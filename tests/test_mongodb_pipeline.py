"""
Tests for MongoDB data cleaner and normalizer using mongomock.
"""

import pytest
import mongomock
from unittest.mock import patch
from datetime import datetime, timezone

from processing.cleaner import clean_and_store_benchmarks
from processing.normalizer import normalize_all_benchmarks
from processing.trend_analyzer import create_history_snapshot


@pytest.fixture
def mock_db():
    """Create a mock MongoDB database using mongomock."""
    client = mongomock.MongoClient()
    db = client["test_db"]
    return db


@patch("processing.cleaner.get_db")
@patch("processing.normalizer.get_db")
@patch("processing.trend_analyzer.get_db")
def test_mongodb_etl_pipeline(mock_trend_db, mock_norm_db, mock_clean_db, mock_db):
    """Test the cleaning, normalization, and snapshot pipeline end-to-end on MongoDB."""
    mock_clean_db.return_value = mock_db
    mock_norm_db.return_value = mock_db
    mock_trend_db.return_value = mock_db

    # 1. Setup mock source
    source_id = mock_db.data_sources.insert_one({
        "name": "Test Source",
        "source_type": "api",
        "refresh_schedule": "weekly"
    }).inserted_id

    # 2. Insert mock raw records
    mock_db.raw_benchmarks.insert_many([
        {
            "source_id": source_id,
            "collection_key": "key1",
            "raw_data": {
                "kpi_name": "Deployment Frequency",
                "kpi_value": 10.0,
                "unit": "per week",
                "department": "Engineering",
                "industry": "Technology",
                "company_size": "Startup (1-50)",
                "region": "Global",
                "year": 2024,
                "is_higher_better": True
            }
        },
        {
            "source_id": source_id,
            "collection_key": "key2",
            "raw_data": {
                "kpi_name": "Deployment Frequency",
                "kpi_value": 15.0,
                "unit": "per week",
                "department": "Engineering",
                "industry": "Technology",
                "company_size": "Startup (1-50)",
                "region": "Global",
                "year": 2023,
                "is_higher_better": True
            }
        }
    ])

    # 3. Clean
    cleaned_count = clean_and_store_benchmarks()
    assert cleaned_count == 2
    assert mock_db.benchmarks.count_documents({}) == 2

    # 4. Normalize
    normalized_count = normalize_all_benchmarks()
    assert normalized_count == 2

    # Verify score is embedded
    doc = mock_db.benchmarks.find_one({"year": 2024})
    assert "scores" in doc
    assert doc["scores"]["pillar"] == "Speed"
    # Predefined bounds for Deployment Frequency are (0, 30, True) => 10.0 is 33.33%
    assert doc["scores"]["normalized_score"] == 33.33

    # 5. History snapshot
    snapshot_count = create_history_snapshot()
    assert snapshot_count == 2
    assert mock_db.historical_data.count_documents({}) == 2
