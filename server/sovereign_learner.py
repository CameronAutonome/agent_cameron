import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional

from server.run_store import RunStore
from server.ollama_client import OllamaClient
from server.learning_system import LearningSystem, KnowledgeAnchor
from server.memory_manager import MemoryManager

logger = logging.getLogger("SovereignLearning")

class SovereignLearner:
    """
    Orchestrates the 'Self-Learning' process.
    Identifies novel information from system logs, briefs, and chat history,
    distills it into Knowledge Anchors and Vector Memory.
    """
    def __init__(self, repo_root: Path, ollama: OllamaClient):
        self.repo_root = repo_root
        self.ollama = ollama
        self.learning_system = LearningSystem(repo_root)
        self.memory_manager = MemoryManager(repo_root)
        self.run_store = RunStore(repo_root)

    async def run_learning_cycle(self) -> Dict[str, Any]:
        """Runs a complete learning cycle across recent system signals."""
        logger.info("Starting Sovereign Learning Cycle...")
        results = {
            "anchors_created": 0,
            "vectors_added": 0,
            "distilled_insights": []
        }

        # 1. Gather Signals
        signals = self._gather_learning_signals()
        
        for signal_type, signal_content in signals.items():
            if not signal_content:
                continue
                
            # 2. Extract Novelty
            novel_insights = await self._extract_novel_insights(signal_type, signal_content)
            
            for insight in novel_insights:
                # 3. Distill into Knowledge Anchor
                if self._is_operational_wisdom(insight):
                    anchor = self._create_anchor_from_insight(insight)
                    success, msg = self.learning_system.save_knowledge_anchor(anchor)
                    if success:
                        results["anchors_created"] += 1
                        results["distilled_insights"].append(anchor.key)
                
                # 4. Save to Vector Store
                vector = self.ollama.embeddings(insight["description"])
                if vector:
                    self.memory_manager.vector_store.add(
                        insight["description"],
                        vector,
                        {"source": signal_type, "type": "learned_insight"}
                    )
                    results["vectors_added"] += 1

        logger.info(f"Learning Cycle Completed: {results}")
        return results

    def _gather_learning_signals(self) -> Dict[str, str]:
        """Aggregates recent logs and briefs as learning signals."""
        signals = {}
        
        # Signal A: Recent Successful Run Logs
        recent_logs = []
        runs = self.run_store.list_runs()[-5:] # Last 5 runs
        for run in runs:
            detail = self.run_store.get_run(run["id"])
            if detail["status"] == "succeeded":
                recent_logs.append(f"Run {run['id']} ({run['workflow']}): {detail.get('logs', [])}")
        signals["run_logs"] = "\n".join(recent_logs)
        
        # Signal B: Scout Briefs
        scout_dir = self.repo_root / "inbox"
        briefs = list(scout_dir.glob("scout_brief_*.md"))[-3:]
        brief_content = []
        for b in briefs:
            brief_content.append(b.read_text(encoding='utf-8'))
        signals["scout_briefs"] = "\n".join(brief_content)
        
        return signals

    async def _extract_novel_insights(self, source_type: str, content: str) -> List[Dict[str, Any]]:
        """Uses LLM to identify things that are 'new' or 'unusual' in the signals."""
        system_prompt = "You are a learning architect. Your goal is to identify novel, useful, or architectural information that an AI might not know."
        user_prompt = f"""
        SOURCE: {source_type}
        CONTENT:
        {content}

        TASK: Identify up to 3 'Novel Insights' from this content. 
        A novel insight is:
        - A specific technical solution to a complex problem.
        - A new trend or fact mentioned in a scout brief.
        - A successful command sequence used to fix a system error.

        OUTPUT: A JSON list of objects with 'title', 'description', and 'type' (Technical/Strategic/Operational).
        Return ONLY the JSON.
        """
        
        response = self.ollama.generate(system_prompt, user_prompt)
        try:
            # Clean response if LLM adds markdown blocks
            import re
            json_match = re.search(r"\[.*\]", response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(0))
            return json.loads(response)
        except:
            logger.warning(f"Failed to parse novel insights from {source_type}")
            return []

    def _is_operational_wisdom(self, insight: Dict[str, Any]) -> bool:
        """Determines if an insight should be a Knowledge Anchor."""
        return insight.get("type") in ["Technical", "Operational"]

    def _create_anchor_from_insight(self, insight: Dict[str, Any]) -> KnowledgeAnchor:
        """Converts a novel insight into a structured KnowledgeAnchor."""
        key = insight["title"].replace(" ", "_").upper()
        return KnowledgeAnchor(
            key=key,
            tier="O",
            description=insight["description"],
            source="SovereignLearningCycle",
            confidence=8,
            verified_date=datetime.now()
        )
