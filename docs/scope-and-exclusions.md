# V1 Scope and Exclusions

**Document:** `docs/scope-and-exclusions.md`  
**Phase:** 02 — Requirements and Scope Definition  
**Status:** Approved by project owner on 2026-12-24  
**Date:** 2026-12-24  
**Related documents:** `docs/requirements.md`, `docs/functional-requirements.md`, `docs/non-functional-requirements.md`, `docs/decision-log.md`, `PROJECT-ROADMAP.md`, `AGENTS.md`

---

## 1. Purpose

This document defines the approved V1 scope boundary, exclusions and future-development separation for the Smart Energy Optimization System for Office Building. It is a scope-control reference and does not add engineering assumptions or actual building specifications.

V1 is an offline or scheduled mathematical optimization and analysis project using supplied hourly data. It is not a real-time building control system and does not claim verified real-world savings.

---

## 2. V1 Objectives

V1 aims to:

1. Model and optimize hourly coordination of solar PV, battery storage, grid import and building electrical load.
2. Minimize modeled grid electricity cost and configured battery degradation cost while respecting the documented V1 constraints.
3. Represent PV self-consumption and curtailment explicitly without grid export.
4. Track battery stored energy (SOC) in kWh, enforce SOC and charging/discharging limits, and prevent simultaneous charging and discharging.
5. Export traceable interval results and daily summaries with solver and validation metadata.
6. Verify energy balance, PV allocation, battery operation, grid limits and terminal SOC conditions.
7. Compare defined baseline and scenario cases and perform reproducible sensitivity analysis within documented limitations.
8. Provide understandable reports/dashboard views generated from actual optimization output.
9. Establish a modular, tested and documented foundation for possible future phases.

Source: `PROJECT-ROADMAP.md` §1.3, §3, §11; `AGENTS.md` §4.

---

## 3. V1 In-Scope Components

### 3.1 Energy system components

| Component | V1 inclusion | Scope notes |
|---|---|---|
| Solar PV | Included | Hourly available PV output at the defined AC modeling boundary; PV allocation to building, battery and curtailment |
| Battery Energy Storage System (BESS) | Included | SOC tracking in kWh, charging/discharging efficiencies, power limits, charge/discharge exclusivity, SOC limits and terminal SOC policy |
| Electricity grid | Included | Grid import only; grid export disabled |
| Building electrical load | Included | Hourly building electrical demand supplied by PV, battery discharge and grid import |
| PV curtailment | Included | Explicitly modeled when available PV is not used |
| Electricity tariff | Included | Energy-based hourly tariff in RM/kWh; negative tariffs rejected in V1 |
| Battery degradation cost | Included as configurable term | Current objective uses AC-side throughput; zero value is for initial technical tests only |

### 3.2 Functional V1 scope

- Hourly 24-hour V1 daily optimization using 24 consecutive one-hour records with consistent timestamps/timezone.
- Input CSV loading and validation with no silent missing-value fill, duplicate removal or unit/timezone alteration.
- Local YAML configuration and tracked example configuration template.
- MILP model construction using Pyomo and solver integration using HiGHS as preferred initial solver.
- Primary cost minimization and second-stage PV curtailment minimization subject to the configured ε tolerance.
- Handling of solver status, termination condition, infeasibility, unboundedness, solver availability and errors.
- Interval CSV export and daily JSON summary export with unique `run_id` and timestamped filenames.
- Post-solve model verification and independent cost recalculation.
- Baseline/scenario comparison, sensitivity analysis and dashboard according to Roadmap Phases 12–14, using actual optimization output.
- Documentation, automated testing, reproducibility, technical diagrams and deployment guidance according to the roadmap phases.

Requirements for this scope are detailed in `docs/functional-requirements.md` and `docs/non-functional-requirements.md`.

### 3.3 Modeling boundary and provisional conventions

The following current modeling conventions remain subject to the recorded decision statuses:

- All electrical power variables are modeled at a common AC bus as a **temporary mathematical assumption**, not a verified physical topology (D-08 / ASM-001).
- Current battery charging formulation is **Solar Allocation Charging** (`P_charge = P_PV_charge`). It is an accounting allocation of available PV to battery charging; it does not physically trace electrons or guarantee charging only from PV surplus, and grid import may serve building demand while PV is allocated to charging. "Solar-only charging" describes this allocation constraint, not a verified physical topology or guaranteed solar-surplus strategy. **Solar Surplus Charging** must be compared in Phase 05 before selecting the final V1 policy or changing any formula (D-07 / ASM-002).
- Terminal SOC policy names and schema are provisional; no engineering values are fixed (D-04 / ASM-003).
- Tolerances ε (RM), τ (kW) and solver feasibility tolerance are separate; no numeric values or hidden defaults are fixed (D-05 / ASM-004).
- Disabled-battery behavior is provisional: zero flows, `null` SOC/SOC%, no terminal SOC constraint; reports/dashboard must not show SOC 0 (D-06 / ASM-005).
- Degradation cost uses AC-side throughput basis; zero value is only for initial technical tests (D-09 / ASM-006).
- Topology-dependent inverter constraints remain inactive until physical topology and equipment specifications are verified (D-08 / ASM-008).

