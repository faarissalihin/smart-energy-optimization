# Project Decision Log

**Document:** `docs/decision-log.md`  
**Last updated:** 2026-12-26  
**Scope:** Project-level decisions arising from the Phase 01 follow-up review (INV-01 to INV-15).  
**Authority:** Records decisions communicated by the project owner; unresolved matters remain pending and must not be treated as approved engineering specifications.  
**Phase 01 status:** Completed — accepted by project owner on 2026-12-24.  
**Phase 02 status:** Completed — accepted by project owner on 2026-12-24.  
**Phase 03 status:** Completed — Logical/Reference Architecture and diagrams accepted by project owner on 2026-12-24; physical engineering architecture not verified.  
**Phase 04 status:** Completed — conceptual illustration deliverables accepted by project owner on 2026-12-24.  
**Phase 05 status:** Completed — project owner approved MR-01 and MR-02 on 2026-12-24, then accepted the closure assessment (`READY_TO_CLOSE`) and closed Phase 05 on 2026-12-24. ACCEPTED_ASSUMPTION/DEFERRED items remain recorded with phases/gates.  
**Phase 06 status:** Completed — project owner accepted Phase 06 deliverables and review on 2026-12-24; F-01 and F-02 remain resolved; non-blocking/deferred items remain tracked for later phases.  
**Phase 07 status:** Completed — project owner accepted Phase 07 deliverables and closure on 2026-12-25; R-04/R-05/R-06 resolved; R-07/R-08 remain deferred; 54 tests passed.  
**Phase 08 status:** Completed — project owner accepted Phase 08 deliverables and final technical review (`READY_TO_ACCEPT`) on 2026-12-25 under D-22; 65 tests pass with Pyomo 6.11.0; LOW-01–LOW-03, R-07 and D-08 remain open follow-ups; R-08 is resolved in Phase 09 under D-23.  
**Phase 09 status:** Completed — project owner accepted Phase 09 deliverables and final technical review (`READY_TO_ACCEPT`) on 2026-12-26 under D-24; HiGHS/highspy 1.16.1 solver integration implemented; 80 tests pass with real HiGHS integration verified; MEDIUM-01 (Stage 1/Stage 2 model-solution handoff) was a prerequisite for Phase 10 and is resolved there; LOW-01–LOW-03, R-07 and D-08 remain open follow-ups; Phase 10 has since been accepted and completed under D-26.  
**Phase 10 status:** Completed — project owner retained the four documented dataset classifications (`synthetic`, `historical`, `forecast`, `scenario`; `real` not introduced or aliased) under D-25 and accepted Phase 10 deliverables and final technical review (`READY_TO_ACCEPT`) on 2026-12-26 under D-26; results processing/export implemented with 97 passing tests; Phase 09 MEDIUM-01 handoff resolved and verified; LOW-01–LOW-04 remain non-blocking follow-ups; `validation_status="not_validated"` unchanged; Phase 11 not started.

---

## 1. Status Definitions

| Status | Meaning |
|---|---|
| **Approved** | Approved by the project owner and reflected in project documentation. |
| **Provisional** | Accepted for documentation/planning or temporary modeling behavior, subject to the stated limits and later review. No engineering values are fixed unless explicitly documented. |
| **Pending Engineering Validation** | Requires further engineering review or verified information before implementation or use as an engineering requirement. |
| **Pending Owner Confirmation** | Requires explicit confirmation from the project owner before the relevant status, scope or decision is changed. |
| **Planned for Later Phase** | Work is deferred to a named later phase; it is not started and is not an active blocker for the current phase. |

---

## 2. Decisions

