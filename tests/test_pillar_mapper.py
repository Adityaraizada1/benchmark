"""Tests for the pillar mapper."""

import pytest
from processing.pillar_mapper import get_pillar_for_kpi, get_kpis_by_pillar, get_all_kpi_mappings


class TestPillarMapper:
    """Test pillar mapping logic."""

    def test_exact_match(self):
        assert get_pillar_for_kpi("Deployment Frequency") == "Speed"
        assert get_pillar_for_kpi("Test Coverage") == "Quality"
        assert get_pillar_for_kpi("Revenue per Employee") == "Efficiency"
        assert get_pillar_for_kpi("Conversion Rate") == "Business Impact"
        assert get_pillar_for_kpi("Code Review Turnaround") == "Collaboration"

    def test_keyword_fallback(self):
        # "response time" → Speed (contains "time" and "response")
        assert get_pillar_for_kpi("API Response Time") == "Speed"
        # "error rate" → Quality (contains "error")
        assert get_pillar_for_kpi("Production Error Rate") == "Quality"
        # "cost per" → Efficiency
        assert get_pillar_for_kpi("Cost per Acquisition") == "Efficiency"

    def test_department_default(self):
        # Unknown KPI with no keyword match
        assert get_pillar_for_kpi("Zzz Unknown Metric", "Engineering") == "Speed"
        assert get_pillar_for_kpi("Zzz Unknown Metric", "Finance") == "Business Impact"
        assert get_pillar_for_kpi("Zzz Unknown Metric", "HR") == "Collaboration"
        assert get_pillar_for_kpi("Zzz Unknown Metric", "Legal") == "Quality"

    def test_all_mappings_have_valid_pillars(self):
        from config.settings import PILLARS
        mappings = get_all_kpi_mappings()
        for kpi, pillar in mappings.items():
            assert pillar in PILLARS, f"KPI '{kpi}' mapped to invalid pillar '{pillar}'"

    def test_get_kpis_by_pillar(self):
        speed_kpis = get_kpis_by_pillar("Speed")
        assert "Deployment Frequency" in speed_kpis
        assert "Lead Time for Changes" in speed_kpis

    def test_all_pillars_have_kpis(self):
        from config.settings import PILLARS
        for pillar in PILLARS:
            kpis = get_kpis_by_pillar(pillar)
            assert len(kpis) > 0, f"Pillar '{pillar}' has no KPIs mapped"