No actual building data, equipment capacity, inverter topology, battery specification, tariff structure, grid limit, savings or payback period is established by this scope document.

---

## 4. V1 Exclusions

The following are explicitly excluded from V1 unless the project owner approves a documented scope change:

| Excluded item | Reason / status |
|---|---|
| Combined Heat and Power (CHP) | Planned for V2/future; no CHP model in V1 |
| Thermal energy generation and consumption | Outside V1 scope |
| Boilers and thermal storage | Outside V1 scope |
| Electricity export to the grid | Disabled in V1; subject to future technical/regulatory assessment |
| AI-based load forecasting | Future development; V1 uses supplied input data |
| AI-based solar forecasting | Future development; V1 uses supplied input data |
| Real-time equipment control and automatic actuation | Outside V1; V1 is offline/scheduled optimization |
| Demand response and electricity-market participation | Outside V1 scope |
| Multi-building optimization | Outside V1 scope |
| Artificial load shedding | Not allowed without explicit approval and documented interpretation |
| Direct grid-to-battery charging source | V1 has no direct grid-charging source variable; however Solar Allocation Charging is an accounting allocation and does not physically prevent grid import serving load while PV is allocated to battery charging. Final V1 charging policy requires Phase 05 comparison |
| Demand charges, fixed charges, taxes and other billing components | Excluded from current energy-only objective; require verified billing rules before inclusion |
| Guaranteed real-world savings or payback claims | Not supported without validated baseline, cost and equipment assumptions and owner approval |
| Real-time deployment or construction-ready electrical drawings | Outside V1 software/documentation scope; require qualified engineering review |

**Negative grid tariffs** are rejected in V1 (D-11 / INV-10).

---

## 5. V2 and Future Capabilities

The following are future/V2 topics, not V1 deliverables:

### 5.1 V2 energy-system expansion

- Combined Heat and Power (CHP) electrical and thermal output.
- Thermal load and thermal energy balance.
- Boiler operation and fuel consumption.
- Thermal energy storage, if justified.
- CHP minimum/maximum operating limits, on/off constraints and startup/shutdown constraints, if required.
- Additional energy-cost components when justified and documented.

### 5.2 Future advanced capabilities

- AI-based electricity demand forecasting.
- Solar generation forecasting.
- Predictive energy scheduling and multi-day optimization.
- Time-of-use tariff structures when actual billing rules and data are available.
- Maximum demand charges.
- Demand response.
- Grid export, subject to applicable technical and regulatory conditions.
- Real-time energy monitoring and eventual control, subject to separate approval.

V2 and future components must not be added to V1 or presented as current capabilities without project owner approval and documented requirements/model changes. CHP must not be added without a documented thermal demand and appropriate equipment model.

---

## 6. Stakeholders and Approval Boundaries

The functional stakeholder roles are listed in `docs/requirements.md` §3. Only the Project Owner is documented as the approval authority for scope, engineering assumptions, mathematical model changes, actual building data, financial claims and public releases.

Human approval is required before:

- Changing V1 scope or adding excluded components.
- Changing the mathematical objective or constraints.
- Introducing or confirming engineering assumptions, equipment specifications or actual tariffs.
- Using actual building data.
- Presenting financial savings or payback claims.
- Treating conceptual illustrations as engineering drawings.
- Introducing new external services, dependencies or repository publication actions.

Decisions and their statuses are recorded in `docs/decision-log.md`.

---

## 7. Assumptions and Pending Matters

The open assumptions and provisional decisions are defined in `docs/requirements.md` §7 (`ASM-001` to `ASM-012`). In summary:

- Provisional: terminal SOC schema, tolerances, disabled-battery behavior, degradation-cost basis.
- Pending Engineering Validation: AC/DC topology and measurement boundary, common AC bus assumption, Solar Allocation Charging vs Solar Surplus Charging comparison, actual tariff/billing verification.
- Planned for Later Phase: dependency/toolchain pinning, `.gitignore`, HiGHS installation.
- Phase 02 scope was approved on 2026-12-24; actual stakeholder/operational appointments are not assumed.

No provisional or pending item may be silently converted into a fixed engineering assumption during later phases.

---

## 8. Scope Change Control

1. Changes to V1 scope, objectives, exclusions, mathematical constraints or engineering assumptions require project owner approval.
2. The change must be recorded in `docs/decision-log.md` and reflected in the affected requirement, model, dataset and roadmap documents.
3. The approved mathematical model (`docs/04-optimization-model.md`) remains the source of truth for optimization implementation; the dataset specification (`docs/05-input-dataset-specification.md`) remains the source of truth for input/output formats.
4. Later phases must not implement a later-phase feature merely because it is easy or appears related.
5. Phase completion requires deliverables, acceptance criteria, tests (where applicable), documentation update and human review where required.

---

## 9. Approval Status

**Status:** Approved by project owner on 2026-12-24.  
The V1 scope and exclusions in this document are accepted as the basis for Phase 03 and later phases. Future scope changes remain subject to the change-control process in §8.
