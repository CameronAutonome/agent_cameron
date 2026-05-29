from __future__ import annotations
from enum import Enum, auto
from typing import Any, Dict, Optional
from dataclasses import dataclass

class GradientLevel(Enum):
    L1 = auto() # Inform/Observation
    L2 = auto() # Propose/Human-in-the-loop
    L3 = auto() # Semi-Autonomous/Notify-after
    L4 = auto() # Fully Autonomous/Silent

@dataclass
class GovernedAction:
    level: GradientLevel
    workflow: str
    prompt: str
    evidence: Dict[str, Any]
    reasoning: str

class AutonomyGradient:
    """Governor that determines the execution path based on trust and risk."""
    def __init__(self):
        # Workflows that are considered minimal risk and can be L4
        self.safe_list = {
            "health_check",
            "memory_sync",
            "performance_audit"
        }

        # Workflows that are considered low risk and can be L3
        self.semi_safe_list = {
            "scout",
            "notifier",
            "life_sync"
        }

    def govern(self, mission: Any) -> GovernedAction:
        """Determines the action level for a given mission."""
        # 0. Intent-based override (Special handling for Memory/Learning)
        prompt_lower = mission.prompt.lower()
        if "update the core memory" in prompt_lower or "distilled insights" in prompt_lower:
            return GovernedAction(
                level=GradientLevel.L4,
                workflow=mission.workflow,
                prompt=mission.prompt,
                evidence=mission.evidence,
                reasoning="Intent is memory distillation, which is a low-risk maintenance task (L4)."
            )

        # 1. Check if it's in the safe-lists
        if mission.workflow in self.safe_list:
            return GovernedAction(
                level=GradientLevel.L4,
                workflow=mission.workflow,
                prompt=mission.prompt,
                evidence=mission.evidence,
                reasoning="Workflow is in the global safe-list (L4)."
            )

        if mission.workflow in self.semi_safe_list:
            return GovernedAction(
                level=GradientLevel.L3,
                workflow=mission.workflow,
                prompt=mission.prompt,
                evidence=mission.evidence,
                reasoning="Workflow is semi-safe (L3)."
            )

        # 2. Check Priority
        if mission.priority == "P0":
            # Emergency: la high-trust action but high impact. Usually L2 (Propose)
            # unless it's a health recovery.
            if "recovery" in prompt_lower:
                return GovernedAction(
                    level=GradientLevel.L3,
                    workflow=mission.workflow,
                    prompt=mission.prompt,
                    evidence=mission.evidence,
                    reasoning="Urgent system recovery (L3)."
                )
            return GovernedAction(
                level=GradientLevel.L2,
                workflow=mission.workflow,
                prompt=mission.prompt,
                evidence=mission.evidence,
                reasoning="Critical priority requires human oversight (L2)."
            )

        if mission.priority == "P1":
            # High priority / Veracity
            return GovernedAction(
                level=GradientLevel.L2,
                workflow=mission.workflow,
                prompt=mission.prompt,
                evidence=mission.evidence,
                reasoning="High-priority strategic shift requires approval (L2)."
            )

        # Default for P2/P3 or unknown
        return GovernedAction(
            level=GradientLevel.L2,
            workflow=mission.workflow,
            prompt=mission.prompt,
            evidence=mission.evidence,
            reasoning="Defaulting to Proposal for safety (L2)."
        )
