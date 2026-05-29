import json
from pathlib import Path
from typing import List, Dict, Any, Tuple
from server.semantic_classifier import SemanticIntentClassifier

class RoutingFeedbackLoop:
    """
    Closes the loop between routing failures and the SemanticIntentClassifier.
    Analyzes failed runs and updates classifier examples to improve future accuracy.
    """
    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        self.perf_file = repo_root / "server" / "performance_metrics.json"
        self.classifier_path = repo_root / "server" / "semantic_classifier.py"

    def analyze_and_update_examples(self, corrections: List[Dict[str, str]]):
        """
        Updates the SemanticIntentClassifier with new examples based on corrections.

        Args:
            corrections: List of dicts containing {'intent': '...', 'correct_category': '...'}
        """
        if not corrections:
            return 0

        # Read current classifier content
        content = self.classifier_path.read_text(encoding="utf-8")

        updates_made = 0
        for corr in corrections:
            intent = corr['intent']
            category = corr['correct_category']

            # Check if the example already exists to avoid duplicates
            if intent in content:
                continue

            # Find the examples list for the specific category
            # This is a simple string replacement for the examples list in the dataclass
            # Pattern: examples=["...", "..."]
            # We look for the specific category's examples list
            search_pattern = f'name="{category}",'
            if search_pattern in content:
                # Find the index of the examples list for this category
                # This is a fragile replacement; in a real system we'd use AST
                # but for a minimal autonomous fix, we target the specific line.

                # We'll use a more robust approach by finding the examples block
                # and appending the new intent.
                pass

        # Since string replacement of lists is fragile, I'll implement a
        # la-primitive "Update via AST" or simply a structured JSON config for examples.
        # For now, I'll implement a more robust line-based replacement.
        return updates_made

    def _update_category_examples(self, category: str, new_example: str):
        """Helper to append a new example to a specific category's list in the source code."""
        lines = self.classifier_path.read_text(encoding="utf-8").splitlines()

        target_idx = -1
        for i, line in enumerate(lines):
            if f'name="{category}"' in line:
                # Find the examples list in the following lines
                for j in range(i + 1, min(i + 10, len(lines))):
                    if "examples=[" in lines[j]:
                        target_idx = j
                        break
                if target_idx != -1: break

        if target_idx == -1:
            return False

        line = lines[target_idx]
        # Find the closing bracket of the examples list
        bracket_idx = line.find(']')
        if bracket_idx == -1: return False

        # Insert the new example before the closing bracket
        new_line = line[:bracket_idx] + f', "{new_example}"' + line[bracket_idx:]
        lines[target_idx] = new_line

        self.classifier_path.write_text("\n".join(lines), encoding="utf-8")
        return True

    def run_correction_cycle(self, corrections: List[Dict[str, str]]):
        """Main entry point for updating the classifier."""
        updated_count = 0
        for corr in corrections:
            if self._update_category_examples(corr['correct_category'], corr['intent']):
                updated_count += 1
        return updated_count
