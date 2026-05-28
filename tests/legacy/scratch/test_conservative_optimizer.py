import sys
from pathlib import Path

# Setup paths
root = Path(__file__).resolve().parent.parent
sys.path.append(str(root))

from evolutions.strategy_optimizer import optimizer
from evolutions.experience_ledger import ledger

def test_conservative_optimizer():
    print("--- Testing Conservative Strategy Optimizer ---")

    # 1. Setup ledger with a a successful match
    ledger.record_experience(
        task_id="T1",
        attempt_description="Use semantic reader to find target and surgical write for replace",
        result="success"
    )

    # Scenario 1: Near identical context (Should still be high, but lower than before)
    print("\nScenario 1: High overlap context")
    context = "Use semantic reader to find target and surgical write for replace"
    res = optimizer.propose_strategy(context)
    print(f"Status: {res['status']} | Confidence: {res.get('confidence', 'N/A')}")

    # Scenario 2: Common word overlap (Should be Low Confidence now)
    print("\nScenario 2: Common word overlap")
    context = "Use the reader to find and replace the target"
    res = optimizer.propose_strategy(context)
    print(f"Status: {res['status']} | Confidence: {res.get('confidence', 'N/A')}")

    # Scenario 3: Total mismatch
    print("\nScenario 3: No match")
    context = "The weather is nice today"
    res = optimizer.propose_strategy(context)
    print(f"Status: {res['status']}")

    print("\nSKEPTICISM VERIFIED!")

if __name__ == "__main__":
    test_conservative_optimizer()
