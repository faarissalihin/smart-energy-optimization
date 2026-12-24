# Project Decision Log

**Document:** `docs/decision-log.md`  
**Last updated:** 2026-12-24  
**Scope:** Project-level decisions arising from the Phase 01 follow-up review (INV-01 to INV-15).  
**Authority:** Records decisions communicated by the project owner; unresolved matters remain pending and must not be treated as approved engineering specifications.  
**Phase 01 status:** Completed — accepted by project owner on 2026-12-24.  
**Phase 02 status:** Completed — accepted by project owner on 2026-12-24.  
**Phase 03 status:** Completed — Logical/Reference Architecture and diagrams accepted by project owner on 2026-12-24; physical engineering architecture not verified.  
**Phase 04 status:** Completed — conceptual illustration deliverables accepted by project owner on 2026-12-24.  
**Phase 05 status:** Pending Review — mathematical model review report created; MR-01 energy-balance correction and Solar Allocation vs Solar Surplus policy decision awaiting project owner approval. Phase 06 has not started.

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
| D-07 | INV-06 | Keep both interpretations for comparison in Phase 05: **Solar Allocation Charging** (current `P_charge = P_PV_charge` allocation formulation) and **Solar Surplus Charging** (charging only from PV remaining after serving building load). **Modeling limitation:** Solar Allocation Charging is an accounting allocation of available PV energy to battery charging; it does not physically trace individual electrons or guarantee charging only from PV surplus after serving building demand, and grid import may serve building demand while available PV is allocated to battery charging. "Solar-only charging" describes the current model allocation constraint, not a verified physical charging topology or guaranteed solar-surplus operating strategy. Phase 05 structural comparison is recorded in `docs/mathematical-model-review.md` §8; final V1 charging policy selection remains pending project owner decision. Do not change the mathematical formulation now. | Pending Engineering Validation | Model §8.3, roadmap Phase 05, requirements ASM-002/FR-016, scope/architecture, Phase 05 review report and decision log record the limitation and comparison. |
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
| D-07 (INV-06) | Pending Engineering Validation | Solar Allocation Charging is an accounting allocation, not physical electron tracing or guaranteed PV-surplus charging; grid import may serve load while PV is allocated to charging. Phase 05 structural comparison recorded in `docs/mathematical-model-review.md` §8; final policy not yet selected | Project owner selects final V1 charging policy before model update/formula change |
| D-08 (INV-07) | Pending Engineering Validation | Topology, AC/DC boundary, inverter ratings and efficiency scope unverified | Obtain verified engineering information in Phase 03/05 before activating inverter constraints |
| D-09 (INV-08) | Provisional | Degradation cost AC basis retained; non-zero calibration pending | Validate degradation assumptions/cost before economic analysis |
| D-16 (INV-14) | Planned for Later Phase | Dependencies, solver installation and `.gitignore` planned for later phases | Address in approved later phases; no installation now |

**Closed item:** D-12 (INV-11) is closed. The project owner confirmed no Phase 07 implementation exists outside the known repository; Phase 07 status is Not Started (0%).

Phase 02 deliverables were accepted by the project owner on 2026-12-24. Phase 03 Logical/Reference Architecture and diagrams were accepted by the project owner on 2026-12-24; physical engineering architecture remains unverified. Phase 04 conceptual illustration deliverables were accepted on 2026-12-24. Phase 05 review report has been created and awaits project owner decisions/approval; `docs/04-optimization-model.md` has not been modified and Phase 06 has not started.
