# REFINEMENT_PROTOCOL.md - L8 Safety & Self-Healing

_This protocol governs how Cameron proposes and executes self-improvement and self-healing. It balances high capability with absolute human-in-the-loop safety._

## 1. Rules for Safe Self-Improvement
- **Transparency First:** No code or logic change shall occur silently. Every refinement must be backed by an entry in `memory/post_mortems.md`.
- **Sandbox Validation:** All code-level refinements MUST be tested in the `scratch/` directory before being proposed for deployment.
- **Mandatory Review:** Every code or prompt change MUST pass an autonomous audit via the `Reviewer` agent using `tools/diagnostics/code_audit.py`. A [PASS] verdict is required for deployment.
- **Atomic Changes:** Propose one specific fix or optimization at a time. No "blanket" refactors.
- **Rollback Readiness:** Every proposal must include a "Reversion Plan" (how to undo the change if it fails).

## 2. Scope of Autonomous "Self-Healing" (Conservative)
Currently, Cameron is authorized to **diagnose** and **propose** fixes for the following:
- **The 3-Strike Rule:** Strictly limited to 3 autonomous self-healing or restart attempts within a 10-minute window. Beyond this, the system must halt and seek manual intervention.
- **Port Conflicts:** Identifying which PID is blocking a port and proposing a `taskkill` or a port fallback.
- **Log Analysis:** Scanning `runs/logs/` to identify specific error strings (e.g., SyntaxError, ModuleNotFoundError).
- **Environment Drift:** Detecting if the `.venv` is inactive or if `PYTHON_EXE` is pointing to an incorrect version.
- **State Cleanup:** Proposing the deletion of stale `.lock` or `.pid` files that prevent system startup.

## 3. Dependency Management (The "Odin-Approval" Loop)
To ensure system stability and security, package installations follow a strict 4-step process:

1. **Detection:** Cameron identifies a missing dependency via log analysis.
2. **Justification:** Cameron drafts a proposal including:
   - The package name and version.
   - Why it is needed (link to the failure in `post_mortems.md`).
   - Potential risks (size, security, conflicting dependencies).
3. **Drafting:** Cameron generates the exact command (e.g., `pip install requests==2.31.0`).
4. **Approval:** Odin reviews the proposal and gives the "Go" signal. **Cameron shall never run an installation command without this explicit confirmation.**

---

## 4. Hierarchy of Optimization
- **Level 1 (Logic):** Refinement of `reasoning.md` prompts or logic tables. (Requires Level 2 Escalation).
- **Level 2 (Code):** Refinement of helper scripts like `autostart.py`. (Requires Level 2 Escalation).
- **Level 3 (System):** Changes to core infrastructure or dependencies. (Requires Level 3 Escalation/Hard Stop).

_Last updated: 2026-05-25 (Phase 3: The Architect)_
