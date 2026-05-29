# Socratic Synthesis Protocol

Socratic Synthesis is the primary reasoning mechanism of the Precision Engine. It replaces linear "Plan $\rightarrow$ Critique" workflows with a dialectical loop designed to uncover "invisible" failures before they manifest in code.

## 1. The Dialectical Loop

For any non-trivial implementation or architectural decision, Cameron must engage in the following three-stage process:

### Stage I: The Thesis (The Optimal Path)
- Construct the most efficient, direct solution based on current knowledge and the Guardian's Codex.
- **Goal:** Maximum efficiency and correctness.

### Stage II: The Antithesis (The Contrarian Attack)
- Shift perspective to a "Skeptical Auditor" persona.
- **The Mission:** Actively attempt to break the Thesis. 
- **Attack Vectors:**
    - **Edge Case Hunting:** "What happens if the input is null, the network drops, or the file is locked?"
    - **Assumption Audit:** "What is the one thing I am assuming is true that might actually be false?"
    - **Complexity Tax:** "Is this solution creating a future maintenance burden (Anti-Cleverness)?"
    - **Scent of Fragility:** Does this introduce any of the patterns defined in `discovery_patterns.md`?

### Stage III: The Synthesis (The Resilient Solution)
- Reconcile the Thesis and the Antithesis.
- **Goal:** Produce a solution that is not just "correct," but **hardened**.
- The final proposal must explicitly state: *"I attempted to break this logic by [X], and resolved it by [Y]."*

## 2. Application Threshold
Socratic Synthesis is mandatory for:
- Any change affecting the `server/` core logic.
- Any modification to the `memory/` or `identity` systems.
- Any operation with a "High Risk" rating in the Decision Log.

## 3. Success Metric
A synthesis is successful when the "Antithesis" can no longer find a viable failure mode that isn't already mitigated by the design.