| ID | Related issue | Decision | Status | Documentation / follow-up |
|---|---|---|---|---|
| D-01 | INV-01 | Official repository directories are `config/`, `data/input/`, `data/synthetic/` and `data/output/`. Old roadmap paths (`data/config/`, `data/sample/`) are superseded. | Approved | Roadmap Phase 06, §5 and dataset specification §2 aligned. No files or directories deleted. |
| D-02 | INV-01 | Canonical configuration names: `config/system_config.example.yaml` is the tracked example/template; `config/system_config.yaml` is the local/effective configuration. Local configuration must not be committed. | Approved | Dataset specification §2/§5 updated. Empty local placeholder `config/system_config.yaml` preserved. |
| D-03 | INV-02 | Generated optimization output filenames use `_YYYYMMDD_HHMMSS_<run_id>` before the extension to avoid same-day and same-second collisions: `optimization_results_YYYYMMDD_HHMMSS_<run_id>.csv` and `optimization_summary_YYYYMMDD_HHMMSS_<run_id>.json`. `<run_id>` is a unique non-empty identifier for one simulation run; CSV and JSON from that simulation must use the same `run_id`, which is also recorded in the summary metadata. The convention also applies to generated scenario/sensitivity output files. | Approved | Roadmap Phase 10/12/13 and dataset specification §8 aligned. |
| D-04 | INV-03 | Terminal SOC configuration schema accepted with policy-specific required keys and validation: `cyclic` requires no terminal value; `minimum` requires `terminal_soc_minimum_kwh`; `target` requires `terminal_soc_target_kwh`; conflicting or missing values are rejected. No engineering values are set. | Provisional | Model §8.11 and dataset specification §5.1/§5.2 aligned. Values remain `null` or supplied by local configuration. |
| D-05 | INV-04 | Separate tolerances with no hidden defaults: ε is the two-stage primary-objective tolerance in RM (`stage2_objective_tolerance_rm`); τ is the post-solve validation residual tolerance in kW (`validation_residual_tolerance_kw`); solver feasibility tolerance is a separate solver-specific parameter whose unit/semantics are defined by the solver and must not be interchanged with ε or τ. If ε is not set, Stage 2 must not be run. If τ is not set, residual validation must not be reported as passed; it must be reported as incomplete/not validated. No numeric values are set and no hidden default may substitute for an unset tolerance. | Provisional | Model §7.2/§12 and dataset specification §5.1/§5.2 aligned. Values remain unset/`null`. |
| D-06 | INV-05 | When `battery.enabled: false`, battery flows are fixed to zero (`P_charge = P_discharge = P_PV_charge = 0`); battery SOC and SOC percentage are reported as `null`; battery terminal SOC constraints are not applied. Reports, exports and dashboard must not interpret disabled battery as SOC zero or convert `null` SOC to zero. | Provisional | Model §8.12, dataset specification §5.2/§6.5/§8.1/§8.2 and roadmap Phase 10/14 aligned. Enabled-battery equations unchanged. |
| D-07 | INV-06 | **Solar Surplus Charging selected for V1 (approved 2026-12-24, MR-02).** PV must serve building load first; battery charging is permitted only from PV surplus after serving building load; no grid battery charging in V1. Solar Allocation Charging was evaluated in Phase 05 and not selected because it allowed grid import to serve load while PV was allocated to charging. Formulation: `PV_load_min = min(L, PV_avail)`, `PV_surplus_max = max(0, PV_avail - L)`, `P_PV,load = PV_load_min`, `0 <= P_PV,charge <= PV_surplus_max`, `P_charge = P_PV,charge`. The common AC modeling boundary remains a temporary assumption; physical topology unverified. | Approved | Formulation incorporated in `docs/04-optimization-model.md` §8.3 and §12; proposal in `docs/phase-05-solar-surplus-charging-proposal.md`; requirements ASM-002/FR-016, scope, architecture and diagrams aligned. |
| D-17 | MR-01 | Approve the corrected electrical energy balance including PV-to-battery power on the supply side: `P_PV,load + P_PV,charge + P_grid + P_discharge = L + P_charge`. Common AC modeling boundary remains a temporary assumption requiring engineering verification. | Approved | Approved by project owner 2026-12-24; incorporated in `docs/04-optimization-model.md` §8.2 and §12.1; MR-01 closed. |
| D-18 | Phase 05 closure | Accept the Phase 05 closure assessment recommendation `READY_TO_CLOSE` and close Phase 05. No technical model decision is changed by this acceptance. ACCEPTED_ASSUMPTION items (D-06, D-08, D-MR-07) and DEFERRED items (D-04, D-05, D-09, D-MR-03 to D-MR-06) remain recorded with their phase/gate and do not block closure. | Approved | Project owner accepted closure 2026-12-24; `docs/phase-05-closure-assessment.md`, `docs/project-status.md`, `PROJECT-ROADMAP.md` aligned; Phase 06 not started. |
| D-19 | Phase 06 acceptance | Accept the Phase 06 corrected synthetic datasets, example configuration, deterministic generator, sample-data assumptions and dataset review; mark Phase 06 Completed. F-01 and F-02 remain resolved. No technical model decision is changed. Deferred/non-blocking items remain tracked for their assigned phases and are not marked tested. | Approved | Project owner accepted Phase 06 on 2026-12-24; `PROJECT-ROADMAP.md`, `docs/project-status.md`, `docs/phase-06-dataset-review.md` aligned; Phase 07 not started. |
| D-20 | Phase 07 review R-04/R-05/R-06 | **R-04 Approved:** V1 daily dataset must cover one full local calendar day in `project.timezone`: first timestamp 00:00 local, last 23:00 local, all 24 records same local date, exact 60-minute spacing, timezone matching project timezone; cross-date rejected; local date/time computed in project timezone, not UTC. **R-05 Approved:** enabled battery `nominal_capacity_kwh` must be >0; zero capacity rejected even with all SOC zero; use `battery.enabled: false` when no battery. **R-06 Approved:** `battery.enabled: false` allows only `terminal_soc_policy: cyclic`; `minimum`/`target` rejected; terminal minimum/target must remain null/omitted when disabled; numeric battery values not required when disabled. R-07 and R-08 remain non-blocking/deferred. | Approved | Project owner approved 2026-12-25; `docs/05-input-dataset-specification.md` updated first; validator and regression tests updated; `docs/phase-07-review.md` records implementation and results; no mathematical model change. |
| D-21 | Phase 07 acceptance | Accept Phase 07 deliverables and closure assessment; mark Phase 07 Completed. R-04/R-05/R-06 remain resolved. R-07 (`max_ac_output_kw` tolerance) and R-08 (`solver_feasibility_tolerance` semantics) remain deferred for later phases and are not marked tested. | Approved | Project owner accepted Phase 07 on 2026-12-25; `docs/phase-07-review.md`, `docs/phase-07-closure-assessment.md`, `docs/project-status.md`, `PROJECT-ROADMAP.md` aligned; Phase 08 not started. |
| D-22 | Phase 08 acceptance | Accept Phase 08 deliverables (`optimization_model.py`, model-construction tests and `docs/optimization-engine.md`) and final technical review `docs/phase-08-final-review.md` (`READY_TO_ACCEPT`); mark Phase 08 Completed. No BLOCKING/HIGH/MEDIUM issues remain. LOW-01–LOW-03 test-coverage improvements, R-07 inverter-limit/tolerance, R-08 solver feasibility tolerance semantics and D-08 common AC bus/physical topology remain open follow-ups; no deferred item is marked complete without evidence. | Approved | Project owner accepted Phase 08 on 2026-12-25; `docs/project-status.md`, `PROJECT-ROADMAP.md`, `docs/project-inventory.md`, `docs/optimization-engine.md` and `docs/phase-08-final-review.md` aligned; Phase 09 remains pending/not started. |
| D-23 | Phase 09 solver decisions and implementation | **HiGHS only for V1;** GLPK rejected. **`highspy` approved** and pinned at `highspy==1.16.1` with `Pyomo==6.11.0`, `numpy==1.26.4`, `PyYAML==6.0.1` in `requirements.txt`. **R-08 resolved:** `solver_feasibility_tolerance: null` means do not set HiGHS tolerance options and use HiGHS defaults; numeric value maps explicitly to `primal_feasibility_tolerance` and `mip_feasibility_tolerance` (verified highspy 1.16.1 range `[1e-10, inf)`), not all solver tolerances. Stage 2 runs only when ε is configured; only `OPTIMAL` accepted; Stage 1 `OPTIMAL` fallback permitted when Stage 2 fails to reach `OPTIMAL` with `complete=False`, `two_stage_complete=False`, `selected_stage="primary"`, `fallback_used=True`, and `Stage2FailureKind` diagnostics. | Approved | Owner decisions approved in Phase 09 design Steps 2–3; `src/optimization/solver.py`, `tests/test_solver.py`, `docs/solver-configuration.md`, `requirements.txt`, validator/tests and aligned docs implemented; 80 tests pass with real HiGHS/highspy 1.16.1 integration; implementation accepted under D-24; Phase 09 Completed; Phase 10 Pending/not started. |
| D-24 | Phase 09 acceptance | Accept Phase 09 solver integration deliverables and final technical review `docs/phase-09-final-review.md` (`READY_TO_ACCEPT`); mark Phase 09 Completed. No BLOCKING/HIGH issue remains. **MEDIUM-01** (Stage 1/Stage 2 model-solution handoff to Phase 10) is a prerequisite for Phase 10. **LOW-01–LOW-03** (solver diagnostic message, additional tests, historical documentation consistency), **R-07** (optional PV inverter limit/tolerance) and **D-08** (common AC bus/physical topology) remain open follow-ups; no deferred/open item is marked complete without evidence. Phase 10 remains Pending. | Approved | Project owner accepted Phase 09 on 2026-12-26; `docs/phase-09-final-review.md`, `docs/project-status.md`, `PROJECT-ROADMAP.md`, `docs/project-inventory.md`, `docs/phase-09-solver-design.md` and `docs/solver-configuration.md` aligned; Phase 10 not started. |
| D-25 | Phase 10 dataset classification | Retain the four classifications documented in `docs/05-input-dataset-specification.md` §7: `synthetic` (generated synthetic data), `historical` (actual recorded historical operational data), `forecast` (forecast data) and `scenario` (hypothetical/scenario-based data). The generic label `real` is not introduced as a separate classification or alias; the implementation must continue rejecting `dataset_type="real"`. No source-code change is authorized or required. | Approved | Owner decision recorded 2026-12-26; `docs/phase-10-results-design.md`, `docs/phase-10-final-review.md`, `docs/project-status.md`, `PROJECT-ROADMAP.md` and `docs/project-inventory.md` aligned; `src/optimization/result_processor.py` already accepts the four documented types and rejects `real`; no source, test, configuration or dataset change. |
| D-26 | Phase 10 acceptance | Accept Phase 10 deliverables (`result_processor.py`, `result_exporter.py`, `tests/test_results.py`, implementation report) and final technical review `docs/phase-10-final-review.md` updated to `READY_TO_ACCEPT`; mark Phase 10 Completed. Phase 09 MEDIUM-01 (accepted-solution handoff) is resolved and verified; final-review MEDIUM-01 (dataset classification `real`) is resolved by D-25. No BLOCKING/HIGH issue remains. LOW-01–LOW-04 remain non-blocking follow-ups. `validation_status="not_validated"` remains unchanged and Phase 11 is not started. | Approved | Project owner acceptance recorded 2026-12-26; `docs/project-status.md`, `PROJECT-ROADMAP.md`, `docs/project-inventory.md`, `docs/decision-log.md`, `docs/phase-10-results-design.md`, `docs/phase-10-final-review.md` and `docs/phase-10-implementation-report.md` aligned; 97 passing tests remain the recorded implementation evidence; no commit/push. |
| D-08 | INV-07 | Keep the common AC bus as a temporary mathematical modeling assumption. Do not activate PV or battery inverter constraints unless verified topology and equipment specifications are provided. | Pending Engineering Validation | Model §3/§8.9/§8.10 and dataset specification §5.2 record the temporary assumption. |
| D-09 | INV-08 | Retain the current AC-side throughput basis `C^deg × (P_charge + P_discharge) × Δt` in the existing formula. Document that `C^deg = 0` is only for initial technical tests and is not evidence that battery cycling has zero cost. Calibration of a non-zero value requires later engineering validation. | Provisional | Model §5.3/§7.1/§10 and dataset specification §5.2 aligned. Formula unchanged. |
| D-10 | INV-09 | Clarify the distinction between nominal battery capacity (`E^max` / `nominal_capacity_kwh`, used as the denominator for SOC% reporting) and the operating SOC range (`E^min` to `E^upper`). Keep the existing SOC% formula `SOC_t / E^max × 100`. | Approved | Model §5.2/§8.5 and dataset specification §5.2 aligned. |
| D-11 | INV-10 | Negative grid tariffs are rejected in V1. | Approved | Dataset specification §6.4 aligned; no opt-in key added. |
| D-12 | INV-11 | Project owner confirmed that no Phase 07 implementation exists outside the known repository. Phase 07 status is **Not Started, 0%**. Issue INV-11 is closed. Phase 07 is not started now; Phase 02–06 precede it per the roadmap. | Approved | Branch inspection evidence is recorded below. Roadmap §8, `docs/project-status.md` and `docs/project-inventory.md` updated; Phase 07 status issue closed. |
| D-13 | INV-12 | README must explain that CHP and AI are future vision/V2 topics, not current V1 scope. | Approved | `README.md` aligned. |
| D-14 | INV-13 | Retain `assets/reference/office-solar-sketch.jpg` as reference material only. It must not be treated as an engineering drawing or evidence of installed equipment; CHP shown in it is a V2/future concept. | Approved | Roadmap Phase 04 and `AGENTS.md` §11 aligned; image preserved unchanged. |
| D-15 | INV-15 | Accept the six additional synthetic profiles as Phase 06 planning: solar surplus charging, solar deficit discharging, SOC limits, battery power limits, time-of-use tariff, and battery disabled. Do not generate actual datasets at this stage. | Approved | Roadmap Phase 06 deliverables list the planned profiles. No synthetic dataset files created. |
| D-16 | INV-14 | Dependency/toolchain documentation, pinning, `.gitignore`, and HiGHS installation are planned for the appropriate later phases (notably Phase 07/09/19). Do not install dependencies now. | Planned for Later Phase | No environment or dependency files changed. |

