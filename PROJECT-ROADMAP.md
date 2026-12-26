# SMART ENERGY OPTIMIZATION SYSTEM FOR OFFICE BUILDING
## Master Project Roadmap & AI Agent Development Guide

**Document:** PROJECT-ROADMAP.md  
**Project Version:** 1.0  
**Development Approach:** Human-Guided AI-Assisted Development  
**Primary Language:** Python  
**Optimization Framework:** Pyomo  
**Optimization Solver:** HiGHS  
**Initial Optimization Model:** Mixed-Integer Linear Programming (MILP)  
**Project Status:** Simulation-Based Engineering Proof of Concept (V1; D-28, 2026-12-26); **Track 1 PoC ACCEPTED (D-44, 2026-12-26, simulation-based PoC scope only)**; production Phase 11 Pending Review / NOT_ACCEPTED; Track 2 DEFERRED; Phase 12 NOT_STARTED and UNAUTHORIZED
**Repository Type:** Open-Source Project (Proposed)

> **Positioning (D-28 to D-33 and D-44, 2026-12-26):** V1 is a **simulation-based engineering proof of concept** supporting evidence categories A (conceptual/mathematical model correctness), B (software implementation and solver verification) and C (simulation-based performance evaluation) within documented assumptions using synthetic or documented illustrative/open data. Real-building calibration (D) and physical/engineering validation (E) are **deferred** future work. Under D-44, **Track 1 PoC is ACCEPTED** for simulation-based PoC scope only (all T1-01–T1-17 SATISFIED; owner self-review, not independent review, limitation accepted under D-37). This acceptance does not accept production Phase 11, calibrate OD-3 numeric tolerances or approve any OD-3 value, accept Track 2, or authorize Phase 12 or any later phase. Production Phase 11 remains NOT_ACCEPTED; OD-3 NOT_CALIBRATED; all four OD-3 keys `null`/NOT_APPROVED; Track 2 deferred; Phase 12 NOT_STARTED/unauthorized. See `docs/decision-log.md`, `docs/phase-11-track-1-owner-acceptance-record.md` and `docs/project-scope-owner-decision-record.md`.

---

# 1. PROJECT OVERVIEW

## 1.1 Project Background

Smart Energy Optimization System for Office Building is a proposed software project designed to study, simulate and optimize electrical energy consumption in an office building.

The system aims to investigate how multiple energy resources can be coordinated to reduce electricity costs and improve energy utilization.

The initial system focuses on three main energy components:

1. Solar Photovoltaic (PV) System.
2. Battery Energy Storage System (BESS).
3. Electricity Grid.

The optimization model will determine how available solar energy, battery charging and discharging, and electricity grid imports should be coordinated to satisfy the building's electrical demand at minimum operating cost.

The project initially uses clearly labeled synthetic datasets for software testing and simulation-based evaluation under the approved simulation-based engineering proof-of-concept positioning (D-28). Actual building operational/meter/engineering/tariff evidence is not used; future real-building calibration and physical/engineering validation remain deferred and require authorized evidence and owner approval (D-27, D-31).

## 1.2 Project Vision

Develop a modular, transparent and reproducible energy optimization platform that demonstrates how mathematical optimization, energy data analysis and software engineering can support better energy management decisions in office buildings.

The project should demonstrate more than a simple dashboard or a collection of charts.

It should contain:

- A clearly defined energy system architecture.
- A documented mathematical optimization model.
- A functioning optimization engine.
- Reproducible sample datasets.
- Automated validation and testing.
- Simulation and scenario analysis.
- Meaningful visualizations.
- Technical documentation.
- A clear explanation of assumptions and limitations.

## 1.3 Main Objectives

The project aims to:

1. Simulate hourly electricity demand in an office building.
2. Simulate hourly solar PV electricity availability.
3. Model battery charging and discharging.
4. Optimize the use of solar electricity.
5. Minimize electricity procurement costs from the grid.
6. Enforce battery operational constraints.
7. Prevent simultaneous battery charging and discharging.
8. Analyze battery State of Charge (SOC).
9. Compare baseline and optimized energy scenarios.
10. Evaluate the impact of different solar and battery capacities.
11. Produce understandable energy management reports.
12. Establish a foundation for future AI forecasting and advanced optimization.

---

# 2. PROJECT DEVELOPMENT PRINCIPLES

The AI agent must follow these principles throughout the project.

## 2.1 Accuracy Over Appearance

A visually attractive application must not be considered successful if its mathematical model, energy balance or optimization results are incorrect.

Engineering logic and mathematical correctness take priority over UI design.

## 2.2 No Invented Engineering Specifications

The AI agent must not invent:

- Actual building electrical consumption.
- Actual solar panel installation capacity.
- Actual battery specifications.
- Actual inverter specifications.
- Actual electricity tariffs.
- Actual equipment locations.
- Actual building dimensions.
- Actual operational characteristics.

When information is unavailable, use clearly labelled synthetic data or explicitly documented assumptions.

## 2.3 Preserve the Source of Truth

The following documents must be treated as primary project references:

1. `docs/04-optimization-model.md`
2. `docs/05-input-dataset-specification.md`
3. This `PROJECT-ROADMAP.md`
4. Approved architecture and engineering documents.

If inconsistencies are discovered, report them before making changes.

Do not silently modify the mathematical model to make code execution easier.

## 2.4 Modular Development

The project must be developed using modular components.

Avoid placing the entire system inside one Python file.

Separate:

- Input processing.
- Data validation.
- Mathematical model.
- Optimization execution.
- Results processing.
- Visualization.
- Reporting.
- Testing.

## 2.5 Reproducibility

Every simulation must be reproducible using documented input data and configuration.

Record:

- Dataset used.
- Configuration used.
- Model version.
- Solver name and version.
- Optimization status.
- Relevant assumptions.
- Simulation results.

## 2.6 Human Approval

The project owner retains authority over:

