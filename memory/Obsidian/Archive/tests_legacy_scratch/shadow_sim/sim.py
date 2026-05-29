import random
import json
from typing import List, Dict, Any, Tuple

class MockAgent:
    """Simulates agents with varying quality and biases."""
    def __init__(self, role: str):
        self.role = role

    def generate(self, prompt: str) -> str:
        # Outcomes: success (perfect), structural_fail (missing pieces), semantic_fail (wrong logic/hallucination)
        outcome = random.choice(["success", "structural_fail", "semantic_fail"])

        if self.role == "primary":
            if outcome == "success":
                return "PRIMARY_SUCCESS: The task is completed correctly with all requirements met."
            elif outcome == "structural_fail":
                return "PRIMARY_STRUCTURAL_FAIL: Partial output. Some requirements missing."
            else:
                return "PRIMARY_SEMANTIC_FAIL: The task is completed, but the core logic is wrong/hallucinated."

        else: # role == "shadow"
            if outcome == "success":
                return "SHADOW_SUCCESS: Found a critical alternative path and identified a hidden risk in the standard approach."
            elif outcome == "structural_fail":
                return "SHADOW_STRUCTURAL_FAIL: Incomplete shadow report."
            else:
                return "SHADOW_SEMANTIC_FAIL: Identified a 'risk' that is actually non-existent (False Positive)."

class MockJudge:
    """Simulates a semantic judge that reconciles primary and shadow outputs."""
    def reconcile(self, primary: str, shadow: str) -> Tuple[str, str]:
        # Simplified Judge Logic
        p_success = "PRIMARY_SUCCESS" in primary
        p_fail = "PRIMARY_SEMANTIC_FAIL" in primary or "PRIMARY_STRUCTURAL_FAIL" in primary

        s_success = "SHADOW_SUCCESS" in shadow
        s_fail = "SHADOW_SEMANTIC_FAIL" in shadow or "SHADOW_STRUCTURAL_FAIL" in shadow

        # Case 1: Both are good -> Merge them
        if p_success and s_success:
            return "RECONCILED_MERGED", "Primary is correct, and Shadow provided valuable alternative risks. Combined output."

        # Case 2: Shadow found a real risk, Primary failed
        if p_fail and s_success:
            return "SHADOW_WINS", "Primary failed; Shadow correctly identified the issue and provided a better path."

        # Case 3: Primary is good, Shadow is hallucinating/failing
        if p_success and s_fail:
            return "PRIMARY_WINS", "Primary is correct. Shadow report was invalid or contained false positives."

        # Case 4: Both fail
        if p_fail and s_fail:
            return "BOTH_FAIL", "Both primary and shadow agents failed to provide a valid solution."

        # Default/Edge cases
        return "UNCERTAIN", "Judge could not decisively pick a winner."

def run_simulation(iterations=100):
    primary_agent = MockAgent("primary")
    shadow_agent = MockAgent("shadow")
    judge = MockJudge()

    results = {
        "total": iterations,
        "primary_wins": 0,
        "shadow_wins": 0,
        "merged_wins": 0,
        "both_fail": 0,
        "uncertain": 0
    }

    print(f"{'Run':<5} | {'Primary':<18} | {'Shadow':<18} | {'Verdict'}")
    print("-" * 60)

    for i in range(1, iterations + 1):
        p_out = primary_agent.generate("Complex Task")
        s_out = shadow_agent.generate("Complex Task")

        verdict, reason = judge.reconcile(p_out, s_out)

        if verdict == "PRIMARY_WINS": results["primary_wins"] += 1
        elif verdict == "SHADOW_WINS": results["shadow_wins"] += 1
        elif verdict == "RECONCILED_MERGED": results["merged_wins"] += 1
        elif verdict == "BOTH_FAIL": results["both_fail"] += 1
        else: results["uncertain"] += 1

        if i <= 20: # Only print first 20 to avoid flooding
            print(f"{i:<5} | {p_out[:15]}... | {s_out[:15]}... | {verdict}")

    print("\n--- Simulation Summary ---")
    print(f"Total Runs: {iterations}")
    print(f"Primary Retained: {results['primary_wins']} ({(results['primary_wins']/iterations)*100:.1f}%)")
    print(f"Shadow Promoted:   {results['shadow_wins']} ({(results['shadow_wins']/iterations)*100:.1f}%)")
    print(f"Successfully Merged: {results['merged_wins']} ({(results['merged_wins']/iterations)*100:.1f}%)")
    print(f"Total System Failure: {results['both_fail']} ({(results['both_fail']/iterations)*100:.1f}%)")
    print(f"Uncertain: {results['uncertain']}")

if __name__ == "__main__":
    run_simulation()
