# Phase 11 — Step 6F Low-Severity Finding Reconciliation Report

**Document:** `docs/phase-11-step-6f-reconciliation-report.md`\
**Phase:** 11 — Energy Balance and Model Verification (Step 6F reconciliation of Step 6E LOW findings NEW-01 through NEW-05 and F-07 documentation)\
**Date:** 2026-12-26\
**Status:** Reconciliation implemented and tested; awaiting owner review; no independent review performed in this step\
**Phase state:** OD-3 **uncalibrated and unapproved**; Phase 11 **unaccepted**; Phase 12 **not started**

---

## 1. Files Changed and Reasons

### Changed
- `src/optimization/model_verification.py`
  - **NEW-01:** `_cost_component_reference_check` now distinguishes malformed interval rows (missing expected record attribute/shape, e.g. `object()` or non-mapping tuple) as `FAILED`; supports mapping rows via key lookup while missing required fields in valid rows/mappings remain `NOT_RUN`; malformed/invalid data cannot silently become `NOT_RUN`. Precedence: malformed rows → invalid fields → missing fields.
  - **NEW-04:** corrected `_check_output_reconciliation` docstring to state that EA-05 reconciles summary `cost_rm.total_operating` only; grid/degradation summary component totals are reconciled by `OBJ-01`/`OBJ-02`. No math/field-coverage change.
- `tests/test_optimization_constraints.py`
  - **NEW-01:** updated malformed-row expectation in `test_malformed_processed_results_structured_failures` from `NOT_RUN` to `FAILED` (strengthened, not weakened) and added `test_obj01_obj02_malformed_missing_invalid_and_tolerance_semantics`.
  - **NEW-05:** added `test_stage2_positive_and_negative_infinity_objective_metadata` and `test_ea05_rejects_nonfinite_and_negative_numeric_fields` (including summary-field bool/numeric-string checks).
  - Phase 11 test count increased from 41 to 44; existing tests retained/strengthened.
- `docs/phase-11-verification-design.md`
  - **NEW-02/NEW-03:** reconciled stale statements while preserving historical OD-1/OD-2/OD-3 decisions: marked state/aggregate/RM keys as implemented optional null-valued configuration keys with OD-3 values pending; updated “approved future keys” wording; explicitly distinguished the original EA-05 proposal (which included rounded serialized export comparison) from current implementation scope (full-precision `ProcessedOptimizationResults` only; serialized CSV/JSON export-file/rounded-value reconciliation explicitly excluded and not claimed).
- `docs/phase-11-implementation-report.md` — updated counts/timing (141 total / 44 Phase 11, `15.256s`), Step 6F changes, OBJ-01/02 malformed-row `FAILED` semantics, EA-05 `total_operating` wording, design reconciliation and recommendation to owner review.
- `docs/model-verification-report.md` — updated counts/timing, reference semantics, Step 6F evidence, EA-05/WF-05 limitations and remaining limitations.
- `docs/project-status.md` — updated Phase 11 current status/counts to 141/44 and Step 6F awaiting owner review; historical sections retained.
- `PROJECT-ROADMAP.md` — updated Phase 11 status row counts/Step 6F state.
- `docs/project-inventory.md` — updated Phase 11 inventory/status paragraph counts/Step 6F state.
- `docs/phase-11-step-6f-reconciliation-report.md` — this report (new).

### Inspected and left unchanged
- `config/system_config.example.yaml` — all four OD-3 keys remain present and `null`; no numeric production tolerance added or changed.
- `src/optimization/data_validator.py`, `src/optimization/solver.py`, `src/optimization/optimization_model.py`, `src/optimization/result_processor.py`, `src/optimization/result_exporter.py` — unchanged.
- `data/synthetic/*`, `data/input/`, `data/output/` — unchanged; `data/output/` empty.
- Prior historical reports (`phase-11-step-6c-independent-review.md`, `phase-11-step-6d-remediation-report.md`, `phase-11-step-6e-independent-review.md`) — retained as historical records, not rewritten to conceal prior state.

---

## 2. NEW-01 through NEW-05 Resolution Details

