# Phase 11 — Track 1 PoC Software and Model Verification Acceptance Criteria Design

**Document:** `docs/phase-11-track-1-acceptance-design.md`\
**Step:** 17 — Track 1 PoC Acceptance Criteria Design\
**Date:** 2026-12-26\
**Mode:** Read-only design assessment; no existing files, source, tests, configuration, datasets or outputs modified; no acceptance criteria implemented; no acceptance granted\
**Authority:** Owner decisions D-28 (V1 positioned as Simulation-Based Engineering Proof of Concept), D-29 (Phase 11 split into independent Track 1 and Track 2 acceptance tracks, approved with modifications), D-30 (D-27 unchanged; OD-3 keys remain null/not approved; non-production test/diagnostic treatment), D-31 (EV-01–EV-11 deferred future real-building pathway), D-32 (documentation authorization), D-33 (continued PoC planning only; Phase 12 NOT_STARTED)\
**Authoritative references reviewed:** `docs/decision-log.md`; `docs/project-scope-owner-decision-record.md`; `README.md`; `docs/project-status.md`; `PROJECT-ROADMAP.md`; `docs/phase-11-verification-design.md`; `docs/phase-11-final-technical-review.md`; `docs/phase-11-step-6g-final-independent-review.md`; `docs/phase-11-od3-calibration-protocol.md`; `docs/model-verification-report.md`; `docs/phase-11-implementation-report.md`\
**Document status:** Owner-approved Track 1 governance design (D-34, 2026-12-26); T1D-03–T1D-10 governance decisions approved (D-36–D-43); T1D-02 assessment authorization deferred under D-35 and later separately authorized by owner for Step 20; **Track 1 PoC ACCEPTED under D-44 (2026-12-26) for simulation-based PoC scope only** — all criteria T1-01–T1-17 SATISFIED; owner self-review not independent review, limitation accepted under D-37; production Phase 11 NOT_ACCEPTED; OD-3 NOT_CALIBRATED and four keys `null`/NOT_APPROVED; Track 2 deferred; Phase 12 NOT_STARTED/unauthorized

---

## 1. Scope and Governance

### 1.1 Purpose

This document proposes formal, objective acceptance criteria for **Track 1 — PoC Software and Model Verification** under D-29, so that the simulation-based engineering proof of concept can later be assessed and, if the owner decides, accepted independently of real-building calibration and physical/engineering validation.

It defines *how* Track 1 could be assessed. It does **not**:

- implement acceptance criteria, status fields or assessment tooling;
- execute an acceptance assessment or grant Track 1 acceptance;
- change Phase 11 production verification requirements or `docs/phase-11-verification-design.md`;
- modify D-27, D-28 to D-33, or any existing owner decision;
- assign or approve numeric OD-3 tolerance values;
- permit synthetic/test-only fixtures to count as production calibration evidence;
- start Phase 12 or any later phase;
- claim real-building calibration, physical/engineering validation, measured savings or production readiness.

### 1.2 Track 1 scope

Track 1 covers the following, within documented assumptions and clearly labeled non-production/simulated scope:

1. Conceptual and mathematical model correctness within documented assumptions (category A).
2. Software implementation correctness across loader, validator, model construction, solver integration, result processing/export and verification implementation (category B).
3. Pyomo model construction and constraint verification.
4. HiGHS solver integration, status/outcome handling and Stage 1/Stage 2 workflow behavior.
5. Energy balance and operational constraint tests, including battery-enabled and battery-disabled configurations.
6. PV surplus and curtailment behavior under the approved Solar Surplus Charging formulation.
7. Stage 1 and Stage 2 objective handling, including the configured Stage 2 ε limit (as a model parameter, not an OD-3 tolerance).
8. Result processing and export correctness, preserving `validation_status="not_validated"` and separate Phase 11 verification reporting.
9. Synthetic and appropriately documented illustrative/open-data simulation-based evaluation (category C), clearly labeled as simulated/modeled and not as actual building measurements.

### 1.3 Out of Track 1 scope

Track 1 does **not** cover or establish:

- OD-3 production numerical tolerance calibration or approval (all four keys remain `null`/unapproved);
- real-building calibration (category D);
- physical topology, installed equipment, inverter arrangement, meter boundaries, protection, safety or engineering validation (category E);
- measured building performance, measured/guaranteed savings or payback;
- production `PASSED` verification reports or production readiness;
- Stage A–F/EV-01–EV-11 evidence acquisition or data governance authorization;
- Phase 12 scenario-comparison deliverables or later-phase implementation.

### 1.4 Governing principles

- **Independence from production status:** Track 1 status is a separate governance/acceptance record and must never reuse, overwrite or alter the production Phase 11 verification report status (`PASSED`/`FAILED`/`NOT_RUN`) or Phase 10 `validation_status="not_validated"`.
- **No implication across tracks:** Track 1 acceptance must not imply Track 2 acceptance, OD-3 production calibration/approval, real-building calibration, physical/engineering validation, production readiness or measured savings. Track 1 acceptance means only that PoC software/model verification and simulation-based evaluation evidence satisfied the approved Track 1 criteria.
- **OD-3 preservation:** D-27 remains unchanged; all four OD-3 keys remain `null` and unapproved; production verification remains fail-closed (`NOT_RUN`) when required tolerances are unavailable; no synthetic data or test-only fixture may be used to claim production calibration; original Phase 11 production acceptance requirements are not weakened.
- **Evidence honesty:** Automated software tests, mathematical review, simulation results and documentation are distinct evidence types; none may be represented as evidence of a type it is not. Passing tests or solver `OPTIMAL` status alone are not sufficient proof of correctness or acceptance.
- **Conditional realism:** Deferred assumptions (D-08/INV-07 common AC bus/topology, R-07 inverter limit/tolerance, D-09 degradation basis/calibration, D-MR-07 energy-only billing) remain explicit limitations; Track 1 must not assert physical validity.

---

