from pathlib import Path
from typing import Any, Dict, Optional, Tuple
from core.state_manager import get_state_manager
# These will be implemented in the next steps
from core.safe_commands import SAFE_COMMANDS
from core.audit_log import AuditLog

class ActionHandler:
    """
    The gatekeeper of the system.
    Validates that agent-requested actions are permitted and safe before
    executing them via the StateManager.

    Responsibilities:
    1. Match requested actions against the whitelist in safe_commands.py.
    2. Validate that the parameters provided for the action are correct.
    3. Coordinate the execution and the logging of the event.
    """

    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        self.state_manager = get_state_manager(repo_root)
        self.audit_log = AuditLog(repo_root)

    def execute_action(self, action_name: str, params: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Validates and executes an action.
        Returns (success, message).
        """
        # 1. Whitelist Check
        if action_name not in SAFE_COMMANDS:
            return False, f"Action '{action_name}' is not permitted by the safety policy."

        # 2. Parameter Validation
        # We check if the params match the required keys for the specific command
        required_params = SAFE_COMMANDS[action_name].get("required", [])
        for param in required_params:
            if param not in params:
                return False, f"Missing required parameter: {param}"

        # 3. Execution
        try:
            # Map action names to StateManager categories/methods
            # Note: This mapping is defined in safe_commands.py for flexibility
            command_info = SAFE_COMMANDS[action_name]
            category = command_info["category"]

            success = self.state_manager.update_state(category, params)

            if success:
                # 4. Audit Logging
                self.audit_log.log_action(
                    action=action_name,
                    params=params,
                    status="SUCCESS"
                )
                return True, f"Successfully executed {action_name}."
            else:
                self.audit_log.log_action(
                    action=action_name,
                    params=params,
                    status="FAILURE"
                )
                return False, f"StateManager failed to execute {action_name}."

        except Exception as e:
            self.audit_log.log_action(
                action=action_name,
                params=params,
                status="ERROR",
                error_msg=str(e)
            )
            return False, f"Internal error during execution of {action_name}: {str(e)}"

# Global instance for the session
action_handler = None

def get_action_handler(repo_root: Path) -> ActionHandler:
    global action_handler
    if action_handler is None:
        action_handler = ActionHandler(repo_root)
    return action_handler
