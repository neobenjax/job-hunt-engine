import pytest
import os
import json
from core.config import validate_assets
from core.orchestrator import run_pipeline

def test_validate_assets_missing(monkeypatch, tmp_path):
    """Test that validation fails when files are missing."""
    # Patch config directory to a temporary path where files don't exist
    monkeypatch.setattr("core.config.CONFIG_DIR", str(tmp_path))
    monkeypatch.setattr("core.config.MASTER_PROFILE_PATH", str(tmp_path / "master_profile.json"))
    monkeypatch.setattr("core.config.STYLE_GUIDE_PATH", str(tmp_path / "writing_style_guide.md"))
    monkeypatch.setattr("core.config.BENCHMARKS_PATH", str(tmp_path / "summary_benchmarks.md"))
    monkeypatch.setattr("core.config.SEARCH_CRITERIA_PATH", str(tmp_path / "search_criteria.json"))
    
    assert validate_assets() is False

def test_validate_assets_present(monkeypatch, tmp_path):
    """Test that validation succeeds when all files are present and valid."""
    monkeypatch.setattr("core.config.CONFIG_DIR", str(tmp_path))
    
    master_profile_path = tmp_path / "master_profile.json"
    style_guide_path = tmp_path / "writing_style_guide.md"
    benchmarks_path = tmp_path / "summary_benchmarks.md"
    search_criteria_path = tmp_path / "search_criteria.json"
    
    monkeypatch.setattr("core.config.MASTER_PROFILE_PATH", str(master_profile_path))
    monkeypatch.setattr("core.config.STYLE_GUIDE_PATH", str(style_guide_path))
    monkeypatch.setattr("core.config.BENCHMARKS_PATH", str(benchmarks_path))
    monkeypatch.setattr("core.config.SEARCH_CRITERIA_PATH", str(search_criteria_path))
    
    with open(master_profile_path, "w") as f:
        json.dump({"personal_info": {}}, f)
    with open(style_guide_path, "w") as f:
        f.write("# Style Guide")
    with open(benchmarks_path, "w") as f:
        f.write("# Benchmarks")
    with open(search_criteria_path, "w") as f:
        json.dump({"target_titles": []}, f)
        
    assert validate_assets() is True

def test_dry_run_pipeline(monkeypatch, tmp_path):
    """Test that a dry-run pipeline executes without errors."""
    # Redirect db path to test db
    test_db = tmp_path / "test_orchestrator.db"
    monkeypatch.setattr("core.database.DB_PATH", str(test_db))
    
    # Run the pipeline in dry-run mode.
    # It should complete successfully using fallback mock data and validate_assets from actual config dir.
    success = run_pipeline(dry_run=True)
    assert success is True
    assert os.path.exists(test_db)
