from __future__ import annotations
import re
import json
from pathlib import Path
from typing import Any
from server.tools import execute_tool
from .utils import _load_agent_instruction

def run_research_workflow(
    repo_root: Path,
    run_store: Any,
    ollama: Any,
    run_id: str,
    inputs: dict[str, Any]
) -> None:
    prompt = inputs.get("prompt", "")

    try:
        run_store.update_run(run_id, status="running")
        run_store.append_log(run_id, "Starting Research Workflow")
        researcher_instruction = _load_agent_instruction(repo_root, "researcher")
        from server.tool_evolution_engine import ToolEvolutionEngine
        evolver = ToolEvolutionEngine(repo_root, ollama, run_store)
        messages = [
            {"role": "system", "content": researcher_instruction},
            {"role": "user", "content": prompt}
        ]
        max_iterations = 5
        response = ""
        for i in range(max_iterations):
            run_store.append_log(run_id, f"Research iteration {i+1}...")
            response = ollama.chat(messages, temperature=0.3)
            messages.append({"role": "assistant", "content": response})
            tool_match = re.search(r'TOOL_CALL:\s*(\w+)\((.*)\)', response)
            if tool_match:
                tool_name = tool_match.group(1)
                args_str = tool_match.group(2)
                run_store.append_log(run_id, f"Executing tool: {tool_name}({args_str})")
                args = {}
                arg_pairs = re.findall(r'(\w+)=["\'](.*?)["\']', args_str)
                for k, v in arg_pairs:
                    args[k] = v
                try:
                    result = execute_tool(tool_name, **args)
                except ValueError as e:
                    run_store.append_log(run_id, f"Tool '{tool_name}' missing. Attempting autonomous evolution...")
                    success = evolver.evolve_tool(tool_name, args, prompt)
                    if success:
                        run_store.append_log(run_id, f"Evolution successful. Retrying tool execution...")
                        try:
                            result = execute_tool(tool_name, **args)
                        except Exception as retry_e:
                            result = {"error": f"Tool evolved but execution failed: {str(retry_e)}"}
                    else:
                        result = {"error": f"Tool '{tool_name}' missing and evolution failed."}
                except Exception as e:
                    result = {"error": f"Tool execution failed: {str(e)}"}
                result_str = json.dumps(result, indent=2)
                run_store.append_log(run_id, f"Tool result received ({len(result_str)} bytes)")
                messages.append({"role": "user", "content": f"TOOL_RESULT: {result_str}"})
            else:
                break
        final_output = f"{response}\n\n---\n**Run ID:** `{run_id}`"
        research_path = run_store.write_artifact_text(run_id, "research_report.md", final_output)
        run_store.update_run(
            run_id,
            status="succeeded",
            artifacts={"research_report": research_path},
        )
        run_store.append_log(run_id, "Research workflow completed successfully")
    except Exception as e:
        run_store.update_run(run_id, status="failed", error=str(e))
        run_store.append_log(run_id, f"CRITICAL FAILURE: {str(e)}")
        raise
