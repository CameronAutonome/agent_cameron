from __future__ import annotations
from pathlib import Path
from typing import Any
from datetime import datetime
from .utils import _load_agent_instruction

def run_proposer_workflow(
    repo_root: Path,
    run_store: Any,
    ollama: Any,
    run_id: str,
    inputs: dict[str, Any]
) -> None:
    prompt = inputs.get("prompt", "")

    try:
        run_store.update_run(run_id, status="running")
        run_store.append_log(run_id, "Starting Mission Proposer Workflow")
        proposals_dir = repo_root / "proposals"
        proposals_dir.mkdir(exist_ok=True)
        proposer_instruction = _load_agent_instruction(repo_root, "proposer")
        proposer_prompt = f"""Based on this signal/intelligence, generate a detailed Mission Proposal:

            {prompt}

            Follow the Proposer agent instructions exactly. Create a complete architectural plan with a Mermaid diagram."""
        response = ollama.generate(proposer_instruction, proposer_prompt, temperature=0.4)
        run_store.append_log(run_id, "Generated mission proposal")
        final_output = f"{response}\n\n---\n**Run ID:** `{run_id}`"
        proposal_path = run_store.write_artifact_text(run_id, "mission_proposal.md", final_output)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        proposal_filename = f"proposal_{timestamp}.md"
        proposal_file = proposals_dir / proposal_filename
        proposal_file.write_text(final_output, encoding="utf-8")
        run_store.append_log(run_id, f"Proposal saved to proposals/ directory: {proposal_filename}")
        run_store.update_run(
            run_id,
            status="succeeded",
            artifacts={"mission_proposal": proposal_path, "proposal_file": str(proposal_file)},
        )
        run_store.append_log(run_id, "Proposer workflow completed successfully")
    except Exception as e:
        run_store.update_run(run_id, status="failed", error=str(e))
        run_store.append_log(run_id, f"CRITICAL FAILURE: {str(e)}")
        raise
