import json
import sys
from pathlib import Path

# Add root and server to path to handle both absolute and relative imports
root = Path("C:/Docs/New_Cameron")
sys.path.append(str(root))
sys.path.append(str(root / "server"))

from server.performance_tracker import PerformanceTracker
from server.mistake_analyzer import MistakeAnalyzer
from server.post_mortem_service import PostMortemService
from server.memory_manager import MemoryManager
from server.guardrail_service import GuardrailService
from server.run_store import RunStore

def test_learning_loop():
    # Setup
    repo_root = root
    run_store = RunStore(repo_root)
    tracker = PerformanceTracker(repo_root)
    mem_manager = MemoryManager(repo_root)
    pm_service = PostMortemService(repo_root)
    guardrails = GuardrailService(repo_root)

    test_workflow = "development"
    test_error = "ModuleNotFoundError: No module named 'fake_package'"
    test_prompt = "Implement a new feature using fake_package"

    # Create runs in DB so RunStore can find them
    run1 = run_store.create_run(test_workflow, {"prompt": test_prompt})
    run2 = run_store.create_run(test_workflow, {"prompt": test_prompt})

    run_id1 = run1['id']
    run_id2 = run2['id']

    # Add some fake logs to make post-mortem useful
    run_store.append_log(run_id1, "Attempting to import fake_package...")
    run_store.append_log(run_id1, f"ERROR: {test_error}")
    run_store.append_log(run_id2, "Attempting to import fake_package again...")
    run_store.append_log(run_id2, f"ERROR: {test_error}")

    print("--- Step 1: Simulate first failure ---")
    # 1st failure
    is_repeated = tracker.track_task_performance(
        run_id1, test_workflow, 0, 1, False, error_string=test_error
    )
    print(f"First failure repeated? {is_repeated}") # Should be False

    print("\n--- Step 2: Simulate second failure ---")
    # 2nd failure
    is_repeated = tracker.track_task_performance(
        run_id2, test_workflow, 0, 1, False, error_string=test_error
    )
    print(f"Second failure repeated? {is_repeated}") # Should be True

    if is_repeated:
        print("\n--- Step 3: Trigger Post-Mortem ---")
        sig_id = tracker.mistake_analyzer._generate_signature(test_workflow, test_error)
        log_entry = tracker.mistake_analyzer.logs.get(sig_id, {})

        analysis = pm_service.perform_post_mortem(
            signature_id=sig_id,
            failure_instances=log_entry.get("failure_instances", []),
            workflow=test_workflow,
            error_sample=log_entry.get("error_sample", "Unknown Error")
        )

        anchor_path = mem_manager.register_cautionary_anchor(
            key=sig_id,
            pattern=analysis.get("pattern", "Test Pattern"),
            root_cause=analysis.get("root_cause", "Test Cause"),
            correction=analysis.get("correction", "Test Correction"),
            severity=analysis.get("severity", "High")
        )
        print(f"Cautionary Anchor created at: {anchor_path}")

    print("\n--- Step 4: Verify Guardrail Injection ---")
    warning = guardrails.get_guardrail_warning(test_prompt, test_workflow)

    if warning:
        print("Guardrail Warning Injected!")
        print(f"Warning Content:\n{warning}")
    else:
        print("Guardrail Warning NOT injected.")

if __name__ == "__main__":
    test_learning_loop()
