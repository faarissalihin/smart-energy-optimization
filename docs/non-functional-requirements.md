# V1 Non-Functional Requirements

**Document:** `docs/non-functional-requirements.md`  
**Phase:** 02 — Requirements and Scope Definition  
**Status:** Approved by project owner on 2026-12-24  
**Date:** 2026-12-24  
**Related documents:** `docs/requirements.md`, `docs/functional-requirements.md`, `docs/scope-and-exclusions.md`, `docs/decision-log.md`, `docs/04-optimization-model.md`, `docs/05-input-dataset-specification.md`

All requirements in this register were approved by the project owner on 2026-12-24. Requirements with recorded dependencies remain subject to those dependencies.

---

## 1. Correctness and Mathematical Integrity

| ID | Requirement | Priority | Verification method | Status | Source |
|---|---|---|---|---|---|
| NFR-001 | Solver results shall not be reported as valid until solver status, termination condition, electrical energy balance, PV allocation balance, battery SOC limits, charge/discharge exclusivity, grid import limits, zero grid export and terminal SOC condition are checked. | Must | Model verification tests; validation report review | Approved | `AGENTS.md` §5.1; Roadmap Phase 11 |
| NFR-002 | Numerical tolerances shall be documented and separated: ε (RM) for the two-stage objective, τ (kW) for post-solve residual validation and solver feasibility tolerance with solver-defined unit/semantics. No hidden default may replace an unset tolerance; Stage 2 shall not run without ε and residual validation shall not pass without τ. | Must | Configuration tests; model/verification tests; document review | Approved | `docs/04` §7.2, §12; `docs/05` §5.2, §12; D-05 |
| NFR-003 | Mathematical variables, equations and constraints shall remain traceable to `docs/04-optimization-model.md`; undocumented decision variables or constraints shall not be introduced. | Must | Model review; test-to-requirement traceability review | Approved | `AGENTS.md` §5, §7.1; Roadmap Phase 08 |
| NFR-004 | Energy balance, PV allocation, SOC progression and grid calculations shall be verified within the documented τ tolerance; excessive tolerances shall not be used to hide energy-balance errors. | Must | Constraint tests; independent residual checks | Approved | `docs/04` §12; `AGENTS.md` §5.3 |

---

## 2. Data Integrity and Provenance

| ID | Requirement | Priority | Verification method | Status | Source |
|---|---|---|---|---|---|
| NFR-005 | Input processing shall not silently discard records, remove duplicate timestamps, fill missing values with zero, change units, change timezone or mix AC/DC measurements without a documented conversion boundary. | Must | Invalid-data and mutation tests; code review | Approved | `AGENTS.md` §6.1; `docs/05` §6 |
| NFR-006 | Dataset classification and provenance shall be recorded; synthetic data shall be clearly labelled and never described as actual building measurements; confidential operational data shall be protected from publication. | Must | Document/export review; privacy checklist | Approved | `AGENTS.md` §6.2–§6.3, §13; `docs/05` §7 |
| NFR-007 | Reproducible runs shall record dataset identifier/classification, configuration, model version, solver name and status, termination condition, runtime, relevant assumptions and `run_id`. | Must | Run-metadata and summary schema tests; reproducibility test | Approved | Roadmap §2.5, Phase 10; `docs/05` §8.2; D-03 |
| NFR-008 | Given identical documented input data and configuration, optimization runs shall produce reproducible results and the same `run_id` linkage between CSV and JSON outputs. | Must | Repeated-run integration tests | Approved | Roadmap §2.5; D-03 |

---

## 3. Error Handling, Safety and Reporting Honesty

| ID | Requirement | Priority | Verification method | Status | Source |
|---|---|---|---|---|---|
| NFR-009 | Expected failures (invalid input, unavailable solver, infeasible model, unbounded model, solver error) shall be handled explicitly and distinguished from software bugs, with clear messages and preserved solver status. | Must | Failure-case tests; error-message review | Approved | `docs/04` §9; `AGENTS.md` §9 |
| NFR-010 | The system shall not fabricate optimization outputs, present infeasible results as valid dispatch, or claim specific real-world savings or payback periods without a validated baseline and required assumptions. | Must | Document review; failure-case tests | Approved | `AGENTS.md` §9, §10.1; `docs/04` §9 |
| NFR-011 | Secrets, credentials, private datasets and meter identifiers shall not be hardcoded, logged or committed; configuration examples shall contain no secrets and generated/local artifacts shall be excluded where appropriate. | Must | Security review; repository check | Approved | `AGENTS.md` §13; `docs/05` §7 |

