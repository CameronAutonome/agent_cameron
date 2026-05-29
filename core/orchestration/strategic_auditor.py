from __future__ import annotations
from pathlib import Path
from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime

from .system_pulse import PulseSnapshot

@dataclass
class StrategicGap:
    """A detected discrepancy between current state and optimal state."""
    id: str
    type: str # e.g., 'competence', 'readiness', 'momentum', 'attention'
    description: str
    priority: str # 'P0', 'P1', 'P2', 'P3'
    target_workflow: str
    prompt: str
    evidence: Dict[str, Any]

class StrategicAuditor:
    """Analyzes PulseSnapshots to identify Strategic Gaps based on Prime Directives."""
    def __init__(self, repo_root: Path):
        self.repo_root = repo_root

    def analyze(self, pulse: PulseSnapshot) -> List[StrategicGap]:
        """Evaluates the pulse against the 'Optimal State' and returns a list of gaps."""
        gaps = []

        # 1. Competence Gaps (Performance Degradation)
        perf = pulse.performance
        for opp in perf.get("improvement_opportunities", []):
            gaps.append(StrategicGap(
                id=f"GAP-COMP-{int(datetime.now().timestamp())}",
                type="competence",
                description=f"Routing accuracy for {opp['task_type']} is only {opp['accuracy']}%",
                priority="P1" if opp['accuracy'] < 60 else "P2",
                target_workflow="optimization",
                prompt=f"Optimize routing accuracy for {opp['task_type']} based on failure patterns.",
                evidence=opp
            ))

        # 2. Readiness Gaps (Life-Sync Events)
        for event in pulse.life_sync:
            gaps.append(StrategicGap(
                id=f"GAP-READ-{int(datetime.now().timestamp())}",
                type="readiness",
                description=f"Upcoming event: {event['description']} on {event['date']}",
                priority="P1" if event.get("priority", "medium") == "high" else "P2",
                target_workflow="orchestrator",
                prompt=f"Prepare for the event: {event['description']}",
                evidence=event
            ))

        # 3. Momentum Gaps (Stale Blockers)
        for blocker in pulse.blockers:
            gaps.append(StrategicGap(
                id=f"GAP-MOM-{int(datetime.now().timestamp())}",
                type="momentum",
                description=f"Stale blocker: {blocker['name']}",
                priority="P1",
                target_workflow="orchestrator",
                prompt=f"Resolve the following blocker: {blocker['name']} - {blocker['description']}",
                evidence=blocker
            ))

        # 4. Attention Gaps (Gmail Signals)
        for signal in pulse.gmail_signals:
            gaps.append(StrategicGap(
                id=f"GAP-ATT-{int(datetime.now().timestamp())}",
                type="attention",
                description=f"High-signal email from {signal.get('sender', 'Unknown')}",
                priority="P1" if signal.get("is_critical") else "P2",
                target_workflow="scout",
                prompt=f"Synthesize a scout brief from this email signal: {signal.get('snippet')}",
                evidence=signal
            ))

        # 5. Stability Gaps (System Health)
        health = pulse.health
        if health.get("status") == "degraded":
            gaps.append(StrategicGap(
                id=f"GAP-STAB-{int(datetime.now().timestamp())}",
                type="stability",
                description="System health is degraded",
                priority="P0",
                target_workflow="orchestrator",
                prompt="Perform a deep system health audit and trigger recovery.",
                evidence=health
            ))

        # 6. Knowledge Gaps (Memory Debt)
        memory_debt = pulse.data.get("memory_debt", {})
        if memory_debt.get("needs_distillation"):
            gaps.append(StrategicGap(
                id=f"GAP-KNOW-{int(datetime.now().timestamp())}",
                type="knowledge",
                description=f"Memory debt detected: Daily note exists={memory_debt.get('daily_note_exists')}, logs={memory_debt.get('log_volume')}",
                priority="P3",
                target_workflow="orchestrator",
                prompt="Review today's logs and update the core memory database with distilled insights.",
                evidence=memory_debt
            ))

        # 7. Sovereign Gaps (Self-Initiated Projects)
        # We look for complex patterns in the capability gap analyzer
        from server.capability_gap_analyzer import CapabilityGapAnalyzer
        analyzer = CapabilityGapAnalyzer(self.repo_root)
        capability_gaps = analyzer.analyze_gaps()
        
        for gap in capability_gaps:
            gaps.append(StrategicGap(
                id=f"GAP-SOV-{int(datetime.now().timestamp())}",
                type="sovereign",
                description=f"Strategic Gap Detected: {gap.hypothesized_gap}",
                priority="P2",
                target_workflow="prototype",
                prompt=f"Develop a prototype solution for: {gap.hypothesized_gap}. Proposed approach: {gap.proposed_solution}",
                evidence=gap.to_dict()
            ))

        # 8. Simulation Opportunities (High-Risk/High-Reward changes)
        # If we have successful evolutions, simulate a "Deep Integration"
        for insight in pulse.data.get("distilled_insights", []):
            gaps.append(StrategicGap(
                id=f"GAP-SIM-{int(datetime.now().timestamp())}",
                type="simulation",
                description=f"Simulate deep integration of learned insight: {insight}",
                priority="P2",
                target_workflow="simulation",
                prompt=f"Run a proactive simulation to integrate the following knowledge into the core system: {insight}",
                evidence={"insight": insight}
            ))

        # 9. Recursive Intelligence (Metacognition)
        # Every 5 pulses, trigger a self-reflection loop
        if int(datetime.now().timestamp()) % 5 == 0:
             gaps.append(StrategicGap(
                id=f"GAP-RECUR-{int(datetime.now().timestamp())}",
                type="metacognition",
                description="Triggering autonomous recursive intelligence loop.",
                priority="P3",
                target_workflow="recursive_loop",
                prompt="Review your own architectural performance and identify one growth task.",
                evidence={}
            ))

        # 10. Visionary Gaps (Aspiration Engine)
        # Occasionally (every 10 pulses) imagine a new multi-step project
        if int(datetime.now().timestamp()) % 10 == 0:
            gaps.append(StrategicGap(
                id=f"GAP-ASP-{int(datetime.now().timestamp())}",
                type="visionary",
                description="Identifying a new multi-step strategic project.",
                priority="P2",
                target_workflow="aspiration",
                prompt="Synthesize a new sovereign mission that aligns with Odin's long-term legacy goals.",
                evidence={}
            ))

        return gaps