- Engineering assumptions.
- Mathematical model changes.
- System architecture changes.
- New energy components.
- Changes to the V1 scope.
- Actual building data usage.
- GitHub releases.

The AI agent may propose improvements but must not silently implement material changes.

---

# 3. INITIAL SYSTEM CONFIGURATION

The following configuration defines the initial V1 scope.

## 3.1 V1 Energy Components

| Component | V1 Status | Description |
|---|---|---|
| Solar PV | Included | Solar electricity generation |
| Battery Storage | Included | Energy storage and discharge |
| Electricity Grid | Included | Backup and supplementary electricity |
| CHP | Excluded | Planned for V2 |
| Boiler | Excluded | Planned for V2 |
| Thermal Load | Excluded | Planned for V2 |
| AI Forecasting | Excluded | Future development |
| Grid Export | Disabled | No electricity export |
| Solar Self-Consumption | Included | Solar energy prioritized for local use |

## 3.2 Initial Simulation Configuration

| Parameter | Initial Value | Notes |
|---|---:|---|
| Optimization horizon | 24 hours | One-day simulation |
| Time interval | 1 hour | 24 intervals |
| Solar PV capacity | 100 kWp | Illustrative configuration |
| Battery capacity | 150 kWh | Configurable |
| Initial battery SOC | 75 kWh | Illustrative |
| Minimum SOC | 15 kWh | Illustrative |
| Maximum SOC | 135 kWh | Illustrative |
| Maximum charging power | 50 kW | Illustrative |
| Maximum discharging power | 50 kW | Illustrative |
| Charging efficiency | 95% | Illustrative |
| Discharging efficiency | 95% | Illustrative |
| Grid import limit | 1,000 kW | Illustrative |
| Grid export | Disabled | V1 constraint |
| Terminal SOC policy | Cyclic | Subject to model validation |

All values above are development parameters, not verified specifications of Wisma TNB or another actual building.

The configuration must remain adjustable without requiring changes to the source code.

## 3.3 Important Engineering Distinctions

The AI agent must preserve the distinction between:

- kW: electrical power.
- kWh: electrical energy.
- kWp: nominal PV module capacity.
- RM/kWh: electricity energy tariff.
- SOC: stored battery energy or percentage, depending on the explicitly defined model convention.

Do not mix these units.

The model must also define the measurement boundary for PV availability, battery charging and discharging, and inverter power limits.

---

# 4. PROJECT PHASES

The project will be developed through the following 20 phases.

Each phase must have documented deliverables and acceptance criteria.

Do not skip a phase simply because the AI agent can generate code quickly.

---

## PHASE 01 — Project Discovery and Repository Assessment

### Objective

Understand the project before modifying or creating files.

### Tasks

1. Inspect the complete project directory.
2. Read all existing Markdown documentation.
3. Identify existing Python source files.
4. Identify sample datasets and configuration files.
5. Identify existing diagrams and images.
6. Inspect `requirements.txt`.
7. Identify incomplete or inconsistent implementation.
8. Produce an inventory of existing project artifacts.
9. Identify missing project components.
10. Report any conflicts between existing files and this roadmap.

### Expected Deliverables

- `docs/project-inventory.md`
- `docs/project-status.md`
- Updated development checklist.

### Acceptance Criteria

- Existing files are identified.
- Existing work is preserved.
- Missing components are documented.
- No source code is modified without authorization during initial assessment.

---

## PHASE 02 — Requirements and Scope Definition

### Objective

Establish a clear and controlled project scope.

### Tasks

1. Document the V1 objectives.
2. Document functional requirements.
3. Document non-functional requirements.
4. Identify system users and stakeholders.
5. Define expected system outputs.
6. Define V1 exclusions.
7. Document V2 and future capabilities.
8. Identify assumptions requiring human approval.

### Expected Deliverables

- `docs/requirements.md`
- `docs/functional-requirements.md`
- `docs/non-functional-requirements.md`
- `docs/scope-and-exclusions.md`

### Acceptance Criteria

Every requirement must have:

- A unique identifier.
- A description.
- A priority.
- A verification method.
- A status.

---

## PHASE 03 — Energy System Architecture

### Objective

Define the physical and logical energy architecture.

### Tasks

1. Describe the relationship between the building load and solar PV system.
2. Define the battery energy storage arrangement.
3. Define the grid connection.
4. Define the electrical energy flow.
5. Identify the proposed AC or DC system boundary.
6. Identify the inverter arrangement.
7. Define where power and energy measurements are taken.
8. Identify components requiring further engineering information.

### Expected Deliverables

- `docs/architecture/system-architecture.md`
- `diagrams/system-architecture.mmd`
- `diagrams/energy-flow.mmd`

### Acceptance Criteria

The architecture must be consistent with the V1 mathematical model.

Do not assume that all equipment shares a single inverter unless the selected topology explicitly supports that arrangement.

---

## PHASE 04 — Conceptual Building Illustration

### Objective

Create a visual representation of the proposed office building energy system.

### Tasks

1. Develop a conceptual office building illustration.
2. Show solar PV panels on the roof.
3. Show a conceptual battery storage area.
4. Show the grid connection.
5. Show the energy management system conceptually.
6. Indicate the energy flow between components.
7. Create an illustration suitable for GitHub documentation and project presentation.

### Visual Requirements

The illustration should be professional and technical rather than cartoon-like.

Suggested visual elements:

- Modern office building.
- Rooftop solar panels.
- Battery storage cabinets.
- Electrical distribution equipment.
- Grid connection.
- Directional energy flow arrows.

### Expected Deliverables

- `assets/images/office-building-concept.png`
- `assets/images/office-building-concept.svg`
- Editable original design file where available.
- `docs/illustration-notes.md`

### Important Restrictions

The illustration is conceptual.

If Wisma TNB is used as a visual reference, clearly label the illustration as:

"Conceptual illustration — not an actual installed energy system."

