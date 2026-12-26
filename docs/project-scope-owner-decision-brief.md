# Smart Energy Optimization System V1 — Owner Decision Brief: Project Scope Positioning

**Document:** `docs/project-scope-owner-decision-brief.md`\
**Prepared for:** Project Owner (formal decision preparation only)\
**Basis:** `docs/project-scope-reassessment.md`\
**Date:** 2026-12-26\
**Mode:** Read-only preparation; no existing file (including README.md and decision log) modified; no owner decisions made\
**Purpose:** Present the six owner decisions required to reposition V1 as a simulation-based engineering proof of concept, with explicit approve/reject mechanisms.

---

## 1. Purpose and How to Use This Brief

This brief extracts and formalizes the six explicit project-owner decisions identified in `docs/project-scope-reassessment.md`. It does not decide them on the owner's behalf and does not implement any proposed change.

For each decision, this brief provides:

- proposed reference and exact decision question;
- recommended option and alternatives;
- technical/documentation implications;
- affected phases/documents/acceptance criteria;
- consequences of approval vs rejection;
- an explicit owner response/approval mechanism.

The current project status and prohibitions remain in force until the project owner records explicit decisions (for example, in `docs/decision-log.md` under new decision IDs; this brief does not modify the decision log, README, project status or any other file).

---

## 2. Summary of the Six Owner Decisions

| Proposed reference | Short title | Recommendation | Primary effect if approved |
|---|---|---|---|
| **SCOPE-01** | Reposition V1 as a simulation-based engineering proof of concept and adopt A–E evidence/claim distinction | **APPROVE** | Formalizes V1 as conceptual/model + software/solver verification + simulation-based proof of concept; no real-building/financial/physical claims. |
| **SCOPE-02** | Separate Phase 11 software/model verification acceptance from future real-building calibration/physical-validation acceptance | **APPROVE** | Allows proof-of-concept/software verification acceptance outcome without weakening the OD-3 production gate; real-building acceptance remains deferred/unaccepted. |
| **SCOPE-03** | Confirm D-27 unchanged, OD-3 calibration/numeric values remain null/deferred, and approve clearly labeled non-production test/diagnostic simulation-verification treatment | **APPROVE** | Preserves D-27 and OD-3 requirements; confirms no production tolerance values or production `PASSED` claims; enables test-only simulation verification labeling. |
| **SCOPE-04** | Defer EV-01–EV-11/real-building evidence acquisition and calibration from current proof-of-concept prerequisites while retaining acquisition plan as future pathway | **APPROVE** | Retains Step 12–14/EV plan unchanged as future real-building pathway; removes it as current PoC acceptance prerequisite; preserves conditional battery/PV applicability. |
| **SCOPE-05** | Authorize documentation/README/scope/status/claims wording changes reflecting proof-of-concept positioning and explicit limitations/non-claims | **APPROVE** | Enables precise non-overclaiming documentation updates after owner approval; preserves D-08/R-07/D-09/D-MR-07 limitations and historical records. |
| **SCOPE-06** | Decide future simulation-based phase sequencing (including whether/when Phase 12 may start) and disposition of real-building pathway, recorded in decision log | **APPROVE** | Keeps Phase 12 not started until explicit sequencing decision; records proof-of-concept roadmap/real-building pathway status (active/paused/deferred) without altering D-27. |

No item is approved by this table; owner responses are required in §8.

---

## 3. Detailed Decision Briefs

### 3.1 SCOPE-01 — Reposition V1 as a simulation-based engineering proof of concept

**Exact decision question:**
> Does the project owner approve repositioning V1 as a **simulation-based engineering proof of concept** covering conceptual/mathematical model correctness (A), software/solver verification (B) and simulation-based performance evaluation (C), and adopting the A–E evidence/claim distinction, with real-building calibration (D) and physical/engineering validation (E) remaining separate future activities?

**Recommended option:** **APPROVE repositioning and A–E distinction** with explicit simulation/proof-of-concept scope and non-claims.

**Alternative options:**
- **Reject / retain current positioning:** Keep real-building OD-3 calibration and physical validation as immediate Phase 11 acceptance prerequisites; project cannot reach Phase 11 acceptance without unavailable real evidence.
- **Approve with modifications:** Reposition but narrow/expand scope (e.g., limited to software/model verification only, or include simulation performance evaluation explicitly).
- **Defer decision:** No change to current statuses/claims; continue as Pending Review/unaccepted.

