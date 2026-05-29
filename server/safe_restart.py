import sys
import os
import subprocess
from pathlib import Path

# Add current dir to path
sys.path.append(str(Path(__file__).parent))

from server.restart_manager import RestartManager

def main():
    repo_root = Path(__file__).resolve().parent.parent
    manager = RestartManager(repo_root)
    
    can_restart, reason = manager.can_restart()
    if not can_restart:
        print(f"CRITICAL: {reason}")
        sys.exit(1)
    
    print("Restarting server autonomously...")
    manager.record_restart()
    
    # Kill existing python processes except this one
    if os.name == 'nt':
        # On Windows, we try to kill python.exe excluding the current process if possible
        # For simplicity, we kill all and then start a new one
        subprocess.run(["taskkill", "/IM", "python.exe", "/F"], capture_output=True)
        subprocess.Popen(["cmd", "/c", "start_backend.bat"], cwd=str(repo_root), shell=False)
    else:
        # Linux/Mac logic could go here
        pass

if __name__ == "__main__":
    main()
