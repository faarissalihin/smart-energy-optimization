# Smart Energy Optimization System V1 — Project Scope Reassessment

**Document:** `docs/project-scope-reassessment.md`\
**Phase:** Cross-phase V1 scope reassessment (assessment only; no implementation changes)\
**Date:** 2026-12-26\
**Mode:** Read-only assessment; no files other than this report modified\
**Recommendation:** **Reposition V1 as a simulation-based engineering proof of concept**, while preserving the approved OD-3 protocol, real-building evidence acquisition plan and physical-validation gates as separate future pathways. Requires explicit project-owner decisions listed in §9 before any status/acceptance/claims change is implemented.

---

## 1. Current Project Positioning

### 1.1 Actual current state
The repository currently contains a documented and tested **offline mathematical optimization and verification prototype**:

- Documented V1 mathematical model (`docs/04-optimization-model.md`, `docs/mathematical-model-review.md`), input/configuration specification (`docs/05-input-dataset-specification.md`), logical/reference architecture and conceptual illustration.
- Ten explicitly labeled synthetic CSV datasets under `data/synthetic/` and a deterministic synthetic generator; illustrative example configuration; empty `data/input/` and `data/output/`.
- Pyomo MILP model, HiGHS solver integration, result processing/export, and Phase 11 independent verification implementation (41 check IDs; recorded 44 Phase 11 tests / 141 total tests in prior reports).
- OD-1/OD-2 approved and implemented; OD-3 calibration protocol owner-approved under **D-27** for future calibration methodology/evidence requirements only; all four OD-3 keys remain `null`.
- Step 12–14 findings: no real-building operational data, meter documentation, engineering/topology evidence or real tariff/billing evidence is present in the repository; organizational availability remains unconfirmed; EV-01–EV-11 acquisition plan and owner Stage A worksheet are prepared but not completed.
- Current governance still treats **Phase 11 as Pending Review/unaccepted** because the approved Phase 11 design states that OD-3 numeric tolerances must be calibrated/owner-approved before `PASSED` verification reports or Phase 11 constraint verification acceptance; **Phase 12 not started**.
- README currently describes an early-stage concept for office-building optimization with V1 energy components and V2 future topics; it already avoids real performance/savings claims but does not explicitly state that current work is simulation/proof-of-concept only and not real-building validated.

### 1.2 The mismatch
The original project concept was an engineering improvement idea for integrating solar PV with grid electricity and battery storage. The current owner is an individual student/developer without access to actual building operational data, meter records, equipment documentation, utility billing records or verified engineering drawings. The original intention was to demonstrate the optimization concept and software, not to calibrate or physically validate a specific real building.

Continuing to treat real-building OD-3 calibration and physical validation as immediate prerequisites for Phase 11 acceptance creates a **scope/governance mismatch**: the implementation and methodology are well developed, but the real-world evidence needed to satisfy production calibration/physical validation is unavailable to the owner. This does not invalidate the conceptual model, software implementation or simulation work; it means the project needs explicit repositioning and layered acceptance criteria rather than treating software/simulation evidence as real-building validation.

### 1.3 Assessment question 1 — Can V1 reasonably be classified as a simulation-based engineering proof of concept?
**Yes, with explicit owner approval and claim controls.** The existing V1 project can reasonably be classified as a **simulation-based engineering proof of concept** because its verified outputs currently rest on:
- a documented conceptual/mathematical model and approved modeling assumptions/limitations;
- synthetic/illustrative datasets and configurations clearly labeled as such;
- executable Pyomo MILP/HiGHS optimization and result processing/export;
- software-level verification/verification tests and documented scenario behavior; and
- no real-building operational calibration or physical-system validation.

However, repositioning should be formalized by a new owner scope decision (or decisions) updating the positioning, acceptance criteria and claims in project documentation; D-27 and existing approved decisions must not be silently changed. Current statuses remain unchanged until the owner explicitly approves them.

---

## 2. Recommended Project Positioning