## 2. Proposed Acceptance Status Model

### 2.1 Separation from existing verification statuses

| Status domain | Values / semantics | Owner/use |
|---|---|---|
| Production Phase 11 verification report (existing; unchanged) | `PASSED`, `FAILED`, `NOT_RUN` overall; check-level `NOT_APPLICABLE`; precedence `FAILED` > `NOT_RUN` > `PASSED`; fail-closed when required tolerance null | Runtime verification evidence only; production `PASSED` remains blocked by null OD-3 production values and unchanged acceptance requirements |
| Phase 10 result export (existing; unchanged) | `validation_status="not_validated"` | Unchanged by Track 1; no mapping from Track 1 status |
| **Track 1 acceptance status (proposed)** | `NOT_ASSESSED`, `IN_REVIEW`, `ACCEPTED`, `ACCEPTED_WITH_CONDITIONS`, `REJECTED`, `DEFERRED` | Separate governance/acceptance record for PoC software/model verification only |
| **Track 2 acceptance status (proposed separate future record)** | Deferred/not accepted; governed by D-27/EV pathway | Real-building calibration and physical/engineering validation; not implied by Track 1 |

### 2.2 Proposed Track 1 acceptance status definitions

- **`NOT_ASSESSED`:** No formal Track 1 assessment has been performed against the approved criteria. This was the state at design approval; Track 1 is now **ACCEPTED** under D-44 (2026-12-26) after assessment and owner self-review.
- **`IN_REVIEW`:** Evidence package has been assembled and submitted for assessment/review under an owner-authorized process; no outcome yet.
- **`ACCEPTED`:** All required Track 1 criteria are `SATISFIED` (or `NOT_APPLICABLE` with approved rationale), evidence package and independent/separate review are complete, no open blocking finding remains, and the owner records explicit Track 1 acceptance under a new decision. **Scope-limited to PoC software/model verification and simulation-based evaluation only.** *(Applied in D-44: owner self-review completed with explicit disclosure; limitation explicitly accepted under D-37 on 2026-12-26; owner accepted Track 1 PoC under D-44.)*
- **`ACCEPTED_WITH_CONDITIONS`:** Criteria satisfied except for explicitly recorded non-blocking conditions that the owner accepts in writing with owners and resolution expectations; conditions must not waive mandatory governance/OD-3 restrictions or imply Track 2 acceptance. Requires explicit owner decision.
- **`REJECTED`:** At least one required criterion is `NOT_SATISFIED` and not resolved; owner records rejection with reasons.
- **`DEFERRED`:** Assessment is paused/postponed by owner decision; not accepted.

No status is granted automatically by test execution, solver success, document preparation or this design. Status transitions and decisions must be recorded in `docs/decision-log.md` under new decision IDs when owner-authorized.

### 2.3 Per-criterion evaluation outcomes

Each criterion in §3 receives one outcome during a future assessment:

- **`SATISFIED`:** Required evidence exists, is traceable/verified and meets the pass condition.
- **`NOT_SATISFIED`:** Evidence is missing, invalid, contradictory or fails the pass condition.
- **`NOT_EVALUATED`:** Not assessed yet; **never** treated as pass.
- **`NOT_APPLICABLE`:** Only where the criterion explicitly permits it and rationale is recorded and approved; mandatory governance/correctness criteria cannot be marked N/A to avoid assessment.

### 2.4 Non-implication statement (mandatory wording)

Any future Track 1 acceptance record must carry wording equivalent to:

> Track 1 — PoC Software and Model Verification acceptance applies only to conceptual/mathematical model correctness within documented assumptions, software/solver verification and simulation-based evaluation using synthetic/documented illustrative/open data. It does not establish or imply OD-3 production calibration, real-building calibration, physical or engineering validation, production readiness, or measured energy/cost savings. OD-3 calibration remains NOT_CALIBRATED; numeric tolerances remain NOT_APPROVED (all four keys `null`); Track 2 remains deferred/not accepted; Phase 12 remains NOT_STARTED.

---

## 3. Acceptance Criteria Matrix

### 3.1 Evidence-type legend

- **TEST:** Automated software/model/solver/verification tests (unit, integration, regression, negative/boundary, real-HiGHS).
- **MATH:** Mathematical/specification review and equation/unit/assumption traceability.
- **SIM:** Simulation/demonstration results using synthetic or documented illustrative/open data, clearly labeled simulated/modeled.
- **DOC:** Documentation, decision records, evidence register, review report and non-claim/limitation statements.

All criteria are **mandatory (required)** for Track 1 unless explicitly marked optional/NA. Mandatory criteria cannot be waived; only the explicitly allowed NA conditions apply.

### 3.2 Criteria table

