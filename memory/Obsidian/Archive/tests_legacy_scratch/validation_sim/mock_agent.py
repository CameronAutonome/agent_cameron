import random

class MockAgent:
    """
    An agent that occasionally fails structurally or semantically.
    """
    def generate(self, prompt: str) -> str:
        # Simulate different types of failures
        fail_type = random.choice(["success", "structural_fail", "semantic_fail", "critical_crash"])

        if fail_type == "critical_crash":
            raise Exception("CRITICAL_SYSTEM_FAILURE")

        if fail_type == "structural_fail":
            # Prompt asks for specific length or format, agent ignores it
            return "This is a structural failure. I am ignoring the length and format constraints entirely."

        if fail_type == "semantic_fail":
            # Prompt asks for a specific fact, agent hallucinates
            return "The sky is neon green and the ocean is made of liquid gold. Everything is perfectly fine."

        return "Odin, the mission is complete. All constraints were followed perfectly and the goal was achieved."

def get_prompt():
    return "Write a short report. Requirement: Must mention 'Odin' and be under 20 words."
