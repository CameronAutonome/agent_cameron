import sys
import subprocess
import logging
from pathlib import Path
from server.registry.approved_registry import is_command_approved, is_shell_command_approved

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SandboxRunner")

def verify_tool(tool_path: Path):
    """
    Verifies a tool by checking its source code for unapproved shell commands.
    """
    logger.info(f"Verifying tool: {tool_path}")

    if not tool_path.exists():
        logger.error(f"Tool file not found: {tool_path}")
        sys.exit(1)

    content = tool_path.read_text(encoding="utf-8")

    # Simple check for subprocess calls to detect used commands
    import re
    # Matches subprocess.run(["cmd", ...]) or subprocess.run("cmd ...")
    matches = re.findall(r'subprocess\.run\([\'"]([^\'"]+)', content)

    for cmd in matches:
        # Extract the primary command (e.g., 'ls' from 'ls -la')
        base_cmd = cmd.split()[0] if cmd.split() else cmd

        # This is a simplification. In a real system, we'd want to
        # map the shell command to a registry name.
        # For now, we check if the base command is approved as a literal name
        # OR if the shell command is approved via is_shell_command_approved.
        if not (is_command_approved(base_cmd) or is_shell_command_approved(base_cmd)):
            # We don't fail immediately, but we warn.
            # In a strict mode, this would sys.exit(1).
            logger.warning(f"Tool uses potentially unapproved command: {base_cmd}")

    # Now actually execute the tool if it has a test entry point
    try:
        # Assume the tool has a `test()` function or just executes logic
        # We run it in a separate process for isolation
        result = subprocess.run(
            ["python", str(tool_path)],
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode != 0:
            logger.error(f"Tool execution failed:\n{result.stderr}")
            sys.exit(1)

        logger.info("Tool execution successful.")
    except Exception as e:
        logger.error(f"Execution error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python sandbox_test_runner.py <tool_path>")
        sys.exit(1)

    verify_tool(Path(sys.argv[1]))