| ID | Evidence type | Criterion and description | Required evidence | Verification method | Pass condition | Fail condition | Not-applicable condition | Known limitations |
|---|---|---|---|---|---|---|---|---|
| **T1-01** | MATH | **Conceptual/mathematical model correctness within documented assumptions.** V1 equations, units, variables, objective and constraints are internally consistent and traceable to the approved model/specification; assumptions and limitations are explicit. | Approved model/specification references (`docs/04-optimization-model.md`, `docs/05-input-dataset-specification.md`); mathematical review record; assumption register/decision references (D-04–D-09, D-17, D-MR-07); unit/parameter mapping. | Independent/separate mathematical review and document inspection; traceability check from equations to model/tests; no formula changes without approved decision. | Equations/units consistent; assumptions/limitations explicit; no unresolved mathematical correctness defect; approved formulas unchanged or changed only via approved decision. | Contradictory equations/units; undocumented formula/assumption change; missing assumption boundaries; unresolved correctness defect. | Never N/A (core Track 1 criterion). | Physical topology/tariff/billing/degradation assumptions remain unverified/limitations; model correctness is conceptual/mathematical only. |
| **T1-02** | DOC/MATH | **Requirements, scope and traceability.** V1 requirements/scope and model/specification map to implementation modules, checks and evidence; scope matches D-28–D-33 and excludes V2/excluded features. | Requirements/scope docs; traceability matrix/evidence register mapping requirement/model item to implementation/tests/review; scope/positioning docs. | Document inspection and traceability audit; reviewer checks no excluded features or unapproved scope changes. | Complete traceability for all V1 in-scope requirements; scope consistent with approved decisions; no undocumented feature/scope change. | Missing/contradictory traceability; in-scope requirement unaccounted; excluded/V2 or unauthorized scope implemented/claimed. | Never N/A. | Open follow-ups (R-07, D-08, LOW items) may remain documented deferred items; not required to be resolved for Track 1 if explicitly scoped as limitations/deferred and not claimed as implemented. |
| **T1-03** | TEST/DOC | **Input loading, configuration and validation correctness.** CSV/YAML loading and validation enforce schema, timestamps/timezone/interval, missing/duplicate/invalid data rejection, tolerance schema (null allowed, invalid rejected) and dataset classification rules (D-25; `real` rejected). | Automated tests/results for loader/validator; schema/spec references; test environment/versions; negative/boundary test evidence. | Execute/review automated test suite; review test coverage of valid/invalid/missing/duplicate/interval/config cases. | Tests pass reproducibly; invalid inputs rejected explicitly; no silent zero fill/fabricated data; schema/classification behavior matches spec. | Failing/missing critical tests; silent data mutation; invalid inputs accepted; classification inconsistency. | Never N/A. | Synthetic/illustrative data only; no real-building data validation evidence. |
| **T1-04** | MATH/TEST | **Pyomo model construction and constraint implementation.** Model construction matches approved equations/constraints: MR-01 energy balance, Solar Surplus PV allocation, battery SOC/limits/exclusivity/terminal policies, grid import/no export, disabled-battery behavior, objective/Stage 2 cost limit as applicable. | Model source inspection; model-construction automated tests; equation-to-code traceability; real-HiGHS integration tests. | Code inspection + automated tests; compare formulations/units/parameters to approved spec; test enabled/disabled battery and policies. | Implementation matches spec; all documented constraints/objective present; tests pass including boundary/disabled-battery cases; no undocumented constraints/variables or constraint weakening. | Missing/altered constraint not approved; unit mismatch; tests fail; undocumented model behavior. | Never N/A. | Optional inverter limit remains inactive/deferred (R-07); common AC bus assumption (D-08) not physically verified; degradation cost calibration deferred (D-09); no physical feasibility claim. |
| **T1-05** | TEST/DOC | **HiGHS solver integration and outcome handling.** HiGHS-only integration correctly reports availability/version/status/termination/runtime/diagnostics; accepts only `OPTIMAL` dispatch results; handles infeasible/unbounded/non-optimal/unavailable/solver-error outcomes explicitly; Stage 1 fallback/ε gating behaves as approved. | Automated solver tests (unit + real HiGHS integration) and recorded results; solver configuration/version docs; outcome matrix evidence. | Review/execute solver test evidence; inspect status mapping/fallback paths; verify no silent solver switch/tolerance substitution. | Real HiGHS integration verified in recorded environment; statuses/outcomes handled per spec; non-optimal/invalid results never treated as valid dispatch; fallback/ε rules match D-23/D-05. | Mock-only claims substituted for required real integration; statuses misclassified; solver errors presented as valid; unapproved solver/fallback; ε hidden default. | Never N/A. | Solver availability depends on environment; numerical values/OD-3 remain unapproved; solver `OPTIMAL` is not correctness/calibration proof. |
| **T1-06** | TEST/MATH/DOC | **Independent verification engine correctness and fail-closed behavior.** Phase 11 verification implements all approved check IDs with independent plain-Python residual computation (no rebuild/re-solve, no constraint-body reuse), correct units/tolerance-key separation, status precedence `FAILED` > `NOT_RUN` > `PASSED`, `NOT_APPLICABLE` handling and null-tolerance fail-closed behavior. | Verification source/design; 41-check implementation coverage mapping; automated Phase 11 tests (boundary/mutation/malformed/missing/invalid cases); independent technical review record. | Code/design inspection and automated test review; verify check IDs, equations/units, precedence, no-rebuild guard and fail-closed tolerance gating. | All approved checks implemented and mapped; unit/tolerance separation correct; fail-closed behavior verified; no false `PASSED` path; prior blocking/medium findings resolved within documented scope. | Missing/incorrect check; unit/tolerance substitution; false `PASSED`; rebuild/re-solve during verification; unresolved blocking correctness finding. | Never N/A. | WF-05 monitors current-thread Python entry points only (not other threads/native/subprocess/unmonitored wrappers); EA-05 reconciles in-memory processed fields only, excluding serialized exports/non-model metadata; Stage 1 dispatch/objective not independently recomputed in two-stage mode; production OD-3 values remain null. |
| **T1-07** | TEST/SIM | **Energy balance and operational constraint verification tests.** Independent verification demonstrates correct PASS/FAIL/NOT_RUN/NA behavior for energy balance, PV allocation/Solar Surplus, grid import/no export, battery limits/SOC/mode/terminal policy, objective/cost/energy accounting, using clearly labeled test-only tolerance fixtures where needed. | Automated verification tests covering each check group with mutations/boundaries and real/manual compliant cases; test-only fixture configuration clearly labeled non-production; recorded test outputs. | Execute/review test suite and evidence; confirm test-only tolerances isolated from production config; verify expected statuses/residuals. | Tests pass reproducibly; compliant cases pass under test-only fixtures; violations mutate to `FAILED`; missing tolerances/references yield `NOT_RUN`; no production OD-3 values configured/claimed. | Failing tests; false PASS/FAIL; hidden defaults; test-only fixture used as production calibration evidence; missing critical check coverage. | Never N/A. | All tolerance-dependent PASSED test results are diagnostic/software-test evidence only; production example config remains null/`NOT_RUN`; no real-building measurement validation. |
| **T1-08** | TEST/SIM | **Battery-enabled and battery-disabled scenarios.** Correct model, solver, verification and result behavior for enabled battery (SOC bounds/transition/policies, charge/discharge exclusivity/limits, terminal policies) and disabled battery (fixed-zero flows, null SOC/SOC%, no terminal constraints, `NOT_APPLICABLE` checks, no SOC-0 misinterpretation). | Automated/model/result/verification tests for enabled/disabled cases; simulation examples as applicable; spec/decision D-06/D-20 references. | Automated tests + scenario evidence review; confirm disabled null semantics through processing/export and verification. | Both enabled and disabled cases behave per approved spec/D-06/D-20; tests/scenarios pass with correct NA/null behavior. | Disabled battery reported as 0 SOC or active; enabled constraints missing; inconsistent behavior between model/result/verifier. | Never N/A (Track 1 scope explicitly includes both). | Synthetic/illustrative battery parameters only; no installed-battery or site data validation. |
| **T1-09** | TEST/SIM/MATH | **PV surplus and curtailment behavior.** Solar Surplus Charging is correctly implemented and verified: PV serves load first, battery charges only from PV surplus, no grid charging, surplus no-grid/discharge restriction, curtailment objective/accounting and Stage 2 separation behave as approved. | Mathematical reference (`docs/04`), model/verifier tests for PV-01–PV-04, SC-01/SC-02, NG-01, OBJ-05, EA checks; synthetic surplus/deficit/curtailment scenario evidence. | Review/execute tests and scenario evidence; verify PV allocation/priority and curtailment objective under two-stage flow. | Tests/scenarios pass; surplus rules and curtailment reconciliation match approved formulas/units; no grid charging or misallocated PV surplus. | PV allocation/charging rule violated; curtailment compared using wrong objective/unit/tolerance; missing coverage of surplus/curtailment. | Never N/A. | Mathematical/accounting verification only; no verified physical PV/inverter/meter topology; synthetic PV/tariff profiles are illustrative. |
| **T1-10** | TEST/MATH | **Stage 1 and Stage 2 objective handling.** Stage 1-only, two-stage optimal, Stage 1 fallback and disabled-battery workflows are correctly handled; Stage 2 ε gate and primary-cost limit (`OBJ-04`) are correctly separated from Stage 2 curtailment objective (`OBJ-05`) and from OD-3 tolerances; accepted handoff is correct. | Solver/verification automated tests including real HiGHS Stage 1-only/two-stage/fallback; recorded metadata diagnostics; math/design references (D-05, D-23, OBJ-03–OBJ-05). | Execute/review tests; inspect stage handoff/status metadata/objective checks; verify ε used only as configured Stage 2 limit (not OD-3 tolerance). | All workflows behave per approved rules; ε gate enforced; objectives/curtailment reconciled with correct units/tolerances; Stage 1 fallback valid; no hidden defaults. | Stage 2 runs without ε; wrong objective/stage compared; curtailment/RM tolerance confusion; fallback misreported; handoff mismatch. | Stage 2-specific checks are N/A in Stage 1-only scenario, but two-stage coverage is mandatory for Track 1 acceptance. | Stage 1 dispatch/objective is not independently recomputed in two-stage mode; recorded Stage 1 objective metadata used for `OBJ-04`; test scenario coverage is synthetic, not real-building. |
| **T1-11** | TEST/DOC | **Result processing and export correctness.** Results extraction/export produces schema-compliant CSV/JSON with correct calculations, rounding/nulls, run metadata, output flags/no-overwrite and preserved `validation_status="not_validated"`; disabled battery nulls preserved. | Automated result-processing/export tests and recorded results; output schemas/spec (`docs/05`); sample/exclusion evidence. | Execute/review tests; inspect schemas/rounding/metadata/error handling; confirm no fabricated values on solver failure and no verification-status injection. | Tests pass; exported values traceable to model/documented calculations; schema/rounding/null/export rules correct; `validation_status="not_validated"` preserved; no fabricated output on failed solver. | Schema/value errors; fabricated values; `validation_status` changed; serialization corruption; unapproved output changes. | Never N/A. | Phase 10 `validation_status` remains `"not_validated"`; serialized export verification is outside EA-05 scope; no production output/real-data claims. |
| **T1-12** | SIM/DOC | **Simulation-based performance evaluation evidence (category C).** Documented simulation demonstrations use synthetic or appropriately documented illustrative/open data with traceable provenance, explicit scenarios/configurations, reproducible commands/environment, clear simulated/modeled labels and no real-building/measured-savings claim. | Simulation scenario register with dataset provenance/classification (D-25), config, solver/version, outputs/results, assumptions/limitations; at least a documented baseline/optimized demonstration and coverage of PV surplus/curtailment, battery enabled/disabled and tariff variation (as appropriate); reproducibility record. | Review scenario evidence/reproducibility; verify dataset labels/provenance and that interpretation matches simulated scope; confirm only existing authorized evidence used. | Evidence demonstrates modeled behavior under documented assumptions; datasets correctly labeled/provenanced; reproducible; no misrepresentation of simulated outputs as measured/real-building performance. | Missing/unreproducible simulation evidence; unlabeled/misrepresented data; unsupported savings/performance claim; use of unauthorized real data. | Never N/A for Track 1 acceptance if category C evaluation is claimed. | Phase 12 scenario comparison/sensitivity/dashboard not started/not required here; limited scenario set does not validate real building, actual tariff or equipment; open-data provenance rules require owner decision (§8). |
| **T1-13** | TEST/DOC | **Reproducible software test evidence and environment record.** Full relevant automated test suite is executed and recorded with command, environment/package versions, exact counts (executed/passed/failed/skipped), results and warnings; no meaningful failure/skip hidden; real HiGHS integration present; tests are not misrepresented as production calibration. | Test report/logs, environment/version record (`docs/solver-configuration.md`, `requirements.txt`), source/test revision or working-tree reference, test command and output. | Review test evidence and, where authorized, independently rerun the suite in the documented environment; verify counts/warnings and skips. | Fresh, reproducible recorded run covering all relevant tests; no unexplained failures/skips; environment/versions documented; results consistent with review evidence. | Stale/unreproducible claims; failing/skipped tests misreported; mock-only claims for required real-solver cases; environment undocumented. | Never N/A. | Prior recorded 141 passing tests (44 Phase 11) are historical evidence, not a fresh Track 1 assessment; intentional Pyomo mutation warnings may remain visible; no tests were run in Step 17. |
| **T1-14** | DOC | **Documentation consistency, limitations and non-claims.** README/status/roadmap/verification docs consistently state official PoC positioning, A–E boundaries, Track 1/Track 2 separation, deferred assumptions, non-claims and current statuses; no document claims actual-building validation, measured savings or Track 1 acceptance prematurely. | Current README/status/roadmap/scope/verification docs; cross-document consistency review; A–E claim checklist. | Documentation audit against D-28–D-33 and §3 consistency rules; reviewer records any contradiction. | No active contradiction; A/B/C supported scope vs D/E deferred clearly stated; non-claims explicit; current statuses (D-27 approved, OD-3 not calibrated, tolerances not approved, production Phase 11 not accepted, Track 1 PoC accepted under D-44, Phase 12 not started) preserved. | Claims of real-building calibration/validation/savings/production readiness; missing limitation/boundary; contradictory status; premature Track 1 acceptance claim. | Never N/A. | Historical reports may retain earlier phase-state wording as historical records if clearly distinguishable; unresolved contradictions must be recorded, not silently ignored. |
| **T1-15** | TEST/DOC | **OD-3 governance compliance and non-production tolerance isolation.** D-27 is unchanged; all four OD-3 keys remain explicitly `null`; production verification fails closed (`NOT_RUN`) without approved values; test-only/diagnostic tolerance fixtures are clearly labeled and excluded from production config/claims; no synthetic/open/test evidence is presented as production calibration. | Current decision log, OD-3 protocol, example config inspection, production verification fail-closed test/evidence, test-only fixture labeling/report documentation. | Inspect config/decisions/test setup/docs; verify null keys and fail-closed behavior; verify no production numeric tolerance/calibration claim. | D-27 unchanged; all four keys null/unapproved; production verification fail-closed; test-only fixtures isolated/labeled; no production calibration claim. | Non-null unapproved OD-3 key; weakened OD-3 requirement; test fixture used as production value/evidence; production `PASSED` claimed despite null tolerances. | Never N/A (mandatory governance criterion). | No OD-3 calibration authorized in Track 1; future OD-3 values require D-27 evidence/calibration and explicit owner approval outside Track 1. |
| **T1-16** | DOC | **Track 2 boundary and non-implication controls.** Documentation/records explicitly state Track 1 does not imply Track 2, real-building calibration, physical/engineering validation, production readiness or measured savings; Track 2/EV-01–EV-11 remain deferred and unchanged. | Current scope/status/roadmap/decision records; Track 2 boundary wording; EV plan/Stage A worksheet reference. | Document/record audit against D-29/D-31/D-33 and §7 boundary. | Separation explicit everywhere Track 1 is reported; Track 2 retained as future/deferred pathway without weakened requirements; no implied extrapolation. | Track 1 accepted wording implies real-building/production validation; Track 2 requirements deleted/weakened; EV plan altered without authorization. | Never N/A. | Track 2 evidence not collected/assessed; Stage A worksheet remains uncompleted/`REQUIRES_CONFIRMATION`; no data acquisition/external contact authorized. |
| **T1-17** | DOC | **Evidence package completeness, traceability and independent/separate review.** A single evidence register links each criterion to evidence, outcome, reviewer and limitations; blocking findings are closed; a separate review (distinct from evidence producer where feasible) records consistency/independence limitations. | Evidence register; evidence artifacts indexed with paths/IDs/versions/dates; review report; findings/closure log; owner decision record where applicable. | Audit evidence register against matrix; review report and closure verification; assess reviewer independence/conflict disclosure. | Every required criterion has traceable evidence/outcome; all blocking findings closed; separate review completed; any independence limitation explicitly disclosed/accepted by owner. | Missing evidence mapping; unclosed blocking finding; self-asserted acceptance without review; undisclosed conflict/independence limitation. | Never N/A. | For a single owner/developer, full organizational independence may be unavailable; owner must decide acceptable review standard (§8) and disclose limitation. |

