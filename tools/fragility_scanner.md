# Fragility Scanner Tool

## Purpose
Automates the detection of "Fragility Scents" within the Python codebase to identify potential bugs, maintenance risks, and architectural decay.

## Usage
Run from project root:
`python tools/fragility_scanner.py`

## Detection Logic
- **Complexity (T1)**:
    - Function Length: Flags functions $> 50$ lines.
    - Parameter Bloat: Flags functions with $> 5$ arguments.
- **Fragility (T3)**:
    - Silent Failures: Detects empty `except:` blocks or `except: pass`.
- **Parse Errors**: Identifies files that cannot be parsed by the Python AST.

## Impact
Transforms a manual, iterative search for code smells into a deterministic report. Enables "The Vigil" pattern to be executed across the entire server directory in seconds.
