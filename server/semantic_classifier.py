import json
from pathlib import Path
from typing import Dict, List, Any, Tuple, Optional
from dataclasses import dataclass

@dataclass
class IntentCategory:
    name: str
    description: str
    examples: List[str]

class SemanticIntentClassifier:
    """
    Provides high-fidelity intent classification for task routing.
    Moves beyond keyword matching to semantic understanding using
    Few-Shot classification patterns.
    """
    def __init__(self):
        self.categories = {
            "analysis": IntentCategory(
                name="analysis",
                description="Deep dives into existing code, auditing for bugs, performance bottlenecks, or architectural flaws.",
                examples=["Audit the database layer for race conditions", "Analyze the performance of the main loop", "Find why the server restarts every 4 hours"]
            ),
            "scout": IntentCategory(
                name="scout",
                description="Broad exploration of the codebase to find where things are, mapping dependencies, or locating specific patterns.",
                examples=["Where are the auth handlers defined?", "Find all files that use the MemoryManager", "Map out the call graph for the workflow engine"]
            ),
            "research": IntentCategory(
                name="research",
                description="Gathering external information, comparing technologies, or exploring theoretical implementations.",
                examples=["What is the current state of the art for agentic loops?", "Compare Redis vs Postgres for our state management", "Research the latest Anthropic API caching limits"]
            ),
            "general": IntentCategory(
                name="general",
                description="General purpose tasks, simple edits, or ambiguous requests that don't fit specialized categories.",
                examples=["Fix the typo in README", "Update the version number", "Help me understand this function"]
            )
        }

    def get_classification_prompt(self, intent: str) -> str:
        """
        Generates a structured prompt for an LLM to classify the intent.
        This ensures that the 'Strategic Learning' is anchored in clear definitions.
        """
        category_defs = "\n".join([
            f"Category: {c.name}\nDescription: {c.description}\nExamples: {', '.join(c.examples)}"
            for c in self.categories.values()
        ])

        prompt = f"""
        Task: Classify the user intent into one of the following categories based on the provided definitions.

        Categories:
        {category_defs}

        User Intent: "{intent}"

        Response Format:
        Return ONLY a JSON object with the following keys:
        - 'category': The name of the category (analysis, scout, research, or general)
        - 'confidence': A float between 0.0 and 1.0
        - 'reasoning': A brief explanation of why this category was chosen.
        """
        return prompt

    def simulate_classification(self, intent: str) -> Tuple[str, float, str]:
        """
        Fallback/Mock classification for testing purposes or when an LLM call is not available.
        In a production environment, this would call the LLM.
        """
        intent_lower = intent.lower()
        if any(word in intent_lower for word in ["analyze", "audit", "performance", "bug", "why"]):
            return "analysis", 0.8, "Matched analysis keywords"
        if any(word in intent_lower for word in ["find", "where", "map", "locate", "search"]):
            return "scout", 0.8, "Matched scout keywords"
        if any(word in intent_lower for word in ["research", "compare", "state of the art", "external"]):
            return "research", 0.8, "Matched research keywords"
        return "general", 0.5, "Defaulted to general"