### 2.1 Recommended positioning statement
> **Smart Energy Optimization System V1 is a simulation-based engineering proof of concept for a conceptual office-building energy system.** It demonstrates a documented mathematical model, an offline optimization engine using Pyomo/HiGHS, result processing/export, and independent software/model verification using synthetic or properly documented illustrative/open datasets. It is **not** a real-building-calibrated system, a physical/engineering validation, or a production control/savings tool. Real-building calibration (OD-3 numeric tolerances) and physical/engineering validation remain separate future activities requiring real operational, metering, engineering and tariff evidence.

### 2.2 Required distinction of evidence and claims (A–E)
Do not treat evidence for A, B or C as proof of D or E.

| Layer | Meaning | Current status permitted by existing evidence | What it does NOT establish |
|---|---|---|---|
| **A. Conceptual and mathematical model correctness** | Internal mathematical/unit consistency of the formal V1 model, documented equations/assumptions and mathematical review. | **Supported at model/specification level** by `docs/04-optimization-model.md`, `docs/mathematical-model-review.md`, specification and assumption records. | Does not establish real-building calibration, physical topology/equipment validity, or real-world performance/savings. |
| **B. Software implementation and solver verification** | Implementation matches the documented model; input validation, solver workflow, result extraction/export and independent verification checks work as designed under software/test evidence. | **Supported at software level** by source, 41-check verification implementation, recorded 44 Phase 11/141 total tests, synthetic fixture/boundary/mutation and real-HiGHS tests (test-only tolerances; production OD-3 keys null). | Passing tests and solver `OPTIMAL` do not prove production numerical tolerance calibration, real measurement validity, physical/engineering correctness, or real-world savings. |
| **C. Simulation-based performance evaluation** | Scenario/optimization/sensitivity/comparison demonstrations using synthetic or documented illustrative/open datasets and clearly stated assumptions/configs; shows modeled energy/cost behavior under scenarios. | **Possible at simulation/proof-of-concept level** (e.g., synthetic scenarios, documented open/illustrative inputs), clearly labeled as simulated/modeled results. | Does not establish measured building performance, validated grid tariff/billing, real equipment behavior, guaranteed savings/payback, or physical feasibility. |
| **D. Real-building calibration** | Production OD-3 numeric tolerance calibration and validation using real-building operational/meter/engineering/tariff evidence, measurement uncertainty, provenance and owner-approved values. | **Not calibrated / not approved**: all four OD-3 keys `null`; calibration protocol approved (D-27) only; no real evidence in repository; EV-01–11/Stage A worksheet not completed. | Cannot be inferred from A/B/C; requires EV-01–11/real evidence, quality/provenance, residual analysis, technical review and owner numeric approval per D-27. |
| **E. Physical and engineering validation** | Verification that actual installed topology, AC/DC/inverter/battery/meter boundaries, equipment ratings/efficiencies, protection/operational constraints, installation/safety and site conditions match the model. | **Not established**: D-08/common AC bus, R-07 inverter limit/tolerance, D-09 degradation and D-MR-07 billing remain unverified/deferred; conceptual illustration/reference sketch are not engineering drawings. | Cannot be inferred from A/B/C or from synthetic data; requires qualified engineering review, verified drawings/specs/site evidence and owner approval. |

### 2.3 Claims to avoid in README, documentation and future presentations
Do **not** claim or imply:
- real-building calibration, real-building validation or that OD-3 tolerances/verification are calibrated/production-approved;
- measured building performance, measured/verified energy or cost savings, payback periods, financial returns or guaranteed benefits;
- actual building data, actual named building/office-building operation, real load/PV/battery/grid measurements, real tariffs/utility bills or metered results;
- verified installed equipment, actual topology, inverter configuration, meter locations/boundaries, common AC bus confirmation, construction-ready or safety/commissioning validation;
- that synthetic datasets, test fixtures, illustrative example-config values or conceptual sketches/illustrations are measured building data or engineering specifications;
- that passing software tests, solver `OPTIMAL` status or synthetic/open simulation results prove physical feasibility, real-world correctness or production numerical calibration;
- that Phase 11 is accepted, numeric tolerance values are approved, or Phase 12/real calibration has started unless/until owner decisions explicitly establish those statuses;
- V1 scope includes CHP, thermal systems, AI forecasting/control, grid export or real-time control (V2/future or excluded).

