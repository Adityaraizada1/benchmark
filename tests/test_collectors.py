"""Tests for data collectors."""

import pytest
from unittest.mock import patch, MagicMock


class TestSeedDataCollector:
    """Tests for the seed data collector."""

    def test_generate_default_seed_returns_records(self):
        from collectors.seed_data import SeedDataCollector
        collector = SeedDataCollector()
        records = collector._generate_default_seed()
        assert len(records) > 0
        assert all("kpi_name" in r for r in records)
        assert all("kpi_value" in r for r in records)
        assert all("department" in r for r in records)

    def test_seed_covers_all_departments(self):
        from collectors.seed_data import SeedDataCollector
        from config.settings import DEPARTMENTS
        collector = SeedDataCollector()
        records = collector._generate_default_seed()
        departments = set(r["department"] for r in records)
        for dept in DEPARTMENTS:
            assert dept in departments, f"Missing department: {dept}"

    def test_seed_covers_all_pillars(self):
        from collectors.seed_data import SeedDataCollector
        from config.settings import PILLARS
        collector = SeedDataCollector()
        records = collector._generate_default_seed()
        pillars = set(r["pillar"] for r in records)
        for pillar in PILLARS:
            assert pillar in pillars, f"Missing pillar: {pillar}"

    def test_seed_has_multiple_years(self):
        from collectors.seed_data import SeedDataCollector
        collector = SeedDataCollector()
        records = collector._generate_default_seed()
        years = set(r["year"] for r in records if r.get("year"))
        assert len(years) >= 3, "Should cover at least 3 years"

    def test_load_from_csv(self, tmp_path):
        from collectors.seed_data import SeedDataCollector
        import csv

        csv_path = tmp_path / "test.csv"
        with open(csv_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=[
                "kpi_name", "kpi_value", "unit", "department", "pillar",
                "industry", "region", "year", "quarter", "company_size",
                "description", "is_higher_better",
            ])
            writer.writeheader()
            writer.writerow({
                "kpi_name": "Test KPI",
                "kpi_value": "42.5",
                "unit": "%",
                "department": "Engineering",
                "pillar": "Speed",
                "industry": "Technology",
                "region": "Global",
                "year": "2024",
                "quarter": "",
                "company_size": "",
                "description": "Test",
                "is_higher_better": "true",
            })

        collector = SeedDataCollector()
        records = collector._load_from_csv(csv_path)
        assert len(records) == 1
        assert records[0]["kpi_name"] == "Test KPI"
        assert records[0]["kpi_value"] == 42.5


class TestStackOverflowCollector:
    """Tests for Stack Overflow collector."""

    def test_returns_records(self):
        from collectors.stackoverflow import StackOverflowCollector
        collector = StackOverflowCollector()
        records = collector.collect()
        assert len(records) > 0
        assert all("kpi_name" in r for r in records)

    def test_salary_data_present(self):
        from collectors.stackoverflow import StackOverflowCollector
        collector = StackOverflowCollector()
        records = collector.collect()
        salary_records = [r for r in records if "Salary" in r["kpi_name"]]
        assert len(salary_records) > 0


class TestWorldBankCollector:
    """Tests for World Bank collector (REST fallback)."""

    def test_country_to_region(self):
        from collectors.world_bank import WorldBankCollector
        assert WorldBankCollector._country_to_region("USA") == "North America"
        assert WorldBankCollector._country_to_region("DEU") == "Europe"
        assert WorldBankCollector._country_to_region("JPN") == "Asia Pacific"
        assert WorldBankCollector._country_to_region("XXX") == "Global"

    def test_get_unit(self):
        from collectors.world_bank import WorldBankCollector
        assert WorldBankCollector._get_unit("NY.GDP.PCAP.CD") == "USD"
        assert WorldBankCollector._get_unit("GB.XPD.RSDV.GD.ZS") == "%"
