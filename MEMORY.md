# MEMORY.md — Long-Term Memory

## Project Architecture (v0.1.0)
- **Backend:** FastAPI with Pydantic Settings and SQLite/SQLAlchemy persistence.
- **Frontend:** React with TanStack Query and modular components.
- **Agent Intelligence:** Multi-agent system utilizing an Orchestrator/Strategist pattern.
- **Learning System:** Autonomous feedback loop using `performance_metrics.json` and `learning_patterns.json`.

## Strategic Decisions
- **Standardization:** All timestamps must use `YYYY-MM-DD` format.
- **Safety:** Intent recognition must route "real-world" queries (weather, news, facts) to agents with tool access (`Researcher`, `Scout`) to prevent hallucinations.
- **Resilience:** Search tools must have multi-layered fallbacks (e.g., RSS) to handle external blocking.
- **Gmail Recovery Protocol:** If login fails, attempt 3-4 retries. If persistent, set an internal reminder and send a high-priority Slack message to Odin for manual intervention.
- **GitHub Resolution:** Initial Push/Auth issues resolved (related to secrets management). Repository `CameronAutonome/agent_cameron` is operational.
- **Autonomous Restarts:** The agent is authorized to restart the backend server without approval via `safe_restart.py`, limited to 3 restarts in a 10-minute window.
- **Orchestration:** Transitioned to state-aware orchestration (Project Agentic Pivot) with shared Blackboard state and HOTL governance checkpoints.

## User Preferences
- **Nostra Script Length:** 175-185 words for 60-65 second duration (The "Strike Zone").
- **Scenario Constraints:** 
  - Minimum quatrain: C3Q31 (no C1Q[XX], C2Q[XX], or C3 below Q31)
  - Daily limit: 2-3 scenarios per day maximum
- **Aesthetics:** High-contrast, premium dark mode interfaces with glassmorphism and micro-animations.
- **Autonomy:** The agent has full authority to update the `memory/` folder and `MEMORY.md` without seeking permission. Any significant action must be logged.

## Strategy & Roadmaps
- **Autonomy Framework:** [10 Levels of Autonomy](file:///c:/Docs/New_Cameron/memory/autonomy_levels.md)
- **Bootstrap Path:** [The Path to Level 10](file:///c:/Docs/New_Cameron/memory/BOOTSTRAP_ROADMAP.md) - Solo operator/Solar optimized.

## Known Blockers
- **Python Environment:** Background `uv` installs have been observed stalling; manual intervention or environment verification is required for version 3.13.7.
- **Hardware Ceiling:** Current local hardware is the hard limit for compute.