Use qualified wording such as: “simulation-based engineering proof of concept”, “conceptual/mathematical model”, “software/model verification under synthetic/illustrative test conditions”, “simulated/modeled results”, “not real-building calibrated”, “not physically/engineering validated”, and “future real-building calibration/validation pathway”.

---

## 3. Existing Deliverables That Remain Valid

The following existing deliverables can be retained without technical changes under a simulation-based proof-of-concept positioning (documentation wording/status/claims updates would require owner approval and are not performed in this assessment):

- **Mathematical/model documentation:** `docs/04-optimization-model.md`, `docs/mathematical-model-review.md`, `docs/05-input-dataset-specification.md`, requirements/scope documents (with explicit scope/positioning follow-up as owner decides), logical architecture and diagrams (`docs/architecture/system-architecture.md`, `diagrams/system-architecture.mmd`, `diagrams/energy-flow.mmd`) as conceptual/logical/reference only.
- **Synthetic data package:** all 10 `data/synthetic/*.csv` profiles, `scripts/generate_synthetic_data.py`, `docs/sample-data-assumptions.md`, `docs/phase-06-dataset-review.md` — retain as synthetic software-test/simulation evidence, never relabeled as real-building data.
- **Example configuration:** `config/system_config.example.yaml` — retain as illustrative/development template with all four OD-3 keys `null`; example values remain explicitly not real equipment specs.
- **Implementation:** `data_loader.py`, `data_validator.py`, `optimization_model.py`, `solver.py`, `result_processor.py`, `result_exporter.py`, `model_verification.py` — retain; all existing Phase 07–10 accepted functionality and Phase 10 `validation_status="not_validated"` remain unchanged.
- **Tests and verification reports:** all existing automated tests (including Phase 11 41 checks/44 tests; recorded 141 total tests), `docs/model-verification-report.md`, `docs/phase-11-implementation-report.md`, review/remediation history — retain as software/model verification evidence; clearly distinguish software-level evidence from real calibration/physical validation.
- **OD-3 calibration protocol and D-27 approval:** `docs/phase-11-od3-calibration-protocol.md`, `docs/decision-log.md` D-27, `docs/phase-11-step-11-owner-approval-record.md` — retain unchanged as the approved **future** real-building calibration methodology/evidence requirements pathway (D-27 unchanged).
- **Data readiness/acquisition planning:** `docs/phase-11-step-12-data-readiness-assessment.md`, `docs/phase-11-step-13-evidence-acquisition-plan.md`, `docs/phase-11-step-14-owner-data-availability-review.md` — retain as future real-building validation pathway; Stage A worksheet remains prepared/not completed.
- **Governance/history:** decision log D-01–D-27, historical review reports (Phase 5–10, Phase 11 Steps 6C–10), project inventory/status/roadmap — retain as historical/current records; future status/positioning changes require explicit owner decision and documentation updates.
- **Conceptual illustration/reference:** `assets/images/office-building-concept.*`, `docs/illustration-notes.md`, `assets/reference/office-solar-sketch.jpg` — retain only as conceptual/reference material, explicitly not engineering drawings, installed-equipment evidence or calibration data.

---

## 4. Activities Possible Without Real-Building Data

Under clearly labeled **simulation-based proof-of-concept / software-model verification** scope, the following can be completed using existing synthetic datasets, test fixtures and/or properly documented open datasets (with source/license/timezone/unit/provenance/classification recorded and never presented as actual building data):