### NEW-01 — OBJ-01/OBJ-02 malformed interval row semantics — RESOLVED
- `_cost_component_reference_check` now detects interval rows with no mapping/record field access:
  - Mapping row: lookup via `row.get(interval_field, _MISSING)`.
  - Non-mapping row: `getattr(row, interval_field)`; `AttributeError`/`TypeError` marks malformed row index → `FAILED`.
- Missing required field on a valid row/mapping (`None` value or absent summary key) remains `NOT_RUN`; present-but-invalid value (bool/non-numeric/non-finite/negative) or malformed row/structure is `FAILED`; mixed missing+invalid remains `FAILED` because invalid/malformed precedence is checked before missing.
- Existing `test_malformed_processed_results_structured_failures` now asserts OBJ-01 `FAILED` with malformed-row diagnostic; new dedicated test covers malformed rows (object/tuple), missing required interval/summary fields, invalid field types, mixed missing+invalid and missing RM tolerance.
- No artificial zero/self-comparison; valid interval/summary reconciliation and maximum-residual calculation unchanged.

### NEW-02 — Design document EA-05 scope/exclusion reconciliation — RESOLVED
- `docs/phase-11-verification-design.md` now explicitly distinguishes:
  1. **Original design proposal:** EA-05 included comparison of processed full-precision values and deterministic six-decimal rounded serialized values.
  2. **Current implementation:** EA-05 reconciles supplied full-precision `ProcessedOptimizationResults` fields only (`unit="status"`; no mixed-unit numeric residual).
  3. **Explicit exclusion:** rounded serialized CSV/JSON export-file/exported-value reconciliation is outside current Phase 11 implementation scope, not implemented, and not claimed.
- Updated §5.1 input/no-rounded-values notes, §6.4 EA-05 row, and alignment with implementation/model reports, docstring/applicability and Step 6D report.
- Historical OD-1/OD-2/OD-3 owner decision record was not rewritten.

### NEW-03 — Stale schema wording — RESOLVED
- `docs/phase-11-verification-design.md` §7.1 table now states state/aggregate keys are implemented optional null-valued configuration keys in Phase 11 (schema/validator present) with no Phase 08–10 usage and OD-3 values pending.
- OD-3 required-key table now marks schema implemented/optional null-valued with values pending OD-3 rather than “schema/value OD-3 pending.”
- §8.1 tolerance handling now names the implemented `validation_residual_tolerance_kwh`, `_kwh_aggregate` and `_rm` keys instead of “approved future keys.”
- Historical design proposal context and OD-3 pending numeric values remain clear.

### NEW-04 — EA-05 docstring accuracy — RESOLVED
- Docstring now states specifically that EA-05 reconciles summary `cost_rm.total_operating`; grid and degradation summary component totals are reconciled by `OBJ-01`/`OBJ-02`.
- Serialized CSV/JSON export-file/exported-value exclusion, non-model metadata exclusion, `unit="status"` and no-mixed-unit-residual semantics remain explicit.
- No EA-05 mathematics or field coverage changed.

### NEW-05 — Explicit edge-case tests — RESOLVED
- Added Stage 2 positive and negative infinity objective metadata tests.
- Added direct EA-05 NaN, positive/negative infinity, negative value and boolean/numeric-string rejection tests across interval, summary energy, summary cost and summary SOC numeric fields.
- No production tolerance values introduced; all test fixtures remain test-only.

---

## 3. Exact Reference-Status Semantics

For OBJ-01/OBJ-02 (`_cost_component_reference_check`):

| Condition | Status |
|---|---|
| Missing/null RM tolerance (even if reference otherwise valid) | `NOT_RUN` (tolerance gating occurs first; residuals `None`) |
| `processed_results is None` (missing processed reference) | `NOT_RUN`; residuals/max `None`; diagnostic requires independent processed reference |
| Missing processed results attributes, non-sized intervals, interval-count mismatch, non-mapping summary/cost mapping | `FAILED` (malformed structure) |
| Present but malformed interval row object (e.g. `object()`, non-mapping tuple/string lacking required field) | `FAILED` with malformed-row diagnostic |
| Genuinely unavailable required field (valid row field `None` or absent summary field, with no malformed/invalid data) | `NOT_RUN` with missing-field diagnostic; residuals `None` |
| Present but invalid reference value (boolean, non-numeric/string, NaN, ±Inf, negative) | `FAILED` with invalid/non-finite-field diagnostic |
| Mixed missing and invalid references (e.g. missing summary field + NaN interval value) | `FAILED` (invalid/malformed precedence); cannot silently become `NOT_RUN` |
| Valid interval and summary references with residuals within RM tolerance | `PASSED`; interval residuals, `failed_intervals`, summary residual included in `maximum_absolute_residual` |
| Valid references with residual above RM tolerance | `FAILED`; identifies failed intervals/summary diagnostic |

