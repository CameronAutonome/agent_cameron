import os
import sys
from pathlib import Path

# Setup paths
root = Path(__file__).resolve().parent.parent
sys.path.append(str(root))

from evolutions.fitness_tracker import tracker
from tools.io.surgical_write import surgical_write

def run_naive_trial(file_path):
    print("\n--- Starting Naive Trial ---")
    tracker.current_session_metrics = {
        "perception_bytes": 0, "successful_actions": 0, "total_actions": 0,
        "recovery_triggers": 0, "start_time": 0
    }

    # 1. Read the whole file
    with open(file_path, "r") as f:
        content = f.read()
    tracker.record_action(True, bytes_read=len(content.encode('utf-8')))

    # 2. Calculate the target (Header)
    # We want to change "=== SYSTEM SELF-CHECK ===" to "=== SYSTEM SELF-CHECK v1.1 ==="
    # Naive approach: just use a simple replace on the whole string
    new_content = content.replace("=== SYSTEM SELF-CHECK ===", "=== SYSTEM SELF-CHECK v1.1 ===")

    # 3. Perform the write
    res = surgical_write(file_path, new_content, mode="replace")
    tracker.record_action(res["status"] == "success")

    return tracker.calculate_fitness()

if __name__ == "__main__":
    target_file = "tools/diagnostics/self_check.py"
    try:
        fitness = run_naive_trial(target_file)
        print(f"Naive Fitness: {fitness['fitness_score']} | Cost: {fitness['perception_cost']} B")
    except Exception as e:
        print(f"Error: {e}")
