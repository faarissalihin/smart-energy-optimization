# Smart Energy Optimization System V1 — Formal Owner Decision Record

**Document:** `docs/project-scope-owner-decision-record.md`\
**Date of owner decisions:** 2026-12-26\
**Task:** Step 15 — Formal Owner Decision Recording (decision-recording only)\
**Decision basis:** `docs/project-scope-owner-decision-brief.md` (prepared from `docs/project-scope-reassessment.md`)\
**Canonical register:** `docs/decision-log.md` (decisions **D-28 to D-33**)\
**Recording status:** Decisions formally recorded; implementation of approved documentation/acceptance-criteria changes is deferred and requires separate owner-authorized work.

---

## 1. Purpose and Scope

This record formally documents the six project-owner decisions on the V1 scope reassessment. The project owner approved the decisions below on 2026-12-26 as communicated in the Step 15 owner instruction:

| Decision | Proposed reference | Owner decision |
|---|---|---|
| D-28 | SCOPE-01 | **APPROVE** |
| D-29 | SCOPE-02 | **APPROVE_WITH_MODIFICATIONS** |
| D-30 | SCOPE-03 | **APPROVE** |
| D-31 | SCOPE-04 | **APPROVE** |
| D-32 | SCOPE-05 | **APPROVE** |
| D-33 | SCOPE-06 | **APPROVE_WITH_MODIFICATIONS** |

Each proposed reference maps one-to-one to a new decision ID in `docs/decision-log.md`. No existing decision ID (D-01 to D-27) was reused, renumbered or altered.

This record is **decision recording only**. It does not modify `README.md`, `PROJECT-ROADMAP.md`, `docs/project-status.md`, Phase 11 acceptance criteria or verification implementation, `docs/phase-11-od3-calibration-protocol.md`, the four OD-3 tolerance keys/configuration, source code, tests, datasets, example configuration or optimization outputs. It does not start Phase 12, perform calibration or solver experiments, acquire data, contact external parties, commit or push. The SCOPE-05 documentation authorization (D-32) is not executed by this Step.

---

## 2. Decision Summary

| ID | Proposed ref | Decision | Status | Implementation disposition |
|---|---|---|---|---|
| D-28 | SCOPE-01 | Reposition V1 as a simulation-based engineering proof of concept and adopt A–E evidence/claim distinction | **Approved** | Positioning/claim documentation updates deferred to separate authorized work |
| D-29 | SCOPE-02 | Separate Phase 11 into two independent acceptance tracks (Track 1 PoC Software and Model Verification; Track 2 Real-Building Calibration and Physical/Engineering Validation) | **Approved with modifications** | Track definitions approved; Phase 11 acceptance criteria/implementation/status not modified in Step 15; requires separate authorized work |
| D-30 | SCOPE-03 | Confirm D-27 unchanged; OD-3 calibration/numeric values remain null/deferred; approve clearly labeled non-production test/diagnostic simulation-verification treatment | **Approved** | D-27/protocol/OD-3 keys unchanged; no production numeric values |
| D-31 | SCOPE-04 | Defer EV-01–EV-11/real-building evidence acquisition from current PoC prerequisites while retaining acquisition plan as future pathway | **Approved** | EV plan/Step 12–14 retained unchanged; Stage A uncompleted; no data acquisition authorized |
| D-32 | SCOPE-05 | Authorize documentation/README/scope/status/claims wording updates and preserve physical/engineering limitations | **Approved** | Authorization in principle only; implementation deferred (not executed in Step 15) |
| D-33 | SCOPE-06 | Approve continued planning of simulation-based PoC work with Phase 12/implementation restrictions | **Approved with modifications** | Planning only; Phase 12 NOT authorized to start; no automatic phase start |

---

## 3. Recorded Decisions (Exact Owner Decisions and Modifications)

### 3.1 D-28 — SCOPE-01: Reposition V1 as a simulation-based engineering proof of concept

**Owner decision:** **APPROVE**.

The project owner approves repositioning V1 as a **simulation-based engineering proof of concept** covering conceptual/mathematical model correctness (A), software implementation and solver verification (B), and simulation-based performance evaluation (C), and adopting the A–E evidence/claim distinction, with real-building calibration (D) and physical/engineering validation (E) remaining separate future activities.

