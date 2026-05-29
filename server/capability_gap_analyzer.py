import json
from pathlib import Path
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass, asdict

@dataclass
class GapProposal:
    area: str
    observed_failure_pattern: str
    hypothesized_gap: str
    proposed_solution: str
    priority: str # 'Low', 'Medium', 'High'

    def to_dict(self):
        return asdict(self)

class CapabilityGapAnalyzer:
    """
    Analyzes performance metrics and optimization history to identify
    systemic capability gaps rather than just tuning parameters.
    """
    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        self.perf_file = repo_root / "server" / "performance_metrics.json"
        self.opt_file = repo_root / "server" / "optimization_history.json"

    def analyze_gaps(self) -> List[GapProposal]:
        gaps = []

        # Load data
        perf_data = self._load_json(self.perf_file)
        opt_data = self._load_json(self.opt_file)

        if not perf_data or not opt_data:
            return gaps

        # 1. Detect "Stagnant Optimizations"
        # If the same target is optimized multiple times but accuracy remains low/flat,
        # it's not a tuning problem; it's a capability gap.
        optimizations = opt_data.get("optimizations", [])
        target_counts = {}

        for entry in optimizations:
            for opt in entry.get("optimizations", []):
                target = opt.get("target")
                if target:
                    target_counts[target] = target_counts.get(target, 0) + 1

        for target, count in target_counts.items():
            if count >= 3: # Stagnant if we've tried 3+ times
                # Check current accuracy for this target
                accuracy = 0.0
                routing_acc = perf_data.get("routing_accuracy", {})
                acc_by_type = routing_acc.get("accuracy_by_task_type", {})
                if target in acc_by_type:
                    # Mocking a success rate calculation from the a-priori data
                    stats = acc_by_type[target]
                    if stats.get("attempts", 0) > 0:
                        accuracy = (stats.get("successes", 0) / stats.get("attempts", 0)) * 100

                if accuracy < 60.0: # Still failing significantly
                    gaps.append(GapProposal(
                        area=f"Routing: {target}",
                        observed_failure_pattern=f"Target '{target}' has been optimized {count} times but remains at {accuracy:.1f}% accuracy.",
                        hypothesized_gap=f"The system lacks the semantic depth or specific toolset to reliably distinguish {target} intents.",
                        proposed_solution=f"Develop a specialized intent-classifier or a dedicated {target}-expert agent with a tailored system prompt.",
                        priority="High" if accuracy < 30.0 else "Medium"
                    ))

        return gaps

    def _load_json(self, path: Path) -> Dict[str, Any]:
        try:
            if path.exists():
                with open(path, 'r') as f:
                    return json.load(f)
        except Exception:
            pass
        return {}

if __name__ == "__main__":
    # Simple CLI for manual verification
    import sys
    from pathlib import Path

    root = Path("C:/Docs/cameron1") # Adjusted for environment
    analyzer = CapabilityGapAnalyzer(root)
    gaps = analyzer.analyze_gaps()
    print(json.dumps([g.to_dict() for g in gaps], indent=2))
