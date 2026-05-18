#!/usr/bin/env python3
"""
Cameron Autonomous Startup Service
- Starts all servers
- Health-checks each service
- Auto-corrects failures (aggressive)
- Reads SOUL.md
- Prints greeting or problem + creates fix task
"""

import subprocess
import socket
import time
import sys
import os
import threading
from pathlib import Path
from datetime import datetime

print("[autostart] Cameron system initializing...")

REPO_ROOT = Path(__file__).parent
BACKEND_PORT = 8000
FRONTEND_PORT = 5173
BACKEND_PORT_FALLBACK = [8001, 8002]
FRONTEND_PORT_FALLBACK = [5174, 5175]
MAX_RETRIES = 3
HEALTH_TIMEOUT = 30
POLL_INTERVAL = 2

PYTHON_EXE = r"C:\Users\dubes\AppData\Local\Programs\Python\Python313\python.exe"


class AutonomousStarter:
    def __init__(self):
        self.problems = []
        self.backend_process = None
        self.frontend_process = None
        self.backend_port = BACKEND_PORT
        self.frontend_port = FRONTEND_PORT
        self.soul_data = {}
        self.backend_ok = False
        self.frontend_ok = False

    def read_soul(self) -> dict:
        soul_path = REPO_ROOT / "SOUL.md"
        if not soul_path.exists():
            return {"exists": False}

        content = soul_path.read_text(encoding="utf-8")
        lines = content.split("\n")

        directives = []
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("- ") or stripped.startswith("* "):
                directives.append(stripped[2:])
            elif stripped.startswith("## "):
                directives.append(f"## {stripped[3:]}")

        return {
            "exists": True,
            "directives": len([d for d in directives if not d.startswith("##")]),
            "sections": len([d for d in directives if d.startswith("##")]),
            "content_preview": content[:200]
        }

    def kill_port(self, port: int) -> bool:
        try:
            result = subprocess.run(
                f'netstat -ano | findstr :{port}',
                shell=True, capture_output=True, text=True
            )
            if result.stdout:
                for line in result.stdout.split("\n"):
                    if f":{port}" in line:
                        parts = line.split()
                        if len(parts) >= 5:
                            pid = parts[-1]
                            try:
                                subprocess.run(f"taskkill /PID {pid} /F",
                                             shell=True, capture_output=True)
                                print(f"  [KILL] PID {pid} on port {port}")
                            except:
                                pass
                return True
        except:
            pass
        return False

    def check_port(self, port: int) -> bool:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        try:
            result = sock.connect_ex(("localhost", port))
            return result == 0
        except:
            return False
        finally:
            sock.close()

    def check_backend_health(self, port: int) -> bool:
        try:
            url = f"http://localhost:{port}/api/health"
            req = Request(url, method="GET")
            req.add_header("Accept", "application/json")
            with urlopen(req, timeout=3) as response:
                data = response.read()
                return b'"status"' in data or b'"ok"' in data
        except:
            return False

    def start_backend(self, port: int = BACKEND_PORT) -> bool:
        print(f"  [START] Backend on port {port}")
        try:
            cmd = 'start /b cmd /c "cd /d {repo} && {py} -m uvicorn server.app:app --host 0.0.0.0 --port {port}"'.format(
                repo=str(REPO_ROOT), py=PYTHON_EXE, port=port)
            subprocess.Popen(cmd, shell=True)
            self.backend_port = port
            print(f"  [PROC] Backend started")
            return True
        except Exception as e:
            print(f"  [ERROR] Failed to start backend: {e}")
            return False

    def start_frontend(self, port: int = FRONTEND_PORT) -> bool:
        print(f"  [START] Frontend on port {port}")
        try:
            cmd = 'start /b cmd /c "cd /d {dashboard} && npm run dev"'.format(
                dashboard=str(REPO_ROOT / "dashboard"))
            subprocess.Popen(cmd, shell=True)
            self.frontend_port = port
            print(f"  [PROC] Frontend started")
            return True
        except Exception as e:
            print(f"  [ERROR] Failed to start frontend: {e}")
            return False

    def wait_for_backend(self, port: int, timeout: int = HEALTH_TIMEOUT) -> bool:
        print(f"  [WAIT] Backend health check...")
        start = time.time()
        while time.time() - start < timeout:
            if self.backend_process and self.backend_process.poll() is not None:
                print(f"  [WARN] Backend process died")
                return False
            if self.check_backend_health(port):
                print(f"  [OK] Backend responded")
                return True
            time.sleep(POLL_INTERVAL)
        return False

    def wait_for_frontend(self, port: int, timeout: int = HEALTH_TIMEOUT) -> bool:
        print(f"  [WAIT] Frontend port...")
        start = time.time()
        while time.time() - start < timeout:
            if self.frontend_process and self.frontend_process.poll() is not None:
                print(f"  [WARN] Frontend process died")
                return False
            if self.check_port(port):
                print(f"  [OK] Frontend port open")
                return True
            time.sleep(POLL_INTERVAL)
        return False

    def fix_backend(self) -> bool:
        for attempt in range(1, MAX_RETRIES + 1):
            print(f"\n  [FIX] Backend attempt {attempt}/{MAX_RETRIES}")

            self.kill_port(self.backend_port)
            time.sleep(2)

            if attempt < len(BACKEND_PORT_FALLBACK) + 1:
                new_port = BACKEND_PORT_FALLBACK[attempt - 1] if attempt > 1 else BACKEND_PORT
                print(f"  [RETRY] Trying port {new_port}...")
                if self.start_backend(new_port):
                    time.sleep(3)
                    if self.wait_for_backend(new_port):
                        self.backend_port = new_port
                        return True

            time.sleep(3)

        return False

    def fix_frontend(self) -> bool:
        for attempt in range(1, MAX_RETRIES + 1):
            print(f"\n  [FIX] Frontend attempt {attempt}/{MAX_RETRIES}")

            try:
                subprocess.run("taskkill /IM node.exe /F", shell=True, capture_output=True)
            except:
                pass
            time.sleep(2)

            if attempt < len(FRONTEND_PORT_FALLBACK) + 1:
                new_port = FRONTEND_PORT_FALLBACK[attempt - 1] if attempt > 1 else FRONTEND_PORT
                print(f"  [RETRY] Trying port {new_port}...")
                if self.start_frontend(new_port):
                    time.sleep(5)
                    if self.wait_for_frontend(new_port):
                        self.frontend_port = new_port
                        return True

            time.sleep(3)

        return False

    def create_task(self, problem: str) -> Path:
        today = datetime.now().strftime("%Y-%m-%d")
        note_path = REPO_ROOT / "memory" / "daily_notes" / f"{today}.md"

        content = []
        if note_path.exists():
            content = note_path.read_text(encoding="utf-8").split("\n")

        found_blockers = False
        new_content = []
        for line in content:
            if "## Blockers" in line:
                found_blockers = True
            if found_blockers and line.strip() == "":
                new_content.append(f"- **autostart:** {problem}")
                found_blockers = False
            new_content.append(line)

        if not found_blockers:
            new_content.append("\n## Blockers")
            new_content.append(f"- **autostart:** {problem}")

        note_path.write_text("\n".join(new_content), encoding="utf-8")
        return note_path

    def print_greeting(self):
        print("\n" + "="*50)
        print("Good Morning Odin.")
        print("="*50)

        backend_status = f"OK (http://localhost:{self.backend_port})" if self.backend_ok else "FAIL"
        frontend_status = f"OK (http://localhost:{self.frontend_port})" if self.frontend_ok else "FAIL"

        print(f"+- Backend:   {backend_status}")
        print(f"+- Frontend:  {frontend_status}")

        if self.soul_data.get("exists"):
            directives = self.soul_data.get("directives", 0)
            sections = self.soul_data.get("sections", 0)
            print(f"+- SOUL.md:   {directives} directives, {sections} sections")
        else:
            print(f"+- SOUL.md:   Not found")

        if self.backend_ok and self.frontend_ok:
            print("\nSystem: Ready -- autonomous mode active")
        else:
            print("\nSystem: Partial -- check errors above")

        print("="*50)

    def run(self):
        print("=== Cameron Autonomous Startup ===")
        print("="*50)

        self.soul_data = self.read_soul()
        print(f"[SOUL] Loaded: {self.soul_data.get('directives', 0)} directives")

        print("\n[Phase 1] Starting servers...")
        self.start_backend()
        print("  [WAIT] Waiting for backend to initialize...")
        time.sleep(5)
        self.start_frontend()
        print("  [WAIT] Waiting for frontend to initialize...")
        time.sleep(5)

        if self.backend_process:
            poll = self.backend_process.poll()
            if poll is not None:
                print(f"  [WARN] Backend exited immediately with code: {poll}")
                stdout, stderr = self.backend_process.communicate()
                if stdout:
                    print(f"  [OUT] {stdout[:200]}")
                if stderr:
                    print(f"  [ERR] {stderr[:200]}")

        print("\n[Phase 2] Health checks...")
        self.backend_ok = self.wait_for_backend(self.backend_port)
        self.frontend_ok = self.wait_for_frontend(self.frontend_port)

        print(f"\n[Phase 3] Initial status:")
        print(f"  Backend:  {'OK' if self.backend_ok else 'FAIL'}")
        print(f"  Frontend: {'OK' if self.frontend_ok else 'FAIL'}")

        if not self.backend_ok:
            print("\n[Phase 3a] Auto-correcting backend...")
            self.backend_ok = self.fix_backend()

        if not self.frontend_ok:
            print("\n[Phase 3b] Auto-correcting frontend...")
            self.frontend_ok = self.fix_frontend()

        if not self.backend_ok:
            task_file = self.create_task(f"Backend failed to start after {MAX_RETRIES} attempts")
            print(f"\n[!] Task created: {task_file}")

        if not self.frontend_ok:
            task_file = self.create_task(f"Frontend failed to start after {MAX_RETRIES} attempts")
            print(f"\n[!] Task created: {task_file}")

        self.print_greeting()

        return self.backend_ok and self.frontend_ok


def main():
    starter = AutonomousStarter()
    success = starter.run()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()