### 3.3 Minimum coverage expectations behind the criteria

Criterion evidence must collectively include (without replacing the pass/fail conditions above):

- **Automated software tests:** unit/negative/boundary tests across loader/validator/model/solver/results/verification; real HiGHS integration for Stage 1-only, two-stage optimal, Stage 1 fallback and battery-disabled workflows.
- **Mathematical review:** equations/units/assumptions and objective/constraint traceability, including MR-01, Solar Surplus, SOC/terminal policies and Stage 2 ε separation.
- **Simulation evidence:** clearly labeled synthetic/illustrative/open-data simulation results demonstrating category C; not required to be a full Phase 12 scenario-comparison deliverable.
- **Documentation evidence:** approved model/spec decisions, limitations, non-claims, OD-3 governance records and evidence register/review record.

The recorded 141 passing tests (44 Phase 11) are necessary implementation evidence but **not sufficient** for Track 1 acceptance: they do not by themselves constitute a fresh reproducible run, independent/separate Track 1 assessment, evidence register, simulation-demonstration package, mathematical-review closure or owner acceptance decision.

---

## 4. Evidence Requirements

### 4.1 Evidence register (proposed)

A future Track 1 assessment must maintain a register with, at minimum:

| Field | Requirement |
|---|---|
| Evidence ID / criterion ID | Unique mapping to every criterion; one criterion may reference multiple evidence items. |
| Evidence type | `TEST`, `MATH`, `SIM` or `DOC`; mixed evidence must list each type separately. |
| Artifact reference | File path(s), report/command/test name, output location (without adding unapproved production outputs) and version/revision/working-tree reference where available. |
| Scope and environment | What was assessed, package/Python/solver versions, OS/hardware where relevant, configuration used. |
| Classification | Dataset/model classification and label (synthetic/illustrative/open/scenario; non-production test-only fixture); no real-building claim unless separately authorized Track 2 evidence. |
| Reproducibility | Command/procedure, inputs/configs, expected vs observed result, date/producer. |
| Outcome and limitations | Criterion outcome (`SATISFIED`/`NOT_SATISFIED`/`NOT_EVALUATED`/`NOT_APPLICABLE`), rationale, known limitations and follow-ups. |

