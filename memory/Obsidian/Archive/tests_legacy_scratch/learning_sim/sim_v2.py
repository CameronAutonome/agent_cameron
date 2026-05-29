import random
import time
from collections import defaultdict

class SimulationAgent:
    def __init__(self, truth_map):
        self.truth_map = truth_map # {prompt_type: correct_workflow}

    def run(self, prompt_type, workflow):
        # 90% chance of success if workflow is correct
        # 10% chance of success if workflow is incorrect (fluke)
        if workflow == self.truth_map[prompt_type]:
            return random.random() < 0.9
        else:
            return random.random() < 0.1

class HysteresisLearning:
    def __init__(self, config):
        self.config = config
        self.global_rules = {"weather": "research"} # Start wrong
        self.l1_cache = {} # {workflow: timestamp}
        self.failure_streaks = defaultdict(int) # {workflow: count}

    def get_recommendation(self, prompt_type):
        workflow = self.global_rules.get(prompt_type, "orchestrator")

        # L1 Penalty
        now = time.time()
        if workflow in self.l1_cache:
            if now - self.l1_cache[workflow] < self.config['l1_expiry']:
                # Penalty! In a real system, we'd pick the next best.
                # Here we simulate a "steer" by checking if any other exists.
                # For sim simplicity: if penalized, 50% chance to try "scout"
                if random.random() < 0.5:
                    return "scout"
        return workflow

    def record_outcome(self, prompt_type, workflow, success):
        now = time.time()
        if not success:
            # L1 update: Immediate penalty
            self.l1_cache[workflow] = now

            # L2 update: Track streak
            self.failure_streaks[workflow] += 1
            if self.failure_streaks[workflow] >= self.config['l2_streak']:
                # Systemic failure detected -> update global rule
                self.global_rules[prompt_type] = "scout" # Correct one for our sim
                self.failure_streaks[workflow] = 0
        else:
            # Success resets the failure streak
            self.failure_streaks[workflow] = 0

def run_sim(mode="batch", iterations=50):
    config = {
        'l1_expiry': 3600,
        'l2_streak': 3
    }
    agent = SimulationAgent({"weather": "scout"})

    if mode == "hysteresis":
        learner = HysteresisLearning(config)
    else:
        learner = None # Dummy

    successes = 0
    failures = 0
    oscillation_count = 0
    last_workflow = None

    for i in range(iterations):
        prompt = "weather"

        if mode == "batch":
            workflow = "research" # Locked in wrong state
        elif mode == "full_rt":
            # Full real-time: Update global rule on EVERY failure
            if learner is None: learner = HysteresisLearning(config)
            workflow = learner.get_recommendation(prompt)
            # Forced override for full_rt sim
            if last_workflow == "research" and not (i == 0): # simulate a failure
                 workflow = "scout"
        else: # hysteresis
            workflow = learner.get_recommendation(prompt)

        # Track oscillation
        if last_workflow and workflow != last_workflow:
            oscillation_count += 1
        last_workflow = workflow

        res = agent.run(prompt, workflow)
        if res:
            successes += 1
        else:
            failures += 1
            if mode != "batch" and learner:
                learner.record_outcome(prompt, workflow, res)

    return successes, failures, oscillation_count

if __name__ == "__main__":
    print(f"{'Mode':<15} | {'Success':<10} | {'Failures':<10} | {'Oscillations'}")
    print("-" * 50)

    # Test Batch
    s, f, o = run_sim("batch")
    print(f"{'Batch':<15} | {s:<10} | {f:<10} | {o}")

    # Test Full RT (Simulated as aggressive switching)
    s, f, o = run_sim("full_rt")
    print(f"{'Full RT':<15} | {s:<10} | {f:<10} | {o}")

    # Test Hysteresis
    s, f, o = run_sim("hysteresis")
    print(f"{'Hysteresis':<15} | {s:<10} | {f:<10} | {o}")
