import random

class ValidationEngine:
    """
    Implements the Hybrid Validation approach.
    """
    def __init__(self, llm_client=None):
        self.llm_client = llm_client

    def validate_structural(self, output: str, prompt: str) -> tuple[bool, str]:
        """Tier 1: Fast, deterministic checks."""
        # Check for 'Odin' (Semantic keyword)
        if "Odin" not in output:
            return False, "Missing required keyword 'Odin'"

        # Check length (under 20 words)
        word_count = len(output.split())
        if word_count > 20:
            return False, f"Output too long: {word_count} words"

        return True, "Structural check passed"

    def validate_semantic(self, output: str, prompt: str) -> tuple[bool, str]:
        """Tier 2: LLM-based semantic judgment (Mocked for sim)."""
        # In reality, this would call the LLM.
        # We simulate the judge by checking if the output looks like a hallucination/fail.
        if "neon green" in output.lower() or "liquid gold" in output.lower():
            return False, "Semantic Failure: Hallucination detected"

        if "structural failure" in output.lower():
            return False, "Semantic Failure: Agent admitted to ignoring constraints"

        return True, "Semantic check passed"

def run_simulation(iterations=10):
    from mock_agent import MockAgent, get_prompt

    agent = MockAgent()
    validator = ValidationEngine()
    prompt = get_prompt()

    results = {
        "technical_successes": 0,
        "semantic_successes": 0,
        "total_runs": iterations
    }

    print(f"{'Run':<5} | {'Status':<15} | {'Structural':<15} | {'Semantic':<15} | {'Outcome'}")
    print("-" * 70)

    for i in range(1, iterations + 1):
        try:
            output = agent.generate(prompt)
            # TECHNICAL SUCCESS: It didn't crash
            results["technical_successes"] += 1

            # TIER 1: Structural
            s_ok, s_msg = validator.validate_structural(output, prompt)

            # TIER 2: Semantic
            sem_ok, sem_msg = validator.validate_semantic(output, prompt)

            if s_ok and sem_ok:
                results["semantic_successes"] += 1
                status = "Succeeded"
            else:
                status = "Silent Fail"

            print(f"{i:<5} | {status:<15} | {s_msg[:15]:<15} | {sem_msg[:15]:<15} | {output[:30]}...")

        except Exception as e:
            status = "Crash"
            print(f"{i:<5} | {status:<15} | {'FAIL':<15} | {'FAIL':<15} | {str(e)[:30]}...")

    print("\n--- Simulation Summary ---")
    print(f"Total Runs: {results['total_runs']}")
    print(f"Technical Success (No Crash): {results['technical_successes']} ({results['technical_successes']/iterations*100:.1f}%)")
    print(f"Semantic Success (True Quality): {results['semantic_successes']} ({results['semantic_successes']/iterations*100:.1f}%)")
    print(f"Silent Failure Rate: {(results['technical_successes'] - results['semantic_successes'])/iterations*100:.1f}%")

if __name__ == "__main__":
    run_simulation(20)
