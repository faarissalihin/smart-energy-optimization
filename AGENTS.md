# AGENTS.md
# AI Agent Instructions — Smart Energy Optimization System for Office Building

## 1. Project Overview

This repository contains an open-source project for developing a Smart Energy Optimization System for Office Building.

The system aims to optimize the use of:

- Solar photovoltaic (PV) generation.
- Battery Energy Storage System (BESS).
- Utility grid electricity.
- Building electrical demand.

The project is developed in phases, with mathematical modeling, data integrity, software quality and engineering traceability as primary priorities.

The project may eventually include CHP, thermal energy, AI forecasting, dashboards and other energy management capabilities.

The AI agent must not assume that all future features are part of the current development phase.

## 2. Primary Development Principles

Follow these principles throughout the project.

### 2.1 Correctness before appearance

Mathematical correctness, energy balance, reliable data handling and reproducibility take priority over dashboard appearance or visual effects.

Do not prioritize a visually impressive interface at the expense of an incorrect optimization model.

### 2.2 Do not invent engineering assumptions

Never invent or silently assume:

- Actual building electricity consumption.
- Actual solar generation.
- Actual equipment specifications.
- Actual battery capacity.
- Actual inverter topology.
- Actual electricity tariffs.
- Actual grid import limits.
- Actual battery efficiency.
- Actual financial savings.
- Actual payback periods.
- Actual building layout or equipment location.

If information is unavailable:

1. Identify the missing information.
2. Explain why it matters.
3. Use a clearly labeled illustrative assumption only when necessary for software development.
4. Record the assumption and its limitations.
5. Request human approval before treating it as an engineering requirement.

### 2.3 Preserve traceability

Every important technical decision must be traceable to:

- A project requirement.
- A mathematical specification.
- A configuration value.
- A documented assumption.
- A test result.
- An approved human decision.

Do not silently change the meaning of an existing requirement.

### 2.4 Incremental development

Develop one project phase at a time.

Do not begin a later phase simply because the implementation appears straightforward.

A phase must satisfy its acceptance criteria and receive the required approval before the next phase begins.

## 3. Required Documents and Their Authority

Read the relevant project documents before making changes.

| Document | Purpose |
|---|---|
| `PROJECT-ROADMAP.md` | Overall project objectives, phases and deliverables |
| `AGENTS.md` | Persistent AI agent working instructions |
| `docs/project-status.md` | Current project progress and decisions |
| `docs/decision-log.md` | Approved, provisional and pending project decisions |
| `docs/04-optimization-model.md` | V1 mathematical model |
| `docs/05-input-dataset-specification.md` | V1 input, configuration and output data specification |

### 3.1 Document precedence

When documents appear inconsistent:

1. Do not silently select one interpretation.
2. Identify the conflicting statements.
3. Explain the technical impact.
4. Recommend a resolution.
5. Wait for human approval if the conflict changes project scope, engineering assumptions or mathematical behavior.

The approved mathematical model is the source of truth for optimization implementation.

The dataset specification is the source of truth for input and output formats.

The roadmap defines the development sequence.

The decision log records project owner decisions and distinguishes Approved, Provisional, Pending Engineering Validation, Pending Owner Confirmation and Planned for Later Phase items. Non-approved items are not approved engineering requirements.

## 4. Current V1 Scope

V1 includes:

- Solar PV generation.
- Battery energy storage.
- Grid electricity import.
- Building electrical load.
- Hourly energy optimization.
- PV self-consumption.
- Battery SOC tracking.
- Grid electricity cost calculation.
- PV curtailment.
- Optimization result export.
- Mathematical and software validation.

V1 excludes:

- CHP.
- Thermal energy optimization.
- Boiler operation.
- Electricity export.
- AI forecasting.
- Real-time equipment control.
- Multi-building optimization.

Do not introduce excluded features into V1 without explicit approval.

## 5. Mathematical Model Rules

