import pytest
from pathlib import Path
import tempfile
import shutil
import json
from server.learning_system import LearningSystem

def test_semantic_routing_improvement():
    # Setup a temporary environment
    tmp_dir = Path(tempfile.mkdtemp())
    server_dir = tmp_dir / "server"
    server_dir.mkdir()

    # 1. Create minimal patterns with some task_type mappings
    # We map the categories from SemanticIntentClassifier to actual workflows
    patterns = {
        "intent_patterns": {},
        "workflow_success_patterns": {},
        "routing_rules": {},
        "task_type_mapping": {
            "analysis": {"analysis_workflow": 10},
            "scout": {"scout_workflow": 10},
            "research": {"research_workflow": 10},
            "general": {"general_workflow": 10}
        },
        "last_updated": "2026-05-29T00:00:00"
    }
    with open(server_dir / "learning_patterns.json", "w") as f:
        json.dump(patterns, f)

    # Initialize system
    ls = LearningSystem(tmp_dir)

    # Test cases: (intent, expected_workflow)
    test_cases = [
        ("Audit the database layer for race conditions", "analysis_workflow"),
        ("Where are the auth handlers defined?", "scout_workflow"),
        ("Compare Redis vs Postgres for our state management", "research_workflow"),
        ("Fix the typo in README", "general_workflow"),
    ]

    for intent, expected in test_cases:
        workflow, confidence = ls.improve_intent_recognition(intent)
        print(f"Intent: {intent} -> Workflow: {workflow} (Conf: {confidence})")
        assert workflow == expected, f"Failed for intent: {intent}. Got {workflow}, expected {expected}"

    shutil.rmtree(tmp_dir)

if __name__ == "__main__":
    try:
        test_semantic_routing_improvement()
        print("Test Passed: Semantic routing is now correctly identifying failing categories.")
    except AssertionError as e:
        print(f"Test Failed: {e}")
    except Exception as e:
        print(f"An error occurred: {e}")