**Technical and documentation implications:**
- No mathematical model, solver, verification equations, OD-3 protocol or code changes required by repositioning itself.
- Positioning/claims throughout project documentation must distinguish A–E and avoid real-building/calibration/physical/savings/payback claims.
- Existing synthetic datasets, test-only fixtures and open datasets (properly documented/classified) are valid for A/B/C only; must not be relabeled real-building evidence.
- D-27 remains unchanged as future real-building calibration methodology; all four OD-3 keys remain `null`.

**Affected phases/documents/acceptance criteria:**
- Phases: Phase 11 positioning/acceptance language; future Phases 12–17 simulation-based work planning; real-building calibration/physical validation deferred future pathway (not Phase 12 start).
- Documents: `README.md`, `docs/project-scope-reassessment.md`, `docs/scope-and-exclusions.md`, `docs/requirements.md` (scope context), `docs/project-status.md`, `PROJECT-ROADMAP.md`, `docs/project-inventory.md`, decision log (new decision), verification/model reports positioning notes.
- Acceptance criteria: A/B/C proof-of-concept scope separate from D/E; no production OD-3 numeric approval or production `PASSED` claim.

**Consequences:**
- **If approved:** Project can be presented honestly as simulation-based proof of concept; work can focus on software/model verification and simulation scenario evaluation; real-building calibration/physical validation becomes a future optional/deferred pathway.
- **If rejected/deferred:** Current real-building-gated positioning/status remains; Phase 11 remains unaccepted pending unavailable real-building evidence; no repositioning documentation changes permitted.

**Owner response mechanism:** [ ] APPROVE recommendation  [ ] APPROVE WITH MODIFICATIONS  [ ] REJECT recommendation  [ ] DEFER\
Conditions/modifications: ______________________________  Owner decision reference/date: ______________________________

---

### 3.2 SCOPE-02 — Separate Phase 11 software/model verification acceptance from real-building calibration/physical-validation acceptance

**Exact decision question:**
> Should Phase 11 have separate acceptance outcomes for (a) **software/model verification capability within a simulation-based proof-of-concept scope** and (b) **future real-building calibration and physical/engineering validation**, with the original OD-3 requirement preserved unchanged for production/real-building acceptance and production `PASSED` reports?

**Recommended option:** **APPROVE a two-track acceptance model** (proof-of-concept software/model verification acceptance separate from future real-building calibration/physical-validation acceptance), without changing runtime verification status semantics or weakening OD-3.

**Proposed two-track structure (for owner decision only; not implemented):**
- **Track 1 — Phase 11 software/model verification (proof-of-concept):** evaluate/accept implementation, mathematical-model implementation consistency, software verification checks, solver workflows, result processing/export and synthetic/test-fixture verification evidence. Clearly labeled proof-of-concept; no production numeric tolerance approval; no production `PASSED` claim; production config OD-3 keys remain `null`.
- **Track 2 — Phase 11 real-building calibration and physical/engineering validation:** future acceptance requires real evidence per EV-01–EV-11/Stage A–F, OD-3 numeric calibration per D-27, owner numeric approval/production configuration, and physical/engineering validation where claimed. Remains **not accepted** until satisfied.

**Alternative options:**
- Retain single Phase 11 acceptance gate requiring OD-3 numeric calibration + real evidence before any Phase 11 acceptance (current design).
- Approve Track 1 only as a documentation/software milestone label without changing Phase 11 acceptance status (owner may prefer Phase 11 remain unaccepted).
- Reject/defer separation.

**Technical and documentation implications:**
- Runtime verification statuses remain `FAILED > NOT_RUN > PASSED`; null OD-3 keys still produce `NOT_RUN` for dependent checks; no production `PASSED` result authorized.
- Track 1 acceptance must cite software/test evidence (including clearly labeled test-only tolerance fixtures) and cannot cite synthetic/test results as real-building calibration/physical validation.
- D-27 protocol, OD-3 keys, Phase 11 design equations/check semantics and Phase 10 `validation_status="not_validated"` remain unchanged.
- Reports/status must record two distinct outcomes and avoid ambiguity; existing historical reviews remain unchanged.