---

## 4. Maintainability and Software Structure

| ID | Requirement | Priority | Verification method | Status | Source |
|---|---|---|---|---|---|
| NFR-012 | The implementation shall separate responsibilities into modules for data loading, validation, configuration, model construction, solver execution, result extraction/export and model verification, without placing the application in one large file. | Must | Architecture/code review; module tests | Approved | `AGENTS.md` §7; Roadmap §2.4 |
| NFR-013 | Code shall use meaningful names, practical type hints, docstrings for important public functions, explicit exception handling, no unnecessary globals and no duplicated business logic; mathematical variable names shall remain traceable to the specification. | Must | Static review/analysis; code review | Approved | `AGENTS.md` §7.1 |
| NFR-014 | The project shall provide layered automated tests covering valid input, invalid input, missing data, duplicate timestamps, incorrect intervals, invalid equipment/SOC settings, energy balance, PV allocation, SOC calculations, battery mode, grid limits, terminal SOC, infeasibility, result export and daily summaries. | Must | Test-suite review and execution reports | Approved | `AGENTS.md` §8; Roadmap Phase 16 |
| NFR-015 | Failing tests shall not be removed or altered to obtain a passing suite; solver warnings shall not be ignored; meaningful exceptions shall not be suppressed; test reports shall distinguish passed, failed, skipped and not-executed tests. | Must | Test-report audit; review | Approved | `AGENTS.md` §8.2 |
| NFR-016 | Dependencies shall be established, justified and pinned/documented for reproducibility; solver installation requirements shall be recorded; dependency installation or solver switching shall not occur without required phase approval. | Must | Dependency/documentation review | Approved — planned later phases | `AGENTS.md` §7.2, §9; D-16 |
| NFR-017 | Documentation shall describe purpose, scope, assumptions, input/output formats, installation, configuration, execution, testing, limitations and known issues, and shall remain consistent with the implementation. | Must | Documentation review | Approved | `AGENTS.md` §14; Roadmap Phase 19 |

---

## 5. Performance, Reliability and Visual Quality

| ID | Requirement | Priority | Verification method | Status | Source |
|---|---|---|---|---|---|
| NFR-018 | Performance or reliability claims shall be based on recorded benchmark results with documented hardware/software environment; no target values are assumed before Phase 17 measurements. | Should | Benchmark report review | Approved | Roadmap Phase 17 |
| NFR-019 | The system shall be tested for 24-hour optimization, repeated execution, malformed input and output consistency; multi-day datasets shall only be claimed if supported and tested. | Should | Performance/reliability tests | Approved | Roadmap Phase 17 |
| NFR-020 | Technical diagrams and illustrations shall reflect approved architecture, distinguish V2 components from V1, label conceptual visuals as conceptual and not present them as engineering drawings; the existing reference sketch remains reference material only. | Should | Visual/document review; owner approval | Approved | `AGENTS.md` §11; Roadmap Phases 04, 15; D-14 |
| NFR-021 | Reports, exports and dashboard shall use explicit units, report not-applicable rather than divide by zero, and display disabled-battery SOC as disabled/not applicable (`null`), never as zero or 0% SOC; production dashboard figures shall come from actual optimization output. | Must | Export/dashboard review; tests | Approved | `docs/05` §8–§9; Roadmap Phase 14; D-06 |

---

## 6. Deployment, Reproducibility and Change Control

| ID | Requirement | Priority | Verification method | Status | Source |
|---|---|---|---|---|---|
| NFR-022 | The project shall provide reproducible installation, configuration, sample-run, dashboard and troubleshooting documentation by the deployment phase, including solver requirements; Docker shall only be added if approved as useful. | Should | Fresh-environment reproduction test; documentation review | Approved | Roadmap Phase 19; `AGENTS.md` §7.2 |
| NFR-023 | Scope, mathematical model, engineering assumptions, actual building data use, financial claims, destructive repository changes and publication shall follow the human approval gates in `AGENTS.md`; approved, provisional and pending decisions shall remain traceable in `docs/decision-log.md`. | Must | Governance/document review | Approved | `AGENTS.md` §3, §5.2, §12, §16; Roadmap §7; `docs/decision-log.md` |

---

## 7. Requirement Review Checklist

- [x] Every requirement has a unique identifier.
- [x] Every requirement has a clear description.
- [x] Every requirement has a priority.
- [x] Every requirement has a verification method.
- [x] Every requirement has a status.
- [x] Requirements do not hide engineering assumptions or numerical tolerances.
- [x] Requirements remain consistent with the approved V1 scope and decision log.
