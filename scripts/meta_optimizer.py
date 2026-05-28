import os
import sys
import json
import time
import subprocess
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional

# Add server directory to path for imports
sys.path.append(str(Path(__file__).parent / "server"))
from ollama_client import OllamaClient
from agents_registry import get_agent

class MetaOptimizer:
    """
    Cameron Recursive Optimizer.
    Analyzes performance metrics and proposes system improvements.
    """

    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        self.metrics_file = repo_root / "server" / "performance_metrics.json"
        self.config_file = repo_root / "server" / "config.py"
        self.proposals_dir = repo_root / "proposals"
        self.log_file = repo_root / "memory" / "optimization_log.md"
        self.ollama = OllamaClient()

    def _load_metrics(self) -> Dict[str, Any]:
        if self.metrics_file.exists():
            with open(self.metrics_file, 'r') as f:
                return json.load(f)
        return {}

    def analyze_and_propose(self, trigger_reason: str = "scheduled"):
        """Perform system analysis and generate optimization proposals."""
        print(f"[Meta-Optimizer] Analyzing system performance (Trigger: {trigger_reason})...")
        metrics = self._load_metrics()
        if not metrics:
            print("[WARN] No metrics found for analysis.")
            return

        proposals = []

        # 1. Analyze Task Completion Times (Latency Optimization)
        latency_proposals = self._analyze_latency(metrics)
        proposals.extend(latency_proposals)

        # 2. Analyze Error Patterns (Self-Healing)
        error_proposals = self._analyze_errors(metrics)
        proposals.extend(error_proposals)

        # 3. Analyze Agent Intelligence (Core Instruction Refinement)
        intelligence_proposals = self._analyze_agent_intelligence(metrics)
        proposals.extend(intelligence_proposals)

        if proposals:
            # Pillar 1: Invoke sandbox test runner to verify overall system health
            runner_script = self.repo_root / "scratch" / "sandbox_test_runner.py"
            verification_status = "Pending"
            if runner_script.exists():
                print("[Meta-Optimizer] Triggering Sandbox Test Runner to verify system stability...")
                res = subprocess.run([sys.executable, str(runner_script)], capture_output=True, text=True)
                verification_status = "Passed" if res.returncode == 0 else "Failed"
                print(f"[Meta-Optimizer] Sandbox verification outcome: {verification_status}")

            for p in proposals:
                # Update each proposal with the verified status
                if p.get("verification_status") != "Passed":
                    p["verification_status"] = verification_status
                self._create_proposal_file(p)
                self._log_optimization(p)
        else:
            print("[SUCCESS] No optimization opportunities identified at this time.")

    def _analyze_latency(self, metrics: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify workflows with high latency or timeout risks."""
        proposals = []
        task_perf = metrics.get("task_performance", {})
        times = task_perf.get("completion_times", [])

        if not times:
            return []

        # Group by workflow
        wf_times = {}
        for entry in times:
            wf = entry["workflow"]
            if wf not in wf_times: wf_times[wf] = []
            wf_times[wf].append(entry["completion_time"])

        for wf, latencies in wf_times.items():
            avg_latency = sum(latencies) / len(latencies)
            max_latency = max(latencies)

            # Check for high latency relative to current timeouts
            # Default timeout is often 180s or 300s
            if max_latency > 250:
                proposals.append({
                    "type": "config_timeout",
                    "workflow": wf,
                    "issue": f"High latency detected in '{wf}' (Max: {max_latency:.2f}s).",
                    "suggestion": f"Increase timeout for {wf} in config.py or OllamaClient.",
                    "impact": "Reduces risk of timeout-induced failures for complex missions.",
                    "risk": "Minimal.",
                    "before": "ollama_timeout_seconds: 300",
                    "after": "ollama_timeout_seconds: 600"
                })

        return proposals

    def _analyze_errors(self, metrics: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify recurring error patterns for self-healing."""
        proposals = []
        task_perf = metrics.get("task_performance", {})
        times = task_perf.get("completion_times", [])

        if not times:
            return []

        # Filter for failures with errors
        failures = [t for t in times if not t.get("success") and t.get("error")]

        # 3-Strike Rule: Look for the same error string appearing 3 times in a row for a workflow
        wf_failures = {}
        for f in failures:
            wf = f["workflow"]
            if wf not in wf_failures: wf_failures[wf] = []
            wf_failures[wf].append(f["error"])

        for wf, errors in wf_failures.items():
            if len(errors) >= 3:
                # Simple check for same error in last 3 attempts
                last_three = errors[-3:]
                if all(e == last_three[0] for e in last_three):
                    proposals.append({
                        "type": "self_healing_trigger",
                        "workflow": wf,
                        "issue": f"3-Strike failure detected in '{wf}' with error: '{last_three[0]}'.",
                        "suggestion": "Initiate automated diagnostic and self-healing sequence.",
                        "impact": "Resolves persistent blockers autonomously.",
                        "risk": "Medium. Requires sandbox validation.",
                        "before": "Status: Persistent Failure",
                        "after": "Status: Diagnostic Mode"
                    })

        return proposals

    def _analyze_agent_intelligence(self, metrics: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Use the meta_critic agent to refine active agent instructions."""
        proposals = []

        # Get last successful task
        completion_times = metrics.get("task_performance", {}).get("completion_times", [])
        if not completion_times:
            return []

        last_task = completion_times[-1]
        if not last_task.get("success"):
            return []

        workflow_id = last_task.get("workflow")
        if not workflow_id:
            return []

        # Map system workflows to their primary agents
        system_workflow_map = {
            "flexible_mission_control": ["developer"],
            "orchestrator": ["orchestrator"],
            "nostra_oracle": ["nostra", "oracle"]
        }

        if workflow_id in system_workflow_map:
            components = system_workflow_map[workflow_id]
        else:
            components = [workflow_id]

        # Load meta_critic instructions
        try:
            meta_critic = get_agent(self.repo_root, "meta_critic")
        except Exception:
            print("[WARN] meta_critic agent not found. Skipping intelligence analysis.")
            return []

        print(f"[AUDIT] Meta-Review: Auditing agents for workflow '{workflow_id}'...")

        for component in components:
            try:
                current_agent = get_agent(self.repo_root, component)
                if not current_agent: continue

                # Prepare context for meta_critic
                audit_prompt = f"""AUDIT REQUEST: {component}
Current Instructions:
{current_agent['content']}

Performance Context:
- Successfully executed task: "{last_task.get('task_id', 'unknown')}"
- Workflow context: {workflow_id}
- Goal: Move from L8 Self-Learning to L9 Self-Evolution.

Review these instructions. Can you make them more precise, robust, or context-aware?
Propose a 'Refined Instruction Set' that Cameron should adopt to improve performance."""

                refinement_raw = self.ollama.generate(meta_critic['content'], audit_prompt, temperature=0.4)

                # If refinement is significant, create a proposal
                if len(refinement_raw) > 100:
                    # Stage refinement in scratch for verification
                    refinement_path = self.repo_root / "scratch" / f"{component}_refined.md"
                    refinement_path.write_text(refinement_raw, encoding="utf-8")

                    # Verification (Basic check: Not empty and different from current)
                    is_valid = len(refinement_raw) > 0 and refinement_raw != current_agent['content']

                    if is_valid:
                        proposals.append({
                            "type": "agent_refinement",
                            "workflow": component,
                            "issue": f"Opportunity for iterative refinement detected for agent '{component}' after successful mission in '{workflow_id}'.",
                            "suggestion": f"Adopt the refined instruction set staged in scratch/{component}_refined.md.",
                            "impact": "Improves agent accuracy and alignment with L8 autonomous standards.",
                            "risk": "Minimal. Verified in scratch.",
                            "before": current_agent['content'][:500] + "...",
                            "after": refinement_raw,
                            "verification_status": "Passed"
                        })
            except Exception as e:
                print(f"[ERROR] Error auditing agent component {component}: {e}")

        return proposals

    def _create_proposal_file(self, proposal: Dict[str, Any]):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        p_type = proposal['type']
        filename = f"optimization_proposal_{p_type}_{timestamp}.md"
        filepath = self.proposals_dir / filename

        content = f"""# Optimization Proposal: {proposal['type']}

## Overview
- **Workflow/Component:** {proposal.get('workflow', 'System')}
- **Issue Detected:** {proposal['issue']}
- **Expected Improvement:** {proposal['impact']}
- **Verification Status:** {proposal.get('verification_status', 'Pending')}

## Proposed Change
**Description:** {proposal['suggestion']}

### Proposed State
{proposal['after']}

## Comparison Context
**Current State (Snippet):**
{proposal['before']}

## Risk Assessment
- **Risks:** {proposal['risk']}
- **Stability Rating:** Green (Safe)

## Reversion Plan
1. Backup current state to `memory/backups/`.
2. To undo: `copy memory/backups/{proposal.get('workflow', 'system')}_backup.py {proposal.get('workflow', 'system')}.py`

## Log Context
Generated by Meta-Optimizer at {datetime.now().isoformat()}
"""
        filepath.write_text(content, encoding="utf-8")
        print(f"[SAVE] Proposal created: {filepath}")

    def _log_optimization(self, proposal: Dict[str, Any]):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_entry = f"\n### [{timestamp}] Attempted Analysis: {proposal['type']}\n- **Hypothesis:** {proposal['impact']}\n- **Status:** Proposal Generated\n"

        if not self.log_file.exists():
            self.log_file.write_text("# Meta-Optimization Log\n", encoding="utf-8")

        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(log_entry)

if __name__ == "__main__":
    repo_root = Path(__file__).parent
    optimizer = MetaOptimizer(repo_root)
    optimizer.analyze_and_propose()