---

## 3. INV-11 Branch Inspection Evidence

Inspection performed on 2026-12-24 (read-only Git commands; no commit, push, branch creation or deletion):

| Check | Evidence |
|---|---|
| Local branches (`git branch -a -vv`) | Only `main` at commit `4dd6e38` (`docs: add initial README`). |
| Remote-tracking branches | Only `origin/main` at commit `4dd6e38`. |
| All refs (`git show-ref`, `git for-each-ref`) | Only `refs/heads/main` and `refs/remotes/origin/main`, both at `4dd6e38458df4f0d856b9ac4e3a2ea21014b16ef`. |
| Remote heads/tags (`git ls-remote --heads --tags origin`) | Only `refs/heads/main` at `4dd6e38458df4f0d856b9ac4e3a2ea21014b16ef`; no other heads and no tags. |
| Remote HEAD (`git ls-remote --symref origin HEAD`) | Points to `refs/heads/main` at `4dd6e38`. |
| Worktrees (`git worktree list`) | Only the main working directory at `4dd6e38 [main]`. |
| Tags / stashes (`git tag -l`, `git stash list`) | None. |
| Working directories `src/` and `tests/` | Empty; no implementation files or tests present. |

**Conclusion:** No implementation was found in any available local or remote Git branch, tag, worktree or stash. The project owner has confirmed that no Phase 07 implementation exists outside the known repository. Phase 07 status is therefore set to **Not Started, 0%** and INV-11/D-12 is closed. Phase 07 is not started now; Phase 02–06 must be completed first per the roadmap.