**Affected phases/documents/acceptance criteria:**
- Phase 11 design/implementation/verification reports, `docs/project-status.md`, `PROJECT-ROADMAP.md`, `docs/project-inventory.md`, decision log (new decision), README/positioning docs.
- Acceptance criteria: new Track 1 criteria defined by owner decision; Track 2 retains existing D-27/OD-3/real-evidence/physical-validation criteria unchanged.

**Consequences:**
- **If approved:** Project can formally close/accept proof-of-concept software/model verification while keeping future real-building calibration/physical validation clearly pending; improves honesty/traceability and unblocks PoC demonstration without weakening OD-3.
- **If rejected/deferred:** Phase 11 remains unaccepted with OD-3 gate; software verification remains documented as work-in-progress/proof of concept only without acceptance.

**Owner response mechanism:** [ ] APPROVE recommendation  [ ] APPROVE WITH MODIFICATIONS  [ ] REJECT recommendation  [ ] DEFER\
Conditions/modifications: ______________________________  Owner decision reference/date: ______________________________

---

### 3.3 SCOPE-03 — Confirm D-27 unchanged and approve non-production simulation-verification treatment

**Exact decision question:**
> Should D-27 remain unchanged, with OD-3 calibration NOT_CALIBRATED and all four production numeric tolerance keys remaining `null`/NOT_APPROVED, and should proof-of-concept/software verification use only clearly labeled **non-production test/diagnostic tolerance fixtures** (never production values or production `PASSED` claims)?

**Recommended option:** **APPROVE confirming D-27 unchanged and authorizing clearly labeled non-production test/diagnostic simulation-verification treatment**; no numeric OD-3 values assigned or approved; production keys remain `null`.

**Alternative options:**
- Keep OD-3 numeric production values as an immediate prerequisite for all verification work (no simulation-verification acceptance).
- Permit only existing automated test fixtures with no formal simulation-verification labeling/status.
- Reject/defer.

**Technical and documentation implications:**
- D-27 approval scope remains methodology/evidence requirements only; protocol, six-state OD-3 governance, real-building data requirements and future owner numeric approval process remain unchanged.
- Production `verify_optimization_result` with null OD-3 keys remains fail-closed (`NOT_RUN`/no production `PASSED`); test-only/diagnostic fixtures remain isolated in tests or clearly labeled non-production calibration/simulation demonstrations; no production configuration values inserted.
- Reports/README must not imply test-only tolerances are approved production values or that calibration has occurred.
- No numeric tolerances are proposed or assigned by this brief/decision.

**Affected phases/documents/acceptance criteria:**
- `docs/phase-11-od3-calibration-protocol.md` (unchanged content retained), `docs/decision-log.md` (new decision confirms D-27 unchanged; does not alter D-27), Phase 11 reports/status, README/positioning docs, test/simulation documentation.
- Acceptance criteria: production OD-3 keys remain `null`; only non-production test/diagnostic tolerances labeled; no production `PASSED` claim.

**Consequences:**
- **If approved:** Preserves all OD-3 governance/real-building requirements exactly while allowing software/simulation proof-of-concept verification demonstrations with clearly labeled test-only tolerances; protects against false production claims.
- **If rejected/deferred:** No simulation/proof-of-concept verification report may use even clearly labeled test/diagnostic tolerances beyond existing test suite; proof-of-concept acceptance remains blocked/less demonstrable; production OD-3 still uncalibrated.

**Owner response mechanism:** [ ] APPROVE recommendation  [ ] APPROVE WITH MODIFICATIONS  [ ] REJECT recommendation  [ ] DEFER\
Conditions/modifications: ______________________________  Owner decision reference/date: ______________________________

---

### 3.4 SCOPE-04 — Defer EV-01–EV-11/real-building evidence acquisition from current proof-of-concept prerequisites

**Exact decision question:**
> Should EV-01–EV-11 real-building operational/meter/engineering/tariff evidence acquisition (Stage A–F) and real-building OD-3 calibration be deferred from current proof-of-concept prerequisites, while retaining the Step 12–14 assessments/EV acquisition plan unchanged as the future real-building validation pathway and preserving conditional battery/PV applicability?

