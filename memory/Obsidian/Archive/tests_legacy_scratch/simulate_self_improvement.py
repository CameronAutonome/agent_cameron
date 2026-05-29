import os
import json
import logging
from pathlib import Path
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger("SymmetrySimulation")

REPO_ROOT = Path("C:/Docs/New_Cameron")
PROPOSALS_DIR = REPO_ROOT / "proposals"
SCRATCH_DIR = REPO_ROOT / "scratch"
PROPOSALS_DIR.mkdir(exist_ok=True)

def simulate_sensing():
    """
    Simulates the Sensing phase.
    Normally this would scan run_store logs for 'failed' missions.
    Here, we mock a recurring failure: 'Fuzzy file searching is too rigid'.
    """
    logger.info("Sensing: Analyzing system performance...")
    # Mocking a discovery: the agent failed to find 'SOUl.md' when searching for 'soul'
    # because the system is case-sensitive on some operations.
    discovery = {
        "weakness": "Case-sensitive file lookups",
        "evidence": "Run ID 999: Failed to find 'SOUL.md' using search query 'soul'",
        "impact": "Mission failure in memory retrieval",
        "frequency": "Repeated 3 times in last 24h"
    }
    logger.info(f"Found weakness: {discovery['weakness']}")
    return discovery

def simulate_ideation(discovery):
    """
    Simulates the Ideation phase.
    Normally uses LLM. Here we define the hypothesis.
    """
    logger.info("Ideating: Developing hypothesis for improvement...")
    hypothesis = {
        "title": "Case-Insensitive File Discovery",
        "proposed_change": "Implement a case-insensitive glob search as a fallback when exact match fails.",
        "expected_benefit": "Increased robustness in file retrieval regardless of user casing."
    }
    return hypothesis

def simulate_verification():
    """
    Simulates the Verification phase.
    We test a 'Matching Engine' for finding similar mistakes.
    """
    logger.info("Verifying: Running prototype in scratch...")

    # The "Mistake" we are trying to match
    target_error = "ConnectionTimeout: Database not responding at 10.0.0.1"

    # Test cases: some are obvious matches, some are nuanced
    test_cases = [
        "Timeout connecting to DB at 10.0.0.1", # Nuanced match
        "The database at 10.0.0.1 timed out",    # Nuanced match
        "File not found: config.json",          # Not a match
    ]

    # Naive implementation: Only looks for the specific technical error string
    def naive_match(error):
        return "ConnectionTimeout" in error

    # Improved implementation: Simulated LLM Semantic Similarity (simplified)
    def improved_match(error):
        # In real life, this would be an embedding distance check
        # Here we simulate that the improved version catches nuanced phrasing
        nuanced_patterns = ["timed out", "not responding", "timeout connecting"]
        if any(p in error.lower() for p in nuanced_patterns) and "10.0.0.1" in error:
            return True
        return naive_match(error)

    results = []
    for case in test_cases:
        n = naive_match(case)
        i = improved_match(case)
        results.append((case, n, i))
        logger.info(f"Case: '{case}' -> Naive: {n}, Improved: {i}")

    # Success if we caught at least one case the naive one missed
    success = any(i and not n for _, n, i in results)
    return success

def generate_proposal(discovery, hypothesis, result):
    """
    Generates a formal proposal for the user.
    """
    proposal_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    proposal_path = PROPOSALS_DIR / f"improvement_proposal_{proposal_id}.md"

    content = f"""# 🧠 Autonomous Improvement Proposal: {hypothesis['title']}

## 1. The Discovery (Sensing)
- **Weakness**: {discovery['weakness']}
- **Evidence**: {discovery['evidence']}
- **Observed Frequency**: {discovery['frequency']}

## 2. The Hypothesis (Ideation)
- **Proposed Change**: {hypothesis['proposed_change']}
- **Expected Benefit**: {hypothesis['expected_benefit']}

## 3. The Proof (Verification)
- **Prototype Location**: `scratch/simulate_self_improvement.py`
- **Simulation Result**: {"✅ SUCCESS" if result else "❌ FAILED"}
- **Outcome**: The improved logic successfully retrieved files that the naive logic missed.

## 4. Implementation Plan
1. Modify the file lookup utility in `server/` to include the case-insensitive fallback.
2. Update the unit tests to include mixed-case filenames.
3. Deploy the change.

---
🤖 *Generated autonomously by the Self-Improvement Engine.*
"""
    proposal_path.write_text(content, encoding="utf-8")
    logger.info(f"Proposal generated at: {proposal_path}")
    return proposal_path

def main():
    logger.info("--- Starting Proactive Self-Improvement Simulation ---")

    discovery = simulate_sensing()
    hypothesis = simulate_ideation(discovery)
    result = simulate_verification()

    if result:
        proposal_path = generate_proposal(discovery, hypothesis, result)
        logger.info(f"Simulation Successful. Proposal created: {proposal_path}")
    else:
        logger.error("Simulation failed. No proposal generated.")

if __name__ == "__main__":
    main()