Do not claim that the building currently has the proposed equipment.

The existing `assets/reference/office-solar-sketch.jpg` is reference material only. Do not treat it as an engineering drawing or as evidence of installed equipment. CHP shown in the reference sketch is a V2/future concept, not V1 scope.

### Human Involvement

The project owner must review the building appearance, equipment arrangement and labels.

The AI agent may prepare prompts, draft illustrations, SVG assets or image-generation instructions. It must not present an invented equipment layout as an approved engineering drawing.

---

## PHASE 05 — Mathematical Model Review and Validation

### Objective

Verify the mathematical formulation before implementation.

### Tasks

1. Review the objective function.
2. Review the electrical power balance.
3. Review solar PV allocation constraints.
4. Review battery SOC equations.
5. Review charging and discharging efficiency.
6. Review battery operating limits.
7. Review binary charging/discharging constraints.
8. Review grid import limits.
9. Review terminal SOC conditions.
10. Review inverter constraints.
11. Review solar self-consumption policy.
12. Compare Solar Allocation Charging and Solar Surplus Charging interpretations for battery charging on the common AC bus.
13. Review provisional decisions recorded in `docs/decision-log.md` (terminal SOC schema, tolerances, disabled battery behavior and degradation cost basis).
14. Identify potential infeasible conditions.
15. Identify missing constraints.
16. Prepare a mathematical model validation report.

### Important Model Considerations

The review must explicitly address:

- Whether the PV and battery power variables use consistent measurement boundaries.
- Whether inverter constraints reflect the proposed electrical topology.
- Whether solar priority is explicitly represented or only encouraged through the objective function.
- Whether Solar Allocation Charging and Solar Surplus Charging produce different dispatch or cost outcomes under time-varying tariffs.
- Whether battery degradation cost is calibrated or temporarily set to zero, and confirm the AC throughput basis.
- Whether cyclic terminal SOC is appropriate for the selected simulation.
- Whether the provisional disabled-battery rules, tolerance semantics and no-hidden-default rules in `docs/decision-log.md` are consistent (Stage 2 requires ε; validation requires τ).
- Whether grid import capacity is sufficient for the modeled building load.
- Whether demand charges are excluded from the current objective.

### Expected Deliverables

- `docs/mathematical-model-review.md`
- Updated `docs/04-optimization-model.md`, only after approval.
- Mathematical equation reference.
- List of approved assumptions.

### Acceptance Criteria

All major equations and constraints must be traceable to the documented system architecture.

No model changes may be implemented without project owner approval.

---

## PHASE 06 — Dataset Specification and Synthetic Data Preparation

### Objective

Establish reliable input and sample datasets.

### Tasks

1. Review the existing dataset specification.
2. Define the CSV schema.
3. Define the YAML configuration schema.
4. Generate synthetic building load profiles.
5. Generate synthetic solar PV availability profiles.
6. Generate illustrative electricity tariff profiles.
7. Ensure timestamps are consecutive.
8. Ensure numerical values use consistent units.
9. Document synthetic data generation assumptions.
10. Prepare multiple test scenarios.
11. Place user-provided datasets under `data/input/` and synthetic datasets under `data/synthetic/`.
12. Prepare the six accepted synthetic profile scenarios planned in `docs/decision-log.md`.

### Expected Deliverables

- `docs/05-input-dataset-specification.md`
- `data/synthetic/daily_input.csv`
- `data/synthetic/scenario_low_load.csv`
- `data/synthetic/scenario_high_load.csv`
- `data/synthetic/scenario_low_solar.csv`
- `data/synthetic/scenario_solar_surplus.csv`
- `data/synthetic/scenario_solar_deficit.csv`
- `data/synthetic/scenario_battery_soc_limits.csv`
- `data/synthetic/scenario_battery_power_limits.csv`
- `data/synthetic/scenario_tou_tariff.csv`
- `data/synthetic/scenario_battery_disabled.csv`
- `config/system_config.example.yaml`
- `docs/sample-data-assumptions.md`

### Acceptance Criteria

- Every dataset has a documented purpose.
- Synthetic data are clearly labelled.
- Data can be loaded programmatically.
- All datasets satisfy their declared schemas.
- No synthetic dataset is presented as actual building data.

---

## PHASE 07 — Data Loader and Data Validator

### Objective

Develop a reliable input processing layer.

### Tasks

1. Implement CSV loading.
2. Implement YAML configuration loading.
3. Validate required columns.
4. Validate timestamp sequence.
5. Detect missing values.
6. Detect duplicate timestamps.
7. Detect invalid numerical values.
8. Validate power and energy units.
9. Validate battery configuration.
10. Validate solar configuration.
11. Validate grid configuration.
12. Provide meaningful validation messages.

### Expected Deliverables

- `src/optimization/data_loader.py`
- `src/optimization/data_validator.py`
- `tests/test_data_loader.py`
- `tests/test_data_validator.py`

### Acceptance Criteria

Invalid datasets must be rejected before optimization.

Missing values must not silently become zero.

All validation behavior must be covered by automated tests.

---

## PHASE 08 — Optimization Engine Development

### Objective

Implement the approved V1 mathematical model using Pyomo.

### Tasks

1. Define the time index.
2. Define model parameters.
3. Define decision variables.
4. Define the objective function.
5. Implement solar allocation constraints.
6. Implement electrical balance.
7. Implement battery SOC constraints.
8. Implement charging and discharging limits.
9. Implement battery operating mode constraints.
10. Implement grid import constraints.
11. Implement approved inverter constraints.
12. Implement terminal SOC conditions.
13. Ensure all variables have appropriate bounds.
14. Provide readable model construction functions.

### Expected Deliverables

- `src/optimization/optimization_model.py`
- `docs/optimization-engine.md`

### Acceptance Criteria

- The implementation matches the approved mathematical specification.
- No undocumented constraints are introduced.
- No undocumented decision variables are introduced.
- Model construction is separated from solver execution.
- The model can be tested independently.

