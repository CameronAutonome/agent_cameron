from pathlib import Path
from server.shadow_swarm_engine import ShadowSwarmEngine

class MockRunStore:
    def __init__(self):
        self.runs = {}
    def create_run(self, workflow, inputs):
        run_id = f"run_{len(self.runs)}"
        self.runs[run_id] = {"id": run_id, "depth": 0}
        return self.runs[run_id]
    def get_run(self, run_id):
        return self.runs.get(run_id, {})
    def update_run(self, run_id, **kwargs):
        self.runs[run_id].update(kwargs)

repo_root = Path(r"C:\Docs\cameron1_Gemini")
run_store = MockRunStore()
swarm = ShadowSwarmEngine(repo_root, run_store)

tests = [
    {"prompt": "What is the weather today?", "workflow": "orchestrator", "expected": False},
    {"prompt": "I need a complete security audit of the primary database and an implementation plan for a zero-trust architecture.", "workflow": "orchestrator", "expected": True},
    {"prompt": "Write a simple hello world function.", "workflow": "orchestrator", "expected": False},
    {"prompt": "Sovereign Charter update for Bella's safety protocols.", "workflow": "research", "expected": True},
]

print(f"{'Prompt':<30} | {'High Stakes?':<12} | {'Result'}")
print("-" * 60)
for t in tests:
    res = swarm.assess_complexity(t["prompt"])
    status = "PASS" if res == t["expected"] else "FAIL"
    print(f"{t['prompt'][:30]:<30} | {str(res):<12} | {status}")
