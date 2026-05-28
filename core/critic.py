# core/critic.py
"""
Core Critic System - Improved version with real LLM call
"""

from dataclasses import dataclass
from typing import Dict, Any, Optional, List
import time
import re

from agents.critic_agent import get_full_prompt as get_critic_prompt
from core.llm import llm


@dataclass
class CritiqueResult:
    score: float
    verdict: str
    critical_issues: List[str]
    improvements: List[str]
    strengths: List[str]
    recommendations: List[str]
    raw_critic_output: str = ""
    latency_ms: float = 0.0


class Critic:
    def __init__(self):
        self.name = "Internal Critic"
    
    async def critique(
        self,
        target: str,
        context: Optional[Dict] = None,
        high_stakes: bool = False
    ) -> CritiqueResult:
        start_time = time.time()
        
        meta = ""
        if high_stakes:
            meta = "This is a HIGH-STAKES evaluation. Be extra strict and thorough.\n"
        if context:
            meta += f"Context: {context}\n"
        
        full_prompt = get_critic_prompt(target + "\n\n" + meta)
        
        # === REAL LLM CALL ===
        raw_output = await llm.generate(
            prompt=full_prompt,
            model="gemma4:31b-cloud",
            temperature=0.2
        )
        
        # Extract score from critic output
        score = 7.0
        try:
            match = re.search(r'Score[:\s]*(\d+\.?\d*)', raw_output, re.IGNORECASE)
            if match:
                score = float(match.group(1))
        except:
            pass
        
        # Determine verdict
        if score >= 8.5:
            verdict = "Strong"
        elif score >= 7.0:
            verdict = "Acceptable"
        elif score >= 5.0:
            verdict = "Weak"
        else:
            verdict = "Poor / Dangerous"
        
        return CritiqueResult(
            score=score,
            verdict=verdict,
            critical_issues=["Will be filled by better parsing later"],
            improvements=["Will be filled by better parsing later"],
            strengths=["Basic structure is present"],
            recommendations=["Consider using Shadow Swarm on ambiguous tasks"],
            raw_critic_output=raw_output[:1000],   # truncate if too long
            latency_ms=(time.time() - start_time) * 1000
        )


# Global instance
critic = Critic()
