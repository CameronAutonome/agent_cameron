from __future__ import annotations
from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from .strategic_auditor import StrategicGap

@dataclass
class PrioritizedMission:
    """A StrategicGap converted into an actionable mission."""
    gap_id: str
    workflow: str
    prompt: str
    priority: str # 'P0', 'P1', 'P2', 'P3'
    evidence: Dict[str, Any]
    original_type: str

class PrioritizationEngine:
    """Ranks Strategic Gaps and aligns them with the Prime Directives."""
    def __init__(self):
        self.priority_map = {
            "P0": 0, # Critical/Emergency
            "P1": 1, # High/Veracity
            "P2": 2, # Medium/Efficiency
            "P3": 3  # Low/Routine
        }

    def rank(self, gaps: List[StrategicGap]) -> List[PrioritizedMission]:
        """Ranks gaps and converts them into missions."""
        # Sort by priority level
        sorted_gaps = sorted(gaps, key=lambda x: self.priority_map.get(x.priority, 3))

        missions = []
        for gap in sorted_gaps:
            missions.append(PrioritizedMission(
                gap_id=gap.id,
                workflow=gap.target_workflow,
                prompt=gap.prompt,
                priority=gap.priority,
                evidence=gap.evidence,
                original_type=gap.type
            ))

        return missions
