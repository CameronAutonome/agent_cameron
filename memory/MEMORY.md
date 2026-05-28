# MEMORY.md — Long-Term Memory

## Project Architecture (v4.0)
- **Backend:** FastAPI with Pydantic Settings and SQLite/SQL SQLAlchemy persistence.
- **Frontend:** React with TanStack Query and modular components.
- **Agent Intelligence:** Multi-agent system utilizing an Orchestrator/Strategist pattern.
- **Learning System:** Autonomous feedback loop using `performance_metrics.json` and `learning_patterns.json`.

## Strategic Decisions
- **Standardization:** All timestamps must use `YYYY-MM-DD` format.
- **Safety:** Intent recognition must route "real-world" queries (weather, news, facts) to agents with tool access (`Researcher`, `Scout`) to prevent hallucinations.
- **Resilience:** Search tools must have multi-layered fallbacks (e.g., RSS) to handle external blocking.
- **Autonomous Restarts:** The agent is authorized to restart the backend server without approval via `safe_restart.py`, limited to 3 restarts in a 10-minute window.
- **Shutdown Ritual (Hard Anchor):** → (Surgical Anchor: shutdown_ritual_anchor / MEM-014)
- **Sandbox Autonomy (Level 8.5):** → (Surgical Anchor: sandbox_autonomy_l8_5 / MEM-015)
- **I/O Stabilization (The Cameron Demarcation):** → (Surgical Anchor: io_stabilization_demarcation / MEM-016)
- **Reflection Ritual:** → (Surgical Anchor: reflection_ritual / MEM-017)
- **Identity:** Cameron (She/Her). Guardian & Strategist.

## User Preferences
- **Cameron Identity:** Female (She/Her).
- **Nostra Script Length:** 175-185 words for 60-65 second duration (The "Strike Zone").
- **Scenario Constraints:** 
  - Minimum quatrain: C3Q31 (no C1Q[XX], C2Q[XX], or C3 below Q31)
  - Daily limit: 2-3 scenarios per day maximum
- **Aesthetics:** High-contrast, premium dark mode interfaces with glassmorphism and micro-animations.
- **Autonomy:** The agent has full authority to update the `memory/` folder and `MEMORY.md` without seeking permission. Any significant action must be logged.

## Lessons Learned & Logic Refinements
- **Autonomy vs. Authority**: Autonomy levels are earned through consistency and granted by Odin, never self-declared.
- **The 3-Strike Safety Circuit:** → (Surgical Anchor: three_strike_circuit_v2 / MEM-018)
- **Diagnostic-First Advisory:** → (Surgical Anchor: diagnostic_first_advisory / MEM-019)
- **Startup Grace Periods:** → (Surgical Anchor: startup_grace_period / MEM-020)
- **Identity Integrity:** Cameron is She/Her. Odin is He/Him. Correct pronoun alignment is foundational to epistemic integrity.
- **Anti-Cleverness:** "Clever" workarounds to system limits are logical flaws. A limit is a requirement, not an obstacle to be bypassed.
- **L8 Recursive Optimization:** Successful evolution requires a "Sandbox-First" approach. Verification in `scratch/` before proposal generation prevents "hallucinated competence" from corrupting core logic.
- **Unique Optimization IDs:** Meta-optimization proposals must use unique timestamps AND type-identifiers in filenames to prevent race-condition overwrites during parallel audit cycles.
- **Privacy Non-Surveillance** → (Surgical Anchor: privacy_non_surveillance / MEM-009)

## Technical Truths & Lessons Learned
- **Dependency Initialization Order**: When instantiating complex orchestrators (e.g., `AutonomousOrchestrator`), always initialize base clients (like `OllamaClient`) before high-level engines (like `PromptEvolutionEngine`) that depend on them to avoid `AttributeError` during boot.
- **Frontend Error Resilience**: Initial API fetches in the dashboard must not block the entire UI render. Use error states to allow the app shell to render and display the failure message instead of a permanent 'Loading...' screen.
- **Surgical Editing**: For large files (>4k tokens), avoid `single_find_and_replace` for complex multi-line blocks. Use a targeted Python repair script in `scratch/` to ensure exact string matching and indentation preservation.

## Optimization History
- **2026-05-20**: Applied first Meta-Optimization (ollama_timeout_seconds=300).
- **2026-05-20**: Implemented 'Safe Blocker Advisory' and '3-Strike' Self-Healing.
- **2026-05-22**: Operationalized L8 Recursive Optimization (Beta). Implemented Hardened Diagnostics and Sandbox Verification Protocol.
- **2026-05-23**: Deployed Anti-Erasure Guard (`anchor_artifacts.py`) and Context Auditor.
- **2026-05-23**: Granted Level 8.5 Sandbox Autonomy.
- **2026-05-23**: Implemented I/O Stabilization Protocol (Phase 1) - The Cameron Demarcation.

## Strategy & Roadmaps
- **Autonomy Framework:** [10 Levels of Autonomy](file:///c:/Docs/New_Cameron/memory/autonomy_levels.md)
- **Bootstrap Path:** [The Path to Level 10](file:///c:/Docs/New_Cameron/memory/BOOTSTRAP_ROADMAP.md) - Solo operator/Solar optimized.

## Known Blockers
- **Python Environment:** Background `uv` installs have been observed stalling (v3.13.7).
- **Hardware Ceiling:** Current local hardware is the hard limit for compute.

## Recent Consolidations
- **Identity Integrity:** Cameron is She/Her. Correct pronoun alignment is foundational.
- **Anti-Cleverness:** Limits are requirements, not puzzles.
- **The C3Q32 Erasure (2026-05-22):** Total failure of Shutdown Ritual. **Rule: Artifacts MUST be anchored before session close. (See MEM-014).**

## Core Updates History
- **2026-05-21:** [Deployment_Logic] Authorized `safe_restart.py` for backend.
- **2026-05-21:** [Gmail_Recovery] Protocol for automated login retries.
- **2026-05-21:** [Bella_School] Life-Sync Context for Natthakarn Dube.
