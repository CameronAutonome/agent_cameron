from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from agents_registry import get_agent
from ollama_client import OllamaClient
from quatrain_scraper import fetch_quatrain
from server.run_store import RunStore


def _extract_json(text: str) -> str:
    match = re.search(r"```(?:json)?(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return text.strip()


def _load_agent_instruction(repo_root: Path, agent_id: str) -> str:
    try:
        return get_agent(repo_root, agent_id)["content"]
    except FileNotFoundError:
        return f"name: {agent_id}\n\n# Role: {agent_id}\nFollow the user request with high quality output."


def run_nostra_oracle(
    repo_root: Path,
    run_store: RunStore,
    ollama: OllamaClient,
    run_id: str,
    inputs: dict[str, Any],
) -> None:
    prompt = inputs.get("prompt", "")
    constraints = inputs.get("constraints", "")
    quatrain_ref = inputs.get("quatrain", "").strip()

    run_store.update_run(run_id, status="running")
    run_store.append_log(run_id, "Starting workflow Nostra -> Oracle")

    # --- Auto-fetch quatrain text from the website if a reference is provided ---
    if quatrain_ref:
        run_store.append_log(run_id, f"Fetching quatrain data for {quatrain_ref}")
        try:
            qdata = fetch_quatrain(quatrain_ref)
            run_store.append_log(run_id, f"Fetched {qdata.reference} from {qdata.url}")
            # Build the prompt from the scraped content
            fetched_prompt = qdata.as_prompt_block()
            # If the user also typed a manual prompt, append it as extra context
            if prompt:
                prompt = f"{fetched_prompt}\n\nAdditional instructions: {prompt}"
            else:
                prompt = fetched_prompt
            # Save the raw scraped data as an artifact for traceability
            run_store.write_artifact_json(run_id, "quatrain_source.json", {
                "reference": qdata.reference,
                "url": qdata.url,
                "old_french": qdata.old_french,
                "modern_english": qdata.modern_english,
                "interpretation": qdata.interpretation,
            })
        except Exception as e:
            run_store.append_log(run_id, f"Failed to fetch quatrain: {e}")
            run_store.update_run(run_id, status="failed", error=f"Quatrain fetch failed: {e}")
            return

    nostra_instruction = _load_agent_instruction(repo_root, "nostra")
    oracle_instruction = _load_agent_instruction(repo_root, "oracle")

    run_store.append_log(run_id, "Generating three high-retention Nostra variants")
    variants_prompt = (
        "Generate exactly 3 complete script variants in JSON array format with keys: "
        "label, content. Labels must be Future/Epic, Imminent/Urgent, Historical/Tragic.\n"
        "ENGINEERING REQUIREMENT: Each script MUST include a '3-Second Lethal Hook' and a 'Suspense Loop' introduced "
        "at the 20-second mark to prevent viewer drop-off. Focus on visceral sensory triads.\n"
        "Each content MUST include the complete formatted output: Title, Hook, Script, Thumbnail Prompt, "
        "Text word count, Titles (A-E), Video Description, and Hashtags.\n"
        f"User prompt: {prompt}\n"
        f"Constraints: {constraints}\n"
        "Return JSON only."
    )
    variants_raw = ollama.generate(nostra_instruction, variants_prompt, temperature=0.5)

    try:
        variants = json.loads(_extract_json(variants_raw))
    except json.JSONDecodeError as e:
        run_store.append_log(run_id, f"Failed to parse Nostra variants JSON: {e}")
        variants = [
            {"label": "Future/Epic", "content": variants_raw},
            {"label": "Imminent/Urgent", "content": ""},
            {"label": "Historical/Tragic", "content": ""},
        ]

    variants_path = run_store.write_artifact_json(run_id, "nostra_variants.json", variants)
    run_store.append_log(run_id, f"Saved variants artifact: {variants_path}")

    selected = next((v for v in variants if v.get("content")), variants[0] if variants else {"content": ""})
    run_store.append_log(run_id, f"Selected variant for Oracle retention audit: {selected.get('label', 'unknown')}")

    oracle_prompt = (
        "Perform a brutal AUDIENCE RETENTION AUDIT on the provided draft. Return JSON with keys: "
        "passes (array), fails (array), revised_content (string), notes (string).\n"
        "CRITICAL: Identify and fix any '25-second drop-off' zones. Ensure the 3-second hook is lethal "
        "and a secondary mystery is introduced mid-script to lock the viewer in.\n"
        f"Original user prompt: {prompt}\n"
        f"Constraints: {constraints}\n"
        f"Draft content:\\n{selected.get('content', '')}\\n"
        "Maintain the complete formatted structure (Title, Hook, Script, Thumbnail, Text, Titles, Video Description, Hashtags)."
        "Return JSON only."
    )
    oracle_raw = ollama.generate(oracle_instruction, oracle_prompt, temperature=0.2)

    try:
        oracle_review = json.loads(_extract_json(oracle_raw))
    except json.JSONDecodeError as decode_error:
        run_store.append_log(run_id, f"Failed to parse Oracle review JSON: {decode_error}")
        oracle_review = {
            "passes": [],
            "fails": ["Oracle output was not valid JSON"],
            "revised_content": selected.get("content", ""),
            "notes": oracle_raw,
        }

    review_path = run_store.write_artifact_json(run_id, "oracle_review.json", oracle_review)
    final_script = oracle_review.get("revised_content", selected.get("content", ""))
    final_path = run_store.write_artifact_text(run_id, "final.md", final_script)

    run_store.append_log(run_id, f"Saved Oracle review artifact: {review_path}")
    run_store.append_log(run_id, f"Saved final artifact: {final_path}")

    run_store.update_run(
        run_id,
        status="succeeded",
        artifacts={
            "nostra_variants": variants_path,
            "oracle_review": review_path,
            "final": final_path,
        },
    )
    run_store.append_log(run_id, "Workflow completed successfully")
