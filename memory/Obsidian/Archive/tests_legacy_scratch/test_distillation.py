import sys
from pathlib import Path

# Setup paths
root = Path(__file__).resolve().parent.parent
sys.path.append(str(root))

from evolutions.workflow_distiller import distiller

def test_distillation():
    print("--- Testing Workflow Distiller ---")

    # Setup a "Chatty" sequence
    chatty_sequence = [
        {"tool": "Read", "file_path": "test.txt", "params": "lines 1-10"},
        {"tool": "Read", "file_path": "test.txt", "params": "lines 11-20"},
        {"tool": "SurgicalWrite", "file_path": "test.txt", "params": "replace line 5"},
        {"tool": "Read", "file_path": "test.txt", "params": "lines 1-10"}, # Redundant check
        {"tool": "CheckStatus", "params": "OK?"},
        {"tool": "CheckStatus", "params": "Still OK?"},
        {"tool": "CheckStatus", "params": "Really OK?"},
        {"tool": "CheckStatus", "params": "Last check"},
    ]

    print(f"Original sequence length: {len(chatty_sequence)}")

    distilled, confidence = distiller.distill_sequence(chatty_sequence)
    print(f"Distilled sequence length: {len(distilled)}")
    print(f"Distillation Confidence: {confidence:.3f}")

    # Verify that the redundant reads were collapsed
    read_count = sum(1 for a in distilled if a.get("tool") == "Read")
    print(f"Reads in distilled: {read_count} (Expected: 1)")
    assert read_count == 1

    # Verify that the write operation was preserved
    write_count = sum(1 if "Write" in a.get("tool", "") else 0 for a in distilled)
    print(f"Writes in distilled: {write_count} (Expected: 1)")
    assert write_count == 1

    print("\nWORKFLOW DISTILLER LOGIC VERIFIED!")

if __name__ == "__main__":
    test_distillation()