No synthetic zero vector, self-comparison or artificial reference is produced. Interval costs and totals remain independently recalculated from dispatch values; summary reconciliation uses `summary.cost_rm.grid_import` / `battery_degradation`.

---

## 4. Design Document Corrections

`docs/phase-11-verification-design.md` corrections:
- §5.1 inputs/no-rounded-values notes: processed full-precision reconciliation current scope; original serialized-value comparison proposal explicitly distinguished and excluded from current implementation.
- §6.4 EA-05 row: explicitly labels original design proposal vs current implementation scope; documents actual fields reconciled and serialized export exclusion; retains kW/kWh/RM tolerance references without mixed-unit residual claim.
- §7.1 tolerance table: state/aggregate keys implemented as optional null-valued configuration keys in Phase 11; no Phase 08–10 usage; OD-3 values pending.
- §7.6.1 key table: state/aggregate/RM keys marked schema implemented optional null-valued, values pending OD-3.
- §8.1 tolerance handling: names implemented state/aggregate/RM keys instead of “approved future keys.”
- Historical Owner Decision Record (OD-1 approved, OD-2 approved, OD-3 pending) untouched and clearly distinguished from current implementation status.

---

## 5. EA-05 Docstring Correction

Updated docstring in `_check_output_reconciliation` states:

- Only in-memory full-precision `ProcessedOptimizationResults` fields are reconciled.
- Numeric fields must be int/float (not bool), finite and non-negative; numeric strings and booleans rejected rather than coerced.
- Fields covered: interval fields, summary energy totals including `pv_energy_utilized`, summary `cost_rm.total_operating` (explicitly noting grid/degradation component summary totals are reconciled by `OBJ-01`/`OBJ-02`), summary SOC endpoints and Phase 10 `validation_status`.
- Serialized CSV/JSON exports, summary indicators and solver/workflow metadata are outside this check; not a claim of complete export-file verification.
- `unit="status"`/structural semantics and no mixed-unit numeric residual preserved.
- No code behavior or field coverage changed.

---

## 6. New Test Names and Assertions

### `test_obj01_obj02_malformed_missing_invalid_and_tolerance_semantics`
- Non-mapping interval rows (`object()`, non-mapping tuple) → OBJ-01/OBJ-02 `FAILED`, diagnostic contains “Malformed interval reference row”.
- Missing required interval field (`grid_cost_rm=None`) → OBJ-01 `NOT_RUN`, residuals `None`, missing-field diagnostic.
- Missing required summary field (`summary.cost_rm` missing `grid_import`) → OBJ-01 `NOT_RUN`, residuals `None`.
- Invalid field types (`"not-a-number"`, `True`) → OBJ-01 `FAILED`, invalid/non-finite diagnostic.
- Mixed missing summary field + NaN interval field → OBJ-01 `FAILED` (invalid precedence).
- Missing RM tolerance with otherwise valid references → OBJ-01/OBJ-02 `NOT_RUN`, residuals/max `None`, overall `NOT_RUN`.

### `test_stage2_positive_and_negative_infinity_objective_metadata`
- Stage 2 objective `+inf` and `-inf`:
  - overall verification `FAILED`;
  - `WF-06` `PASSED` (flags/stages otherwise valid);
  - `WF-07` `FAILED` with “finite” diagnostic;
  - `OBJ-05` `NOT_RUN` with “stage2 objective metadata missing/invalid” diagnostic.