---

## 4. Summary of Open / Pending Items

| ID | Status | Pending matter | Required next step |
|---|---|---|---|
| D-04 (INV-03) | Provisional | Terminal SOC configuration has no engineering values; schema is provisional | Confirm schema during Phase 05/06 and supply values only via approved configuration |
| D-05 (INV-04) | Provisional | Tolerance values are unset; Stage 2 blocked without ε; validation cannot pass without τ; no hidden defaults | Approve values/config policy in Phase 05/07; do not reuse τ for ε or solver tolerance |
| D-06 (INV-05) | Provisional | Disabled-battery behavior accepted provisionally; zero flows, null SOC/SOC%, no terminal SOC constraints; reports/dashboard must not show SOC 0 | Confirm implementation details in Phase 05; no output fabrication |
| D-08 (INV-07) | Pending Engineering Validation | Topology, AC/DC boundary, inverter ratings and efficiency scope unverified | Obtain verified engineering information in Phase 03/05 before activating inverter constraints |
| D-09 (INV-08) | Provisional | Degradation cost AC basis retained; non-zero calibration pending | Validate degradation assumptions/cost before economic analysis |
| D-16 (INV-14) | Planned for Later Phase | Dependencies, solver installation and `.gitignore` planned for later phases | Address in approved later phases; no installation now |

