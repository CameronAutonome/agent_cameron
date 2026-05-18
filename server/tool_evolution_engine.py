import os
import re
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger("ToolEvolution")

class ToolEvolutionEngine:
    """Manages the autonomous creation and deployment of new Python tools."""
    
    def __init__(self, repo_root: Path, ollama_client: Any, run_store: Any):
        self.repo_root = repo_root
        self.ollama = ollama_client
        self.run_store = run_store
        self.tools_evolved_dir = repo_root / "server" / "tools_evolved"
        self.tools_evolved_dir.mkdir(exist_ok=True)

    def evolve_tool(self, tool_name: str, failed_args: Dict[str, Any], context_prompt: str) -> bool:
        """
        Attempts to autonomously create a new tool based on a failed execution.
        """
        logger.info(f"🚀 Evolving new tool: {tool_name}")
        
        # 1. Create a "Tool Development" run
        run = self.run_store.create_run("tool_evolution", {
            "tool_name": tool_name,
            "failed_args": failed_args,
            "context": context_prompt
        })
        run_id = run["id"]
        self.run_store.update_run(run_id, status="running")
        self.run_store.append_log(run_id, f"Initiating evolution for tool: {tool_name}")

        try:
            # 2. Generate the tool code using the Developer agent instructions
            code = self._generate_tool_code(tool_name, failed_args, context_prompt, run_id)
            if not code:
                raise Exception("Failed to generate tool code")

            # 3. Basic Safety Check (No destructive commands)
            if self._is_unsafe(code):
                raise Exception("Generated code failed safety audit (destructive commands detected)")

            # 4. Save the tool
            file_path = self.tools_evolved_dir / f"{tool_name}.py"
            file_path.write_text(code, encoding="utf-8")
            
            self.run_store.append_log(run_id, f"Tool code deployed to {file_path}")
            self.run_store.write_artifact_text(run_id, f"{tool_name}_source.py", code)
            
            self.run_store.update_run(run_id, status="succeeded", artifacts={"tool_source": str(file_path)})
            logger.info(f"✅ Tool {tool_name} successfully evolved and deployed.")
            return True

        except Exception as e:
            logger.error(f"❌ Evolution failed for {tool_name}: {str(e)}")
            self.run_store.update_run(run_id, status="failed", error=str(e))
            return False

    def _generate_tool_code(self, tool_name: str, args: Dict[str, Any], context: str, run_id: str) -> Optional[str]:
        """Uses LLM to generate the Python function for the tool."""
        # Load developer instructions
        dev_inst_path = self.repo_root / "agents" / ".agent.developer.md"
        dev_instruction = dev_inst_path.read_text(encoding="utf-8") if dev_inst_path.exists() else "You are a Python developer."

        prompt = f"""
AUTONOMOUS TOOL EVOLUTION TASK
The system tried to execute a tool named '{tool_name}' with these arguments: {json.dumps(args)}
The tool does not exist. 

TASK: Write a robust Python function named '{tool_name}' that fulfills this requirement.
CONTEXT: The user was trying to: {context}

CONSTRAINTS:
1. The function name MUST be exactly '{tool_name}'.
2. It MUST be self-contained (imports inside or at top).
3. Use common libraries (requests, bs4, json, etc.). 
4. Return a JSON-serializable object (Dict, List, String, Int).
5. Include docstrings.
6. NO destructive operations (os.remove, shutil.rmtree, etc.).

OUTPUT: Generate ONLY the Python code block. No explanation.
"""
        response = self.ollama.generate(dev_instruction, prompt, temperature=0.2)
        
        # Extract code block
        code_match = re.search(r"```python\n(.*?)\n```", response, re.DOTALL)
        if code_match:
            return code_match.group(1)
        
        # Fallback if no code block tags
        if "def " in response:
            return response
            
        return None

    def _is_unsafe(self, code: str) -> bool:
        """Simple blacklist check for safety."""
        blacklist = ["os.remove", "os.rmdir", "shutil.rmtree", "subprocess.call(['rm'", "subprocess.run(['rm'"]
        return any(cmd in code for cmd in blacklist)