**Recommended option:** **APPROVE deferral from current proof-of-concept prerequisites**, retain EV-01–EV-11/Step 12–14 unchanged as future real-building validation pathway, and keep all Stage A worksheet statuses `REQUIRES_CONFIRMATION`/uncompleted.

**Alternative options:**
- Keep EV-01–EV-11/real data acquisition as an immediate prerequisite (blocks proof-of-concept acceptance until real evidence exists).
- Formally cancel/remove the EV plan (not recommended; would discard future real-building governance/traceability).
- Pause/defer decision only; continue Stage A availability confirmation while PoC proceeds (owner may choose to keep Stage A separately active).

**Technical and documentation implications:**
- No change to EV-01–EV-11 register, conditional applicability, D-27 protocol or Step 12–14 documents; no data collection/external contact authorized.
- EV-01–EV-11 remain required if/when owner authorizes future real-building calibration/physical validation; battery evidence conditional on installed battery; PV/inverter conditional on installed PV/equipment; no synthetic substitution.
- Phase 11 proof-of-concept acceptance under SCOPE-02 no longer depends on Stage A completion; future real-building acceptance remains blocked until evidence/OD-3 satisfied.
- Decision log records new deferral/retention decision; no prior decision altered.

**Affected phases/documents/acceptance criteria:**
- Phase 11 real-building acceptance criteria/status; Step 12/13/14 documents (retained unchanged); future real-building validation pathway; project status/roadmap/README scope wording (with SCOPE-05).
- Acceptance criteria: current PoC Track 1 evidence does not require real-building data; Track 2 real-building acceptance still requires EV-01–EV-11/Stage A–F/D-27 evidence.

**Consequences:**
- **If approved:** Proof-of-concept work can proceed with synthetic/open data without being blocked by unavailable building evidence; future pathway preserved for when evidence becomes available.
- **If rejected:** Proof-of-concept/Phase 11 acceptance remains dependent on real-building evidence unavailable to owner; project likely remains stalled on data prerequisite; EV plan continues as active prerequisite.

**Owner response mechanism:** [ ] APPROVE recommendation  [ ] APPROVE WITH MODIFICATIONS  [ ] REJECT recommendation  [ ] DEFER\
Conditions/modifications: ______________________________  Owner decision reference/date: ______________________________

---

### 3.5 SCOPE-05 — Authorize documentation/README/scope/status/claims wording changes and preserve physical/engineering limitations

**Exact decision question:**
> Should the project owner authorize documentation-only updates to README, scope/requirements/status/verification reports and roadmap to reflect simulation-based proof-of-concept positioning, A–E evidence/claim boundaries and explicit non-claims, while preserving D-08/R-07/D-09/D-MR-07 physical/engineering assumptions as limitations/deferred?

**Recommended option:** **APPROVE documentation/claim wording updates after recording the scope decisions**, with precise non-overclaiming language and no changes to code/math/OD-3 values.

**Alternative options:**
- Limit changes to README only (status/scope docs remain potentially inconsistent).
- Defer all documentation updates (claims/positioning remain ambiguous; higher risk of overclaiming).
- Reject wording changes.

**Technical and documentation implications:**
- No source code, tests, configuration, datasets, mathematical model, OD-3 protocol/values or Phase 10 `validation_status` changes.
- Documentation must present A–E distinction, synthetic/open/illustrative labels, non-calibration/physical-validation/savings statements and future real-building pathway.
- Preserve historical decisions/reviews; add new owner decision(s) rather than rewriting history.
- Physical/engineering assumptions D-08/INV-07 common AC bus, R-07 inverter limit/tolerance, D-09 non-zero degradation cost and D-MR-07 energy-only billing remain explicit limitations/deferred; no physical validation claim.

**Affected phases/documents/acceptance criteria:**
- `README.md` (exact sections listed in §5), `docs/project-scope-reassessment.md`, `docs/scope-and-exclusions.md`, `docs/requirements.md`/non-functional docs where positioning/claims appear, `docs/project-status.md`, `PROJECT-ROADMAP.md`, `docs/project-inventory.md`, Phase 11/model reports positioning notes, `docs/decision-log.md` (new decision record).
- Acceptance criteria: claims match A–E scope; no production/real-building claims; all statuses accurately reflect owner decisions.