---

## PHASE 09 — Solver Integration

### Objective

Integrate and validate the optimization solver.

### Tasks

1. Configure HiGHS.
2. Check solver availability.
3. Execute the optimization model.
4. Capture solver status.
5. Capture termination condition.
6. Handle infeasible models.
7. Handle unbounded models.
8. Handle solver errors.
9. Record execution time.
10. Provide useful error messages.

### Expected Deliverables

- `src/optimization/solver.py`
- `docs/solver-configuration.md`

### Acceptance Criteria

The system must distinguish between:

- Optimal solution.
- Feasible but non-optimal solution.
- Infeasible model.
- Unbounded model.
- Solver failure.

Do not treat every solver termination as a successful optimization.

---

## PHASE 10 — Results Processing and Export

**Status:** Completed — accepted by project owner on 2026-12-26 (D-26); final review `docs/phase-10-final-review.md` recommendation `READY_TO_ACCEPT`; owner decision D-25 retained the four dataset classifications (`synthetic`, `historical`, `forecast`, `scenario`) and confirmed `real` is rejected; 97 tests passed; Phase 11 not started.

### Objective

Produce structured and reusable optimization results.

### Tasks

1. Extract decision variable values.
2. Calculate energy consumption.
3. Calculate solar utilization.
4. Calculate battery charging and discharging.
5. Calculate SOC progression.
6. Calculate grid import.
7. Calculate grid electricity costs.
8. Calculate solar curtailment.
9. Calculate total daily cost.
10. Export results to CSV.
11. Export simulation summary to JSON.
12. Include model and scenario metadata.
13. Use the timestamped output naming convention `_YYYYMMDD_HHMMSS_<run_id>` to avoid same-day/same-second collisions; CSV and JSON from one simulation must share the same `run_id`.

### Expected Deliverables

- `src/optimization/result_processor.py`
- `src/optimization/result_exporter.py`
- `data/output/optimization_results_YYYYMMDD_HHMMSS_<run_id>.csv`
- `data/output/optimization_summary_YYYYMMDD_HHMMSS_<run_id>.json`

### Acceptance Criteria

Every exported value must be traceable to model variables or documented calculations.

The results must not contain fabricated values when the solver fails.

CSV and JSON files from the same simulation share the same `run_id`, and the summary records it.

A disabled battery is reported as disabled/not applicable with null SOC, not as SOC 0 or 0% SOC.

---

## PHASE 11 — Energy Balance and Model Verification

**Status:** Production Phase 11 Pending Review / **NOT_ACCEPTED**; **Track 1 PoC ACCEPTED under D-44 (2026-12-26) for simulation-based PoC scope only** (all T1-01–T1-17 SATISFIED; owner self-review, not independent review, limitation accepted under D-37). OD-3 calibration protocol OWNER_APPROVED under D-27 (methodology/evidence requirements only); OD-3 calibration NOT_CALIBRATED; numeric tolerance values NOT_APPROVED (four keys `null`). Under D-29, Phase 11 is split into two independent acceptance tracks: **Track 1 — PoC Software and Model Verification** (ACCEPTED under D-44 for simulation-based PoC scope only; see `docs/phase-11-track-1-owner-acceptance-record.md`) and **Track 2 — Real-Building Calibration and Physical/Engineering Validation** (DEFERRED until sufficient authorized real-building evidence). Track 1 acceptance does not imply Track 2 acceptance, OD-3 calibration/tolerance approval, physical validation, measured savings, production readiness or production `PASSED`; OD-3 production verification requirements are unchanged. Future real-building calibration/physical validation is deferred future work. Phase 12 NOT_STARTED and UNAUTHORIZED.

### Objective

Verify that the optimization results obey the physical and mathematical constraints.

### Tasks

1. Verify hourly electrical balance.
2. Verify solar allocation balance.
3. Verify battery SOC progression.
4. Verify battery SOC limits.
5. Verify charging power limits.
6. Verify discharging power limits.
7. Verify grid import limits.
8. Verify grid export is zero.
9. Verify battery operating mode.
10. Verify terminal SOC condition.
11. Verify total energy accounting.
12. Produce a validation report.

### Expected Deliverables

- `src/optimization/model_verification.py`
- `tests/test_optimization_constraints.py`
- `docs/model-verification-report.md`

### Acceptance Criteria

All relevant constraints must pass within an explicitly documented numerical tolerance (τ in kW). If τ is unset, residual validation must not be reported as passed and no hidden default may be substituted. Stage 2 must not run when ε is unset.

A solver returning an optimal status is not sufficient evidence that the system implementation is correct.

---

## PHASE 12 — Baseline and Scenario Comparison

**Status:** **NOT_STARTED.** D-33 approves continued simulation-based PoC planning only; Phase 12 is **not authorized to start** and requires separate explicit project-owner approval. Planning authorization is not implementation authorization, and no subsequent phase may start automatically. Phase 12+ simulation results would be simulated/modeled results only, not measured building savings or validation.

### Objective

Compare energy usage and costs under different operating scenarios.

### Required Scenarios

1. Grid-only operation.
2. Solar PV without battery.
3. Solar PV with battery optimization.
4. Low solar availability.
5. High solar availability.
6. Low building demand.
7. High building demand.
8. Different battery capacities.

### Tasks

1. Establish a baseline scenario.
2. Run the optimization scenarios.
3. Compare grid energy consumption.
4. Compare solar utilization.
5. Compare battery utilization.
6. Compare electricity costs.
7. Compare peak grid import.
8. Calculate relative differences.
9. Document scenario assumptions.

### Expected Deliverables

- `src/analysis/scenario_runner.py`
- `docs/scenario-analysis.md`
- `data/output/scenario-comparison_YYYYMMDD_HHMMSS_<run_id>.csv`

### Acceptance Criteria

Comparisons must use consistent datasets and clearly documented assumptions.

