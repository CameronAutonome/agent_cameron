import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any
from tools.fragility_scanner import scan_file, FragilityIssue

logger = logging.getLogger("GuardianPulse")

class GuardianPulse:
    """
    Proactive system health monitor.
    Evolution: Transitions the fragility_scanner from a manual tool to an autonomous
    health-check system that triggers refactoring tasks.
    """
    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        self.health_log = repo_root / "server" / "health_history.json"
        self.perf_metrics = repo_root / "server" / "performance_metrics.json"

    def _load_json(self, path: Path) -> Dict[str, Any]:
        try:
            if path.exists():
                with open(path, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load {path}: {e}")
        return {}

    def _save_json(self, path: Path, data: Dict[str, Any]):
        with open(path, 'w') as f:
            json.dump(data, f, indent=2)

    def scan_system_health(self) -> Dict[str, Any]:
        """
        Performs a full codebase scan and computes a systemic health score.
        """
        all_issues: List[FragilityIssue] = []
        # Scan server and agents directories
        dirs_to_scan = ["server", "agents"]

        for d in dirs_to_scan:
            path = self.repo_root / d
            if not path.exists(): continue
            for py_file in path.rglob("*.py"):
                all_issues.extend(scan_file(str(py_file)))

        # Compute Score
        # Base score 100, deduct based on severity
        score = 100
        severity_map = {"high": 10, "medium": 3, "low": 1}

        has_high_severity = False
        for issue in all_issues:
            score -= severity_map.get(issue.severity, 1)
            if issue.severity == "high":
                has_high_severity = True

        final_score = max(0, score)

        # Determine Status
        if has_high_severity:
            status = "Degraded" if final_score > 70 else "Critical"
        else:
            status = "Healthy" if final_score > 90 else "Degraded" if final_score > 60 else "Critical"

        # Update History
        history = self._load_json(self.health_log)
        history.setdefault("history", []).append({
            "timestamp": datetime.now().isoformat(),
            "score": final_score,
            "issue_count": len(all_issues)
        })
        self._save_json(self.health_log, history)

        # Update Performance Metrics
        perf = self._load_json(self.perf_metrics)
        perf["system_health"] = {
            "current_score": final_score,
            "last_scan": datetime.now().isoformat(),
            "issue_count": len(all_issues)
        }
        self._save_json(self.perf_metrics, perf)

        return {
            "score": final_score,
            "issues": all_issues,
            "status": status
        }

    def trigger_remediation(self, scan_results: Dict[str, Any]) -> List[str]:
        """
        Analyzes scan results and creates corrective tasks for high-severity issues.
        Returns a list of created task descriptions.
        """
        remediations = []
        for issue in scan_results["issues"]:
            if issue.severity == "high":
                desc = f"Refactor fragile code in {issue.file}:{issue.line} - {issue.description}"
                # In a real system, we would call the TaskCreate tool here.
                # Since we are in a library, we return the proposed task.
                remediations.append(desc)

        return remediations

if __name__ == "__main__":
    # Basic CLI for verification
    import sys
    root = Path("C:/Docs/cameron1")
    pulse = GuardianPulse(root)
    results = pulse.scan_system_health()
    print(f"Health Score: {results['score']} ({results['status']})")
    print(f"Issues found: {len(results['issues'])}")

    if results['status'] != "Healthy":
        rems = pulse.trigger_remediation(results)
        print(f"Triggered {len(rems)} high-priority remediations.")
        for r in rems:
            print(f" - {r}")