1. **Conceptual/mathematical model correctness (A):** review and test equations, units, dimensional consistency, constraint/objective definitions, assumptions/limitations, infeasibility behavior and model documentation; trace requirements to equations.
2. **Software implementation and solver verification (B):**
   - full automated unit/integration/regression suite (currently recorded 141 total/44 Phase 11 tests; not rerun in this assessment);
   - input loader/validator tests, timestamp/timezone/interval/missing/duplicate/schema validation;
   - Pyomo model construction tests for constraints/objective/Stage 1 vs Stage 2, battery enabled/disabled, terminal SOC policies;
   - real HiGHS solver workflow tests on synthetic data: Stage 1-only, two-stage optimal (with explicit documented epsilon where applicable), Stage 1 fallback, disabled battery, solver failure/infeasibility status handling, termination/runtime/solver metadata;
   - result processing/export schema/rounding/filename/no-overwrite tests and `validation_status="not_validated"` preservation;
   - independent verification implementation tests using synthetic/test fixtures and clearly labeled **test-only** tolerance fixtures: energy balance, PV allocation/Solar Surplus, grid/battery/SOC limits, objective/cost reconciliation, workflow metadata, malformed/missing/invalid references, null-tolerance fail-closed behavior (`NOT_RUN`), boundary/mutation detection, cross-unit/tolerance-key separation, WF-05 instrumentation scope;
   - reproducibility, performance/runtime, and negative/error-path testing on synthetic/open datasets.
3. **Simulation-based performance evaluation (C):**
   - scenario comparisons (e.g., load/PV/tariff/battery variants), sensitivity analysis, simple dashboard/report demonstration using synthetic or documented open/illustrative datasets;
   - modeled energy balance, modeled curtailment/self-consumption/grid import/cost behavior, and sensitivity to illustrative parameters;
   - clearly labeled **simulated/modeled results** with stated scenario inputs/config assumptions; no measured savings/payback/real-building performance claims.
4. **Methodology/tooling readiness exercises:** validate OD-3 calibration protocol mechanics, evidence templates, boundary/mutation testing methodology and verification reporting on synthetic/open data only — **not** production calibration, not production numeric tolerance approval, and not a substitute for real evidence.
5. **Documentation/communication:** explain the model, assumptions, software architecture, test coverage, verification semantics, limitations and future real-building calibration/physical-validation pathway.

**Important limit:** successful synthetic/open tests and `PASSED` test-only fixtures establish A/B/C only. Production OD-3 production tolerance values remain unapproved/null; no production `PASSED` verification report or real-building performance claim is authorized by this activity set.

---

## 5. Activities Deferred Until Real Evidence Becomes Available

The following genuinely require real-building operational, metering, engineering, tariff or physical evidence and remain deferred; they cannot be completed with synthetic/open data alone:

1. **Real-building operational data calibration (D):** collecting/validating real load/PV/grid/battery operational data, meter accuracy/resolution/boundaries, time/interval provenance and real tariff/billing evidence per EV-01–EV-11/Stage A–E; deriving production residual distributions/statistics and OD-3 numeric candidate values; independent calibration evidence review; owner numeric tolerance approval; production configuration of the four OD-3 tolerance keys.
2. **Real-building cost/tariff/degradation calibration (D/RM):** actual tariff contract/schedule/effective periods/TOU/billing reconciliation, actual cost-component scope decisions (demand/fixed/tax outside V1 unless approved), non-zero battery degradation/throughput/economic calibration (D-09).
3. **Physical and engineering validation (E):** as-built single-line diagram, actual PV/battery inverter topology, AC/DC coupling, meter locations/boundaries, equipment ratings/efficiencies/limits, protection/operational constraints, confirmation of common AC bus assumption (D-08/INV-07), inverter limit/tolerance R-07, installation/commissioning/safety review by qualified engineering roles.
4. **Real-building performance/savings validation:** baseline/optimized comparison against measured building operation, verified measured energy/cost savings, payback/financial claims, real-world control/deployment; requires verified baseline/data/equipment/tariff and owner approval.
5. **Stage A–F real evidence acquisition/readiness and OD-3 production acceptance:** owner completion of Step 14 worksheet, data-sharing/authorization/custody, Stage B–F evidence acquisition/quality/provenance review, calibration residual-capture harness authorization/construction, repeated-run/solver calibration evidence on real scenarios, independent technical review and owner numeric approval. **EV-01–EV-11 are not immediate prerequisites for simulation-based proof-of-concept work**, but remain required for any future real-building calibration/validation claim.
6. **Any Phase 11 production constraint-verification acceptance requiring OD-3 numeric values:** remains deferred under current approved design unless the owner explicitly adopts separate software-verification acceptance criteria/positioning (see §6–§7, §9).