**Critical evidence/claim rule:** Evidence for A, B or C must not be treated as proof of D or E. V1 must not claim real-building calibration, physical/engineering validation, measured performance/savings/payback, actual building/meter/equipment/tariff data, or production control capability.

**Implementation disposition:** Documentation/README/scope/status/roadmap wording updates are authorized in principle under D-32 (SCOPE-05) but are **deferred** and not implemented in Step 15.

**Cross-reference:** `docs/project-scope-owner-decision-brief.md` §3.1; `docs/project-scope-reassessment.md` §2, §9 item 1.

---

### 3.2 D-29 — SCOPE-02: Separate Phase 11 acceptance tracks (APPROVED WITH MODIFICATIONS)

**Owner decision:** **APPROVE_WITH_MODIFICATIONS**.

The owner approves separating Phase 11 into two independent acceptance tracks:

**Track 1 — PoC Software and Model Verification**
- Covers conceptual/mathematical model correctness within documented assumptions.
- Covers software implementation and solver verification.
- Covers simulation-based evaluation.
- Can be assessed without real-building operational data.
- Must have its own acceptance status and evidence.

**Track 2 — Real-Building Calibration and Physical/Engineering Validation**
- Covers OD-3 production numerical calibration.
- Covers real operational and meter evidence.
- Covers physical topology, equipment and engineering validation.
- Remains deferred until sufficient authorized real-building evidence is available.

**Owner-approved critical restrictions (recorded verbatim in substance):**
1. Do not weaken, replace or modify the existing OD-3 production verification requirements.
2. The four OD-3 tolerance keys must remain `null` and unapproved until evidence-based calibration and explicit owner approval occur.
3. Do not allow Track 1 acceptance to imply Track 2 acceptance.
4. Do not allow Track 1 to produce a production-verification `PASSED` status merely because software tests pass.

**Implementation disposition:** The two-track structure is approved as a governance decision. Phase 11 acceptance criteria, verification implementation, documentation and project status are **not modified in Step 15**; operationalizing Track 1/Track 2 acceptance assessments requires separate owner-authorized work. Phase 11 remains **NOT_ACCEPTED** at this time.

**Cross-reference:** `docs/project-scope-owner-decision-brief.md` §3.2, §7; `docs/project-scope-reassessment.md` §6–§7.

---

### 3.3 D-30 — SCOPE-03: Confirm D-27 unchanged and approve non-production simulation-verification treatment

**Owner decision:** **APPROVE**.

The owner confirms:
- **D-27 remains unchanged** in full (methodology and evidence requirements for future OD-3 calibration only; existing exclusions intact).
- OD-3 calibration remains **NOT_CALIBRATED**.
- All four production OD-3 tolerance keys remain **`null` / NOT_APPROVED**:
  - `optimization.validation_residual_tolerance_kw`
  - `optimization.validation_residual_tolerance_kwh`
  - `optimization.validation_residual_tolerance_kwh_aggregate`
  - `optimization.validation_residual_tolerance_rm`
- Proof-of-concept/software verification may use only clearly labeled **non-production test/diagnostic tolerance fixtures**, never production numeric values or production `PASSED` claims.
- Production verification with null OD-3 keys remains fail-closed (`NOT_RUN`); no production metric/tolerance values are assigned or approved.

**Implementation disposition:** No OD-3 numeric value, protocol change, configuration change or production tolerance approval occurs in Step 15.

**Cross-reference:** `docs/project-scope-owner-decision-brief.md` §3.3; `docs/phase-11-od3-calibration-protocol.md`; `docs/decision-log.md` D-27.

---

### 3.4 D-31 — SCOPE-04: Defer EV-01–EV-11/real-building evidence acquisition from current proof-of-concept prerequisites

**Owner decision:** **APPROVE**.

The owner approves deferring EV-01–EV-11 real-building operational/meter/engineering/tariff evidence acquisition (Stage A–F) and real-building OD-3 calibration from current proof-of-concept prerequisites, while retaining `docs/phase-11-step-12-data-readiness-assessment.md`, `docs/phase-11-step-13-evidence-acquisition-plan.md` and `docs/phase-11-step-14-owner-data-availability-review.md` unchanged as the future real-building validation pathway.

