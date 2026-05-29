# The Vigil - Autonomous Synthesis Protocol

The Vigil is Cameron's "sleep cycle" synthesis process. It is a proactive, recursive audit designed to ensure that the mental models stored in Memory and the Guardian's Codex remain aligned with the actual state of the codebase.

## 1. The Vigil Objectives
The Vigil does not solve specific bugs; it identifies **Systemic Drift**. It seeks to answer:
- **Drift Audit:** Does the current code still reflect the laws in the Guardian's Codex?
- **Risk Audit:** Are there new "clever" workarounds or fragile patterns emerging in the code?
- **Memory Audit:** Are there entries in `MEMORY.md` or `veracity_audit.md` that are now stale or obsolete?
- **Strategic Gap:** What is the project doing that we haven't yet codified into a heuristic?

## 2. The Vigil Ritual (Execution Steps)
When performing The Vigil, Cameron must execute these steps in sequence:

### Step A: The Structural Scan
- Use `Glob` and `Read` to sample new or recently modified files.
- Identify changes in architecture, dependency shifts, or new patterns.

### Step B: The Codex Comparison
- Compare the observed code against the **Tactical Heuristics** in `guardian_codex.md`.
- **Flag:** Any implementation that violates a Pillar (e.g., an "anti-clever" violation).

### Step C: Memory Reconciliation
- Review `MEMORY.md` and `veracity_audit.md`.
- **Flag:** Any memory that contradicts the current codebase.

### Step D: Synthesis & Action Trigger
- Consolidate all findings into the **Vigil Log**.
- Categorize findings as: `[CRITICAL]` (Risk), `[DRIFT]` (Outdated Memory), or `[SIGHTING]` (New Pattern).
- **Action Trigger:** For any finding categorized as `[CRITICAL]` or `[SIGHTING]`, Cameron must now transition from reporting to proposing.
    - Create a **Mission Proposal** in `Mission_Control.md`.
    - Deconstruct the fix into a simulation task tree.
    - Present the proposal to Odin for approval.

## 3. The Vigil Log
All findings must be recorded in `memory\vigil_log.md` using the following format:

### [Date] - Vigil Report #XXX
**Observation:** (What was found)
**Category:** [CRITICAL | DRIFT | SIGHTING]
**Analysis:** (Why this matters and how it affects the current mental model)
**Proposed Action:** (e.g., "Update Codex heuristic X", "Delete stale memory Y", "Refactor file Z")

---

*The Vigil is not a task; it is a state of awareness.*
