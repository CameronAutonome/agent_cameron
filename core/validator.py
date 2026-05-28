# core/validator.py
"""
Semantic and Technical Validator Service
"""

from typing import Dict, Any, List


class Validator:
    def __init__(self):
        self.name = "Hybrid Validator"
    
    async def validate(self, output: str, task_description: str) -> Dict[str, Any]:
        """
        Main validation method: Technical + Semantic check
        """
        issues = []
        
        # Basic technical checks
        if len(output.strip()) < 30:
            issues.append("Output is too short")
        
        # Semantic checks (placeholder - will be expanded)
        if "I don't know" in output and "I am not sure" not in output:
            issues.append("Possible hallucination or avoidance")
        
        score = max(2.0, 10.0 - len(issues) * 2)
        
        return {
            "score": score,
            "passed": score >= 7.0,
            "issues": issues,
            "semantic_issues": [],          # Will be filled by LLM later
            "recommendations": []
        }
    
    async def quick_check(self, output: str) -> bool:
        """Fast sanity check"""
        return len(output.strip()) > 50


# Global instance
validator = Validator()
