"""Tests for the data cleaner."""

import pytest
from processing.cleaner import _clean_record, _clean_string, _to_float, _to_int, _standardize_department


class TestCleanString:
    def test_normal_string(self):
        assert _clean_string("hello") == "hello"

    def test_strips_whitespace(self):
        assert _clean_string("  hello  ") == "hello"

    def test_none_returns_none(self):
        assert _clean_string(None) is None

    def test_nan_returns_none(self):
        assert _clean_string("nan") is None
        assert _clean_string("NaN") is None

    def test_null_returns_none(self):
        assert _clean_string("null") is None
        assert _clean_string("None") is None

    def test_empty_returns_none(self):
        assert _clean_string("") is None


class TestToFloat:
    def test_integer(self):
        assert _to_float(42) == 42.0

    def test_string_float(self):
        assert _to_float("3.14") == 3.14

    def test_none(self):
        assert _to_float(None) is None

    def test_invalid_string(self):
        assert _to_float("not_a_number") is None

    def test_nan(self):
        assert _to_float(float("nan")) is None


class TestToInt:
    def test_integer(self):
        assert _to_int(42) == 42

    def test_float_input(self):
        assert _to_int(42.7) == 42

    def test_string_int(self):
        assert _to_int("2024") == 2024

    def test_none(self):
        assert _to_int(None) is None


class TestStandardizeDepartment:
    def test_canonical_names(self):
        assert _standardize_department("Engineering") == "Engineering"
        assert _standardize_department("HR") == "HR"
        assert _standardize_department("Customer Support") == "Customer Support"

    def test_aliases(self):
        assert _standardize_department("eng") == "Engineering"
        assert _standardize_department("human resources") == "HR"
        assert _standardize_department("ops") == "Operations"
        assert _standardize_department("mktg") == "Marketing"
        assert _standardize_department("support") == "Customer Support"

    def test_case_insensitive(self):
        assert _standardize_department("ENGINEERING") == "Engineering"
        assert _standardize_department("hr") == "HR"

    def test_empty_returns_none(self):
        assert _standardize_department("") is None


class TestCleanRecord:
    def test_valid_record(self):
        record = {
            "kpi_name": "Test KPI",
            "kpi_value": 42.5,
            "department": "Engineering",
        }
        result = _clean_record(record)
        assert result is not None
        assert result["kpi_name"] == "Test KPI"
        assert result["kpi_value"] == 42.5
        assert result["department"] == "Engineering"

    def test_missing_kpi_name(self):
        record = {"kpi_value": 42.5, "department": "Engineering"}
        assert _clean_record(record) is None

    def test_missing_value(self):
        record = {"kpi_name": "Test", "department": "Engineering"}
        assert _clean_record(record) is None

    def test_defaults(self):
        record = {
            "kpi_name": "Test",
            "kpi_value": 1,
            "department": "Engineering",
        }
        result = _clean_record(record)
        assert result["industry"] == "All Industries"
        assert result["region"] == "Global"
        assert result["unit"] == ""
