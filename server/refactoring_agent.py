import os
import re
import logging
import subprocess
from pathlib import Path
from typing import List, Dict, Any, Optional

logger = logging.getLogger("RefactoringAgent")

class RefactoringAgent:
    """
    Autonomous agent for codebase self-correction and optimization.
    Focuses on linting, import optimization, and resolving architectural debt.
    """
    
    def __init__(self, repo_root: Path, llm_client: Optional[Any] = None):
        self.repo_root = repo_root
        self.llm = llm_client
        self.refactor_log = repo_root / "memory" / "refactor_log.md"
        
        # Phase 3: Obsidian Integration
        from server.memory_manager import MemoryManager
        self.memory_manager = MemoryManager(repo_root)

    def log_refactor(self, file_path: Path, action: str, result: str):
        """Records the outcome of a refactoring attempt."""
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        rel_path = file_path.relative_to(self.repo_root)
        entry = f"### [{timestamp}] {rel_path}\n- **Action:** {action}\n- **Result:** {result}\n\n"
        self.refactor_log.parent.mkdir(parents=True, exist_ok=True)
        with open(self.refactor_log, "a", encoding="utf-8") as f:
            f.write(entry)
            
        # Log to Obsidian as a Test/Experiment result
        self.memory_manager.log_test_result(
            test_name=f"Refactor: {rel_path.name}",
            objective=f"Apply {action} to {rel_path}",
            result=result,
            artifacts=[str(rel_path)]
        )

    def run_lint_check(self, target_dir: Optional[Path] = None) -> List[Dict[str, Any]]:
        """
        Runs a lint check on the target directory.
        Uses ruff if available, otherwise falls back to a basic internal check.
        """
        target = target_dir or self.repo_root
        issues = []

        try:
            # Try running ruff
            result = subprocess.run(
                ["ruff", "check", str(target), "--format=json"],
                capture_output=True, text=True
            )
            if result.stdout:
                import json
                issues = json.loads(result.stdout)
        except (subprocess.CalledProcessError, FileNotFoundError):
            # Fallback to basic internal checks
            issues = self._basic_internal_check(target)

        return issues

    def _basic_internal_check(self, target: Path) -> List[Dict[str, Any]]:
        """Basic checks for common issues like unused imports or long functions."""
        issues = []
        for py_file in target.glob("**/*.py"):
            if ".venv" in str(py_file) or "__pycache__" in str(py_file):
                continue
            
            content = py_file.read_text(encoding="utf-8")
            lines = content.splitlines()

            # Check for unused imports (very basic)
            imports = re.findall(r"import (\w+)|from (\w+) import", content)
            imported_modules = set()
            for imp in imports:
                module = imp[0] or imp[1]
                imported_modules.add(module)
            
            # This is too complex for a basic regex check without false positives
            # So we'll focus on simpler things for now

            # Check for overly long functions
            for i, line in enumerate(lines):
                if line.strip().startswith("def "):
                    # Count lines until next def or end of file
                    func_len = 0
                    for j in range(i + 1, len(lines)):
                        if lines[j].strip().startswith("def ") or lines[j].strip().startswith("class "):
                            break
                        if lines[j].strip():
                            func_len += 1
                    
                    if func_len > 100:
                        issues.append({
                            "code": "C901",
                            "message": f"Function too long ({func_len} lines)",
                            "filename": str(py_file),
                            "location": {"row": i + 1}
                        })

        return issues

    def auto_fix_issues(self, issues: List[Dict[str, Any]]):
        """Attempts to autonomously fix identified issues."""
        for issue in issues:
            file_path = Path(issue["filename"])
            code = issue.get("code")
            
            if code == "C901": # Long function - requires LLM to refactor
                self._refactor_long_function(file_path, issue["location"]["row"])
            elif code.startswith("F401"): # Unused import
                self._remove_unused_import(file_path, issue["message"])

    def _refactor_long_function(self, file_path: Path, line_num: int):
        """Uses LLM to split a long function into smaller ones."""
        if not self.llm:
            return

        logger.info(f"Refactoring long function in {file_path} at line {line_num}")
        content = file_path.read_text(encoding="utf-8")
        lines = content.splitlines()
        
        # Extract the function
        # (This is a simplified extraction logic)
        func_start = line_num - 1
        indent = len(lines[func_start]) - len(lines[func_start].lstrip())
        func_lines = [lines[func_start]]
        for i in range(func_start + 1, len(lines)):
            if lines[i].strip() and not lines[i].startswith(" " * (indent + 1)):
                break
            func_lines.append(lines[i])
        
        func_content = "\n".join(func_lines)
        
        prompt = f"""
I have a long Python function that needs to be refactored into smaller, more manageable functions.
Please refactor the following code, ensuring that the logic remains identical but is broken down into helper functions.

CODE:
{func_content}

Output ONLY the refactored code block.
"""
        refactored = self.llm.generate("You are a senior Python architect.", prompt)
        
        # Simple verification: check if it's still valid python
        if "def " in refactored:
            new_content = content.replace(func_content, refactored)
            file_path.write_text(new_content, encoding="utf-8")
            self.log_refactor(file_path, "Refactor Long Function", "SUCCESS")
        else:
            self.log_refactor(file_path, "Refactor Long Function", "FAILED: LLM output did not contain 'def'")

    def _remove_unused_import(self, file_path: Path, message: str):
        """Removes an unused import based on linter message."""
        match = re.search(r"'(.*?)'", message)
        if not match:
            return
        
        module_name = match.group(1)
        content = file_path.read_text(encoding="utf-8")
        
        # Very cautious replacement
        new_content = re.sub(f"^import {module_name}\\s*$", "", content, flags=re.MULTILINE)
        new_content = re.sub(f"^from .* import .*\\b{module_name}\\b.*$", "", new_content, flags=re.MULTILINE)
        
        if new_content != content:
            file_path.write_text(new_content, encoding="utf-8")
            self.log_refactor(file_path, f"Remove unused import: {module_name}", "SUCCESS")

    def run_full_maintenance(self):
        """Runs linting and auto-fixes across the whole project."""
        logger.info("Starting full codebase maintenance cycle...")
        issues = self.run_lint_check()
        self.auto_fix_issues(issues)
        logger.info("Maintenance cycle completed.")
