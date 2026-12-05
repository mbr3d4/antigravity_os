import os
import sys
import json
import pytest

# Add the scripts directory to the path so we can import the engine
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'scripts')))

from learning_feedback import LearningFeedback
from conftest import create_mock_investigation_state

def _run_learning_test(mock_incident_env, incident_id, pattern_id, pattern_desc):
    """Helper to run the learning engine against a mock state"""
    data_dir = mock_incident_env["data_dir"]
    runs_dir = mock_incident_env["runs_dir"]
    
    state_file = create_mock_investigation_state(runs_dir, incident_id, pattern_id, pattern_desc)
    
    engine = LearningFeedback(data_dir=data_dir)
    success = engine.process_incident(str(state_file))
    
    assert success is True
    
    # Verify the pattern was extracted and scored
    patterns = engine.load_patterns()
    slug = pattern_desc.lower().replace(" ", "_")[:30]
    
    assert slug in patterns["patterns"]
    assert patterns["patterns"][slug]["success_count"] == 1

def test_alertmanager_slack_404(mock_incident_env):
    _run_learning_test(mock_incident_env, "INC-TEST-1", "H1", "alertmanager_slack_404")

def test_rabbitmq_ha_quorum_loss(mock_incident_env):
    _run_learning_test(mock_incident_env, "INC-TEST-2", "H1", "rabbitmq_ha_quorum_loss")

def test_pvc_full_disk_pressure(mock_incident_env):
    _run_learning_test(mock_incident_env, "INC-TEST-3", "H1", "pvc_full_disk_pressure")

def test_node_pressure_oomkilled(mock_incident_env):
    _run_learning_test(mock_incident_env, "INC-TEST-4", "H1", "node_pressure_oomkilled")

def test_dns_failure_coredns(mock_incident_env):
    _run_learning_test(mock_incident_env, "INC-TEST-5", "H1", "dns_failure_coredns")

def test_ingress_5xx_retry_storm(mock_incident_env):
    _run_learning_test(mock_incident_env, "INC-TEST-6", "H1", "ingress_5xx_retry_storm")
