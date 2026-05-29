
import asyncio
import threading
from pathlib import Path
import sys
import os

# Setup paths
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.append(str(REPO_ROOT))

# Import as a module to avoid relative import errors
# Import the simulated store instead of the real one
from scratch.simulated_run_store import SimulatedRunStore as RunStore

def append_logs_worker(run_store, run_id, count):
    for i in range(count):
        run_store.append_log(run_id, f"Log entry {i} from thread {threading.current_thread().name}")

async def main():
    # Use a dedicated test database to avoid corrupting production data
    test_runs_dir = REPO_ROOT / "runs_test"
    test_runs_dir.mkdir(exist_ok=True)

    # Override RunStore to use the test directory
    rs = RunStore(REPO_ROOT, runs_dir_name="runs_test")

    # Create a run
    run = rs.create_run("race_test", {"prompt": "Test log race condition"})
    run_id = run["id"]

    num_threads = 5
    logs_per_thread = 20
    total_expected = num_threads * logs_per_thread

    print(f"Starting race condition test: {num_threads} threads, {logs_per_thread} logs each. Total expected: {total_expected}")

    threads = []
    for i in range(num_threads):
        t = threading.Thread(target=append_logs_worker, args=(rs, run_id, logs_per_thread), name=f"Worker-{i}")
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    # Verify result
    run_data = rs.get_run(run_id)
    actual_logs = run_data.get("log", "")
    # Count occurrences of "Log entry"
    actual_count = actual_logs.count("Log entry")

    print(f"\n--- Result ---")
    print(f"Expected logs: {total_expected}")
    print(f"Actual logs:   {actual_count}")

    if actual_count < total_expected:
        print(f"❌ RACE CONDITION PROVEN: Lost {total_expected - actual_count} log entries.")
    else:
        print(f"✅ No race condition detected (this time).")

if __name__ == "__main__":
    asyncio.run(main())
