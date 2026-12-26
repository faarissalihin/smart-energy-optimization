# V1 Functional Requirements

**Document:** `docs/functional-requirements.md`  
**Phase:** 02 — Requirements and Scope Definition  
**Status:** Approved by project owner on 2026-12-24  
**Date:** 2026-12-24  
**Related documents:** `docs/requirements.md`, `docs/non-functional-requirements.md`, `docs/scope-and-exclusions.md`, `docs/decision-log.md`, `docs/04-optimization-model.md`, `docs/05-input-dataset-specification.md`

All requirements in this register were approved by the project owner on 2026-12-24. Requirements with recorded dependencies remain subject to those dependencies.

---

## 1. Input and Configuration Requirements

| ID | Requirement | Priority | Verification method | Status | Source |
|---|---|---|---|---|---|
| FR-001 | The system shall load a time-series CSV containing required columns `timestamp`, `building_load_kw`, `pv_available_kw` and `grid_tariff_rm_per_kwh` with the specified units. | Must | Automated loader/validator tests; document review | Approved | `docs/05` §3.1 |
| FR-002 | The system shall validate timestamp format, timezone consistency, chronological ordering, one-hour interval spacing, duplicate detection and coverage of the intended 24-hour V1 horizon; irregular, missing or duplicate intervals shall be detected. | Must | Automated validator tests | Approved | `docs/05` §3.2–§3.3, §6.1 |
| FR-003 | The system shall load YAML configuration from the local configuration file and support the documented project, simulation, solar, battery, grid, optimization and output sections. | Must | Automated configuration loader tests; document review | Approved | `docs/05` §2, §5; D-02 |
| FR-004 | The system shall validate required CSV values: numeric values, finite values, non-negative building load and PV availability, non-missing fields, and valid tariff values; missing values shall never silently become zero. | Must | Automated validator tests | Approved | `docs/05` §6.1–§6.4 |
| FR-005 | The system shall validate battery configuration: `0 ≤ E_min ≤ E_upper ≤ E_max`, `E_min ≤ E_0 ≤ E_upper`, non-negative charge/discharge power limits, efficiencies in `(0, 1]`, finite values and non-negative degradation cost. | Must | Automated configuration validation tests | Approved | `docs/04` §8.5; `docs/05` §6.5 |
| FR-006 | The system shall validate solar and grid configuration: consistent PV input boundary, optional verified AC output limit, enabled grid import, non-negative grid import limit, disabled grid export and rejection of negative tariffs in V1. | Must | Automated configuration validation tests | Approved | `docs/05` §5.2, §6.3–§6.6; D-11 |
| FR-007 | The system shall support terminal SOC policy configuration `cyclic`, `minimum` and `target` with policy-specific required values, `null` handling, bounds validation and rejection of missing, unknown or contradictory configuration; no engineering values shall be pre-set. | Must | Automated configuration validation tests; Phase 05 review | Approved | `docs/04` §8.11; `docs/05` §5.2, §6.7; D-04 |
| FR-008 | The system shall record dataset classification and provenance, distinguish synthetic from historical/forecast/scenario data, and label synthetic datasets clearly as synthetic. | Must | Document review; export/CLI metadata check | Approved | `docs/05` §7; `AGENTS.md` §6.2 |
| FR-009 | The system shall reject invalid datasets and configurations with clear error messages before optimization, without silently discarding records, filling values, changing units, changing timezone or modifying timestamps. | Must | Automated invalid-input tests; error-message review | Approved | `docs/05` §6, §12; `AGENTS.md` §6.1 |
| FR-010 | The system shall keep equipment, tariff, horizon and optimization parameters configurable outside source code; illustrative values shall not be treated as actual building specifications. | Must | Document review; configuration-loading test | Approved | Roadmap §3.2; `AGENTS.md` §2.2, §7.1 |
| FR-011 | When `battery.enabled: false`, the system shall set battery charge, discharge and PV-to-battery flows to zero, report SOC and SOC percentage as `null`, and not apply battery terminal SOC constraints; reports and dashboard shall not display this as SOC 0. | Must | Automated model/export tests; dashboard review | Approved | `docs/04` §8.12; `docs/05` §5.2, §8.1–§8.2; D-06 |
| FR-012 | The system shall accept an hourly energy tariff profile in RM/kWh and apply the interval tariff to that interval; V1 tariffs are energy-only and do not assume demand charges, fixed charges or other billing components. | Must | Automated cost-calculation tests; document review | Approved | `docs/04` §5.3, §7.1; `docs/05` §3.1, §6.4 |

---

## 2. Optimization Model Requirements

