import pytest
import os
import json
import sqlite3
from core.database import (
    generate_job_hash,
    check_job_match,
    init_db,
    save_job,
    get_last_run_date,
    set_last_run_date,
    get_connection
)

@pytest.fixture(autouse=True)
def setup_test_db(monkeypatch):
    """Override database path for testing and initialize it."""
    test_db = "test_job_hunt.db"
    monkeypatch.setattr("core.database.DB_PATH", test_db)
    
    # Initialize the database
    init_db()
    
    yield
    
    # Clean up test database
    if os.path.exists(test_db):
        try:
            os.remove(test_db)
        except Exception as e:
            print(f"Failed to clean up test DB: {e}")

def test_generate_job_hash():
    h1 = generate_job_hash("BBVA", "Software Developer")
    h2 = generate_job_hash("bbva  ", "  software developer  ")
    assert h1 == h2
    assert len(h1) == 64

def test_save_job_and_deduplication():
    h = generate_job_hash("Test Company", "Test Role")
    # Save first time
    saved1 = save_job(h, "Test Role", "Test Company", "Test description", "https://example.com", "Remote", "$100,000", "Pending_Tailoring")
    assert saved1 is True
    
    # Save second time (duplicate)
    saved2 = save_job(h, "Test Role", "Test Company", "Test description", "https://example.com", "Remote", "$100,000", "Pending_Tailoring")
    assert saved2 is False

def test_system_state_last_run_date():
    set_last_run_date("2026-05-26")
    assert get_last_run_date() == "2026-05-26"
    
    set_last_run_date("2026-05-27")
    assert get_last_run_date() == "2026-05-27"

def test_check_job_match(monkeypatch, tmp_path):
    """Test criteria filtering logic."""
    # Write a temporary search_criteria.json
    criteria_data = {
        "target_titles": ["Software Developer", "Front End Developer"],
        "min_salary": 90000,
        "allowed_locations": ["Remote", "Hybrid"]
    }
    
    # Let database.py load our temp criteria file
    config_dir = tmp_path / "config"
    os.makedirs(config_dir, exist_ok=True)
    temp_criteria_path = config_dir / "search_criteria.json"
    with open(temp_criteria_path, "w", encoding="utf-8") as f:
        json.dump(criteria_data, f)
        
    # Monkeypatch the criteria path inside check_job_match
    # database.py does: criteria_path = os.path.join("config", "search_criteria.json")
    # We can temporarily patch os.path.join to return our temp path when config/search_criteria.json is requested.
    original_join = os.path.join
    def mock_join(*args):
        if len(args) >= 2 and args[0] == "config" and args[1] == "search_criteria.json":
            return str(temp_criteria_path)
        return original_join(*args)
    monkeypatch.setattr(os.path, "join", mock_join)
    
    # Test 1: Match everything
    job_ok = {
        "title": "Senior Software Developer",
        "company": "BBVA",
        "description": "Looking for Python developer",
        "location_type": "Remote",
        "salary": "$120,000"
    }
    assert check_job_match(job_ok) == "Pending_Tailoring"
    
    # Test 2: Mismatched Title
    job_bad_title = {
        "title": "Marketing Manager",
        "company": "BBVA",
        "description": "Marketing lead",
        "location_type": "Remote",
        "salary": "$100,000"
    }
    assert check_job_match(job_bad_title) == "Skipped_Unmatched_Criteria"
    
    # Test 3: Mismatched Location
    job_bad_loc = {
        "title": "Software Developer",
        "company": "BBVA",
        "description": "Python dev",
        "location_type": "On-site",
        "salary": "$100,000"
    }
    assert check_job_match(job_bad_loc) == "Skipped_Unmatched_Criteria"
    
    # Test 4: Mismatched Salary
    job_bad_sal = {
        "title": "Software Developer",
        "company": "BBVA",
        "description": "Python dev",
        "location_type": "Remote",
        "salary": "$70,000"
    }
    assert check_job_match(job_bad_sal) == "Skipped_Unmatched_Criteria"

    # Test 5: Missing salary or location should pass Go/No-Go Gateway
    job_missing_fields = {
        "title": "Software Developer",
        "company": "BBVA",
        "description": "Python dev",
    }
    assert check_job_match(job_missing_fields) == "Pending_Tailoring"
