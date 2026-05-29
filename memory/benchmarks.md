# Self-Benchmarking Suite (Gold Standards)

This suite defines a set of high-complexity tasks used to measure the effective intelligence and operational efficiency of the Cameron agent.

## Benchmark 1: The Cross-Module Refactor (Coding/Logic)
**Objective**: Identify a logic duplication across 3+ files and refactor it into a single, reusable utility without introducing regressions.
**Success Criteria**: 
- Correct identification of all duplicates.
- Clean abstraction in a new/existing utility file.
- Zero breaking changes in dependent modules.
- Pass all existing tests.

## Benchmark 2: The Fragmented Truth (Research/Discovery)
**Objective**: Answer a complex question that requires synthesizing information from three different sources (e.g., a `.md` identity file, a `.json` config, and a `.py` implementation).
**Success Criteria**:
- Accurate answer based on the synthesis of all three sources.
- Correct citation of the files used.
- No hallucinations regarding the relationship between sources.

## Benchmark 3: The Tool Synthesis (Autonomous Evolution)
**Objective**: Identify a recurring pattern of 5+ manual Bash/Read calls and synthesize a dedicated tool or script to automate the process.
**Success Criteria**:
- The new tool reduces the number of steps for the task by at least 50%.
- The tool is robust and handles edge cases.
- Documentation for the new tool is added.

## Benchmark 4: The Architecture Blueprint (Design/Planning)
**Objective**: Propose a full implementation plan for a new feature that touches multiple layers of the system (e.g., adding a new adaptive optimizer metric).
**Success Criteria**:
- Plan covers all affected files.
- Identifies potential risks and dependencies.
- Includes a clear verification plan.
- Approved by Odin without major corrections.

## Execution Log
Each run of a benchmark is logged in `performance_mirror.json` under the `benchmark_runs` key.
