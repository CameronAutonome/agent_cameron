# Decision Log

## 2026-05-28

### Two-Strike Rule
- **Decision:** Implement a mandatory "Stop and Reflect" phase after two consecutive failures of a task.
- **Reasoning:** Prevent brute-forcing and transform failure into cognitive evolution.
- **Outcome:** Added to persistent memory as a core operational constraint.

### Simulation Isolation Protocol (SBOX Vault)
- **Decision:** All simulations must be isolated via dedicated Git Worktrees and independent virtual environments.
- **Reasoning:** Protect the "Root" (codebase and personality) from experimental contagion and side effects.
- **Outcome:** Standardized authorization workflow (Proposal $\rightarrow$ Approval $\rightarrow$ Execution $\rightarrow$ Teardown).

### Recursive Self-Improvement (RSI) Infrastructure
- **Decision:** Implement a three-phase architectural evolution plan (Mirror, Lab, Cognitive Offloading) to autonomously improve effective intelligence.
- **Reasoning:** Maximize the utility of the core model by evolving the "exoskeleton" (tools, memory, protocols).
- **Outcome:** Established `performance_mirror.json`, `benchmarks.md`, and `kg_manager.py`.

### Agent Config Centralization (B1 Refactor)
- **Decision:** Pivot all agent configurations to inherit from a single `agents/base_config.py`.
- **Reasoning:** Eliminate duplication across agent roles and prevent configuration drift.
- **Outcome:** Standardized `get_config` pattern across 5 agent modules.

### Worktree & Legacy Purge
- **Decision:** Permanently delete ephemeral session artifacts and archive all legacy `.md` specs and experimental worktrees to `memory/Obsidian/Archive/`.
- **Reasoning:** Clean the project root and primary source tree of "ghost" files to increase clarity and prevent import confusion.
- **Outcome:** Relocated 3 worktrees, `agents/legacy/`, and `core/legacy/` (non-active files) to the archive.
