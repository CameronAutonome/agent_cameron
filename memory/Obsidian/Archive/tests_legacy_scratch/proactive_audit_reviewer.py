from pathlib import Path
import sys
import os

# Add server directory to path
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(REPO_ROOT / "server"))

from run_store import RunStore
from ollama_client import OllamaClient
from flexible_workflows import run_code_review_workflow

def main():
    rs = RunStore(REPO_ROOT)
    ollama = OllamaClient()

    # Create a run for the audit
    run = rs.create_run("code_review", {
        "prompt": "Review server/run_store.py for potential bugs, race conditions, or architectural weaknesses. Focus on the SQLite implementation and file system interactions.",
        "constraints": "Proactive System Audit"
    })
    run_id = run["id"]

    print(f"Starting review for run: {run_id}")
    run_code_review_workflow(REPO_ROOT, rs, ollama, run_id, run["inputs"])
    print(f"Review completed. Check artifacts in runs/{run_id}/")

if __name__ == "__main__":
    main()
