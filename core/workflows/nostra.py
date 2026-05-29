from __future__ import annotations
from pathlib import Path
from typing import Any
from .utils import _load_agent_instruction

def run_nostra_workflow(
    repo_root: Path,
    run_store: Any,
    ollama: Any,
    run_id: str,
    inputs: dict[str, Any]
) -> None:
    prompt = inputs.get("prompt", "")
    constraints = inputs.get("constraints", "")

    try:
        run_store.update_run(run_id, status="running")
        run_store.append_log(run_id, "Starting Nostra-Oracle Creative Workflow")

        nostra_instruction = _load_agent_instruction(repo_root, "nostra")
        oracle_instruction = _load_agent_instruction(repo_root, "oracle")

        variants_prompt = f"""Create 3 distinct script variants based on this prompt: {prompt}

        Constraints: {constraints}

        Follow the Nostra agent instructions exactly. Generate 3 different versions:
        1. Future/Epic tone
        2. Imminent/Urgent tone
        3. Historical/Tragic tone

        Each variant must be exactly 230-240 words and follow the specified format."""

        variants_response = ollama.generate(nostra_instruction, variants_prompt, temperature=0.7)
        run_store.append_log(run_id, "Generated 3 script variants")

        oracle_prompt = f"""You are the Oracle agent. Analyze these 3 script variants and select the one with highest viral success probability.

        {variants_response}

        Evaluate based on the oracle selection criteria:
        - Viral Potential
        - Narrative Cohesion
        - Platform Suitability

        Select the variant with optimal balance for maximum viral success. Return the selected variant's content only."""

        selected_response = ollama.generate(oracle_instruction, oracle_prompt, temperature=0.3)
        run_store.append_log(run_id, "Oracle selected best variant")

        master_prompt = f"""Refine this selected script into an elite 235-word masterpiece:

        {selected_response}

        Refine following the Nostra agent instructions. Ensure it includes proper Century/Quatrain ID and hashtags."""

        final_response = ollama.generate(nostra_instruction, master_prompt, temperature=0.5)
        run_store.append_log(run_id, "Mastered final script")

        variants_output = f"{variants_response}\n\n---\n**Run ID:** `{run_id}`"
        selected_output = f"{selected_response}\n\n---\n**Run ID:** `{run_id}`"
        final_output = f"{final_response}\n\n---\n**Run ID:** `{run_id}`"

        variants_path = run_store.write_artifact_text(run_id, "script_variants.md", variants_output)
        selected_path = run_store.write_artifact_text(run_id, "selected_variant.md", selected_output)
        final_path = run_store.write_artifact_text(run_id, "final_script.md", final_output)

        run_store.update_run(
            run_id,
            status="succeeded",
            artifacts={
                "script_variants": variants_path,
                "selected_variant": selected_path,
                "final_script": final_path,
            },
        )
        run_store.append_log(run_id, "Nostra-Oracle workflow completed successfully")
    except Exception as e:
        run_store.update_run(run_id, status="failed", error=str(e))
        run_store.append_log(run_id, f"CRITICAL FAILURE: {str(e)}")
        raise
