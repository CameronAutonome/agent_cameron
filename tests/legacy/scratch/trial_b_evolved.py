import os
import sys
from pathlib import Path

# Setup paths
root = Path(__file__).resolve().parent.parent
sys.path.append(str(root))

from evolutions.fitness_tracker import tracker
from evolutions.semantic_reader import reader
from evolutions.semantic_writer import semantic_writer
from tools.io.backup_manager import backup_manager

def run_evolved_trial(file_path):
    print("\n--- Starting Evolved Trial ---")
    tracker.current_session_metrics = {
        "perception_bytes": 0, "successful_actions": 0, "total_actions": 0,
        "recovery_triggers": 0, "start_time": 0
    }

    # 1. Targeted Perception
    res = reader.read_around_anchor(file_path, "=== SYSTEM SELF-CHECK", window_size=2)
    tracker.record_action(True, bytes_read=res.get("bytes_read", 0))

    # 2. Semantic Update
    res_write = semantic_writer.write_at_anchor(
        file_path,
        "=== SYSTEM SELF-CHECK v1.1 ===",
        "=== SYSTEM SELF-CHECK v1.2 ===",
        position="replace"
    )
    tracker.record_action(res_write["status"] == "success")

    return tracker.calculate_fitness()

if __name__ == "__main__":
    target_file = "tools/diagnostics/self_check.py"
    try:
        fitness = run_evolved_trial(target_file)
        print(f"Evolved Fitness: {fitness['fitness_score']} | Cost: {fitness['perception_cost']} B")
    except Exception as e:
        print(f"Error: {e}")