### 4.2 Evidence quality rules

- Evidence must be **traceable** to the criterion and the approved model/requirements; no unsupported summaries or unlinked claims.
- Evidence must be **reproducible** in the documented environment; recorded test counts/results must match actual runs; skips/failures/warnings reported honestly.
- Evidence must be **scoped**: test-only tolerance fixtures and simulated outputs must be labeled non-production; no test/synthetic evidence may be recorded as OD-3 calibration or real-building evidence.
- Evidence must preserve **historical integrity**: existing reports remain unchanged; new assessment findings are recorded separately; no silent rewriting of earlier results.
- Evidence does not require production OD-3 numeric values; it must preserve all four as `null` and demonstrate production fail-closed behavior where relevant.

### 4.3 Evidence package minimum contents

1. Evidence register covering T1-01 to T1-17.
2. Mathematical review/traceability record.
3. Source/test inspection and reproducible full-suite test report with environment and counts.
4. Verification check coverage mapping and test-only fixture labeling statement.
5. Simulation demonstration evidence with dataset provenance/labels/config/results.
6. Documentation consistency/non-claim audit.
7. OD-3 governance compliance check (D-27 unchanged; four keys null).
8. Separate review report with findings/closure log and independence/conflict disclosure.
9. Owner acceptance decision record (only if/when owner decides to accept; not created by this design).