### `test_ea05_rejects_nonfinite_and_negative_numeric_fields`
- Interval field `pv_curtailed_kw`: NaN, ±Inf → `FAILED` with invalid/non-finite diagnostic; `-0.25` → `FAILED` with negative diagnostic.
- Summary energy `building_load`, cost `total_operating`, SOC `final_kwh`: NaN, ±Inf → `FAILED` invalid/non-finite; negative → `FAILED` negative.
- Summary energy/cost/SOC boolean (`False`) and numeric strings (`"1.0"`, `"75.0"`) → `FAILED` invalid-type diagnostic.

### Existing strengthened test
- `test_malformed_processed_results_structured_failures` malformed interval row assertion tightened from OBJ-01 `NOT_RUN` to `FAILED` with diagnostic assertion; EA-05 still asserted `FAILED`.

---

## 7. Exact Test Command and Results

Command:

```bash
.venv/bin/python -m unittest discover -s tests -v
```

Result:

```text
Ran 141 tests in 15.256s
OK
```

- Executed: **141**; passed: **141**; failed: **0**; skipped: **0**.
- Phase 11 tests: **44** in `tests/test_optimization_constraints.py`.
- Existing Phase 07–10 tests: **97**, all passing.
- `pip check`: **No broken requirements found.**
- Warnings: **21** Pyomo W1001/W1002 occurrences (11 W1001, 10 W1002), all visible from intentional adversarial mutation tests; not suppressed (F-06 intact).
- `data/output/` empty; datasets/outputs unchanged.

### Regression verification
- **F-01:** valid references still reconcile interval/aggregate residuals; missing → `NOT_RUN`; invalid/non-finite/negative/malformed/mixed → `FAILED`; no artificial zeros/self-comparison.
- **F-02:** boundary and tolerance-key substitution tests remain intact and pass.
- **F-03:** current-thread `sys.setprofile` instrumentation and identity/scope limitations unchanged; WF-05 detection/restoration/nested tests pass.
- **F-04:** EA-05 field coverage/math unchanged except docstring wording; boolean/string/non-finite/negative rejection verified; serialized export exclusion explicit in design/implementation/model/Step 6D/6F docs.
- **F-05:** four OD-3 keys remain present and `null` in `config/system_config.example.yaml`; null tolerance checks remain `NOT_RUN`/fail-closed.
- **F-06:** W1001/W1002 warnings remain visible from mutation tests.
- **F-07:** remaining design-document stale statements reconciled; current docs consistent on scope/status.
- **Phase 10:** export schemas and `validation_status="not_validated"` unchanged; Phase 11 report status separate.
- **Phase 12:** not started.

---

## 8. Unresolved Issues

- **OD-3 remains uncalibrated/unapproved:** no calibration evidence package, candidate values or owner approval exists; all four keys remain `null`. Not resolved by this step (out of scope).
- **Intentional limitations retained:** WF-05 current-thread Python-call instrumentation only (other threads/native/subprocess/unmonitored wrappers outside scope); EA-05 full-precision in-memory processed fields only (serialized CSV/JSON export-file reconciliation excluded); Stage 1 dispatch/objective not independently recomputed in two-stage mode (recorded metadata used for OBJ-04); Pyomo W1001/W1002 warnings visible from intentional mutation tests.
- No other code, test, math or documentation defect is known from this reconciliation. Owner review of this report (not an independent review in this step) remains required.

---

## 9. OD-3 Status

**OD-3 remains uncalibrated and unapproved.** All four keys (`validation_residual_tolerance_kw`, `validation_residual_tolerance_kwh`, `validation_residual_tolerance_kwh_aggregate`, `validation_residual_tolerance_rm`) remain present with `null` values; no numeric production tolerance values were added or changed; no calibration activity was started; synthetic data remains software-test evidence only and `data/input/` contains no actual building operating data. Example config remains fail-closed `NOT_RUN` for tolerance-dependent checks.

---

## 10. Phase 11 Status

**Phase 11 remains unaccepted** and Pending Review. This file is a remediation report for owner review; no independent review was performed in this step, no Phase 11 acceptance was declared, and no commit/push was performed.

---

## 11. Phase 12 Status

**Phase 12 has not started.**
