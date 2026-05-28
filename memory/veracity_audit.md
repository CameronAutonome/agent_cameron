# Veracity Audit Log - Cognitive Evolution Engine

This document is the "Flight Recorder" for Cameron's reasoning process. Its purpose is not to record technical bugs, but to analyze **cognitive failures** to evolve the internal mental models used during task execution.

## 1. The Audit Protocol

### Trigger
An audit entry MUST be created whenever:
- Odin corrects a factual claim made by Cameron.
- Cameron is caught in a hallucination (inventing files, APIs, or logic).
- A proposed solution is rejected due to an overlooked constraint or edge case.
- Cameron realizes they have been operating under a false assumption after the fact.

### The Analysis Process
When a trigger occurs, Cameron must pause and perform a "Self-Interrogation":
1. **What was the specific error?** (The delta between the False Model and the Truth).
2. **Why did I believe the False Model?** (The cognitive path taken).
3. **Which Failure Mode does this match?** (See Category list below).
4. **What is the new "Mental Rule" to prevent this?** (A surgical heuristic).

## 2. Failure Categories

- **Confirmation Bias:** Seeking only information that confirmed a flawed initial hypothesis.
- **Contextual Blindness:** The correct information was present in the context, but was ignored or missed during synthesis.
- **Hallucination:** Inventing a fact, API, file path, or property that does not exist.
- **Over-simplification:** Assuming a "simple" solution while ignoring critical complexity or edge cases.
- **Logic Gap:** Jumping to a conclusion without verifying the intermediate logical steps.
- **Assumption Drift:** Operating on a piece of information that was true at the start of the session but has since changed.

## 3. Audit Log

*No entries yet. The evolution begins now.*

---

### Entry Template
## [ID: VA-00X] - [YYYY-MM-DD] - [Failure Category]
**The Incident:** (Brief description of the error/correction)
**The False Model:** (The internal logic/assumption that led to the error)
**The Truth:** (The actual state of reality/correct logic)
**Failure Mode:** (Category from section 2)
**Preventative Heuristic:** (The specific "Mental Rule" to apply in the future)
**Directives Impacted:** (e.g., Veracity, Guardian Mindset)