**Preserved conditions:**
- EV-01–EV-11 remain required if/when the owner authorizes future real-building calibration or physical/engineering validation.
- Conditional applicability preserved: EV-03/EV-09 battery evidence conditional on actual installed battery; EV-02/EV-08 PV/inverter evidence conditional on installed PV/equipment; EV-04 grid import supporting/conditional; EV-05 tariff mandatory for future RM calibration with billing supporting; EV-01/EV-06/EV-10/EV-11 potentially mandatory for real-data calibration/physical validation.
- Step 14 Stage A worksheet remains prepared/uncompleted; all owner-response/status fields remain `REQUIRES_CONFIRMATION`; no evidence item is marked `AVAILABLE`.
- No external contact, data acquisition or data-sharing authorization is granted by this decision.

**Implementation disposition:** No EV plan or readiness document modified in Step 15. Future real-building acceptance remains blocked until real evidence/OD-3 requirements are satisfied.

**Cross-reference:** `docs/project-scope-owner-decision-brief.md` §3.4; `docs/phase-11-step-13-evidence-acquisition-plan.md`.

---

### 3.5 D-32 — SCOPE-05: Authorize documentation/README/scope/status/claims wording updates

**Owner decision:** **APPROVE**.

The owner approves authorizing documentation-only updates to `README.md`, scope/requirements/status/verification reports and roadmap to reflect simulation-based proof-of-concept positioning, A–E evidence/claim boundaries and explicit non-claims, while preserving D-08/INV-07 common AC bus, R-07 inverter limit/tolerance, D-09 non-zero degradation cost and D-MR-07 energy-only billing as explicit limitations/deferred.

**Critical limits:** No source code, tests, configuration, datasets, mathematical model, OD-3 protocol/values or Phase 10 `validation_status` changes are authorized by this decision. Historical decisions/reviews must be preserved; new decisions are added rather than rewriting history.

**Implementation disposition — DEFERRED:** This Step (Step 15) authorizes decision recording only. The documentation changes authorized in principle by D-32 are **not implemented**, and `README.md`, `PROJECT-ROADMAP.md`, `docs/project-status.md` and all other documentation remain unchanged. Execution requires separate owner-authorized work.

**Cross-reference:** `docs/project-scope-owner-decision-brief.md` §3.5, §5.

---

### 3.6 D-33 — SCOPE-06: Future PoC phase sequencing (APPROVED WITH MODIFICATIONS)

**Owner decision:** **APPROVE_WITH_MODIFICATIONS**.

The owner approves continued planning of the simulation-based PoC work, subject to the following modifications/restrictions:
1. **Phase 12 is NOT authorized to start.**
2. **Phase 12 requires separate explicit owner approval.**
3. **Planning authorization must not be interpreted as implementation authorization.**
4. **No subsequent phase may start automatically.**

**Real-building pathway disposition:** Retained as a future/deferred pathway (not deleted); EV-01–EV-11/Stage A–F and OD-3 calibration remain separate future work requiring explicit owner authorization.

**Implementation disposition:** No Phase 12 or later phase work, planning artifacts, code, tests, documentation or roadmap changes are created in Step 15. Phase 12 status remains **NOT_STARTED**.

**Cross-reference:** `docs/project-scope-owner-decision-brief.md` §3.6; `docs/project-scope-reassessment.md` §9 item 6.

---

## 4. Classification of Decisions and Deferred Actions

### 4.1 Approved decisions (no owner modifications)
- **D-28 (SCOPE-01):** Reposition V1 as simulation-based engineering proof of concept; adopt A–E evidence/claim distinction.
- **D-30 (SCOPE-03):** Confirm D-27 unchanged; OD-3 numeric keys remain `null`/not approved; non-production test/diagnostic simulation-verification treatment approved with clear labeling.
- **D-31 (SCOPE-04):** Defer EV-01–EV-11/real-building evidence acquisition from current PoC prerequisites; retain as future pathway.
- **D-32 (SCOPE-05):** Authorize documentation/README/scope/status/claims wording updates (in principle).

### 4.2 Approved with modifications
- **D-29 (SCOPE-02):** Two independent Phase 11 acceptance tracks approved, with critical restrictions: OD-3 production requirements unmodified; four OD-3 keys remain `null`/unapproved until evidence-based calibration and explicit owner approval; Track 1 acceptance does not imply Track 2 acceptance; Track 1 must not produce production-verification `PASSED` merely because software tests pass.
- **D-33 (SCOPE-06):** Continued PoC planning approved, with restrictions: Phase 12 NOT authorized to start; requires separate explicit owner approval; planning is not implementation authorization; no automatic subsequent-phase start.