---

## 6. Proposed Separation of Software Verification and Physical Validation

### 6.1 Proposed layered model
Separate project assurance into three explicitly different layers instead of one ambiguous “validation” concept:

| Layer | Proposed scope/acceptance evidence | Production/real-world claim allowed? |
|---|---|---|
| **Layer 1 — Conceptual/mathematical model + software/solver verification (A+B)** | Documented equations/units/assumptions; implementation follows model; input validation; solver workflows; result processing/export; independent software verification checks; automated tests on synthetic/open/test fixtures; explicit limitations/assumptions (common AC bus, no export/grid charging, AC-side degradation basis, energy-only tariff scope, etc.); no production numeric tolerance values required if tests remain clearly test-only/null production config. | **No real-building calibration/physical/savings claim.** May state software/model proof-of-concept verification succeeded within documented synthetic/test scope. |
| **Layer 2 — Simulation-based performance evaluation (C)** | Representative synthetic/open/illustrative scenario runs, comparative/sensitivity analysis, dashboard/report demonstrations, documented inputs/configs/assumptions and reproducibility; results labeled simulated/modeled. | **No measured building performance/savings/payback or physical validation claim.** May state modeled/simulated behavior under documented conditions. |
| **Layer 3 — Real-building calibration and physical/engineering validation (D+E)** | Real operational/meter/engineering/tariff evidence EV-01–EV-11, Stage A–F, OD-3 numeric calibration per D-27, owner numeric approval/production config, verified SLD/topology/equipment/meter boundaries, qualified engineering review, measured performance/billing reconciliation. | Only after real evidence/calibration/engineering validation and explicit owner approval; still requires careful scope/claims governance. |

### 6.2 Key separation rules
- Software verification acceptance (`Layer 1`) must not be presented as real-building calibration (`Layer 3`) or physical validation.
- Simulation results (`Layer 2`) must be labeled as simulated/modeled; synthetic data must never be relabeled real/measured.
- OD-3 numeric production values remain `null`/not approved; test-only fixtures do not become production tolerance values.
- Physical/engineering assumptions (common AC bus, inverter topology, meter boundaries, AC-side degradation, energy-only billing) remain explicit limitations until verified (D-08/R-07/D-09/D-MR-07).
- A future owner-approved new decision may define a **separate simulation/proof-of-concept acceptance status** for Phase 11 software verification; it must not silently rewrite the existing OD-3 production gate or D-27. Existing `FAILED > NOT_RUN > PASSED` verification status semantics and null-tolerance fail-closed behavior remain intact.

---

## 7. Proposed Treatment of Phase 11 and OD-3

### 7.1 Phase 11
- **Recommended:** preserve all Phase 11 implementation/verification work and its review history; treat **software/model verification capability as an independent proof-of-concept deliverable** (Layer 1), with software-level acceptance criteria defined by a new owner decision if desired.
- Keep the existing OD-3 requirement for **production constraint-verification acceptance/production numeric values** clearly separate: OD-3 protocol D-27 remains approved for future real-building calibration methodology/evidence requirements only; OD-3 calibration remains NOT_CALIBRATED; numeric values remain NOT_APPROVED.
- If the owner decides to accept Phase 11 for proof-of-concept/software verification scope, document explicitly:
  - what is accepted (implementation, model equations, synthetic/test verification, documentation, limitations);
  - what is explicitly not accepted/remains deferred (OD-3 production numeric values, real-building calibration, physical/engineering validation, production `PASSED` reports, real performance/savings claims).
- Until an explicit owner decision changes acceptance criteria/status, current statuses remain: OD-3 protocol OWNER_APPROVED (D-27), OD-3 calibration NOT_CALIBRATED, numeric values NOT_APPROVED, Phase 11 NOT_ACCEPTED, Phase 12 NOT_STARTED.