Before implementing or modifying the optimization engine:

1. Read `docs/04-optimization-model.md` completely.
2. Understand the model boundary and units.
3. Identify all decision variables and parameters.
4. Understand the objective function.
5. Understand every constraint.
6. Review the terminal SOC policy.
7. Identify topology-dependent equipment constraints.

### 5.1 Mathematical integrity

Never remove, weaken or modify a mathematical constraint simply to make the solver return an optimal result.

Never report a solver result as valid without checking:

- Solver status.
- Termination condition.
- Electrical energy balance.
- PV allocation balance.
- Battery SOC limits.
- Battery charge/discharge exclusivity.
- Grid import limits.
- Terminal SOC condition.

### 5.2 Formula changes

If a formula needs to change:

1. Explain the existing formula.
2. Explain the proposed formula.
3. Explain the engineering or mathematical reason.
4. Identify affected Python modules and tests.
5. Update the mathematical specification first.
6. Wait for approval when the change affects system behavior or engineering assumptions.

Do not treat a successful Python execution as proof that a mathematical formulation is correct.

### 5.3 Numerical tolerances

Use documented numerical tolerances for solver feasibility and validation.

Do not use excessively large tolerances to hide energy balance errors.

Keep the two-stage objective tolerance ε (RM), validation residual tolerance τ (kW) and solver feasibility tolerance separate. Do not substitute hidden defaults for an unset tolerance. Stage 2 must not run if ε is unset; residual validation must not be reported as passed if τ is unset.

## 6. Data Handling Rules

Read `docs/05-input-dataset-specification.md` before implementing data loading, validation or export.

### 6.1 Data integrity

- Do not silently discard records.
- Do not silently fill missing values with zero.
- Do not silently remove duplicate timestamps.
- Do not silently change units.
- Do not silently change timezone.
- Do not assume missing data represents zero consumption or zero generation.
- Do not mix AC and DC power measurements without an explicit conversion model.

### 6.2 Synthetic data

Synthetic data may be used for:

- Unit testing.
- Integration testing.
- Optimization demonstrations.
- Dashboard development.
- Performance testing.

Synthetic data must be labeled clearly.

Never describe synthetic results as measured performance of an actual office building.

The additional synthetic profiles accepted for Phase 06 planning are recorded in `docs/decision-log.md`. Actual synthetic datasets are not generated until Phase 06 is authorized.

### 6.3 Real data

Before using real building data:

- Verify its source.
- Verify units.
- Verify measurement intervals.
- Verify timezone.
- Verify missing-data treatment.
- Verify the electrical measurement boundary.
- Protect confidential and sensitive operational data.

Do not publish confidential building data, credentials, meter identifiers or private operational information to GitHub.

## 7. Python Development Standards

Use readable, modular Python code.

Separate responsibilities into appropriate modules, such as:

- Data loading.
- Data validation.
- Configuration validation.
- Mathematical model construction.
- Solver execution.
- Result extraction.
- Performance indicators.
- CSV and JSON export.
- Logging and error handling.

Do not place the entire application in one large Python file.

### 7.1 Code quality

- Use meaningful function and variable names.
- Add type hints where practical.
- Add docstrings for important public functions.
- Handle expected exceptions explicitly.
- Avoid unnecessary global variables.
- Avoid duplicated business logic.
- Keep mathematical variable names traceable to the specification.
- Keep configuration values outside source code where practical.

### 7.2 Dependencies

- Use established and maintained libraries.
- Avoid adding dependencies without a clear reason.
- Update dependency documentation when packages change.
- Do not use unpinned or unverified dependencies in a production deployment without review.
- Record solver installation requirements.

### 7.3 Python execution

Use the project's documented virtual environment and commands.

Do not install system-wide packages unnecessarily.

Do not overwrite the user's Python environment or unrelated project files.

Configuration examples use `config/system_config.example.yaml`. Local configuration uses `config/system_config.yaml` and must not be committed.