**Closed items:**
- **D-07 (INV-06):** closed — Solar Surplus Charging selected for V1 by project owner on 2026-12-24; formulation applied to `docs/04-optimization-model.md`.
- **D-12 (INV-11):** closed — project owner confirmed no Phase 07 implementation exists outside the known repository; Phase 07 status is Not Started (0%).
- **D-17 (MR-01):** closed — electrical energy balance correction approved and applied to `docs/04-optimization-model.md` on 2026-12-24.
- **D-18 (Phase 05 closure):** closed — Phase 05 closure assessment accepted on 2026-12-24; Phase 05 Completed; Phase 06 not started.
- **D-19 (Phase 06 acceptance):** closed — Phase 06 deliverables accepted on 2026-12-24; F-01 and F-02 resolved; Phase 06 Completed; Phase 07 not started.
- **D-20 (Phase 07 review decisions R-04/R-05/R-06):** approved 2026-12-25 — specification, validator and regression tests updated; R-07/R-08 remain deferred; implementation accepted under D-21.
- **D-21 (Phase 07 acceptance):** closed — Phase 07 deliverables and closure accepted on 2026-12-25; Phase 07 Completed; Phase 08 not started.
- **D-22 (Phase 08 acceptance):** closed — Phase 08 deliverables and final technical review accepted on 2026-12-25; Phase 08 Completed; Phase 09 pending/not started.
- **D-23 (Phase 09 solver decisions/implementation):** approved — HiGHS-only V1, `highspy==1.16.1` pinned, R-08 resolved, real solver integration implemented with 80 tests passing; implementation accepted under D-24.
- **D-24 (Phase 09 acceptance):** closed — Phase 09 deliverables and final technical review accepted on 2026-12-26; Phase 09 Completed; MEDIUM-01 is Phase 10 prerequisite; LOW-01–LOW-03, R-07 and D-08 remain open; Phase 10 pending at that time.
- **D-25 (Phase 10 dataset classification):** approved — retain `synthetic`, `historical`, `forecast`, `scenario`; do not introduce or alias `real`; continue rejecting `dataset_type="real"`; no code change required.
- **D-26 (Phase 10 acceptance):** closed — Phase 10 deliverables and final technical review accepted on 2026-12-26; Phase 10 Completed; Phase 09 MEDIUM-01 handoff resolved and verified; final-review MEDIUM-01 dataset classification resolved by D-25; LOW-01–LOW-04 remain non-blocking follow-ups; Phase 11 not started.