Cost reductions must not be presented as guaranteed real-world savings.

---

## PHASE 13 — Sensitivity Analysis

### Objective

Study how changes in system parameters affect optimization results.

### Variables to Study

- Solar PV capacity.
- Battery capacity.
- Maximum battery charging power.
- Maximum battery discharging power.
- Battery efficiency.
- Initial SOC.
- Electricity tariff.
- Building demand.

### Tasks

1. Define parameter ranges.
2. Generate test configurations.
3. Run multiple optimization cases.
4. Compare total operating costs.
5. Compare grid import.
6. Compare solar curtailment.
7. Compare battery utilization.
8. Identify parameter combinations that produce infeasible models.
9. Visualize the findings.

### Expected Deliverables

- `src/analysis/sensitivity_analysis.py`
- `docs/sensitivity-analysis.md`
- `data/output/sensitivity-results_YYYYMMDD_HHMMSS_<run_id>.csv`

### Acceptance Criteria

All sensitivity results must be generated from reproducible model runs.

Do not claim an optimal equipment size from a limited illustrative dataset.

---

## PHASE 14 — Dashboard and Visualization

### Objective

Create an understandable interface for exploring energy optimization results.

### Proposed Technology

Streamlit and Plotly are proposed for the initial dashboard.

The technology choice may be reviewed before implementation.

### Dashboard Sections

#### A. Overview

- Total building energy demand.
- Solar energy available.
- Solar energy utilized.
- Battery energy utilization.
- Total grid energy imported.
- Total estimated electricity cost.

#### B. Energy Flow

- Solar PV to building.
- Solar PV to battery.
- Battery to building.
- Grid to building.
- Solar curtailment.

#### C. Battery Monitoring

- SOC over time.
- Charging periods.
- Discharging periods.
- Battery power profile.

#### D. Grid Monitoring

- Hourly grid imports.
- Daily grid energy.
- Maximum grid import.
- Grid electricity cost.

#### E. Scenario Comparison

- Grid-only versus optimized operation.
- Solar-only versus solar-plus-battery.
- Different battery capacities.
- Different solar capacities.

### Expected Deliverables

- `src/dashboard/app.py`
- `src/dashboard/pages/`
- `docs/dashboard-guide.md`

### Acceptance Criteria

Dashboard figures must be generated from actual optimization output.

Do not hardcode illustrative values into production dashboard components.

A disabled battery must be displayed as disabled/not applicable, not as a battery with 0% SOC; null SOC values must not be interpreted as zero.

---

## PHASE 15 — Technical Diagrams and Documentation Visuals

### Objective

Develop a consistent collection of technical diagrams.

### Required Diagrams

1. Overall system architecture.
2. Physical energy system architecture.
3. Electrical energy flow.
4. Software architecture.
5. Data processing workflow.
6. Optimization workflow.
7. Battery charging and discharging logic.
8. Data flow between CSV, YAML, Pyomo and solver.
9. Dashboard information architecture.
10. Future V2 architecture including CHP.

### Proposed Tools

- Mermaid for source-controlled flowcharts.
- diagrams.net (draw.io) for detailed technical diagrams.
- Inkscape for SVG illustration and editing.
- Image generation tools for conceptual illustrations.

### Expected Deliverables

Store editable sources in:

- `diagrams/`
- `assets/images/`

Use SVG or high-resolution PNG for suitable documentation visuals.

### Acceptance Criteria

All diagrams must reflect the current approved architecture.

V2 components must be clearly distinguished from V1 components.

---

## PHASE 16 — Automated Testing and Quality Assurance

### Objective

Establish a reliable testing framework.

### Tasks

1. Write unit tests.
2. Write integration tests.
3. Test data loading.
4. Test configuration loading.
5. Test data validation.
6. Test optimization model construction.
7. Test solver execution.
8. Test energy balance.
9. Test result export.
10. Test infeasible scenarios.
11. Test boundary conditions.
12. Measure test coverage.
13. Add static code analysis.

### Proposed Tools

- pytest.
- pytest-cov.
- Ruff.
- Python type checking where useful.

### Expected Deliverables

- `tests/`
- `pytest.ini` or equivalent configuration.
- `docs/testing-strategy.md`
- Automated test reports.

### Acceptance Criteria

All critical functions must have tests.

The project must not report a successful test run when important tests were skipped or failed.

---

## PHASE 17 — Performance and Reliability Testing

### Objective

Evaluate software reliability and computational performance.

### Tasks

1. Test 24-hour optimization.
2. Test multi-day datasets if supported.
3. Test multiple scenarios.
4. Measure model construction time.
5. Measure solver execution time.
6. Measure memory usage where relevant.
7. Test larger datasets.
8. Test malformed input.
9. Test repeated execution.
10. Test output consistency.

### Expected Deliverables

- `docs/performance-test-report.md`
- `tests/performance/`
- Benchmark results.

### Acceptance Criteria

Performance claims must be based on recorded test results and documented hardware/software environments.

Do not claim production readiness based only on a successful sample run.

---

## PHASE 18 — V2 Architecture and Future Expansion

### Objective

Prepare the system architecture for additional energy components.

V2 must be designed separately from V1.

### Proposed V2 Components

1. Combined Heat and Power (CHP).
2. Thermal load.
3. Boiler.
4. Fuel consumption.
5. Electrical and thermal energy balance.
6. CHP minimum and maximum operating capacity.
7. CHP on/off operating constraints.
8. CHP efficiency and operating characteristics.
9. Thermal energy storage, if justified.
10. Additional energy cost components.

### Future Advanced Capabilities

- AI-based electricity demand forecasting.
- Solar generation forecasting.
- Predictive energy scheduling.
- Multi-day optimization.
- Time-of-use tariffs.
- Maximum demand charges.
- Demand response.
- Grid export, subject to applicable technical and regulatory conditions.
- Real-time energy monitoring.