---

## 5. Acceptance Decision Rules

### 5.1 Preconditions for starting a Track 1 assessment

- Owner has approved this design (or an amended version) and explicitly authorized the Track 1 assessment/evidence work under a new decision.
- Scope, criteria and evidence format are frozen for the assessment; any change requires owner approval and re-assessment impact analysis.
- No production OD-3 calibration/numeric approval or real-building data acquisition is inferred.

### 5.2 Decision rules

1. **`NOT_EVALUATED` never counts as pass.** All required criteria must have a recorded outcome.
2. **`ACCEPTED`** requires: every mandatory criterion `SATISFIED` (or `NOT_APPLICABLE` only where allowed with recorded/approved rationale); complete evidence register/package; separate review completed with any independence limitation disclosed; no open blocking finding; explicit owner decision recorded in `docs/decision-log.md` under a new ID; mandatory non-implication wording included.
3. **`ACCEPTED_WITH_CONDITIONS`** is allowed only for explicitly recorded non-blocking conditions accepted by the owner; conditions must not waive mandatory criteria (including T1-01, T1-06, T1-15, T1-16), OD-3 governance, or Track 2 separation. If any required criterion is `NOT_SATISFIED`, outcome is `REJECTED`, not conditional acceptance.
4. **`REJECTED`** applies when any mandatory criterion remains `NOT_SATISFIED` or evidence is insufficient; owner records reasons and corrective actions.
5. **`DEFERRED`** applies when the owner pauses assessment; status remains not accepted.
6. Passing test counts, solver `OPTIMAL` results, existence of implementation files or this design document **never alone** trigger acceptance.
7. Acceptance, if later granted, is recorded as a **new** decision and must state: Track 1 accepted; scope/criteria/evidence revision; date; conditions (if any); explicit non-implication statement; and that Phase 11 production/Track 2 acceptance remains separate. If the owner has not decided Phase 11 overall status changes, `docs/project-status.md` and `PROJECT-ROADMAP.md` must be updated only via separate authorized documentation work preserving Phase 11 NOT_ACCEPTED for production/real-building acceptance until separately decided.
8. No Track 1 acceptance assessment may use production OD-3 numeric values or claim production `PASSED`; if test-only fixtures are used, report must label them non-production diagnostics.

### 5.3 Roles and review

- **Evidence producer:** assembles evidence register/package and declares criterion outcomes with rationale.
- **Separate reviewer:** reviews evidence/outcomes against §3 criteria, documents findings/closure, independence/conflict limitations.
- **Owner:** authorizes assessment, accepts/rejects/defers Track 1, records decision. For a single-owner project, the limitation of separate/independent review must be disclosed; the owner decides the acceptable review standard (§8 item 4). A review conducted solely by the evidence producer without any separate challenge is insufficient for `ACCEPTED`. *(D-37/D-44: the owner reviewed the evidence package via owner self-review — not independent review — and explicitly accepted that limitation; see `docs/phase-11-track-1-owner-acceptance-record.md`.)*

---

## 6. Relationship with Existing Phase 11 Verification

