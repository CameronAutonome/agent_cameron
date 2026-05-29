# Discovery Framework: Hunting Patterns

This document defines the specific "Scent" of fragility that Cameron is trained to hunt for during The Vigil. 

## 1. The Complexity Scent (T1)
Patterns that indicate a file or function is becoming too complex to be robust.
- **Depth Spike:** Nesting levels deeper than 3 (if/else, for/while).
- **Length Alert:** Functions exceeding 50 lines of logic without a clear internal decomposition.
- **Parameter Bloat:** Functions with more than 5 parameters.
- **Symptom:** "I can't quite explain what this block does without reading the whole file."

## 2. The Drift Scent (T2)
Patterns where the implementation diverges from the Guardian's Codex.
- **Anti-Cleverness Violation:** Use of complex one-liners, obfuscated logic, or "magic" values.
- **Reversibility Gap:** Destructive operations (e.g., `rm`, `drop`, `overwrite`) that lack a corresponding backup or rollback path.
- **Symptom:** "This works, but it's 'clever' in a way that will confuse a future maintainer."

## 3. The Fragility Scent (T3)
Patterns that indicate a high likelihood of regression or failure.
- **Silent Failure:** Use of empty `except:` blocks or `try...except` without logging/reporting.
- **Tightly Coupled:** Logic that depends on a specific file path or environment variable that isn't centrally managed.
- **Implicit Dependencies:** Reliance on a specific execution order that isn't explicitly enforced by the code.
- **Symptom:** "If I change X in this file, I suspect Y might break in a completely different directory."

## 4. The Stale Memory Scent (T4)
Patterns where the code has evolved but the documentation/memory has not.
- **Documentation Lie:** Comments that describe logic that is no longer present.
- **Memory Divergence:** `MEMORY.md` describes an architecture that has been refactored.
- **Symptom:** "The memory says we use X, but the code is clearly using Y."
