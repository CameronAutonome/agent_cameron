# Zero-Fragility Audit - Strategic Plan

This document defines the execution framework for the Zero-Fragility Audit. The goal is to transition the codebase from "functional" to "hardened."

## 1. Audit Domains
The audit is divided into four primary domains of fragility:

### Domain A: Technical Debt & Anti-Patterns
- **Target:** "Clever" code, magic numbers, deep nesting, and redundant logic.
- **Scent:** Patterns defined in `discovery_patterns.md`.
- **Tooling:** `Grep` for common fragility patterns, `Read` for structural analysis.

### Domain B: Security & Robustness
- **Target:** Potential command injections, unvalidated user input, and insecure file handling.
- **Scent:** Use of `eval()`, `os.system()`, `subprocess.shell=True`, or unrestricted `Path` operations.
- **Tooling:** Focused search for high-risk Python functions.

### Domain C: Error Handling & Reliability
- **Target:** Silent failures and "optimistic" code.
- **Scent:** Empty `except:` blocks, missing `try...except` in critical paths, and lack of validation for external API responses.
- **Tooling:** Searching for `except: pass` or generic `Exception` catches.

### Domain D: Documentation & Sync Drift
- **Target:** Divergence between code and the "Shared Brain" (Obsidian/Memory).
- **Scent:** Outdated comments, missing documentation for new features, and contradictions between `MEMORY.md` and implementation.
- **Tooling:** Cross-referencing `Surgical Memory` with current logic.

## 2. The Audit Execution Loop
For every sighting, Cameron will follow the **SBOX Vault Protocol**:
1. **Sighting:** Identify a fragility.
2. **Proposal:** Draft a KISS refactor.
3. **SBOX Simulation:** Verify the fix in a worktree.
4. **Council Seal:** Verify the refactor is safe and simple.
5. **Deployment:** Apply to the root.

## 3. Success Criteria
The audit is complete when:
- No high-risk security vulnerabilities are found in `server/`.
- All "Magic Numbers" in core engines are moved to configuration.
- Silent failures in critical paths are replaced with explicit error handling.
- The `knowledge_graph.md` is fully synced with the current state.