**Consequences:**
- **If approved:** Project communications become consistent and defensible for a simulation proof of concept; avoids misleading claims and future rework.
- **If rejected/deferred:** Existing generic README/status may remain ambiguous; risk of implying real-building validation or unfinished acceptance; documentation decisions remain open.

**Owner response mechanism:** [ ] APPROVE recommendation  [ ] APPROVE WITH MODIFICATIONS  [ ] REJECT recommendation  [ ] DEFER\
Conditions/modifications: ______________________________  Owner decision reference/date: ______________________________

---

### 3.6 SCOPE-06 — Decide future simulation-based phase sequencing and real-building pathway disposition

**Exact decision question:**
> Should future simulation-based proof-of-concept work be sequenced separately from real-building validation (e.g., plan future scenario comparison/sensitivity/dashboard/performance testing using synthetic/documented open data), should Phase 12 remain **not started** until the owner explicitly approves a post-Phase-11 plan, and should the real-building pathway be active, paused or formally deferred?

**Recommended option:** **APPROVE keeping Phase 12 not started for now; plan future simulation/PoC phases only after SCOPE-01–05 decisions are recorded; retain the real-building pathway as deferred/paused future work (not deleted); record all new owner decisions in `docs/decision-log.md`.**

**Alternative options:**
- Start Phase 12 immediately (not recommended in this brief and prohibited before explicit owner approval; OD-3/Phase 11 acceptance decisions must be recorded first).
- Formally close/cancel the real-building pathway (not recommended; loses future validation pathway/traceability).
- Pause all future work/defer sequencing indefinitely.
- Keep real-building pathway active alongside PoC work.

**Technical and documentation implications:**
- No Phase 12/scenario/sensitivity/dashboard/performance code or outputs started by this decision; future work requires a separate owner-approved plan/scope and appropriate synthetic/open-data labeling.
- Future simulation-based work may use synthetic/documented open datasets with documented assumptions/limitations and no real-building/performance/savings/physical-validation claims.
- Real-building pathway EV-01–EV-11/D-27 retained unchanged; if paused/deferred, Stage A worksheet remains uncompleted and `REQUIRES_CONFIRMATION`; if later activated, resumes owner authorization/Stage A.
- Roadmap/project-status updates only after owner approval (SCOPE-05); record decision in decision log with new decision ID.

**Affected phases/documents/acceptance criteria:**
- Phases 11–17 roadmap/status sequencing; Phase 12–14 future simulation planning; future real-building validation pathway; `PROJECT-ROADMAP.md`, `docs/project-status.md`, `docs/decision-log.md`, README/positioning docs.
- Acceptance criteria: Phase 12 remains Not Started until owner approval; future Phase 12+ scope/claims explicitly limited to simulation PoC as approved; real-building pathway status explicitly recorded.

**Consequences:**
- **If approved:** Provides orderly proof-of-concept direction without prematurely starting Phase 12 or discarding future real-building pathway; establishes clear next-planning gate.
- **If rejected/deferred:** Future sequencing/pathway disposition remains undecided; Phase 12 still not started; real-building pathway status remains unconfirmed.

**Owner response mechanism:** [ ] APPROVE recommendation  [ ] APPROVE WITH MODIFICATIONS  [ ] REJECT recommendation  [ ] DEFER\
Conditions/modifications: ______________________________  Owner decision reference/date: ______________________________

---

## 4. Explicit Distinction Between A–E Evidence and Claims

Do not treat evidence for A, B or C as proof of D or E.