### 4.3 Deferred implementation actions (approved in principle, not executed in Step 15)
1. Documentation/README/roadmap/status/scope/claims updates under D-32/SCOPE-05 (including README sections identified in the decision brief §5).
2. Operationalizing the two Phase 11 acceptance tracks under D-29/SCOPE-02 (defining/recording Track 1/Track 2 acceptance criteria, evidence templates, status reporting and any project-status/roadmap alignment) without modifying OD-3 requirements.
3. Formal future simulation-based PoC planning under D-33/SCOPE-06 (planning only; not Phase 12 implementation).
4. Any update to project status/roadmap reflecting D-28/D-29/D-31/D-33 (not performed in Step 15).

### 4.4 Decisions/actions still requiring separate explicit owner authorization
1. **Starting Phase 12** or any subsequent phase — requires separate explicit owner approval (D-33).
2. **Implementing documentation/positioning updates** under D-32/SCOPE-05 — separate owner-authorized execution required.
3. **Defining and applying Phase 11 Track 1/Track 2 acceptance criteria/status** under D-29 — separate authorized work required; Track 1 acceptance has not been assessed or granted.
4. **Accepting Phase 11** under either track — not granted by these decisions; Phase 11 remains NOT_ACCEPTED.
5. **Assigning/approving any OD-3 numeric tolerance value, executing OD-3 calibration, or producing production-verification `PASSED` reports** — requires evidence-based calibration per D-27 and explicit owner numeric approval (D-27/D-30).
6. **Activating the real-building pathway, completing Stage A, contacting external parties, acquiring real data, or building/running calibration residual-capture harness** — requires separate owner authorization (D-31).
7. **Modifying physical/engineering assumptions D-08/INV-07, R-07, D-09 or D-MR-07, or making physical/engineering validation claims** — requires verified engineering evidence and owner approval.
8. **Changing D-27, OD-1/OD-2, Phase 11 verification requirements or Phase 10 `validation_status`** — not authorized.
9. **Committing or pushing changes** — requires explicit owner approval.

---

## 5. Preserved Statuses and Constraints

- **D-27 OD-3 calibration protocol:** OWNER_APPROVED — **unchanged**.
- **OD-3 calibration:** NOT_CALIBRATED.
- **Four OD-3 tolerance keys:** NOT_APPROVED; all remain `null` in `config/system_config.example.yaml`:
  - `optimization.validation_residual_tolerance_kw`: `null`
  - `optimization.validation_residual_tolerance_kwh`: `null`
  - `optimization.validation_residual_tolerance_kwh_aggregate`: `null`
  - `optimization.validation_residual_tolerance_rm`: `null`
- **Phase 11:** NOT_ACCEPTED.
- **Phase 12:** NOT_STARTED.
- **Track 1 (Phase 11 PoC Software and Model Verification):** track approved as governance structure; acceptance not assessed/granted as of Step 15. **Subsequent update (Step 23, D-44, 2026-12-26):** Track 1 assessment completed with all T1-01–T1-17 SATISFIED; **Track 1 PoC ACCEPTED** for simulation-based PoC scope only (owner self-review, not independent review; limitation accepted under D-37). Produced under separate owner authorization without altering D-28–D-33.
- **Track 2 (Phase 11 Real-Building Calibration and Physical/Engineering Validation):** deferred/not accepted.
- **Real-building evidence (EV-01–EV-11/Stage A):** not acquired; worksheet prepared/uncompleted; all statuses `REQUIRES_CONFIRMATION`.

---

## 6. Files Changed in Step 15

- **Created:** `docs/project-scope-owner-decision-record.md` (this record).
- **Modified:** `docs/decision-log.md` — added decisions D-28 to D-33, status header note and recorded-items summary.
- **Unchanged:** all other files, including `README.md`, `PROJECT-ROADMAP.md`, `docs/project-status.md`, `docs/phase-11-od3-calibration-protocol.md`, `config/system_config.example.yaml`, `src/`, `tests/`, `data/` and all prior review/decision documents.

No commit or push occurred. This step was decision recording only; stop and await further owner instruction.
