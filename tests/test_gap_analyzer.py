import json
import pytest
from pathlib import Path
import tempfile
import shutil
from server.capability_gap_analyzer import CapabilityGapAnalyzer

def test_detects_stagnant_routing_gap():
    # Setup a temporary environment
    tmp_dir = Path(tempfile.mkdtemp())
    server_dir = tmp_dir / "server"
    server_dir.mkdir()

    # 1. Create a performance file with low accuracy for 'analysis'
    perf_metrics = {
        "routing_accuracy": {
            "accuracy_by_task_type": {
                "analysis": {"attempts": 10, "successes": 2} # 20% accuracy
            }
        }
    }
    with open(server_dir / "performance_metrics.json", "w") as f:
        json.dump(perf_metrics, f)

    # 2. Create an optimization history with multiple attempts to fix 'analysis'
    opt_history = {
        "optimizations": [
            {"optimizations": [{"target": "analysis", "action": "enhance_intent_recognition"}]},
            {"optimizations": [{"target": "analysis", "action": "enhance_intent_recognition"}]},
            {"optimizations": [{"target": "analysis", "action": "enhance_intent_recognition"}]},
        ]
    }
    with open(server_dir / "optimization_history.json", "w") as f:
        json.dump(opt_history, f)

    # Execute the analyzer
    analyzer = CapabilityGapAnalyzer(tmp_dir)
    gaps = analyzer.analyze_gaps()

    # Assertions
    assert len(gaps) > 0
    assert gaps[0].area == "Routing: analysis"
    assert gaps[0].priority == "High"
    assert "stagnant" in gaps[0].observed_failure_pattern.lower() or "optimized 3 times" in gaps[0].observed_failure_pattern

    shutil.rmtree(tmp_dir)

if __name__ == "__main__":
    # Allow running directly without pytest
    try:
        test_detects_stagnant_routing_gap()
        print("Test Passed: CapabilityGapAnalyzer correctly identified the stagnant gap.")
    except AssertionError as e:
        print(f"Test Failed: {e}")
    except Exception as e:
        print(f"An error occurred: {e}")
