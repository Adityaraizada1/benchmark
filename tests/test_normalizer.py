"""Tests for the KPI normalizer."""

import pytest
from processing.normalizer import normalize_score


class TestNormalizeScore:
    """Test the normalization function."""

    def test_higher_is_better_mid_range(self):
        score, _, _ = normalize_score(50, "Test KPI", True, 0, 100)
        assert score == 50.0

    def test_higher_is_better_max(self):
        score, _, _ = normalize_score(100, "Test KPI", True, 0, 100)
        assert score == 100.0

    def test_higher_is_better_min(self):
        score, _, _ = normalize_score(0, "Test KPI", True, 0, 100)
        assert score == 0.0

    def test_lower_is_better(self):
        # For "lower is better", low values should score high
        score, _, _ = normalize_score(10, "Test KPI", False, 0, 100)
        assert score == 90.0

    def test_lower_is_better_max(self):
        score, _, _ = normalize_score(100, "Test KPI", False, 0, 100)
        assert score == 0.0

    def test_clamping_above_max(self):
        score, _, _ = normalize_score(150, "Test KPI", True, 0, 100)
        assert score == 100.0

    def test_clamping_below_min(self):
        score, _, _ = normalize_score(-10, "Test KPI", True, 0, 100)
        assert score == 0.0

    def test_predefined_bounds_deployment_frequency(self):
        # Deployment Frequency: bounds (0, 30, True)
        score, min_val, max_val = normalize_score(15, "Deployment Frequency")
        assert 0 <= score <= 100
        assert min_val == 0
        assert max_val == 30
        assert score == 50.0

    def test_predefined_bounds_change_failure_rate(self):
        # Change Failure Rate: bounds (0, 30, False) — lower is better
        score, _, _ = normalize_score(0, "Change Failure Rate")
        assert score == 100.0  # 0% failure rate = perfect score

    def test_predefined_bounds_nps(self):
        # NPS Score: bounds (-100, 100, True)
        score, _, _ = normalize_score(50, "NPS Score")
        assert score == 75.0  # 50 is 75% of the way from -100 to 100

    def test_equal_min_max(self):
        # Edge case: should return 50
        score, _, _ = normalize_score(5, "Test KPI", True, 5, 5)
        assert score == 50.0

    def test_returns_tuple(self):
        result = normalize_score(50, "Test KPI", True, 0, 100)
        assert isinstance(result, tuple)
        assert len(result) == 3

    def test_score_always_in_range(self):
        """Property test: score should always be 0-100."""
        import random
        random.seed(42)
        for _ in range(100):
            value = random.uniform(-1000, 1000)
            min_val = random.uniform(-100, 0)
            max_val = random.uniform(1, 1000)
            higher = random.choice([True, False])
            score, _, _ = normalize_score(value, "Random KPI", higher, min_val, max_val)
            assert 0 <= score <= 100, f"Score {score} out of range for value={value}"