### 7.2 OD-3
- **Do not change D-27** or the approved calibration protocol.
- Retain OD-3 as the future real-building calibration pathway; all four keys remain `null` and fail-closed (`NOT_RUN`) until real evidence/owner numeric approval/production configuration.
- For proof-of-concept simulation/software tests, continue using clearly labeled test-only tolerance fixtures/isolated diagnostics; do not assign production tolerance values or claim production `PASSED`. If owner wants a named simulation-verification status/report, owner must explicitly define its non-production scope/limits in a new decision (no numeric values proposed here).
- Data-readiness/acquisition steps 12–14 remain future pathway; no calibration work authorized by simulation proof-of-concept positioning.

---

## 8. Proposed Treatment of EV-01–EV-11

- Retain `docs/phase-11-step-13-evidence-acquisition-plan.md` (EV-01–EV-11 acquisition register, questionnaire, Stage A–F, minimum package, risks, owner decision points) and Step 12/14 assessments **unchanged** as a future real-building validation pathway.
- Reclassify EV-01–EV-11 from “immediate Phase 11 acceptance prerequisite” to **deferred/conditional future real-building validation work**, without deleting or weakening the requirements: EV items remain required if/when the owner authorizes real-building calibration/physical validation.
- Stage A worksheet (Step 14) remains prepared/uncompleted; no requirement to complete Stage A for simulation proof-of-concept. Do not mark any evidence available or assume data exists; all statuses remain `REQUIRES_CONFIRMATION`.
- Preserve conditional applicability already identified: EV-03/EV-09 battery evidence conditional on actual installed battery; EV-02/EV-08 PV/inverter evidence conditional on installed PV/equipment; EV-04 grid import supporting/conditional; EV-05 tariff mandatory for future RM calibration with billing supporting; EV-01/EV-06/EV-10/EV-11 potentially mandatory for real-data calibration/physical validation.
- No external contact/data acquisition authorized; future real-building work requires explicit owner decision and Stage B authorization.

---

## 9. Required Owner Decisions

All of the following require explicit project-owner approval before any corresponding change is implemented; none are made by the agent:

1. **Approve repositioning of V1** as a **simulation-based engineering proof of concept** for conceptual/mathematical model, software/solver verification and simulation-based performance evaluation using synthetic/illustrative/properly documented open datasets — with no real-building calibration/physical validation claims.
2. **Approve the evidence distinction/claim boundaries A–E** (model correctness vs software verification vs simulation evaluation vs real calibration vs physical/engineering validation) and require documentation/README/presentations to state them explicitly.
3. **Approve separate acceptance criteria for Phase 11 software/model verification (proof-of-concept)** independent of OD-3 production numeric calibration and physical validation, or explicitly define an alternative Phase 11 status/acceptance path. This may include whether to accept Phase 11 as software/model verification proof-of-concept while OD-3 remains not calibrated/values not approved.
4. **Confirm D-27 remains unchanged** and OD-3 calibration/numeric values remain deferred/future real-building work (all four keys `null`, fail-closed, no production `PASSED` claim).
5. **Approve the treatment of OD-3/test-only simulation verification**: whether future proof-of-concept verification reports/demonstrations may use clearly labeled non-production test/diagnostic tolerance fixtures (no production numeric values) and how they must be labeled; any new simulation-verification status/criteria require explicit owner decision.
6. **Approve deferral of EV-01–EV-11 real evidence acquisition/Stage A–F and real-building calibration** from current proof-of-concept prerequisites, while retaining the acquisition plan/EV register as the future real-building validation pathway and preserving conditional applicability (no battery requirement if no battery installed, etc.).
7. **Approve scope/claim wording changes to README and project documentation** (e.g., simulation proof-of-concept positioning, synthetic/illustrative data labels, “not real-building calibrated/physically validated”, no savings/payback claims) — implementation of documentation edits only after owner approval.
8. **Confirm physical/engineering assumptions remain explicit limitations/deferred:** common AC bus/D-08/INV-07, R-07 inverter limit/tolerance, D-09 non-zero degradation cost, D-MR-07 energy-only billing scope; no physical/engineering validation claims without qualified engineering evidence/owner approval.
9. **Decide roadmap/phase sequencing** for future simulation-based proof-of-concept work (e.g., future scenario comparison/sensitivity/dashboard/performance testing using synthetic/open data) and whether/when Phase 12 may start after Phase 11 decision; **no Phase 12 work is authorized by this assessment**.
10. **Decide whether to keep the real-building pathway active, paused or formally deferred** (including any future owner/data acquisition planning) and whether to record all these decisions in `docs/decision-log.md` under a new decision ID; no existing decision D-01–D-27 may be altered.

