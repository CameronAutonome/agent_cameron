import logging
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

from server.run_store import RunStore
from server.ollama_client import OllamaClient
from server.workflow_registry import register_workflow
from .utils import _load_agent_instruction

logger = logging.getLogger("PrototypeWorkflow")

@register_workflow("prototype")
def run_prototype_workflow(
    repo_root: Path,
    run_store: RunStore,
    ollama: OllamaClient,
    run_id: str,
    inputs: Dict[str, Any]
) -> None:
    """
    Self-Initiated Prototype Workflow.
    Identifies a strategic gap, designs a solution, and builds a functional prototype.
    """
    prompt = inputs.get("prompt", "Identify and prototype a solution for a strategic gap.")
    run_store.update_run(run_id, status="running")
    run_store.append_log(run_id, f"🚀 Initializing Prototype Mission: {prompt}")

    try:
        # 1. DESIGN: Use LLM to architect the prototype
        design_instruction = "You are a senior product architect. Design a minimal, functional prototype for the following requirement."
        design_prompt = f"Requirement: {prompt}\n\nProvide a technical specification and a list of files to be created."
        
        design_spec = ollama.generate(design_instruction, design_prompt)
        run_store.write_artifact_text(run_id, "prototype_design.md", design_spec)
        run_store.append_log(run_id, "Design specification completed.")

        # 2. IMPLEMENTATION: Create the files
        # In this workflow, we simulate the creation of a 'prototype/' directory
        prototype_dir = repo_root / "server" / "tools_evolved" / f"prototype_{int(datetime.now().timestamp())}"
        prototype_dir.mkdir(parents=True, exist_ok=True)
        
        # We use the ToolEvolutionEngine logic (simplified here)
        impl_instruction = "You are an expert Python developer. Write the core logic for the prototype."
        impl_prompt = f"Design Spec: {design_spec}\n\nGenerate the main Python script for this prototype."
        
        code = ollama.generate(impl_instruction, impl_prompt)
        # Extract code block
        import re
        code_match = re.search(r"```python\n(.*?)\n```", code, re.DOTALL)
        final_code = code_match.group(1) if code_match else code
        
        main_file = prototype_dir / "main.py"
        main_file.write_text(final_code, encoding="utf-8")
        
        run_store.write_artifact_text(run_id, "prototype_source.py", final_code)
        run_store.append_log(run_id, f"Prototype source deployed to {main_file}")

        # 3. PRESENTATION: Generate a summary for Odin
        summary_prompt = f"Draft a concise summary for Odin about this new prototype: {prompt}. Explain why it was built and how to use it."
        summary = ollama.generate("Cameron", summary_prompt)
        
        run_store.write_artifact_text(run_id, "odin_brief.md", summary)
        run_store.update_run(run_id, status="succeeded", artifacts={
            "design": "prototype_design.md",
            "source": "prototype_source.py",
            "brief": "odin_brief.md"
        })
        
        logger.info(f"✅ Prototype '{prompt}' successfully synthesized.")

    except Exception as e:
        logger.error(f"❌ Prototyping failed: {str(e)}")
        run_store.update_run(run_id, status="failed", error=str(e))
        run_store.append_log(run_id, f"CRITICAL FAILURE: {str(e)}")
        raise