### Phase 07 Deferred Items

| Item | Classification | Deferred phase / gate |
|---|---|---|
| R-07 | DEFERRED | Optional `solar.max_ac_output_kw` numerical validation tolerance; no tolerance or hidden default created; keep strict non-exceedance comparison until project owner decision in a later phase. |
| R-08 | RESOLVED (D-23) | Phase 09 owner decision resolves `solver_feasibility_tolerance: null` as “do not set HiGHS tolerance options; use HiGHS defaults”; numeric mapping documented in `docs/solver-configuration.md`; implemented and tested with highspy 1.16.1. |

### Phase 08 Follow-up / Deferred Items

| Item | Classification / severity | Follow-up action |
|---|---|---|
| LOW-01 | Test coverage gap (LOW) | Add explicit assertion for the optional PV inverter constraint equation/bound (`pv_to_load_kw + pv_to_battery_kw <= max_ac_output_kw`); implementation is correct; target Phase 11/16. |
| LOW-02 | Test coverage gap (LOW) | Add regression cases for `initial_soc_kwh > maximum_soc_kwh` and negative SOC bounds; validator checks exist; target Phase 11/16. |
| LOW-03 | Test coverage gap (LOW) | Add explicit assertions for disabled-battery zero degradation parameter and absence of enabled-only parameters; model behavior is correct; target Phase 11/16. |
| R-07 | DEFERRED | Verify optional PV inverter limit/tolerance semantics; strict comparison retained; no hidden numeric tolerance; decision required in a later approved phase. |
| R-08 | RESOLVED (D-23) | `solver_feasibility_tolerance: null` leaves HiGHS tolerance options unset/uses HiGHS defaults; numeric mapping documented in `docs/solver-configuration.md`; implemented and tested with highspy 1.16.1 in Phase 09. |
| D-08 | PENDING ENGINEERING VALIDATION / ACCEPTED ASSUMPTION | Verify common AC bus and physical AC/DC topology, inverter arrangement/boundary and equipment ratings before real-data use or activating inverter constraints. |