| Layer | Definition | Current evidence/status | Permitted claim level |
|---|---|---|---|
| **A. Conceptual/mathematical model correctness** | Internal consistency, units, equations, assumptions and documented model review. | Supported at model/specification level by `docs/04`, `docs/mathematical-model-review.md`, specification/assumption records. | “Documented conceptual/mathematical model” — not real calibration or physical validation. |
| **B. Software implementation and solver verification** | Implementation follows the documented model; validation/loader/model/solver/export/verifier tests and workflows behave as specified. | Supported at software level by code, 41-check verifier, recorded 44 Phase 11/141 tests, synthetic/test-fixture and HiGHS tests; production OD-3 values `null`. | “Software/model verification under synthetic/test conditions” — not production numerical calibration or physical validation. |
| **C. Simulation-based performance evaluation** | Scenario/optimization/sensitivity/comparison demonstrations using synthetic or documented illustrative/open datasets and stated assumptions/configs. | Possible with existing synthetic/open data; not started as formal Phase 12+ work; results are modeled/simulated. | “Simulated/modeled results under stated assumptions” — not measured savings/payback/real-building performance. |
| **D. Real-building calibration** | Production OD-3 numeric tolerance calibration from real operational/meter/engineering/tariff evidence, uncertainty analysis, provenance and owner-approved values. | **Not calibrated / not approved**: all four OD-3 keys `null`; D-27 protocol approved only; EV-01–EV-11/Stage A not completed. | No calibration claim; production `PASSED` not authorized. |
| **E. Physical and engineering validation** | Verification of actual installed topology, AC/DC/inverter/battery/meter boundaries, equipment ratings/efficiencies, protection/safety/installation and site conditions. | **Not established**: D-08/INV-07 common AC bus, R-07 inverter limit/tolerance, D-09 degradation, D-MR-07 billing deferred/unverified; illustration/reference not engineering drawings. | No physical/engineering/safety/construction/equipment-validity claim. |

---

## 5. README Sections Requiring Update After Owner Approval

**No README changes are made by this brief.** After owner approval of SCOPE-01–05 (and SCOPE-06 sequencing as applicable), the following exact README sections/contents would need updates:

1. **Top title/introductory paragraph** (`# Smart Energy Optimization System for Office Building` / `An early-stage concept for optimizing energy use in an office building.`):
   - State explicitly that V1 is a **simulation-based engineering proof of concept** (conceptual/mathematical model, software/solver verification and synthetic/simulated scenario evaluation), not a real-building-validated/calibrated system.
2. **`## Current Scope (V1, in development)`**:
   - Retain V1 energy components (solar PV, battery, grid import only, building load, offline optimization), clarify conceptual/mathematical model and synthetic/illustrative/open-data simulation scope; avoid implying actual installed equipment/building/real data.
   - Add explicit statement that OD-3 production calibration is not performed, all four tolerance keys remain unset, and Phase 11 production/real-building validation is not accepted/claimed.
3. **New/expanded section(s) (to be added under owner approval):**
   - e.g., `## Proof-of-Concept Verification Status` / `## Evidence and Claim Boundaries` distinguishing A–E; synthetic datasets/test-only fixtures/simulated results vs real-building calibration/physical validation; verification/failed/NOT_RUN semantics; no measured savings/payback claims.
   - `## Limitations and Non-Claims` listing real-building data/meter/engineering/tariff unavailability, conceptual illustration/topology not engineering drawings, D-08/R-07/D-09/D-MR-07 deferred assumptions, no physical/engineering/safety/financial claims.
   - `## Future Real-Building Calibration and Validation Pathway` explaining D-27/OD-3 protocol, EV-01–EV-11 acquisition plan/Stage A–F retained future pathway (deferred/conditional), no current authorization to collect data/calibrate.
4. **`## Future Plans (V2)`**:
   - Keep AI/CHP as V2/future only; distinguish future V2 features from future real-building calibration/physical validation pathway (which is not V2 feature scope and requires separate owner approval).
5. **Status blockquote** (`> **Status:** V1 is under development. Details may change.`):
   - Replace/update after owner decisions with precise current statuses (e.g., proof-of-concept scope per owner decision; OD-3 protocol OWNER_APPROVED/D-27; OD-3 calibration NOT_CALIBRATED; numeric tolerances NOT_APPROVED; Phase 11 acceptance outcome as decided; Phase 12 NOT_STARTED).

Any additional README changes should use the exact owner decisions recorded in `docs/decision-log.md`; no claims beyond approved A–C scope.

---

## 6. Conflicts and Consistency With D-27 and Existing Approved Decisions