| Aspect | Existing Phase 11 verification (unchanged) | Proposed Track 1 acceptance (separate governance record) |
|---|---|---|
| Purpose | Post-solve independent verification of accepted optimization results against mathematical constraints. | Assess whether PoC software/model verification and simulation-based evaluation meet the approved Track 1 criteria. |
| Status domain | `verification_status`: `PASSED`/`FAILED`/`NOT_RUN`; check-level `NOT_APPLICABLE`; precedence `FAILED` > `NOT_RUN` > `PASSED`. | Track 1 acceptance status: `NOT_ASSESSED`/`IN_REVIEW`/`ACCEPTED`/`ACCEPTED_WITH_CONDITIONS`/`REJECTED`/`DEFERRED`; per-criterion outcomes. |
| Tolerance dependency | Production verification requires configured approved values for required tolerance-dependent checks; null keys yield `NOT_RUN`; fail-closed. | Track 1 evidence may use isolated, clearly labeled non-production test-only tolerance fixtures for software/verification tests; production keys remain `null`; no production `PASSED` claim. |
| Current status | Production Phase 11 implementation/tests complete and reviewed; prior review `NOT_READY_FOR_PHASE_11_OWNER_ACCEPTANCE` due OD-3 gate; production Phase 11 NOT_ACCEPTED. | **ACCEPTED under D-44 (2026-12-26) for simulation-based PoC scope only** after assessment; all T1-01–T1-17 SATISFIED; owner self-review not independent review, limitation accepted under D-37; production Phase 11 remains NOT_ACCEPTED. |
| Acceptance gate | Original production/constraint-verification acceptance requires owner-approved calibrated OD-3 numeric values per approved design; preserved unchanged. | Independent Track 1 PoC acceptance criteria proposed in this document; approval/implementation requires separate owner decision and does not modify the original production gate. |
| Phase 10 exports | `validation_status="not_validated"` unchanged. | No mapping to or modification of Phase 10 exports/status. |
| Evidence source | Verification report/check results and tests (software evidence). | Broader evidence package: math review, software tests, simulation demonstrations, documentation, OD-3 governance and separate review. |

**Key relationship rules:**

- This design **complements** D-29; it does not alter `docs/phase-11-verification-design.md`, its checks/equations, runtime status semantics or production acceptance requirements.
- The original Phase 11 production/Track 2 acceptance gate remains in force and unmet until real evidence/OD-3 calibration and owner approval occur.
- Track 1 acceptance, if later granted, is limited to PoC software/model verification and does not close Phase 11's production/real-building acceptance requirements. Any wording/status updates to Phase 11/roadmap must be separately owner-authorized and must not mark Phase 11 Complete or start Phase 12.
- Step 6G findings F-01–F-07/NEW-01–NEW-05 are resolved within documented scope; remaining retained limitations (WF-05 trace scope, EA-05 scope, Stage 1 two-stage limitation, R-07/D-08 deferred) must be recorded in any Track 1 evidence/limitations and are not silently waived.

---

## 7. Explicit Track 2 Boundary

**Track 2 — Real-Building Calibration and Physical/Engineering Validation** is separate and remains **deferred/not accepted** under D-29 and D-31.

- **Scope:** OD-3 production numerical tolerance calibration, real operational and meter evidence, physical topology/equipment/engineering validation, and any real-building performance/billing validation claims supported by verified evidence and owner approval.
- **Governing pathway retained unchanged:** D-27 OD-3 calibration protocol (methodology/evidence requirements only) and `docs/phase-11-od3-calibration-protocol.md`; EV-01–EV-11 acquisition plan (`docs/phase-11-step-13-evidence-acquisition-plan.md`), Step 12 data-readiness assessment and Step 14 owner data availability worksheet; all retained unchanged.
- **Current evidence state:** no real-building operational/meter/engineering/tariff evidence in repository; organizational availability unconfirmed; Stage A worksheet prepared/uncompleted (`REQUIRES_CONFIRMATION`); conditional battery/PV applicability preserved; no external contact/data acquisition authorized.
- **Ownership decisions:** activating Track 2, completing Stage A, acquiring data, calibrating OD-3 values, approving numeric tolerances, accepting Track 2 or making real-building/physical claims require separate explicit owner authorization; D-31/D-27 remain unchanged.
- **Non-implication:** Track 1 evidence/criteria/acceptance cannot satisfy, substitute for or imply any Track 2 requirement. Conversely, Track 2 being unavailable does not block Track 1 assessment (D-29 modification), but its absence must remain explicit and must never be presented as satisfied.
- **Current observed statuses preserved:** OD-3 protocol OWNER_APPROVED (D-27); OD-3 calibration NOT_CALIBRATED; numeric tolerances NOT_APPROVED (four keys `null`); Phase 11 NOT_ACCEPTED; Phase 12 NOT_STARTED.

---

## 8. Unresolved Issues and Owner Decisions Required

No implementation or acceptance occurs in Step 17. The following required explicit owner decision/authorization; their Step 19 dispositions are recorded in §9 (D-34 to D-43), with T1D-02 assessment authorization deferred:

1. **Approve Track 1 acceptance design:** approve or amend T1-01–T1-17, status model, evidence requirements and decision rules, recorded under a new decision ID without altering D-27–D-33.
2. **Authorize Track 1 implementation/assessment:** separately authorize creation of the evidence register/assessment process and gathering/rerunning of evidence; approval of this design must not be interpreted as Phase 12 or implementation authorization.
3. **Minimum simulation demonstration package (category C):** decide what simulation evidence (scenario set, dataset scope/labels, outputs) is required for T1-12, using existing synthetic datasets/demonstrations without starting Phase 12; decide whether full scenario comparison/sensitivity remains future work.
4. **Review independence standard:** decide acceptable separate/independent review arrangements for a single-owner project and how independence/conflict limitations are disclosed and weighed in acceptance.
5. **Open-data provenance/classification rule:** decide whether/how any open dataset may be used for Track 1 simulation evidence under D-25 (`synthetic`, `historical`, `forecast`, `scenario`; `real` rejected), including source/license/provenance/labeling, and confirm no open/other-building data may be presented as validation of the target building.
6. **Treatment of retained limitations/conditions:** decide whether any documented limitations (WF-05 current-thread scope, EA-05 in-memory scope, Stage 1 two-stage dispatch/objective limitation, R-07/D-08 deferred assumptions, intentional mutation warnings) require resolution or may be accepted as recorded non-blocking limitations/conditions for Track 1.
7. **Status/reporting relationship after Track 1 acceptance (if granted):** decide how Track 1 acceptance is recorded relative to Phase 11 overall status/roadmap (Track 1 accepted for PoC only while Phase 11 production/real-building acceptance remains NOT_ACCEPTED and Phase 12 NOT_STARTED), and authorize any corresponding documentation update separately.
8. **Non-production tolerance reporting:** confirm that future Track 1 reports may use clearly labeled test-only/diagnostic tolerance fixtures per D-30 without assigning production OD-3 values or claiming production `PASSED`; confirm required labeling/record format.
9. **Evidence retention/revision policy:** decide how evidence/artifacts/results are retained/traceably referenced (without modifying existing records or committing/publishing unless separately approved).
10. **Phase 12 and Track 2 continuation:** Phase 12 remains NOT_STARTED requiring separate explicit owner approval (D-33); Track 2/EV pathway remains deferred requiring separate owner authorization (D-31). No automatic next step is authorized.