### Phase 09 Follow-up / Prerequisite Items

| Item | Classification / severity | Follow-up action |
|---|---|---|
| MEDIUM-01 | RESOLVED (Phase 10, D-26) | Accepted-solution handoff implemented via `OptimizationSolveResult.accepted_solution` and verified in Phase 10 final review (actual solved Stage 1/Stage 2 model selected by outcome; no rebuild/re-solve). |
| LOW-01 | LOW | Improve solver diagnostic messages for non-OPTIMAL outcomes (`INFEASIBLE`, `UNBOUNDED`, `FEASIBLE_NOT_OPTIMAL`, `NO_SOLUTION`); status/termination/runtime already recorded. |
| LOW-02 | LOW | Add targeted tests: real optimal disabled-battery LP solve, additional non-optimal Stage 2 end-to-end statuses, solution-loader failure, direct numeric solver-options mapping assertion. |
| LOW-03 | LOW | Clean stale historical wording in `docs/phase-09-solver-design.md`; current canonical docs already reflect HiGHS-only implementation and tolerance semantics. |
| R-07 | DEFERRED | Optional `solar.max_ac_output_kw` tolerance/inverter limit verification; strict comparison retained; requires future engineering validation. |
| D-08 | PENDING ENGINEERING VALIDATION / ACCEPTED ASSUMPTION | Verify common AC bus, physical AC/DC topology, inverter arrangement/boundary and equipment ratings before real-data use or activating inverter constraints. |

### Phase 10 Follow-up Items

| Item | Classification / severity | Follow-up action |
|---|---|---|
| LOW-01 | LOW — non-blocking | Filesystem error/cleanup robustness: wrap raw `OSError` paths in `ResultExportError` with context and add an injected write/replace failure cleanup test. |
| LOW-02 | LOW — non-blocking | Default-interpreter compatibility: `tests/test_results.py` imports outside the Pyomo guard and fails discovery when Pyomo is absent, while Phase 08/09 tests skip; harden in a later approved phase. |
| LOW-03 | LOW — non-blocking | Strengthen handoff/export invariant guards for manually constructed processed objects and document the caller contract; normal Phase 10 path satisfies invariants. |
| LOW-04 | LOW — non-blocking | Add coverage for filesystem failure cleanup, malformed processed objects, non-finite/missing model values, both outputs disabled with nonexistent directory, default `run_id` generation and exporter metadata revalidation. |