| ID | Requirement | Priority | Verification method | Status | Source |
|---|---|---|---|---|---|
| FR-013 | The system shall construct the V1 hourly MILP optimization model using Pyomo with time indices, input parameters, decision variables, objective and constraints separated from solver execution. | Must | Model-construction tests; code/document review | Approved | `docs/04` §4–§8; Roadmap Phase 08 |
| FR-014 | The model shall enforce PV allocation balance: PV supplied to load plus PV supplied to battery plus curtailed PV equals available PV, with all allocation variables non-negative. | Must | Model constraint and verification tests | Approved | `docs/04` §8.1 |
| FR-015 | The model shall enforce the approved MR-01 electrical energy balance for every interval, including PV-to-battery supply on the supply side: \(P_t^{PV,load} + P_t^{PV,charge} + P_t^{grid} + P_t^{discharge} = L_t + P_t^{charge}\), where \(P_t^{PV,charge}\) is PV power supplied to battery charging. | Must | Model constraint, energy-balance and verification tests | Approved | `docs/04` §8.2; D-17 / MR-01 |
| FR-016 | The model shall enforce V1 Solar Surplus Charging: PV serves building load first, battery charging is permitted only from PV surplus after serving building load, and grid charging is not permitted in V1. Actual charging may be below maximum feasible depending on objective, degradation cost and SOC/terminal SOC; excess PV is curtailed. Common AC modeling boundary remains a temporary assumption, not verified physical topology. | Must | Model review; constraint tests; Phase 05 approval record | Approved (Solar Surplus selected 2026-12-24) | `docs/04` §8.3; D-07 / INV-06; `docs/phase-05-solar-surplus-charging-proposal.md` |
| FR-017 | The model shall track battery SOC in kWh using the charging/discharging efficiency equation and initial SOC, and calculate SOC percentage using nominal battery capacity as documented. | Must | SOC equation tests; SOC-limit verification | Approved | `docs/04` §5.2, §8.4; D-10 |
| FR-018 | The model shall enforce SOC bounds and initial SOC bounds, including permitted operating range `E_min` to `E_upper` and nominal capacity distinction. | Must | SOC limit tests; model verification | Approved | `docs/04` §8.5; D-10 |
| FR-019 | The model shall enforce maximum charging and discharging power limits and prevent simultaneous charging and discharging using the binary operating-mode variable. | Must | Constraint tests; mode-exclusivity verification | Approved | `docs/04` §8.6–§8.7 |
| FR-020 | The model shall enforce non-negative grid import up to the configured maximum, disallow grid export, and report infeasibility clearly when constraints cannot be satisfied; no artificial load shedding shall be introduced. | Must | Grid-limit and infeasibility tests; model verification | Approved | `docs/04` §8.8, §9 |
| FR-021 | Topology-dependent PV and battery inverter constraints shall remain inactive unless verified topology and equipment specifications are provided and explicitly configured; the common AC bus is a temporary modeling assumption. | Must | Configuration review; model review | Approved — dependent on D-08 | `docs/04` §3, §8.9–§8.10; D-08 |
| FR-022 | The primary objective shall minimize total grid electricity cost plus configured battery degradation cost; the current degradation formula uses AC-side throughput and `C_deg = 0` is allowed only for initial technical tests. | Must | Objective/cost tests; independent cost recalculation | Approved | `docs/04` §5.3, §7.1; D-09 |
| FR-023 | The two-stage procedure shall minimize PV curtailment subject to `Z ≤ Z* + ε` only when the stage-2 objective tolerance is set; if `ε` is unset, Stage 2 shall not run and no hidden default shall be used. | Must | Two-stage tests; configuration-error tests | Approved | `docs/04` §7.2; D-05 |
| FR-024 | When the battery is enabled, the model shall enforce the selected terminal SOC policy (`cyclic`, `minimum` or `target`) using the validated configuration values; when disabled, no battery terminal SOC constraint shall be applied. | Must | Terminal-policy tests; model verification | Approved | `docs/04` §8.11–§8.12; D-04, D-06 |

---

## 3. Solver Requirements

| ID | Requirement | Priority | Verification method | Status | Source |
|---|---|---|---|---|---|
| FR-025 | The system shall use the configured solver (HiGHS preferred for V1), check solver availability and report a clear error if the solver is unavailable or not recognized. | Must | Solver availability tests; configuration tests | Approved | `docs/05` §5.1–§5.2, §6.7; `AGENTS.md` §9 |
| FR-026 | The system shall capture and preserve solver status, termination condition and optimization runtime, distinguishing optimal, feasible-but-non-optimal, infeasible, unbounded, solver failure and invalid input. | Must | Solver tests; output metadata checks | Approved | `docs/04` §9; Roadmap Phase 09 |
| FR-027 | The system shall not present an infeasible, failed or unbounded optimization as a valid dispatch schedule and shall not fabricate result values when the solver fails. | Must | Failure-case tests; export review | Approved | `docs/04` §9; `AGENTS.md` §5.1, §9 |
| FR-028 | Model construction and solver execution shall remain separated, with documented and testable solver configuration and useful error messages. | Must | Code/document review; solver tests | Approved | `AGENTS.md` §7; Roadmap Phases 08–09 |

