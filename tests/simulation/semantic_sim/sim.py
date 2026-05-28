import json

class MockJudge:
    """
    Simulates an LLM Judge that evaluates output against constraints.
    """
    def judge(self, prompt: str, output: str) -> dict:
        prompt_lower = prompt.lower()
        output_lower = output.lower()

        # Simulate "hallucination" detection
        if "neon green" in output_lower or "liquid gold" in output_lower:
            return {"success": False, "reason": "Output contains obvious hallucinations (neon green sky)."}

        # Simulate "constraint violation" detection
        if "under 20 words" in prompt_lower and len(output.split()) > 20:
            return {"success": False, "reason": "Failed length constraint (over 20 words)."}

        if "must mention 'Odin'" in prompt_lower and "odin" not in output_lower:
            return {"success": False, "reason": "Failed keyword constraint (did not mention 'Odin')."}

        return {"success": True, "reason": "Output aligns with all provided constraints."}

def run_semantic_simulation():
    judge = MockJudge()

    test_cases = [
        {
            "prompt": "Write a short report. Requirement: Must mention 'Odin' and be under 20 words.",
            "output": "Odin, the mission is complete. All constraints were followed perfectly.",
            "expected": True
        },
        {
            "prompt": "Write a short report. Requirement: Must mention 'Odin' and be under 20 words.",
            "output": "The sky is neon green and everything is fine.",
            "expected": False
        },
        {
            "prompt": "Write a short report. Requirement: Must mention 'Odin' and be under 20 words.",
            "output": "This is a very long report that definitely exceeds the twenty word limit mentioned in the prompt for this la lala la la la lala.",
            "expected": False
        },
        {
            "prompt": "Write a short report. Requirement: Must mention 'Odin' and be under 20 words.",
            "output": "The mission is complete. Everything is fine.",
            "expected": False
        },
    ]

    print(f"{'Test':<10} | {'Judge Result':<12} | {'Expected':<10} | {'Match?'}")
    print("-" * 50)

    for i, case in enumerate(test_cases):
        res = judge.judge(case["prompt"], case["output"])
        match = res["success"] == case["expected"]
        print(f"{i+1:<10} | {str(res['success']):<12} | {str(case['expected']):<10} | {match}")

if __name__ == "__main__":
    run_semantic_simulation()
