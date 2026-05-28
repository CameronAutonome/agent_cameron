# Protocol: Knowledge Capture (L9 Autonomous Learning)

## 1. Objective
To bridge information gaps by autonomously researching external solutions, distilling them into surgical "Knowledge Anchors," and persisting them for future reuse.

## 2. Triggers (The "Gap" Detection)
Research is initiated when:
- **3-Strike Failure:** A specific shell command or script fails 3 times with the same error.
- **Low Confidence:** An agent assigns a confidence score of **< 4** to a proposed solution.
- **Novel Dependency:** A `ModuleNotFoundError` or `command not found` occurs for a tool not previously documented in `TOOLS.md`.
- **Explicit Inquiry:** The user asks a "How to" question where the solution is not found in local `memory/`.

## 3. The Research Loop
1.  **Contextualize:** Extract the error message, environment details (OS, Python version), and the specific goal.
2.  **Search:** Execute `google_web_search` with high-signal queries (e.g., "site:stackoverflow.com [error message] [library]").
3.	**Fetch:** Use `web_fetch` on the top 2-3 most relevant results.
4.	**Synthesize:** Use the `researcher` agent to draft a concise, actionable fix.

## 4. The Knowledge Firewall (Quality Control)
To prevent the ingestion of "Internet Trash" or deprecated hacks, the following filters are mandatory:

- **Source Weighting:** Prioritize Official Documentation > GitHub Issues (Resolved) > StackOverflow (High Score/Accepted) > Blogs.
- **Triangulation Rule:** Seek consensus. A solution is considered "High Confidence" only if verified across at least two independent sources.
- **The Critic Pass:** A secondary agent must audit the proposed fix for security risks (e.g., `chmod 777`, `disable_ssl`, hardcoded secrets).
- **Empirical Validation (Mandatory):** No knowledge is saved until it is verified in `scratch/`. If the fix does not resolve the error or introduces a new one, the research is discarded.

## 5. Knowledge Volatility Tiers
Every captured anchor must be assigned a **Volatility Tier** to prevent "Stale Knowledge" errors:

- **Tier 1: Permanent (P):** Architectural truths, user preferences, and fundamental logic. *No expiry.*
- **Tier 2: Operational (O):** Bug fixes, library workarounds, and tool-specific knowledge. *Verification recommended every 6 months.*
- **Tier 3: Temporal (T):** Volatile data like prices, weather, news, or session-specific states. *Must have an `EXPIRY_DATE` (Default: 24h).*

## 6. Distillation & Storage (Tier 2 Memory)
Solutions must be saved in `memory/anchors/` using the prefix `LEARN-`.

**Format of `LEARN-*.txt`:**
```text
KEY: LEARN_problem_slug
TIER: [P | O | T]
DESCRIPTION: Concise summary of the fix.
SOURCE: Primary URL + Triangulation URLs.
CONFIDENCE: Score (1-10) based on source quality and consensus.
VERIFIED_DATE: YYYY-MM-DD
EXPIRY_DATE: YYYY-MM-DD (Mandatory for Tier T)
COMMANDS:
  - Specific terminal commands to run.
CODE_SNIPPET:
  - The logic change required.
CAUTION: Potential side effects or version dependencies.
```

## 7. Persistence & Integration
1.  **Update Index:** The `MemoryManager` must append the new `LEARN-` key to `memory/index.json`.
2.  **Staleness Check:** Before using a Tier T or O anchor, the agent must check `VERIFIED_DATE`. If `today > EXPIRY_DATE`, the agent MUST re-initiate the Research Loop.
3.	**Startup Ritual:** The `Startup Ritual` (Step 4) automatically loads these anchors. Tier T anchors older than 24h are flagged as "Stale - Re-verification Required."

## 8. Knowledge Lifecycle & Pruning (Scaling Guardrails)
As the knowledge base grows, stringency must increase to prevent "Knowledge Bloat":

- **Access Tracking:** Every anchor must track its `ACCESS_COUNT`.
- **Pruning Ritual:** The Meta-Optimizer (L8) performs a monthly "Knowledge Audit." Any Tier 2 (O) or Tier 3 (T) anchor with `ACCESS_COUNT == 0` for over 30 days or `CONFIDENCE < 6` is deleted.
- **Promotion to Core:** If an Operational (O) anchor is accessed **3+ times** with successful outcomes, it is proposed for promotion to **Tier 1 (Permanent)** and merged into `MEMORY.md`.
- **The "Valid Only" Filter:** Once the `memory/anchors/` directory exceeds 100 entries, the "Permissive Ingestion" mode is disabled; new anchors then require a **Confidence Score of 8+** to be saved.

## 9. Safety Boundaries
- No `pip install` or `npm install` without a generated **Installation Proposal** (per `GEMINI.md`).
- Knowledge Anchors must never store API keys or secrets found online.

## 10. Proactive Scoping (Anticipatory Learning)
To ensure expertise precedes action, the agent performs a lightweight **Tech Audit** at startup:

- **Triggers:** 
  1. Detection of a new project root or significant folder shift.
  2. Version mismatch detection (e.g., Project uses `SvelteKit 5`, Memory has `SvelteKit 4`).
  3. Low-Confidence Discovery: Identification of a technology with no local anchor or a Tier 3 (Temporal) status.
- **Rules of Conduct:**
  - **Lightweight Only:** Scans manifest files (`package.json`, `requirements.txt`, `pyproject.toml`) and the first 10 files of the root.
  - **User Consent (Mandatory):** Must present a brief summary and ask "Would you like me to run a Knowledge Capture?" before any external research.
  - **Opt-Out:** Respect "skip proactive scoping" or "disable for today" commands by setting a flag in `.restart_tracker.json`.
