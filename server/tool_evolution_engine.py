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
            # 2. Generate the tool code
            code = self._generate_tool_code(tool_name, failed_args, context_prompt, run_id)
            if not code:
                raise Exception("Failed to generate tool code")

            # 3. Basic Safety Check
            if self._is_unsafe(code):
                raise Exception("Generated code failed safety audit (destructive commands detected)")

            # 4. Verification Step (Sandbox Testing)
            if not self._verify_tool(tool_name, code, failed_args, run_id):
                raise Exception("Generated tool failed verification (test execution failed)")

            # 5. Save the tool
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

    def _verify_tool(self, tool_name: str, code: str, args: Dict[str, Any], run_id: str) -> bool:
        """Tests the tool in a sandbox environment before deployment."""
        self.run_store.append_log(run_id, f"Verifying tool {tool_name}...")
        
        sandbox_file = self.repo_root / "server" / "tools_evolved" / f"test_{tool_name}.py"
        test_code = f"""
{code}

if __name__ == "__main__":
    try:
        result = {tool_name}(**{json.dumps(args)})
        print("SUCCESS")
        print(f"RESULT: {{result}}")
    except Exception as e:
        print(f"ERROR: {{e}}")
"""
        sandbox_file.write_text(test_code, encoding="utf-8")
        
        try:
            result = subprocess.run(
                ["python", str(sandbox_file)],
                capture_output=True, text=True, timeout=10
            )
            sandbox_file.unlink(missing_ok=True)
            
            if "SUCCESS" in result.stdout:
                self.run_store.append_log(run_id, "Verification successful.")
                return True
            else:
                self.run_store.append_log(run_id, f"Verification failed: {result.stdout} {result.stderr}")
                return False
        except Exception as e:
            self.run_store.append_log(run_id, f"Verification crashed: {str(e)}")
            return False

    def _generate_tool_code(self, tool_name: str, args: Dict[str, Any], context: str, run_id: str) -> Optional[str]:
        """Uses LLM to generate the Python function for the tool with technical research."""
        from server.tools import technical_research
        
        # Load developer instructions
        dev_inst_path = self.repo_root / "agents" / ".agent.developer.md"
        dev_instruction = dev_inst_path.read_text(encoding="utf-8") if dev_inst_path.exists() else "You are a Python developer."

        # Proactive Research: If the context mentions a specific library, research it first
        research_data = ""
        if "library" in context.lower() or "module" in context.lower():
            import re
            match = re.search(r"library (\w+)|module (\w+)", context.lower())
            lib_name = match.group(1) or match.group(2) if match else None
            if lib_name:
                self.run_store.append_log(run_id, f"Researching technical documentation for {lib_name}...")
                research = technical_research(lib_name)
                research_data = str(research.get("findings", []))

        prompt = f"""
AUTONOMOUS TOOL EVOLUTION TASK
The system tried to execute a tool named '{tool_name}' with these arguments: {json.dumps(args)}
The tool does not exist. 

TASK: Write a robust Python function named '{tool_name}' that fulfills this requirement.
CONTEXT: The user was trying to: {context}
TECHNICAL RESEARCH: {research_data}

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
        """Uses static analysis to audit code integrity and safety."""
        from server.tools import audit_code_integrity
        audit = audit_code_integrity(code)
        if audit["status"] == "invalid":
            logger.error(f"Generated code has syntax errors: {audit['error']}")
            return True
            
        if not audit["is_safe"]:
            logger.warning(f"Generated code failed safety audit: {audit['issues']}")
            return True
            
        return False