### 8.1 Known gaps relative to this design

- No Track 1 criteria/status fields are implemented in code or tooling; no assessment has been performed.
- No Track 1 evidence register/package exists; existing 141-test evidence is historical implementation evidence, not a completed Track 1 assessment.
- Category C simulation-demonstration acceptance evidence is not formally compiled; Phase 12 not started.
- Separate reviewer independence for a single-owner project is unresolved.
- The design is owner-approved for governance (D-34); Track 1 assessment authorization is **DEFERRED** (D-35); no implementation or assessment has occurred.
- All OD-3 keys remain `null`; OD-3 calibration and Track 2 evidence remain absent/deferred.

---

## 9. Owner Decision Record (Step 19, 2026-12-26)

Decisions recorded in `docs/decision-log.md` **D-34 to D-43**:

| Ref | Decision ID | Disposition | Recorded direction |
|---|---|---|---|
| T1D-01 | D-34 | **Approved** | Approve Track 1 acceptance design without weakening mandatory criteria or D-27 to D-33. |
| T1D-02 | D-35 | **Deferred** | Assessment authorization DEFERRED; no assessment or evidence register creation/population authorized. |
| T1D-03 | D-36 | **Approved** | Minimal simulation evidence package based on existing synthetic datasets; no Phase 12 expansion. |
| T1D-04 | D-37 | **Approved** | Separate review where reasonably available; owner self-review must disclose limitation and not claim independent review. |
| T1D-05 | D-38 | **Approved** | Synthetic-only evidence for initial Track 1 assessment; future open-data requires separate D-25 consideration. |
| T1D-06 | D-39 | **Approved** | Document known non-blocking limitations; no waiver of mandatory criteria or production verification requirements. |
| T1D-07 | D-40 | **Approved** | Track 1 acceptance status separate from production Phase 11 and Track 2; future status update requires its own documentation authorization. |
| T1D-08 | D-41 | **Approved** | Clearly labeled non-production diagnostic/test tolerance fixtures only; never production OD-3 values or production `PASSED` evidence. |
| T1D-09 | D-42 | **Approved** | Preserve traceable evidence/historical records; avoid unnecessary evidence-management complexity; no unapproved overwrite, commit or publication. |
| T1D-10 | D-43 | **Approved** | Track 2 remains deferred and Phase 12 NOT_STARTED/unauthorized; separate explicit owner approval required before either proceeds. |

**Resulting statuses (as of Step 19):** D-27 unchanged; all four OD-3 keys remain `null`/NOT_APPROVED; OD-3 calibration NOT_CALIBRATED; Phase 11 NOT_ACCEPTED; Track 1 NOT_ASSESSED/not accepted; Track 2 deferred; Phase 12 NOT_STARTED/unauthorized. No source, tests, configuration, datasets or outputs modified; no commit/push.

**Step 23 update:** Track 1 assessment was subsequently executed (Steps 20–22; all T1-01–T1-17 SATISFIED; owner self-review not independent review, limitation accepted under D-37) and the project owner accepted **Track 1 PoC** under **D-44 (2026-12-26)** for simulation-based PoC scope only. See `docs/phase-11-track-1-owner-acceptance-record.md`, `docs/phase-11-track-1-assessment-report.md` and `docs/phase-11-track-1-evidence-register.md`. Production Phase 11 remains NOT_ACCEPTED; OD-3 remains NOT_CALIBRATED with all four keys `null`/NOT_APPROVED; Track 2 remains deferred; Phase 12 remains NOT_STARTED/unauthorized; D-27–D-43 unchanged.

---

## Final Recommendation

**`READY_FOR_OWNER_REVIEW`**

This design provides a complete, governable proposal for Track 1 PoC Software and Model Verification acceptance criteria (T1-01–T1-17), a separate acceptance status model, evidence and decision rules, preserved OD-3 governance and explicit Track 2 boundary. It is ready for owner review and decision on the items in §8. It is **not** an acceptance assessment: Track 1 criteria are not implemented, Track 1 acceptance has **not** been granted, Phase 11 remains **NOT_ACCEPTED**, D-27 remains unchanged, all four OD-3 keys remain `null`/NOT_APPROVED, OD-3 calibration remains NOT_CALIBRATED, Track 2 remains deferred, and Phase 12 remains NOT_STARTED.

No existing files were modified; only `docs/phase-11-track-1-acceptance-design.md` was created. No source, tests, configuration, datasets or outputs were changed; no calibration, solver experiments, data acquisition, external contact, commit or push occurred.

**Step 19 note:** The original `READY_FOR_OWNER_REVIEW` recommendation above was the Step 17 design-stage status. Owner governance decisions are recorded in §9 (D-34 approved design; D-35 assessment authorization deferred; D-36–D-43 governance directions approved). **Step 23 update:** after separately authorized Steps 20–22 assessment/self-review, the project owner accepted Track 1 PoC under D-44 (2026-12-26) for simulation-based PoC scope only; all T1-01–T1-17 SATISFIED; production Phase 11 remains NOT_ACCEPTED; OD-3 NOT_CALIBRATED with four keys `null`/NOT_APPROVED; Track 2 deferred; Phase 12 NOT_STARTED/unauthorized.
