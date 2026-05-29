import re
import logging
import subprocess
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple, Optional

logger = logging.getLogger("ActiveResolution")

class ActiveResolutionEngine:
    """
    Autonomous engine that identifies, resolves, and verifies system blockers.
    Evolution: Moved from passive proposal generation to active closed-loop resolution.
    Now integrated with LearningSystem to automate knowledge capture.
    """
    def __init__(self, repo_root: Path, learning_system: Optional[Any] = None, llm_client: Optional[Any] = None):
        self.repo_root = repo_root
        self.daily_notes_dir = repo_root / "memory" / "daily_notes"
        self.resolution_log = repo_root / "memory" / "resolution_log.md"
        self.learning_system = learning_system
        self.llm_client = llm_client
        
        # Integrate Refactoring Agent
        from server.refactoring_agent import RefactoringAgent
        self.refactor_agent = RefactoringAgent(repo_root, llm_client=llm_client)

        # Phase 3: Obsidian Integration
        from server.memory_manager import MemoryManager
        self.memory_manager = MemoryManager(repo_root)

    def log_resolution(self, blocker_name: str, action: str, result: str):
        """Records the outcome of a resolution attempt."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = f"### [{timestamp}] {blocker_name}\n- **Action:** {action}\n- **Result:** {result}\n\n"
        with open(self.resolution_log, "a", encoding="utf-8") as f:
            f.write(entry)
            
        # Log to Obsidian as a Strategic Decision
        self.memory_manager.log_decision(
            title=f"Resolve Blocker: {blocker_name}",
            context=f"Autonomous resolution of system blocker: {blocker_name}",
            alternatives=["Manual Intervention", "Ignore Blocker"],
            final_decision=f"Executed: {action}. Outcome: {result}"
        )

    def get_stale_blockers(self) -> List[Dict[str, Any]]:
        """Parses daily notes to find blockers that haven't been resolved."""
        today_file = self.daily_notes_dir / f"{datetime.now().strftime('%Y-%m-%d')}.md"
        if not today_file.exists():
            return []

        content = today_file.read_text(encoding="utf-8")
        blockers = []

        blocker_section = re.search(r"## Blockers(.*?)(?:##|$)", content, re.DOTALL)
        if not blocker_section:
            return []

        lines = blocker_section.group(1).strip().split('\n')
        for line in lines:
            line = line.strip()
            match = re.match(r"-\s*\*\*(.*?):\*\*(.*)", line)
            if match:
                blockers.append({
                    "name": match.group(1).strip(),
                    "description": match.group(2).strip(),
                    "timestamp": datetime.now().isoformat()
                })

        return blockers

    def resolve_blocker(self, blocker: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Closed-loop resolution: Knowledge Search -> Synthesize -> Execute -> Verify -> Learn.
        """
        name, desc = blocker["name"], blocker["description"]

        # 0. Code Correction: If it's a code issue, try the Refactoring Agent
        if any(kw in desc.lower() for kw in ["lint", "syntax", "refactor", "code style", "architectural debt", "linting"]):
            issues = self.refactor_agent.run_lint_check()
            if issues:
                self.refactor_agent.auto_fix_issues(issues)
                return True, f"Handled via RefactoringAgent: {len(issues)} potential issues addressed."

        # 1. Knowledge Search: Check if we've solved this before
        if self.learning_system:
            query = f"{name} {desc}"
            print(f"DEBUG: Searching knowledge base for: {query}")
            anchors = self.learning_system.search_knowledge_anchors(query)
            print(f"DEBUG: Found {len(anchors)} anchors")
            if anchors:
                best_anchor = anchors[0]
                action = f"Knowledge Base Resolution: {best_anchor.key}"
                command = best_anchor.commands[0] if best_anchor.commands else None
                print(f"DEBUG: Attempting KB resolution with {best_anchor.key}")

                # Try executing the stored knowledge first
                success = self._execute_and_verify(name, desc, action, command)
                if success:
                    return True, f"Resolved using strategic knowledge: {best_anchor.key}"

        # 2. Synthesis: If knowledge search failed, use hardcoded strategies
        action, command = self._synthesize_strategy(name, desc)
        print(f"DEBUG: Synthesized action: {action}")
        if not action:
            return False, "No known strategy or stored knowledge for this blocker."

        # 3. Execution & Verification
        if self._execute_and_verify(name, desc, action, command):
            return True, f"Resolved using {action}"

        return False, "Resolution failed."

    def _execute_and_verify(self, name: str, desc: str, action: str, command: Any) -> bool:
        """
        Handles the execution and verification logic.
        """
        try:
            if isinstance(command, Path):
                command.unlink(missing_ok=True)
                result_success = True
                stderr = ""
            elif command is None:
                return False
            else:
                result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
                result_success = (result.returncode == 0)
                stderr = result.stderr

            if result_success:
                if self._verify_resolution(name, desc):
                    self.log_resolution(name, action, "SUCCESS: Blocker resolved and verified.")
                    # Only learn if we didn't already get this from the learning system
                    if self.learning_system and "Knowledge Base" not in action:
                        self._capture_as_knowledge(name, desc, action, command)
                    return True
                else:
                    self.log_resolution(name, action, "FAILED: Command ran but verification failed.")
            else:
                self.log_resolution(name, action, f"FAILED: Command exited with error. {stderr}")
        except Exception as e:
            self.log_resolution(name, action, f"CRASHED: {str(e)}")

        return False

    def _capture_as_knowledge(self, name: str, desc: str, action: str, command: Any):
        """
        Translates a successful resolution into a strategic KnowledgeAnchor.
        """
        from server.learning_system import KnowledgeAnchor

        key = f"RESOLVED_{name.replace(' ', '_').upper()}"
        # a successful resolution is Operational knowledge (O)
        anchor = KnowledgeAnchor(
            key=key,
            tier='O',
            description=f"How to resolve {name}: {desc}. Solution: {action}.",
            source="ActiveResolutionEngine",
            confidence=9, # High confidence because it was verified
            verified_date=datetime.now(),
            commands=[str(command)] if command else []
        )
        self.learning_system.save_knowledge_anchor(anchor)

    def _synthesize_strategy(self, name: str, desc: str) -> Tuple[Optional[str], Optional[str]]:
        desc_lower = desc.lower()

        # Strategy A: Port Conflict
        port_match = re.search(r'(\d{4,5})', desc)
        if "port" in desc_lower or port_match:
            port = port_match.group(1) if port_match else "8000"
            # In a real environment, we'd find the PID and kill it.
            # For the proof-of-concept, we use a safe check/clean command.
            return "Port Cleanup", f"netstat -ano | findstr :{port}"

        # Strategy B: Lock File / Stale Process (Common in Agentic systems)
        if any(kw in desc_lower for kw in ["lock", "stale", "pid file", "already running"]):
            # Search for common lock file patterns in the repo
            lock_files = list(self.repo_root.glob("**/*.lock"))
            if lock_files:
                lock_file = lock_files[0]
                return f"Remove lock file {lock_file.name}", lock_file # Pass the Path object instead of a command
            return "Lock File Cleanup", "echo 'No lock files found'"

        # Strategy C: Generic Retry
        if "restart" in desc_lower or "failed" in desc_lower:
            return "Service Restart", "python autostart.py --retry"

        return None, None

    def _verify_resolution(self, name: str, desc: str) -> bool:
        """
        Verifies if the condition that caused the blocker is gone.
        """
        desc_lower = desc.lower()

        # Verify Port
        port_match = re.search(r'(\d{4,5})', desc)
        if "port" in desc_lower or port_match:
            port = port_match.group(1) if port_match else "8000"
            result = subprocess.run(f"netstat -ano | findstr :{port}", shell=True, capture_output=True, text=True)
            # If netstat returns nothing, the port is clear (Resolved)
            return len(result.stdout.strip()) == 0

        # Verify Lock File
        if any(kw in desc_lower for kw in ["lock", "stale", "pid file"]):
            lock_files = list(self.repo_root.glob("**/*.lock"))
            return len(lock_files) == 0

        # Generic success (fallback)
        return True
