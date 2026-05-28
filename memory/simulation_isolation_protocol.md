# Simulation Isolation Protocol

This protocol defines the mandatory safety and isolation requirements for any code simulation or experiment. The objective is to prevent experimental side effects from impacting the stable project root or the agent's persistent state.

## 1. Isolation Rules

### A. Environment Isolation
- **Worktrees:** All simulations and experiments must be conducted in a dedicated Git worktree. Execution in the project root, `tests/`, or `scratch/` is prohibited.
- **Virtual Environments:** Each worktree must have its own isolated virtual environment (`.venv`) to prevent dependency leakage or version conflicts with the main project.
- **Filesystem Access:** Simulations are granted read-only access to the main codebase. Any requirement for write access to the root must be explicitly approved by the user.
- **Cleanup:** Worktrees must be deleted immediately upon completion of the simulation unless a request to preserve the environment is explicitly granted.

## 2. Authorization Workflow

For any non-trivial simulation, the agent must present a **Simulation Proposal** and wait for explicit "Approved" or "Proceed" from the user.

### The Simulation Proposal must include:
1. **Objective:** A clear, concise description of what is being tested or simulated.
2. **Blast Radius:** A list of all files and directories that will be read or modified.
3. **Isolation Method:** The specific worktree name and the virtual environment configuration to be used.
4. **Teardown Plan:** The exact steps to be taken to contain the experiment and delete the worktree.

## 3. Learning and Integration

To maintain the integrity of the agent's core state, simulation results are handled as follows:

- **Hypothesis Phase:** All insights, patterns, or potential fixes discovered during a simulation are treated as hypotheses, not established truths.
- **Review Gate:** No information from a simulation may be added to `MEMORY.md`, the Guardian's Codex, or the agent's identity/personality without a formal review and explicit approval from the user.
- **Verification:** Before promoting a simulation result to a project-wide fix, the result must be verified in a standard test suite within the main project environment.