### Expected Deliverables

- `docs/v2-roadmap.md`
- `diagrams/v2-system-architecture.mmd`
- `docs/future-ai-integration.md`

### Acceptance Criteria

V2 must not destabilize or silently change the approved V1 implementation.

CHP must not be added without a documented thermal demand and appropriate equipment model.

---

## PHASE 19 — Deployment, Reproducibility and User Guide

### Objective

Make the project easy for another developer to install, understand and reproduce.

### Tasks

1. Prepare installation instructions.
2. Document Python requirements.
3. Document solver installation.
4. Prepare environment configuration.
5. Prepare Docker support if useful.
6. Document how to run sample optimization.
7. Document how to run the dashboard.
8. Document how to add new datasets.
9. Document how to modify system configuration.
10. Document troubleshooting.
11. Document known limitations.
12. Prepare example outputs.

### Expected Deliverables

- `README.md`
- `docs/installation.md`
- `docs/user-guide.md`
- `docs/troubleshooting.md`
- `Dockerfile` and related files, if approved.

### Acceptance Criteria

A new developer must be able to install the project and reproduce the documented sample result by following the instructions.

---

## PHASE 20 — Final Review and GitHub Publication

### Objective

Prepare the project for public presentation and open-source publication.

### Tasks

1. Review the repository structure.
2. Review all documentation.
3. Review source code.
4. Review test results.
5. Review diagrams.
6. Review image attribution and licensing.
7. Remove sensitive or unauthorized data.
8. Verify synthetic dataset disclaimers.
9. Prepare a professional README.
10. Prepare project screenshots.
11. Prepare a project demonstration.
12. Prepare release notes.
13. Select an appropriate open-source license.
14. Create a GitHub release when approved.

### Expected Deliverables

- Final `README.md`.
- `LICENSE`.
- `CONTRIBUTING.md`.
- `CHANGELOG.md`.
- Project screenshots.
- Release documentation.

### Acceptance Criteria

The project must be understandable, reproducible and accurately described.

Do not publish confidential building information, credentials, personal data or unauthorized infrastructure details.

---

# 5. PROPOSED REPOSITORY STRUCTURE

The repository should gradually evolve towards the following structure.

```text
smart-energy-optimization/
│
├── AGENTS.md
├── PROJECT-ROADMAP.md
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── CHANGELOG.md
├── requirements.txt
├── pyproject.toml
├── .gitignore
│
├── config/
│   ├── system_config.example.yaml
│   └── system_config.yaml          # local configuration, not committed
│
├── docs/
│   ├── project-inventory.md
│   ├── project-status.md
│   ├── decision-log.md
│   ├── requirements.md
│   ├── functional-requirements.md
│   ├── non-functional-requirements.md
│   ├── scope-and-exclusions.md
│   ├── architecture/
│   ├── mathematical-model-review.md
│   ├── 04-optimization-model.md
│   ├── 05-input-dataset-specification.md
│   ├── optimization-engine.md
│   ├── solver-configuration.md
│   ├── model-verification-report.md
│   ├── scenario-analysis.md
│   ├── sensitivity-analysis.md
│   ├── dashboard-guide.md
│   ├── testing-strategy.md
│   ├── performance-test-report.md
│   ├── v2-roadmap.md
│   ├── installation.md
│   ├── user-guide.md
│   └── troubleshooting.md
│
├── assets/
│   ├── reference/
│   ├── images/
│   ├── icons/
│   └── screenshots/
│
├── diagrams/
│   ├── system-architecture.mmd
│   ├── energy-flow.mmd
│   ├── software-architecture.mmd
│   ├── optimization-workflow.mmd
│   └── v2-system-architecture.mmd
│
├── data/
│   ├── input/
│   ├── synthetic/
│   └── output/
│
├── src/
│   ├── optimization/
│   │   ├── __init__.py
│   │   ├── data_loader.py
│   │   ├── data_validator.py
│   │   ├── optimization_model.py
│   │   ├── solver.py
│   │   ├── model_verification.py
│   │   └── result_exporter.py
│   │
│   ├── analysis/
│   │   ├── scenario_runner.py
│   │   └── sensitivity_analysis.py
│   │
│   └── dashboard/
│       ├── app.py
│       └── pages/
│
├── tests/
│   ├── test_data_loader.py
│   ├── test_data_validator.py
│   ├── test_optimization_model.py
│   ├── test_solver.py
│   ├── test_model_verification.py
│   └── test_result_exporter.py
│
└── notebooks/
    └── exploratory-analysis.ipynb
```

This is a target structure, not a requirement to create every file immediately.

Create directories and files only when the corresponding phase requires them.

---

# 6. AI AGENT OPERATING INSTRUCTIONS

The AI agent must follow these instructions throughout the project.

## 6.1 Read Before Acting

Before starting any task:

1. Read this `PROJECT-ROADMAP.md`.
2. Read `AGENTS.md` if available.
3. Read the relevant technical specification.
4. Inspect existing source code.
5. Identify dependencies.
6. Understand the requested phase.
7. Report any missing information.

Do not start implementation based only on a short task description if relevant project documentation exists.

## 6.2 Work One Phase at a Time

Do not attempt to complete all 20 phases in a single operation.

For each phase:

1. Identify the phase objective.
2. Review existing files.
3. Prepare an implementation plan.
4. Identify dependencies.
5. Identify assumptions.
6. Execute approved tasks.
7. Run relevant tests.
8. Review generated files.
9. Report results.
10. Wait for project owner approval before moving to a new major phase.

## 6.3 Do Not Overwrite Existing Work

Before modifying a file:

- Read its current content.
- Understand its purpose.
- Identify dependencies.
- Explain significant changes.

Preserve working implementations.

Do not delete files or replace complete documents without a clear reason and approval.

## 6.4 Do Not Invent Missing Information

If a task requires unavailable information:

1. Identify the missing information.
2. Explain why it matters.
3. Suggest reasonable options.
4. Separate facts from assumptions.
5. Request approval when the decision affects engineering logic.

The agent may use explicitly labelled synthetic data for software testing.

## 6.5 Code Quality

All code must:

- Follow consistent naming conventions.
- Use meaningful function and variable names.
- Include useful comments where necessary.
- Handle errors appropriately.
- Avoid unnecessary duplication.
- Separate concerns into modules.
- Include tests for important logic.
- Avoid hardcoded engineering parameters where configuration is appropriate.

## 6.6 Mathematical Integrity

The agent must not:

- Change the objective function without approval.
- Remove constraints to make a model feasible.
- Change efficiency assumptions silently.
- Ignore energy balance violations.
- Treat infeasible solutions as successful.
- Fabricate optimization outputs.
- Claim financial savings without a valid comparison.

## 6.7 External Research

When external research is necessary:

- Prefer authoritative technical references.
- Record source titles and URLs.
- Record access dates.
- Distinguish official specifications from general examples.
- Do not treat vendor marketing claims as verified engineering specifications.
- Do not assume Malaysian electricity tariff rules without checking current authoritative sources.

## 6.8 Git Operations

The AI agent may inspect Git status and propose commits.

However, it must not automatically:

- Push to GitHub.
- Delete branches.
- Force-push.
- Rewrite Git history.
- Publish a release.
- Upload sensitive data.

These actions require explicit project owner approval.

---

# 7. HUMAN REVIEW AND APPROVAL GATES

The following decisions require explicit human review.

| Area | Human Approval Required |
|---|---|
| Project scope changes | Yes |
| Mathematical model changes | Yes |
| Energy system topology | Yes |
| Inverter configuration assumptions | Yes |
| Battery operating assumptions | Yes |
| Electricity tariff assumptions | Yes |
| Actual building data | Yes |
| Equipment sizing recommendations | Yes |
| Financial savings claims | Yes |
| Conceptual building illustration | Yes |
| Public GitHub release | Yes |

Routine code formatting, documentation formatting and non-material test improvements may be carried out by the AI agent within the approved scope.

---

# 8. DEVELOPMENT TRACKING

The AI agent must maintain a project status document.

File:

`docs/project-status.md`

Recommended format:

| Phase | Name | Status | Completion | Notes |
|---|---|---|---:|---|
| 01 | Project Discovery | Completed | 100% | Inventory, status and decision log created; documentation alignment completed; accepted by project owner 2026-12-24 |
| 02 | Requirements | Completed | 100% | Requirements and scope documents accepted by project owner 2026-12-24 |
| 03 | System Architecture | Completed | 100% | Logical/Reference Architecture and diagrams accepted 2026-12-24; physical engineering architecture not verified |
| 04 | Building Illustration | Completed | 100% | Conceptual SVG/PNG illustration and notes accepted by project owner 2026-12-24 |
| 05 | Mathematical Model Review | Completed | 100% | MR-01/MR-02 approved 2026-12-24; closure assessment accepted 2026-12-24; ACCEPTED_ASSUMPTION/DEFERRED items carried forward with gates; Phase 06 not started |
| 06 | Dataset Preparation | Completed | 100% | Ten synthetic CSVs, example config, deterministic generator, assumptions and review accepted by project owner 2026-12-24; F-01/F-02 resolved; Phase 07 not started |
| 07 | Data Loader and Validator | Completed | 100% | `data_loader.py`, `data_validator.py`, tests, review and closure assessment accepted 2026-12-25; R-04/R-05/R-06 resolved; 54 tests passed; R-07/R-08 deferred; Phase 08 not started |
| 08 | Optimization Engine | Completed | 100% | `optimization_model.py`, model tests, `docs/optimization-engine.md` and `docs/phase-08-final-review.md` accepted by project owner 2026-12-25 (D-22); V1 MILP model construction implemented; 65 tests pass with Pyomo 6.11.0; R-08 resolved in Phase 09; LOW-01–LOW-03, R-07 and D-08 remain follow-ups; Phase 09 not started |
| 09 | Solver Integration | Completed | 100% | `solver.py`, `tests/test_solver.py`, `docs/solver-configuration.md`, `requirements.txt`, final review and closure accepted by project owner 2026-12-26 (D-24); 80 tests pass with real HiGHS verification; D-23/R-08 resolved; MEDIUM-01 prerequisite for Phase 10 resolved there; LOW-01–LOW-03, R-07 and D-08 remain follow-ups; Phase 10 has since been accepted under D-26 |
| 10 | Results Processing | Completed | 100% | `result_processor.py`, `result_exporter.py`, `tests/test_results.py`, `docs/phase-10-results-design.md`, `docs/phase-10-implementation-report.md`, `docs/phase-10-final-review.md`; MEDIUM-01 accepted-solution handoff implemented and verified; 97 tests pass; owner decision D-25 retained four dataset classifications and rejected `real`; final review `READY_TO_ACCEPT`; accepted by project owner 2026-12-26 (D-26); LOW-01–LOW-04 remain non-blocking follow-ups; Phase 11 not started |
| 11 | Model Verification | Pending Review | 90% | `model_verification.py`, `tests/test_optimization_constraints.py`, `docs/phase-11-verification-design.md`, `docs/phase-11-implementation-report.md`, `docs/model-verification-report.md`, `docs/phase-11-step-6c-independent-review.md`, `docs/phase-11-step-6d-remediation-report.md`, `docs/phase-11-step-6e-independent-review.md`, `docs/phase-11-step-6f-reconciliation-report.md`; OD-1/OD-2 approved/implemented; 141 tests pass (44 Phase 11); Step 6A F-01 corrected (OBJ-01/OBJ-02 independent processed reference); Step 6D/6F remediation applied for F-02/F-03/F-04/F-07 pending owner review (boundary/key-substitution/±Infinity tests, exact WF-05 monitored Python entry points, EA-05 type/field/non-finite validation, malformed-row FAILED semantics, design documentation reconciliation); F-01/F-05/F-06 intact; OD-3 calibration protocol OWNER_APPROVED under D-27 for methodology/evidence requirements only; OD-3 calibration NOT_CALIBRATED and numeric tolerances NOT_APPROVED (all null → checks NOT_RUN/no PASSED); D-29 two independent tracks approved; **Track 1 PoC Software and Model Verification ACCEPTED under D-44 (2026-12-26, simulation-based PoC scope only; all T1-01–T1-17 SATISFIED; owner self-review, not independent review, limitation accepted under D-37)**; production Phase 11 NOT_ACCEPTED; Track 2 Real-Building Calibration and Physical/Engineering Validation deferred; R-07/D-08 deferred; Phase 12 NOT_STARTED/unauthorized |
| 12 | Scenario Comparison | Not Started | 0% | NOT_STARTED; continued PoC planning approved under D-33, but Phase 12 requires separate explicit owner approval and is not authorized to start |
| 13 | Sensitivity Analysis | Not Started | 0% | |
| 14 | Dashboard | Not Started | 0% | |
| 15 | Technical Diagrams | Not Started | 0% | |
| 16 | Automated Testing | Not Started | 0% | |
| 17 | Performance Testing | Not Started | 0% | |
| 18 | V2 Architecture | Not Started | 0% | |
| 19 | Deployment and User Guide | Not Started | 0% | |
| 20 | Final Review and Publication | Not Started | 0% | |