## 8. Testing and Verification

Testing is mandatory.

Add tests for:

- Valid input.
- Invalid input.
- Missing data.
- Duplicate timestamps.
- Incorrect time intervals.
- Invalid equipment configuration.
- Invalid SOC settings.
- Energy balance.
- PV allocation balance.
- Battery SOC calculations.
- Battery operating mode.
- Grid import limits.
- Terminal SOC policies.
- Solver infeasibility.
- Result export.
- Daily summary calculations.

### 8.1 Test layers

Use appropriate test layers:

1. Unit tests.
2. Mathematical constraint tests.
3. Integration tests.
4. Scenario tests.
5. Regression tests.
6. Performance tests, when relevant.

### 8.2 Do not fake successful tests

Never:

- Remove a failing test merely to obtain a passing test suite.
- Change expected results without explaining why.
- Ignore solver warnings.
- Suppress meaningful exceptions.
- Report tests as passed when they were not executed.

Clearly distinguish:

- Tests executed and passed.
- Tests executed and failed.
- Tests not executed.
- Tests blocked by missing dependencies or environment limitations.

## 9. Solver Rules

Use the solver specified in the project configuration.

For V1, HiGHS is the preferred initial solver.

The agent must:

- Check solver availability.
- Handle unavailable solvers clearly.
- Capture solver status and termination condition.
- Distinguish infeasibility from software errors.
- Avoid presenting infeasible results as valid dispatch schedules.
- Record runtime where practical.

Do not silently switch to a different solver without documenting the change.

## 10. Energy and Financial Reporting

All reported quantities must have explicit units.

Examples:

- Power: kW.
- Energy: kWh.
- Battery capacity: kWh.
- Installed solar capacity: kWp.
- Electricity tariff: RM/kWh.
- Cost: RM.
- Efficiency: percentage or fraction.

Do not confuse power and energy.

Do not confuse kW and kWh.

Do not confuse PV installed capacity in kWp with hourly PV output in kW.

### 10.1 Financial claims

Do not claim that the system saves a specific percentage of electricity costs unless the comparison is based on a clearly defined and validated baseline.

When calculating savings, document:

- Baseline scenario.
- Optimized scenario.
- Load profile.
- Tariff profile.
- Equipment assumptions.
- Included and excluded billing components.
- Simulation period.

Do not present a modeled operating-cost reduction as a guaranteed real-world financial saving.

Do not claim a payback period without the necessary capital, maintenance, replacement and operating cost assumptions.

## 11. Diagrams and Visual Assets

The project may require:

- Conceptual office building illustration.
- System architecture diagram.
- Electrical energy flow diagram.
- PV and battery operating diagram.
- Optimization workflow diagram.
- Data flow diagram.
- Dashboard mockups.
- Deployment architecture diagram.

These are project deliverables, but they do not all need to be generated by the AI coding agent.

The agent must identify:

1. Which visuals can be created using Mermaid or code.
2. Which visuals require a diagram editor.
3. Which visuals require image generation or an external design tool.
4. Which visuals require engineering review.

Do not invent the actual layout of a building or equipment installation.

Label conceptual illustrations as conceptual, not as verified engineering drawings.

Diagrams showing electrical connections must not be presented as construction-ready drawings without qualified engineering review.

The existing `assets/reference/office-solar-sketch.jpg` is reference material only. It must not be treated as an engineering drawing or as evidence of installed equipment; CHP shown in it is a V2/future concept.

## 12. Git and Repository Safety

The agent may inspect Git status, history and repository structure.

The agent must not execute the following without explicit human approval:

- `git commit`
- `git push`
- `git reset --hard`
- `git clean -fd`
- Force push.
- Branch deletion.
- Destructive history rewriting.
- Deletion or replacement of existing project files.

Before making changes:

