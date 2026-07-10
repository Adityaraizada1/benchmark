"""
World Bank data collector using the wbgapi library.

Pulls development indicators mapped to departments and pillars.
Free API, no authentication required.
"""

from collectors.base import BaseCollector
from config.settings import WORLD_BANK_INDICATORS

try:
    import wbgapi as wb
    WBGAPI_AVAILABLE = True
except ImportError:
    WBGAPI_AVAILABLE = False


class WorldBankCollector(BaseCollector):
    SOURCE_NAME = "World Bank"
    SOURCE_TYPE = "api"
    SOURCE_URL = "https://data.worldbank.org/"
    SOURCE_DESCRIPTION = "World Development Indicators from the World Bank Open Data portal"
    REFRESH_SCHEDULE = "weekly"

    # Countries to track (G20 + key economies)
    COUNTRIES = [
        "USA", "GBR", "DEU", "FRA", "JPN", "CHN", "IND", "BRA",
        "CAN", "AUS", "KOR", "SGP", "ISR", "SWE", "NLD", "CHE",
    ]

    # Year range
    YEAR_RANGE = range(2018, 2026)

    def collect(self) -> list[dict]:
        if not WBGAPI_AVAILABLE:
            self.logger.warning("wbgapi not installed. Using fallback REST API.")
            return self._collect_via_rest()
        return self._collect_via_wbgapi()

    def _collect_via_wbgapi(self) -> list[dict]:
        """Collect data using the wbgapi Python library."""
        records = []

        for indicator_code, meta in WORLD_BANK_INDICATORS.items():
            try:
                self.logger.info(f"Fetching indicator: {meta['name']} ({indicator_code})")
                data = wb.data.DataFrame(
                    indicator_code,
                    economy=self.COUNTRIES,
                    time=self.YEAR_RANGE,
                    labels=True,
                    columns="time",
                    numericTimeKeys=True,
                )

                if data.empty:
                    self.logger.warning(f"No data for {indicator_code}")
                    continue

                # Iterate over rows (countries) and columns (years)
                for country_label, row in data.iterrows():
                    for year in self.YEAR_RANGE:
                        if year in row.index:
                            value = row[year]
                            if value is not None and str(value) != "nan":
                                records.append({
                                    "kpi_name": meta["name"],
                                    "kpi_value": float(value),
                                    "unit": self._get_unit(indicator_code),
                                    "department": meta["department"],
                                    "pillar": meta["pillar"],
                                    "industry": "All Industries",
                                    "region": self._country_to_region(str(country_label)),
                                    "country_code": str(country_label),
                                    "year": year,
                                    "quarter": None,
                                    "description": f"{meta['name']} for {country_label} ({year})",
                                    "is_higher_better": indicator_code not in [],
                                })
            except Exception as e:
                self.logger.error(f"Error fetching {indicator_code}: {e}")
                continue

        self.logger.info(f"World Bank: collected {len(records)} total records")
        return records

    def _collect_via_rest(self) -> list[dict]:
        """Fallback: collect via World Bank REST API (no wbgapi dependency)."""
        records = []
        base_url = "https://api.worldbank.org/v2"

        for indicator_code, meta in WORLD_BANK_INDICATORS.items():
            try:
                url = f"{base_url}/country/all/indicator/{indicator_code}"
                params = {
                    "format": "json",
                    "per_page": 1000,
                    "date": "2018:2025",
                }
                resp = self._fetch_url(url, params=params)
                data = resp.json()

                if len(data) < 2 or not data[1]:
                    continue

                for entry in data[1]:
                    value = entry.get("value")
                    country_code = entry.get("countryiso3code", "")
                    year_str = entry.get("date", "")

                    if value is None or country_code not in self.COUNTRIES:
                        continue

                    records.append({
                        "kpi_name": meta["name"],
                        "kpi_value": float(value),
                        "unit": self._get_unit(indicator_code),
                        "department": meta["department"],
                        "pillar": meta["pillar"],
                        "industry": "All Industries",
                        "region": self._country_to_region(country_code),
                        "country_code": country_code,
                        "year": int(year_str) if year_str.isdigit() else None,
                        "quarter": None,
                        "description": f"{meta['name']} for {entry.get('country', {}).get('value', country_code)}",
                        "is_higher_better": True,
                    })
            except Exception as e:
                self.logger.error(f"REST fallback error for {indicator_code}: {e}")
                continue

        return records

    @staticmethod
    def _get_unit(indicator_code: str) -> str:
        """Determine unit from indicator code pattern."""
        if "GD.ZS" in indicator_code or "ZS" in indicator_code:
            return "%"
        if "CD" in indicator_code or "KD" in indicator_code:
            return "USD"
        return "index"

    @staticmethod
    def _country_to_region(country_code: str) -> str:
        """Map ISO3 country code to broad region."""
        region_map = {
            "USA": "North America", "CAN": "North America",
            "GBR": "Europe", "DEU": "Europe", "FRA": "Europe",
            "SWE": "Europe", "NLD": "Europe", "CHE": "Europe",
            "JPN": "Asia Pacific", "CHN": "Asia Pacific", "IND": "Asia Pacific",
            "KOR": "Asia Pacific", "SGP": "Asia Pacific", "AUS": "Asia Pacific",
            "BRA": "Latin America", "ISR": "Middle East & Africa",
        }
        return region_map.get(country_code, "Global")