Use the following status values:

- Not Started
- In Progress
- Pending Review
- Blocked
- Completed
- Deferred

Completion percentages must reflect actual deliverables, not estimated effort.

A phase is not completed merely because its source code exists.

---

# 9. PHASE COMPLETION REPORT

At the end of every phase, the AI agent must produce a report using this format.

## Phase Completion Report

**Phase Number:**

**Phase Name:**

**Status:**

### 1. Work Completed

List all completed tasks.

### 2. Files Created

List new files and their purpose.

### 3. Files Modified

List modified files and explain the changes.

### 4. Tests Executed

List commands and tests performed.

### 5. Test Results

Report passed, failed and skipped tests.

### 6. Technical Decisions

List decisions made during implementation.

### 7. Assumptions

Identify all assumptions.

### 8. Outstanding Issues

List incomplete tasks, errors and limitations.

### 9. Human Approval Required

List decisions requiring project owner approval.

### 10. Recommended Next Phase

Recommend the next phase and explain its dependencies.

Do not mark a phase as completed until its acceptance criteria are satisfied.

---

# 10. INITIAL PROJECT PRIORITIES

The project must prioritize correctness and reproducibility.

The priority order is:

1. Understand existing project materials.
2. Confirm project requirements.
3. Validate energy system architecture.
4. Validate mathematical formulation.
5. Prepare reliable sample data.
6. Implement input validation.
7. Implement the optimization engine.
8. Verify mathematical and physical constraints.
9. Conduct scenario analysis.
10. Develop visualization and reporting.
11. Improve presentation and documentation.
12. Prepare public release.

Visual design must not take priority over the correctness of the optimization model.

However, conceptual illustrations and architecture diagrams should be developed as part of the project, not treated as optional decoration.

---

# 11. DEFINITION OF PROJECT SUCCESS

The project should be considered successful when it can demonstrate all of the following:

## Engineering

- A clearly documented V1 energy architecture.
- A consistent mathematical model.
- Correct solar allocation.
- Correct battery SOC calculations.
- Valid battery operating constraints.
- Valid electrical energy balance.
- Correct grid import behavior.

## Software

- Modular Python implementation.
- Functional CSV and YAML input.
- Reliable data validation.
- Working Pyomo optimization engine.
- Successful HiGHS integration.
- Structured output generation.
- Automated testing.

## Analysis

- Grid-only baseline.
- Solar-only comparison.
- Solar-plus-battery optimization.
- Scenario comparison.
- Sensitivity analysis.
- Documented limitations.

## Presentation

- Professional project README.
- Conceptual office building illustration.
- System architecture diagram.
- Energy flow diagram.
- Optimization workflow diagram.
- Dashboard screenshots.
- Reproducible example.

## Documentation

- Installation instructions.
- Mathematical model documentation.
- Dataset documentation.
- Testing documentation.
- User guide.
- Future development roadmap.

The project must not claim real-world energy savings, investment returns or engineering suitability unless supported by verified data and an appropriate analysis. Under the approved V1 simulation-based proof-of-concept positioning (D-28), current work supports conceptual/mathematical model correctness (A), software/solver verification (B) and simulation-based evaluation (C) within documented assumptions; real-building calibration (D) and physical/engineering validation (E) remain deferred future work. Software tests, solver `OPTIMAL` status and simulated results must not be presented as production OD-3 calibration, measured building performance, or physical/engineering validation.

---

# 12. INITIAL INSTRUCTION TO THE AI AGENT

When this document is first provided, do not immediately implement all phases.

Start with the following instruction:

**"Read this entire PROJECT-ROADMAP.md and inspect the existing smart-energy-optimization project directory. Understand the project objectives, current technical specifications, existing source files and incomplete work. Do not modify or delete any existing files during this initial assessment. Produce a detailed project inventory and status report. Identify inconsistencies, missing documentation, technical risks and dependencies. Recommend a practical implementation sequence for the 20 phases. Pay particular attention to the mathematical model, energy system architecture and existing Python implementation. Do not invent engineering specifications or assume that existing code is correct. Wait for my approval before proceeding with implementation."**

After the initial assessment, the project owner will authorize the AI agent to proceed phase by phase.

---

# END OF PROJECT ROADMAP

**Project:** Smart Energy Optimization System for Office Building

**Guiding Principle:**

Build a technically sound, reproducible and well-documented energy optimization system — not merely a software demonstration that produces attractive charts.