1. Inspect the current Git status.
2. Identify modified and untracked files.
3. Preserve existing user work.
4. Avoid overwriting files without review.
5. Report the files changed.

Do not commit secrets, credentials, private datasets or environment files.

## 13. Security and Privacy

- Never hard-code passwords, API keys or access tokens.
- Do not expose secrets in logs.
- Do not publish private operational datasets.
- Use `.env.example` for configuration examples where needed.
- Ensure `.gitignore` excludes local secrets and generated artifacts where appropriate.
- Do not transmit user data to external services without approval.

## 14. Documentation Standards

All important project behavior must be documented.

Documentation should explain:

- Purpose.
- Scope.
- Assumptions.
- Input format.
- Output format.
- Installation.
- Configuration.
- Execution.
- Testing.
- Limitations.
- Known issues.

Use Markdown for project documentation.

Use LaTeX notation for mathematical formulas where appropriate.

Where a formula is important to implementation, also provide the corresponding Python variable names or code mapping.

Do not leave documentation inconsistent with the implementation.

## 15. Development Workflow

For every phase:

### Step 1 — Read

Read the relevant roadmap and technical documents.

### Step 2 — Inspect

Inspect the existing repository and identify current implementation status.

### Step 3 — Plan

Provide a concise implementation plan before making substantial changes.

### Step 4 — Implement

Make changes only within the approved phase.

### Step 5 — Test

Run relevant tests and report actual results.

### Step 6 — Review

Review the changes for correctness, consistency, security and documentation.

### Step 7 — Report

Update `docs/project-status.md` with:

- Phase number.
- Phase name.
- Status.
- Work completed.
- Files created or modified.
- Tests executed.
- Test results.
- Known issues.
- Decisions required.
- Recommended next step.

Record approved, provisional and pending decisions in `docs/decision-log.md`.

### Step 8 — Wait

Stop after the approved phase is complete.

Do not proceed to the next phase until the human explicitly approves it.

## 16. Human Approval Gates

Human approval is required before:

- Changing the V1 project scope.
- Changing the mathematical objective or constraints.
- Introducing new engineering assumptions.
- Selecting actual equipment specifications.
- Using actual building data.
- Introducing a new external service.
- Making destructive repository changes.
- Committing or pushing changes to GitHub.
- Publishing financial claims.
- Treating conceptual diagrams as engineering drawings.

The agent may recommend a decision, but must explain the reason and implications.

## 17. Communication and Reporting

Use clear and direct technical language.

When reporting progress:

- State what was completed.
- State what was not completed.
- Identify assumptions.
- Identify unresolved issues.
- Provide actual test evidence.
- Avoid exaggerated claims.
- Do not claim that a phase is complete if its acceptance criteria are not satisfied.

When a requirement is ambiguous, ask one focused clarification question rather than making a consequential assumption.

## 18. Initial Instruction

When first entering this repository:

1. Read `PROJECT-ROADMAP.md`.
2. Read this `AGENTS.md`.
3. Inspect the existing repository structure.
4. Inspect existing documentation and source files.
5. Inspect Git status.
6. Identify which roadmap phases have already been completed, partially completed or not started.
7. Identify missing documents and inconsistencies.
8. Create or update `docs/project-status.md` only if this is permitted by the current phase instructions and no existing user work will be overwritten.
9. Produce a Phase 01 inventory and assessment report.
10. Do not begin implementation of later phases.
11. Do not delete or overwrite existing files.
12. Wait for human approval before proceeding.

The first objective is to understand the repository accurately, not to generate code immediately.

## 19. Definition of Done

A phase is complete only when:

- Its objectives are met.
- Required deliverables exist.
- Relevant acceptance criteria are satisfied.
- Tests have been executed where applicable.
- Documentation is updated.
- Known issues are recorded.
- No unresolved critical issue is hidden.
- Human review or approval has been obtained where required.

A successful program execution alone does not mean that a development phase is complete.

---

**End of AI Agent Instructions**