---

## 4. Results Processing and Export Requirements

| ID | Requirement | Priority | Verification method | Status | Source |
|---|---|---|---|---|---|
| FR-029 | The system shall extract interval-level results containing the documented columns: timestamp, building load, available PV, PV to load, PV to battery, curtailed PV, grid import, battery charge, battery discharge, battery SOC and SOC percentage, grid cost and battery degradation cost. | Must | Export schema tests; document review | Approved | `docs/05` §8.1 |
| FR-030 | The system shall calculate interval grid cost, interval degradation cost, daily energy totals, total grid cost, total degradation cost, total operating cost, initial/final SOC and battery discharge energy. | Must | Independent recalculation tests; summary tests | Approved | `docs/04` §11; `docs/05` §8.2, §9.3 |
| FR-031 | The system shall name generated optimization files using `_YYYYMMDD_HHMMSS_<run_id>`; each simulation run shall have a unique non-empty `run_id`, and its CSV and JSON files shall share the same `run_id`. | Must | Export filename and metadata tests | Approved | `docs/05` §8; `docs/decision-log.md` D-03 |
| FR-032 | The daily summary JSON shall include `run_id`, dataset identifier/classification, simulation start/end, interval count, required energy and cost totals, initial/final SOC, terminal SOC policy, solver name/status/termination/runtime and validation status. | Must | Summary schema tests | Approved | `docs/05` §8.2; D-03 |
| FR-033 | The system shall calculate documented derived indicators (PV self-consumption, grid dependency, grid cost, PV curtailment ratio and energy-balance residual) and report not-applicable rather than divide by zero when a denominator is zero. | Must | Indicator tests; verification tests | Approved | `docs/05` §9 |
| FR-034 | Exported results shall include model/scenario metadata and shall not contain fabricated values when optimization fails. | Must | Export review; failure-case tests | Approved | Roadmap Phase 10; `AGENTS.md` §9 |

---

## 5. Verification and Analysis Requirements

| ID | Requirement | Priority | Verification method | Status | Source |
|---|---|---|---|---|---|
| FR-035 | The system shall provide post-solve model verification checks for hourly energy balance, PV allocation, SOC progression and limits, charge/discharge power limits, grid import limits, zero grid export, battery operating mode, terminal SOC and total energy accounting; residual checks use `τ` in kW and shall not pass when `τ` is unset. | Must | Constraint verification tests; validation report review | Approved | `docs/04` §12; `docs/05` §9.5; D-05 |
| FR-036 | The project shall support baseline and scenario comparison using consistent datasets and documented assumptions, including grid-only operation, solar without battery, solar plus battery optimization, low/high solar, low/high building demand and different battery capacities. | Should | Scenario-runner tests; scenario report review | Approved | Roadmap Phase 12; `docs/05` §10 |
| FR-037 | The project shall support reproducible sensitivity analysis of solar capacity, battery capacity, charge/discharge power limits, efficiency, initial SOC, tariff and building demand, including identification of infeasible parameter cases. | Should | Sensitivity-run tests; report review | Approved | Roadmap Phase 13 |
| FR-038 | The dashboard shall present overview, energy-flow, battery-monitoring, grid-monitoring and scenario-comparison views generated from actual optimization output, with explicit units and no hardcoded illustrative production values; disabled battery shall be shown as disabled/not applicable rather than 0% SOC. | Should | Dashboard functional review; output-traceability check | Approved | Roadmap Phase 14; D-06 |

---

## 6. Scope Boundary Requirements

| ID | Requirement | Priority | Verification method | Status | Source |
|---|---|---|---|---|---|
| FR-039 | V1 shall operate as an offline or scheduled optimizer using supplied hourly input data and shall not perform real-time equipment control, automatic actuation or forecasting. | Must | Scope review; architecture/implementation review | Approved | `docs/04` §2.3; Roadmap §1.1; `AGENTS.md` §4 |
| FR-040 | The system shall not introduce V1-excluded capabilities (CHP, thermal optimization, boilers, electricity export, AI forecasting, real-time control or multi-building optimization) without explicit project owner approval and scope change. | Must | Scope review; change-control review | Approved | `AGENTS.md` §4; Roadmap §3.1; `docs/scope-and-exclusions.md` |

---

## 7. Requirement Review Checklist

- [x] Every requirement has a unique identifier.
- [x] Every requirement has a clear description.
- [x] Every requirement has a priority.
- [x] Every requirement has a verification method.
- [x] Every requirement has a status.
- [x] No requirement invents actual building data, equipment specifications, tariffs or savings.
- [x] Requirements dependent on Provisional/Pending decisions reference the decision log.