| Decision/reference | Consistency/conflict assessment | Required handling if SCOPE-01–06 approved |
|---|---|---|
| **D-27 (OD-3 protocol owner approval)** | **No inherent conflict if D-27 is preserved unchanged.** D-27 approved methodology/evidence requirements only, explicitly excluding numeric values, calibration execution, physical/engineering validity, Phase 11 acceptance and Phase 12 authorization. Repositioning proof-of-concept work does not require changing D-27. **Potential conflict only if** the owner treats D-27 as superseded/unneeded or uses synthetic/test data as production calibration/OD-3 approval. | Confirm D-27 remains unchanged (SCOPE-03); retain protocol/OD-3 gate for future real-building acceptance; no production OD-3 values/calibration claims. |
| **Approved Phase 11 design/OD-3 acceptance gate** | Current approved design states numeric tolerance values must be calibrated/owner-approved/configured before any verification report may be `PASSED` or Phase 11 constraint verification accepted. **SCOPE-02 creates a new separate software/model-verification acceptance outcome**; this is a governance/acceptance-scope change requiring explicit owner decision, not a silent change to the existing production gate. | Owner must explicitly approve SCOPE-02 and record it as a new decision; do not alter D-27, OD-1/OD-2, verification equations/runtime status semantics or production OD-3 requirement; label Track 1 proof-of-concept/software verification and keep Track 2 production/real-building acceptance blocked. |
| **D-08 / INV-07 / R-07 / D-09 / D-MR-07** | D-08 common AC bus/topology pending engineering validation; R-07 optional inverter limit/tolerance deferred; D-09 AC-side degradation basis provisional/non-zero calibration deferred; D-MR-07 energy-only billing assumption. Repositioning does not resolve these; treating physical/engineering validity as established would conflict. | Preserve as explicit limitations/deferred; no physical/engineering validation claims; no active inverter/topology constraints without verified data; no savings/payback claims. |
| **D-25 dataset classification** | Approved classifications: `synthetic`, `historical`, `forecast`, `scenario`; generic `real` rejected. Synthetic data must remain labeled synthetic; open datasets must use documented approved classification/provenance and must not be presented as actual building measurements/physical validation. | Preserve D-25; document open dataset source/license/timezone/units/provenance/classification; do not relabel synthetic/open data as real-building calibration evidence. |
| **Phase 10 acceptance/D-26 and `validation_status="not_validated"`** | No conflict; Phase 10 exports/status remain unchanged and separate from Phase 11 verification report. | Preserve Phase 10 export schemas/`validation_status`; do not claim Phase 10 validation status changed. |
| **Scope and exclusions / requirements (approved Phase 02)** | Core V1 offline mathematical scope/no real-world savings claims aligns with proof-of-concept positioning; however approved scope/requirements/roadmap mention later phases/real validation expectations that may need owner-approved wording updates. | Do not rewrite approved scope/requirements silently; approve documentation updates via SCOPE-05/new owner decision; preserve traceability/history. |
| **Prior Phase 11/Step 6–14 reviews and OD-1/OD-2/OD-3 decisions** | Historical findings/reviews remain valid for software/model verification; D-27 and OD-1/OD-2 remain unchanged; Step 12–14 data readiness/acquisition/owner worksheet retained as future pathway. | Preserve historical records; record new scope decisions in decision log without rewriting history or changing prior decisions. |
| **Phase 12 not started** | No conflict with assessment; Phase 12 remains not started until owner approves sequencing/scope. | SCOPE-06 explicitly keeps Phase 12 unstarted; no Phase 12 implementation in this brief. |

No action in this brief changes D-27 or any existing decision. If owner approves any new decision, it should be recorded as a **new** decision entry (proposed references SCOPE-01–06; final decision IDs to follow project register convention) without altering D-01–D-27.

---

## 7. Proposed Phase 11 Dual Acceptance Outcomes (Without Weakening OD-3)

To preserve the original OD-3 requirements while allowing proof-of-concept software/model verification acceptance, the owner may approve a two-track **acceptance-outcome** structure (recommended under SCOPE-02):

