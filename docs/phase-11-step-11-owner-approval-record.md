# Phase 11 — Step 11 Owner Approval Record (OD-3 Calibration Protocol)

**Document:** `docs/phase-11-step-11-owner-approval-record.md`\
**Phase:** 11 — Energy Balance and Model Verification (Step 11 formal recording of OD-3 owner protocol approval)\
**Date:** 2026-12-26\
**Mode:** Documentation-only decision recording; no calibration executed\
**Owner decision:** **APPROVED** — OD-3 calibration protocol for future calibration methodology and evidence requirements only

---

## 1. Owner Decision Record

- **Decision ID:** **D-27**
- **Decision date:** 2026-12-26
- **Decision:** **APPROVED**
- **Canonical owner decision register location:** `docs/decision-log.md` §2 Decisions (row **D-27**, related issue: Phase 11 OD-3 calibration protocol approval)
- **Owner's explicit decision:** "Approve the OD-3 protocol for future calibration methodology and evidence requirements only."
- **Status in decision log:** Approved (recorded 2026-12-26)
- **No duplicate decision register was created**; `docs/decision-log.md` remains the canonical owner decision record. The approval is also reflected in `docs/phase-11-od3-calibration-protocol.md` and `docs/project-status.md` for consistency.

---

## 2. Exact Approval Scope

The owner approved the OD-3 calibration protocol (`docs/phase-11-od3-calibration-protocol.md`) for future calibration methodology and evidence requirements only, covering:

1. **Mathematical residual definitions and verification-check mappings** — definitions and units for `validation_residual_tolerance_kw`, `validation_residual_tolerance_kwh`, `validation_residual_tolerance_kwh_aggregate` and `validation_residual_tolerance_rm`, including `τ_kWh,interval = τ_kW × Δt` for `SOC-02`, independent aggregate kWh calibration, Stage 2 ε separation and check mapping/combined residual rules.
2. **Calibration evidence requirements** — 12-item evidence matrix, evidence-level classifications, solver metadata, residual distributions/statistics, operating scales, repeated-run stability, boundary/mutation evidence, real-building data requirements and outstanding evidence list.
3. **Uncertainty-separation methodology** — separation of solver numerical, floating-point/decimal, measurement, input/timestamp/interval, model-structure and physical-system/engineering uncertainty; prohibition on absorbing model/physical mismatch into numerical tolerances.
4. **Future calibration methodology** — 11-step future authorized procedure from data/version collection through candidate proposal, sensitivity/regression testing, explicit owner approval and only-then production configuration.
5. **Governance and owner-approval requirements** — six-state tolerance-key approval model, evidence archive/versioning/reviewer-independence expectations, explicit owner decision requirement and Phase 11 acceptance gate.

---

## 3. Explicit Exclusions

This approval **does NOT**:

- approve any numeric tolerance values;
- mean that calibration has been executed;
- establish physical-system or engineering validity;
- accept Phase 11; or
- authorize Phase 12.

All four OD-3 tolerance keys remain present with `null` values in `config/system_config.example.yaml`; no candidate numeric values were proposed or approved. The calibration protocol approval is distinct from tolerance-key state approvals: all tolerance keys remain in the **Not available** state until future evidence collection, technical review, explicit numeric-value owner approval and production configuration per the protocol's six-state process.

---

## 4. Files Modified

### Modified
- `docs/decision-log.md`
  - Recorded canonical owner decision **D-27** in §2 Decisions with decision date 2026-12-26, status Approved, exact approval scope and explicit exclusions.
  - Added Phase 11 status header distinguishing OD-3 protocol approval from calibration/Phase 11 acceptance and added D-27 to the closed/approved decisions summary.
- `docs/phase-11-od3-calibration-protocol.md`
  - Added owner-approval status in document header and current state.
  - Clarified §7.1 that D-27 protocol approval is separate from tolerance-value approval and all keys remain **Not available** with `null` production config.
  - Updated §9 current calibration status and §10 item 12 wording to distinguish recorded protocol approval from future numeric-value owner approval.
  - Updated Current Status Summary to required final state.
- `docs/project-status.md`
  - Updated current-phase header, Phase 11 status table row, executive summary, recommended next phase, §13 Phase 11 implementation status and development checklist to record D-27 protocol owner approval while preserving OD-3 NOT_CALIBRATED, numeric values NOT_APPROVED, Phase 11 NOT_ACCEPTED and Phase 12 NOT_STARTED.

### Created
- `docs/phase-11-step-11-owner-approval-record.md` — this record.

### Preserved unchanged
- All previous owner decisions D-01 through D-26 remain unchanged.
- Historical independent review/remediation reports (`docs/phase-11-final-technical-review.md`, `docs/phase-11-step-6c-independent-review.md` through `docs/phase-11-step-10-final-independent-review.md`, `docs/phase-11-step-6d-remediation-report.md`, `docs/phase-11-step-6f-reconciliation-report.md`, `docs/phase-11-step-9-remediation-report.md`) were not modified or rewritten.
- `docs/phase-11-verification-design.md`, `docs/phase-11-implementation-report.md`, `docs/model-verification-report.md` were inspected for consistency and did not require modification.
- Mathematical model, verification equations, tolerance definitions, calibration methodology, source code, tests, configuration, datasets and optimization outputs were not modified.

---

## 5. Confirmation: No Numeric Values or Calibration Results Introduced

- No numeric OD-3 tolerance values were assigned, approved, recommended, configured or inserted into source, configuration or documentation.
- All four keys remain explicitly `null` in `config/system_config.example.yaml`.
- No calibration activity, residual evidence collection, solver experiment, calibration result or numeric-value approval occurred in Step 11.
- D-27 approves the calibration **protocol/methodology/evidence requirements only**.

---

## 6. Confirmation: Phase 11 and Phase 12 Statuses Unchanged

- **Phase 11 remains unaccepted** and Pending Review; D-27 does not accept Phase 11, establish physical-system/engineering validity or satisfy the Phase 11 acceptance gate (which still requires owner-approved/configured numeric OD-3 values and evidence).
- **Phase 12 remains not started**; D-27 does not authorize Phase 12.
- No source code, tests, configuration, datasets, optimization outputs or Phase 10 exports/`validation_status` were modified; no commit or push was performed.

---

## Final State

- OD-3 protocol: OWNER_APPROVED
- OD-3 calibration: NOT_CALIBRATED
- Numeric tolerance values: NOT_APPROVED
- Phase 11: NOT_ACCEPTED
- Phase 12: NOT_STARTED
