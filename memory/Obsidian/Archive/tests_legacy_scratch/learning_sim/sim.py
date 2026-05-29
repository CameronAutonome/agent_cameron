import random
from collections import Counter

class LearningSim:
    def __init__(self):
        # Initial wrong state: "research" is used for "weather" (should be "scout")
        self.routing_rules = {"weather": "research"}
        self.success_count = 0
        self.failure_count = 0

    def get_recommendation(self, prompt):
        # Simplified routing logic
        keyword = "weather" if "weather" in prompt.lower() else "other"
        return self.routing_rules.get(keyword, "orchestrator")

    def simulate_run(self, workflow):
        # The truth: "weather" tasks ONLY succeed in "scout"
        if "weather" in "the weather is sunny" and workflow == "scout":
            return True
        return False

    def update_rules(self, prompt, workflow, success):
        if not success:
            # Learn that "weather" -> "research" is bad, try "scout"
            self.routing_rules["weather"] = "scout"

def run_batch_test(mode="batch"):
    sim = LearningSim()
    prompts = ["What is the weather?", "Current weather?", "Weather update", "Forecast today", "Weather in NY"]

    results = []
    for p in prompts:
        workflow = sim.get_recommendation(p)
        success = sim.simulate_run(workflow)

        if mode == "realtime" and not success:
            sim.update_rules(p, workflow, success)

        results.append(success)

    if mode == "batch":
        # In batch mode, we only update AFTER the whole batch is done
        # (Simulating the current system behavior)
        pass

    return results

if __name__ == "__main__":
    # Test 1: Current Batch Behavior
    batch_results = run_batch_test(mode="batch")
    # Test 2: Real-time Behavior
    realtime_results = run_batch_test(mode="realtime")

    print(f"Batch Mode Results:    {batch_results} (Success: {sum(batch_results)})")
    print(f"Realtime Mode Results: {realtime_results} (Success: {sum(realtime_results)})")
    print(f"Latency Gap: {len(batch_results) - sum(batch_results)} vs {len(realtime_results) - sum(realtime_results)} failures")
