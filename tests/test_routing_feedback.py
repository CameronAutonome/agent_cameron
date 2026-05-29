import pytest
import shutil
from pathlib import Path
import tempfile
from server.routing_feedback_loop import RoutingFeedbackLoop

def test_feedback_loop_updates_examples():
    # 1. Setup environment
    tmp_dir = Path(tempfile.mkdtemp())
    server_dir = tmp_dir / "server"
    server_dir.mkdir()

    # Create a dummy semantic_classifier.py
    classifier_content = """
from dataclasses import dataclass
from typing import List

@dataclass
class IntentCategory:
    name: str
    description: str
    examples: List[str]

class SemanticIntentClassifier:
    def __init__(self):
        self.categories = {
            "analysis": IntentCategory(
                name="analysis",
                description="Deep dives",
                examples=["Audit the db"]
            ),
            "scout": IntentCategory(
                name="scout",
                description="Exploration",
                examples=["Find the files"]
            )
        }
"""
    classifier_file = server_dir / "semantic_classifier.py"
    classifier_file.write_text(classifier_content)

    # Initialize Feedback Loop
    loop = RoutingFeedbackLoop(tmp_dir)

    # 2. Run correction cycle
    corrections = [
        {"intent": "Check for race conditions", "correct_category": "analysis"},
        {"intent": "Map out the architecture", "correct_category": "scout"}
    ]
    updates = loop.run_correction_cycle(corrections)

    # 3. Assertions
    assert updates == 2, f"Should have updated 2 categories. Got {updates}"

    updated_content = classifier_file.read_text()
    assert "Check for race conditions" in updated_content
    assert "Map out the architecture" in updated_content

    shutil.rmtree(tmp_dir)

if __name__ == "__main__":
    try:
        test_feedback_loop_updates_examples()
        print("Feedback Loop Test Passed: System can now autonomously update its own classifier examples.")
    except Exception as e:
        print(f"Feedback Loop Test Failed: {e}")
        import traceback
        traceback.print_exc()