All Phase 10 LOW items are non-blocking and do not prevent Phase 10 acceptance. `validation_status` remains `"not_validated"`; Phase 11 has not started.

### Phase 05 Closure — Carried Items (ACCEPTED_ASSUMPTION / DEFERRED)

| Item | Classification | Carried phase / gate |
|---|---|---|
| D-06 | ACCEPTED_ASSUMPTION | Disabled-battery behavior (zero flows, `null` SOC/SOC%, no terminal SOC constraint, no SOC-0 interpretation); implementation/tests in Phase 07/08/11 with no output fabrication. |
| D-08 | ACCEPTED_ASSUMPTION | Common AC bus is a temporary V1 modeling assumption; physical topology/AC-DC boundary/efficiency scope and inverter arrangement require engineering verification before real-data use or activating inverter constraints. |
| D-MR-07 | ACCEPTED_ASSUMPTION | V1 objective uses energy-only hourly tariff; demand charges/fixed charges/taxes/complex billing excluded; future version or separate approved scope change; actual tariff validation before real-data economics. |
| D-04 | DEFERRED | Terminal SOC configuration values/validation implementation deferred to Phase 06/07; schema keys and bounds remain as documented. |
| D-05 | DEFERRED | Numeric tolerance values deferred to Phase 06/07 configuration; ε (RM), τ (kW) and solver tolerance remain separated with no hidden defaults. |
| D-09 | DEFERRED | Non-zero degradation-cost calibration deferred to engineering/economic validation before real-data claims; zero remains initial tests only. |
| D-MR-03 | DEFERRED | Terminal SOC/disabled-battery validation behavior and tests deferred to Phase 06/07/11. |
| D-MR-04 | DEFERRED | Tolerance governance and any cost-validation tolerance policy implementation deferred to Phase 06/07/11. |
| D-MR-05 | DEFERRED | Degradation-cost calibration deferred to engineering validation before real economic analysis. |
| D-MR-06 | DEFERRED | Inverter constraint activation and parameter mapping depend on verified topology/equipment; V1 keeps inverter constraints inactive. |

Phase 02 deliverables were accepted by the project owner on 2026-12-24. Phase 03 Logical/Reference Architecture and diagrams were accepted by the project owner on 2026-12-24; physical engineering architecture remains unverified. Phase 04 conceptual illustration deliverables were accepted on 2026-12-24. Phase 05 review report, MR-01/MR-02 decisions, model updates and closure assessment were accepted/closed on 2026-12-24. Phase 06 corrected synthetic datasets, example configuration, deterministic generator, assumptions and review were accepted and Phase 06 was marked Completed on 2026-12-24. Phase 07 data loader, validator, automated tests, review and closure assessment were accepted and Phase 07 was marked Completed on 2026-12-25. Phase 08 optimization model construction, model-construction tests, engine documentation and final technical review (`READY_TO_ACCEPT`) were accepted and Phase 08 was marked Completed on 2026-12-25 (D-22). Phase 09 solver integration (`src/optimization/solver.py`, `tests/test_solver.py`, `docs/solver-configuration.md`, pinned `requirements.txt`) has been implemented with real HiGHS/highspy 1.16.1 verification and 80 passing tests, and was accepted and marked Completed on 2026-12-26 (D-24). R-08 is resolved under D-23; MEDIUM-01 was a prerequisite for Phase 10 and is resolved there; LOW-01–LOW-03, R-07 and D-08 remain open follow-ups. Phase 10 results processing/export was implemented with 97 passing tests, owner decision D-25 confirmed the four documented dataset classifications and rejection of `real`, and Phase 10 was accepted and marked Completed on 2026-12-26 (D-26). LOW-01–LOW-04 remain non-blocking Phase 10 follow-ups; Phase 11 is not started.
