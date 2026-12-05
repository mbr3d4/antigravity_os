import pytest
import os
import shutil
import json
from pathlib import Path

@pytest.fixture
def mock_incident_env(tmp_path):
    """
    Creates a temporary simulated ecosystem for testing the SRE learning scripts.
    Returns the paths to the mock workspace, runs dir, and data dir.
    """
    workspace = tmp_path / "mock_workspace"
    runs_dir = workspace / "runs"
    data_dir = workspace / ".agent" / "data"
    
    runs_dir.mkdir(parents=True)
    (data_dir / "knowledge").mkdir(parents=True)
    
    # Initialize the pattern_statistics mock
    stats_file = data_dir / "knowledge" / "pattern_statistics.json"
    with open(stats_file, "w") as f:
        json.dump({"patterns": {}}, f)
        
    yield {
        "workspace": workspace,
        "runs_dir": runs_dir,
        "data_dir": data_dir
    }

def create_mock_investigation_state(runs_dir, incident_id, pattern_id, pattern_desc, rca_level="RCA-L5"):
    incident_dir = runs_dir / incident_id
    incident_dir.mkdir(exist_ok=True)
    
    state_file = incident_dir / "investigation_state.json"
    state_data = {
        "incident_id": incident_id,
        "phase": "4",
        "rca_resolution_level": rca_level,
        "hypothesis_history": [
            {
                "id": pattern_id,
                "description": pattern_desc,
                "confidence": 0.9,
                "status": "confirmed"
            }
        ],
        "decision_history": []
    }
    
    with open(state_file, "w") as f:
        json.dump(state_data, f)
        
    return state_file
