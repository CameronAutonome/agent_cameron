import sys
from pathlib import Path

# Setup paths
root = Path(__file__).resolve().parent.parent
sys.path.append(str(root))

from evolutions.strategy_optimizer import optimizer
from evolutions.experience_ledger import ledger

def test_optimizer_logic():
    print("--- Testing Proactive Strategy Optimizer ---")

    # 1. Setup the ledger with some "Lessons"
    # Lesson A: Success with Semantic Reading
    ledger.record_experience(
        task_id="T1",
        attempt_description="Use semantic reader to find target and surgical write for replace",
        result="success"
    )
    # Lesson B: Failure with Patch solved by Replace
    ledger.record_experience(
        task_id="T2",
        attempt_description="Attempted patch on large file",
        result="failure",
        resolution="Pivoted to replace mode for reliability"
    )

    # Scenario 1: High Confidence Match
    print("\nScenario 1: High Confidence Match (Exact keyword overlap)")
    context = "I need to use a semantic reader and surgical write for replace"
    res = optimizer.propose_strategy(context)
    print(f"Status: {res['status']} | Confidence: {res.get('confidence', 'N/A')} | Strategy: {res.get('proposed_strategy', 'N/A')}")
    assert res["status"] == "high_confidence"

    # Scenario 2: Low Confidence Match (Vague overlap)
    print("\nScenario 2: Low Confidence Match (Weak overlap)")
    context = "I want to modify a file" # Generic context
    res = optimizer.propose_strategy(context)
    print(f"Status: {res['status']} | Confidence: {res.get('confidence', 'N/A')} | Strategy: {res.get('proposed_strategy', 'N/A')}")
    assert res["status"] == "low_confidence"

    # Scenario 3: No match
    print("\nScenario 3: No match")
    context = "The weather is nice today"
    res = optimizer.propose_strategy(context)
    print(f"Status: {res['status']}")
    assert res["status"] == "no_match"

    print("\nSTRATEGY OPTIMIZER LOGIC VERIFIED!")

if __name__ == "__main__":
    test_optimizer_logic()