---

## 10. Recommended Next Steps

1. **Owner review of this reassessment** and explicit decisions on the items in §9; do not implement scope/status/README changes until owner decisions are recorded.
2. If repositioning is approved, record a new owner decision (new decision ID in `docs/decision-log.md`) stating simulation-based proof-of-concept scope, A–E evidence/claim boundaries, Phase 11 software-verification acceptance criteria/status treatment, deferral of real-building calibration/EV Stage A–F, and D-27 preservation.
3. Update project positioning/README/status/roadmap/scope documentation only under explicit owner authorization, using precise non-overclaiming language and retaining historical decisions/reviews.
4. Retain OD-3 protocol/D-27, Step 12–14 data readiness/acquisition plan and EV-01–EV-11 unchanged as future real-building validation pathway; keep all four OD-3 keys `null`; no calibration/real data acquisition now.
5. Plan future proof-of-concept work (not started in this assessment) using synthetic/documented open data only with clear synthetic/modeled labels, reproducible scenarios, documented assumptions/limitations and no real-building performance/savings/physical claims.
6. If/when real-building evidence becomes available and owner authorizes, resume Stage A–F/OD-3 calibration and physical/engineering validation separately; only then consider production numeric values and real-building claims.
7. Do not start Phase 12, modify source/tests/config/datasets, change D-27, or commit/push without further explicit owner instruction.

---

## Assessment Limitations

- This is an assessment only; no files other than `docs/project-scope-reassessment.md` were created/modified, no owner decisions were changed, no calibration/solver/tests/data acquisition/external contact occurred, and no numeric tolerance values were assigned.
- Current statuses remain unchanged and must not be inferred otherwise:
  - D-27 OD-3 protocol: OWNER_APPROVED
  - OD-3 calibration: NOT_CALIBRATED
  - Numeric tolerances: NOT_APPROVED
  - Phase 11: NOT_ACCEPTED
  - Phase 12: NOT_STARTED
- No real-building data, meter/engineering records, equipment specifications or actual tariffs exist in the repository; organizational availability is unconfirmed. The conceptual sketch/illustration and synthetic datasets cannot substitute for real evidence or engineering validation.
---

## Final Recommendation

**Reposition V1 as a simulation-based engineering proof of concept** (conceptual/mathematical model correctness, software/solver verification and simulation-based performance evaluation using synthetic or properly documented illustrative/open datasets), while preserving the approved OD-3 protocol (D-27), EV-01–EV-11 acquisition plan and physical/engineering validation requirements as a separate future real-building pathway. Do not claim real-building calibration, physical/engineering validation, measured savings/payback or production `PASSED` status.

**Decisions requiring explicit project-owner approval:**
1. Repositioning V1 as a simulation-based engineering proof of concept and adopting the A–E evidence/claim distinction.
2. Separate Phase 11 proof-of-concept/software-verification acceptance criteria and status treatment independent of OD-3 production numeric calibration/physical validation.
3. Confirming D-27 remains unchanged and OD-3 production calibration/numeric values (`null`) remain deferred; approving non-production test/diagnostic simulation-verification labeling/treatment.
4. Deferring EV-01–EV-11/real-building evidence acquisition and calibration from current proof-of-concept prerequisites while retaining the acquisition plan as future pathway (including conditional battery/PV applicability).
5. Approving README/documentation/scope/status/claims wording changes and preserving physical/engineering limitations (D-08/R-07/D-09/D-MR-07).
6. Deciding future simulation-based phase sequencing (including whether/when Phase 12 may start) and whether the real-building pathway remains active/paused/deferred; recording new owner decision(s) in `docs/decision-log.md`.