| Aspect | Track 1 — Phase 11 Software/Model Verification (Proof of Concept) | Track 2 — Phase 11 Real-Building Calibration & Physical Validation |
|---|---|---|
| Evidence required | Documented model/requirements traceability; software implementation/verification tests on synthetic/test fixtures/open datasets; solver workflow/result processing/export tests; documented assumptions/limitations; non-production test/diagnostic tolerance fixtures clearly labeled. | Real-building operational/meter/engineering/tariff evidence EV-01–EV-11 (Stage A–F), OD-3 numeric calibration/evidence per D-27, repeated-run/solver metadata, owner numeric approval/production config; physical/engineering validation evidence where claimed. |
| OD-3 keys | Public/production keys remain `null`; test-only/diagnostic fixtures must not be presented as approved production values. | All four keys must be evidence-supported, owner-approved and production-configured per D-27 before production acceptance/`PASSED` claims. |
| Runtime `verification_status` semantics | Unchanged: `FAILED > NOT_RUN > PASSED`; null required keys produce `NOT_RUN`; production `verify_optimization_result` cannot report production `PASSED` under null OD-3 values. | Same semantics, with production `PASSED` possible only after approved numeric configuration and all applicable checks passing. |
| Acceptance outcome | May be recorded as accepted **only for proof-of-concept software/model verification scope** if owner approves SCOPE-02; must state clearly it is not production/real-building calibration or physical validation. | Remains separate/deferred/not accepted until real evidence, OD-3 calibration/numeric approval and any physical validation are complete and owner explicitly accepts. |
| Claims | “Proof-of-concept software/model verification within synthetic/test scope”; no real-building/savings/payback/physical claims. | Only claims supported by verified real evidence/calibration/physical validation and owner approval; still no unsupported financial guarantees. |

**No weakening of OD-3:** all four OD-3 keys remain `null`; D-27 protocol unchanged; production `PASSED`/real-building acceptance remains blocked until real calibration requirements are satisfied; no synthetic/open data used as production calibration evidence.

---

## 8. Explicit Approval/Rejection Mechanism

The owner may use this consolidated response sheet; no option is preselected. Record chosen decisions in `docs/decision-log.md` under new decision IDs (do not modify D-01–D-27). Until recorded, no proposed change is authorized.

| Proposed ref | Approve recommendation | Approve with modifications | Reject recommendation | Defer | Owner conditions/modifications | Owner decision/date/reference |
|---|---|---|---|---|---|---|
| SCOPE-01 | [ ] | [ ] | [ ] | [ ] | | |
| SCOPE-02 | [ ] | [ ] | [ ] | [ ] | | |
| SCOPE-03 | [ ] | [ ] | [ ] | [ ] | | |
| SCOPE-04 | [ ] | [ ] | [ ] | [ ] | | |
| SCOPE-05 | [ ] | [ ] | [ ] | [ ] | | |
| SCOPE-06 | [ ] | [ ] | [ ] | [ ] | | |

Owner name/role: ____________________  Date: __________  Decision-log reference(s): ____________________

**Interpretation:** approval of a SCOPE item authorizes only the scope/acceptance/documentation/planning action described in that item, subject to any recorded conditions; it does not by itself assign numeric OD-3 values, execute calibration, establish physical validity, accept Phase 11 production validation, start Phase 12 or change D-27.

---

## 9. Current Project Status and Prohibited Actions Pending Owner Approval

### Current status (unchanged by this brief)
- **D-27 OD-3 protocol:** OWNER_APPROVED (methodology and evidence requirements only)
- **OD-3 calibration:** NOT_CALIBRATED
- **Numeric tolerances:** NOT_APPROVED (all four OD-3 keys remain `null`)
- **Phase 11:** NOT_ACCEPTED
- **Phase 12:** NOT_STARTED
- **Scope repositioning:** not decided; `docs/project-scope-reassessment.md` and this brief are assessments/proposals only.

### Actions prohibited until explicit owner approval/recorded decisions
1. Do not modify `README.md`, decision log, project status, roadmap, scope documents or Phase 11 acceptance criteria based on this brief without owner approval.
2. Do not assert/reposition project status or claims as simulation proof-of-concept acceptance before owner decisions are recorded.
3. Do not assign, approve or configure numeric OD-3 tolerance values; do not change D-27 or OD-1/OD-2 or disable OD-3 fail-closed behavior.
4. Do not execute calibration, collect external/real data, contact departments/external parties, build residual-capture harness, run solver experiments or claim real-building calibration/physical validation.
5. Do not accept Phase 11 production validation or change Phase 10 `validation_status`; no production `PASSED` claim under null OD-3 keys.
6. Do not start Phase 12 or modify source code, tests, configuration, datasets, optimization outputs or existing historical review documents.
7. Do not commit or push changes.

This brief is prepared only for owner decision; no files other than `docs/project-scope-owner-decision-brief.md` were created or modified.
