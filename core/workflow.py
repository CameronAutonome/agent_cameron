# core/workflow.py
"""
Workflow utilities and critic integration
"""

from typing import Dict, Any
from core.critic import critic


async def run_with_critique(
    target: str, 
    stage: str = "planning", 
    high_stakes: bool = False
) -> Dict[str, Any]:
    """
    Standard way to run critic on any plan or output
    """
    print(f"🔍 Critic running on [{stage}] stage...")
    
    critique_result = await critic.critique(
        target=target,
        high_stakes=high_stakes
    )
    
    approved = critique_result.score >= 7.0
    
    print(f"   → Critic Score: {critique_result.score:.1f}/10 | Approved: {approved}")
    
    return {
        "approved": approved,
        "score": critique_result.score,
        "critique": critique_result,
        "stage": stage
    }


async def run_critique_loop(
    initial_output: str, 
    max_iterations: int = 2
) -> Dict[str, Any]:
    """Run critic + revision loop if needed"""
    current = initial_output
    
    for i in range(max_iterations):
        result = await run_with_critique(current, stage=f"iteration_{i+1}")
        if result["approved"]:
            return result
        # In real version, you would ask Cameron to revise here
        current = current + "\n\n[Previous version was critiqued - improve it]"
    
    return result
    