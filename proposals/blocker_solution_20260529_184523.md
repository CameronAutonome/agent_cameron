# Blocker: Port Conflict
**Description:** The server is failing to start because port 8000 is already in use by another process.
**Priority:** High

## 🛠️ Proposed Solution (Safest First)
1. **Action:** Change service port in config.py (Safest) or check conflicting PID for port 8000.
2. **Command:** `netstat -ano | findstr :8000`

## ⚠️ Risk: Green (Safe)
*Waiting for Odin's approval.*