# Phase 11 — Energy Balance and Model Verification Implementation Report

**Document:** `docs/phase-11-implementation-report.md`\
**Phase:** 11 — Energy Balance and Model Verification (Step 4 implementation; Steps 6A/6B/6D/6F remediation applied)\
**Date:** 2026-12-26\
**Status:** Implementation and Step 6F low-severity reconciliation completed; pending owner review; OD-3 calibration values NOT APPROVED; Phase 11 not accepted\
**Design reference:** `docs/phase-11-verification-design.md`

---

## 1. Files Created and Modified

### Created
- `src/optimization/model_verification.py` — independent post-solve verification layer: eligibility/handoff validation, plain-Python snapshot reader, all approved check IDs, tolerance fail-closed handling, structured check/report dataclasses and overall status precedence.
- `tests/test_optimization_constraints.py` — 44 Phase 11 verification tests covering check matrix, boundaries, key-substitution detection, mutations, missing/invalid values, tolerances, workflows, disabled battery, independent OBJ-01/OBJ-02 reference reconciliation, BAT-05 min/target policies and tolerance boundaries, malformed/missing/invalid processed references, EA-05 type/field/non-finite validation, Stage 2 ±Infinity metadata, real HiGHS integration and WF-05 trace/profile-hook coverage.
- `docs/phase-11-implementation-report.md` — this implementation report.
- `docs/model-verification-report.md` — Phase 11 verification evidence/status report (separate from Phase 10 exports).
- `docs/phase-11-step-6c-independent-review.md` — independent Step 6C review record.
- `docs/phase-11-step-6d-remediation-report.md` — Step 6D targeted remediation report (historical).
- `docs/phase-11-step-6e-independent-review.md` — Step 6E independent review report (historical).
- `docs/phase-11-step-6f-reconciliation-report.md` — Step 6F low-severity finding reconciliation report.

### Modified
- `src/optimization/data_validator.py` — extended optional optimization tolerance schema validation to accept approved keys `validation_residual_tolerance_kwh`, `validation_residual_tolerance_kwh_aggregate` and `validation_residual_tolerance_rm` alongside existing `validation_residual_tolerance_kw`. Missing/null allowed; non-null must be finite non-negative; invalid values rejected.
- `docs/05-input-dataset-specification.md` — documented new verification tolerance keys/semantics, corrected stale `real` classification wording per D-25, clarified Phase 10 `validation_status`/separate Phase 11 report.
- `docs/04-optimization-model.md` — corrected document status header to reflect approved V1 mathematical specification while keeping D-08/R-07 engineering assumptions deferred (no equation change).
- `docs/project-status.md`, `PROJECT-ROADMAP.md`, `docs/project-inventory.md` — Phase 11 implementation/design status updated to Pending Review/implementation completed; Phase 11 not accepted; Phase 12 not started.
- `config/system_config.example.yaml` — contains all four approved optional verification tolerance keys with explicit `null` values (`validation_residual_tolerance_kw`, `validation_residual_tolerance_kwh`, `validation_residual_tolerance_kwh_aggregate`, `validation_residual_tolerance_rm`), aligning the template with `docs/05` (no numeric OD-3 values assigned).
- Step 6D changes in `src/optimization/model_verification.py`, `tests/test_optimization_constraints.py` and documentation updates are recorded in `docs/phase-11-step-6d-remediation-report.md`.
- Step 6F low-severity reconciliation changes (OBJ-01/02 malformed-row `FAILED` semantics, EA-05 docstring accuracy, design-document reconciliation, ±Infinity/EA-05 non-finite tests) are recorded in `docs/phase-11-step-6f-reconciliation-report.md`.

### Files explicitly not changed
- Phase 10 `result_processor.py` / `result_exporter.py` and CSV/JSON export schemas were not changed. Phase 10 `validation_status="not_validated"` is unchanged.
- `src/optimization/solver.py`, `optimization_model.py`, mathematical equations, synthetic datasets and dependencies were not changed.
- No numeric OD-3 values were added to source or configuration; all four tolerance keys remain `null` in the example configuration.

---

## 2. Implementation Summary

### 2.1 Public API

`src/optimization/model_verification.py` exposes:

```python
verify_optimization_result(
    solve_result: OptimizationSolveResult,
    intervals: Sequence[ValidatedInterval],
    config: Mapping[str, Any],
    *,
    processed_results: ProcessedOptimizationResults | None = None,
) -> VerificationReport
```

Structured types/errors:
- `VerificationStatus`: `PASSED`, `FAILED`, `NOT_RUN`, `NOT_APPLICABLE`.
- `CheckResult`: `check_id`, description, status, unit, tolerance, per-interval residuals/violations, `maximum_absolute_residual`, `failed_intervals`, acceptance condition, applicability, diagnostic.
- `VerificationReport`: `verification_status`/`overall_status`, checks, tolerances, maximum absolute residual by unit, failed constraints, diagnostics, workflow metadata, recomputed values.
- `VerificationError`, `VerificationEligibilityError`.
- `DispatchSnapshot` dataclass for plain-Python snapshot values.

### 2.2 Independent verification architecture

1. `validate_config(config)` validates input/config schema; invalid tolerance values raise `ValidationError`.
2. Basic eligibility/handoff validation:
   - requires `OptimizationSolveResult` with accepted outcome and `valid_dispatch_available=True`;
   - requires accepted `AcceptedSolution` with matching outcome/stage, accepted `OPTIMAL` stage result, model reference;
   - rejects `NO_VALID_DISPATCH` and invalid handoff with `VerificationEligibilityError`; never produces `PASSED`.
3. Snapshot reader reads actual accepted solved model variable/parameter values into plain floats; disabled battery fixed-zero `(0,0)` bounds are treated as exact `0.0`; missing/non-finite values fail `WF-03` and prevent misleading physical checks.
4. No Pyomo constraint bodies or objective expressions are evaluated as verification arithmetic; no `build_optimization_model()` or solver call occurs during verification (tests patch both to fail if invoked).
5. Residual calculations use full-precision resolved values; no Phase 10 serialization rounding is used in verification.
6. Stage 1-only/fallback verify the accepted Stage 1 model; Stage 2 optimal verifies the accepted Stage 2 model and recorded Stage 1 objective metadata. No solver.py change or Stage 1 model retention is introduced.

### 2.3 Two-stage verification separation

- `OBJ-03` [RM]: primary-stage accepted outcomes (`STAGE1_ONLY_STAGE2_NOT_CONFIGURED`, `STAGE1_FALLBACK`) reconcile recalculated primary cost against recorded `stage1.objective_value`; `NOT_APPLICABLE` for `OPTIMAL_TWO_STAGE` because Stage 2 solver objective is curtailment.
- `OBJ-04` [RM]: Stage 2 primary-cost limit check: `max(0, Z2_primary_calc - (Z1_stage1_opt + epsilon_rm)) <= tau_RM`; epsilon only defines the constraint limit and does not replace `tau_RM`.
- `OBJ-05` [kWh]: Stage 2 curtailment objective `sum(pv_curtailed_kw * delta_t)` compared with recorded `stage2.objective_value` within `tau_kWh,aggregate`; never compared with RM costs or epsilon.
- `WF-06`/`WF-07` verify two-stage workflow flags/objective metadata; Stage 1 dispatch feasibility/objective is not independently recomputed (documented limitation).

---

## 3. Check-by-Check Implementation Status

All approved design check IDs are implemented in stable report order.

| Check ID | Implemented behavior | Tolerance dependency | Test evidence (`tests/test_optimization_constraints.py`) |
|---|---|---|---|
| `WF-01` | Accepted OPTIMAL eligibility/no-valid-dispatch rejection | None | `test_no_valid_dispatch_and_invalid_handoff_rejected`; all report tests |
| `WF-02` | Outcome-to-stage mapping and accepted stage result | None | `test_no_valid_dispatch_and_invalid_handoff_rejected`; real workflow tests |
| `WF-03` | Loaded/finite solved values and accepted objective | None | `test_missing_nonfinite_solution_values_failed` |
| `WF-04` | Model/input/config consistency (24 intervals, T=1..24, exact inputs/delta_t/config params) | None (structural exact comparison) | `test_wf04_model_input_mismatch_failed` |
| `WF-05` | Current-thread `sys.setprofile` Python call-trace guard monitors exact builder/solver entry points (`optimization.optimization_model.build_optimization_model`, `optimization.solver.solve_stage`/`solve_optimization`, `pyomo.contrib.solver.common.persistent.solve`, `pyomo.contrib.solver.solvers.highs._solve`); zero monitored calls → PASSED, any monitored call → FAILED; preserves/restores prior profile hooks; limited scope documented in diagnostics | None | `test_no_rebuild_or_resolve_during_verification`; `test_wf05_runtime_trace_guard_detects_builder_call`; `test_wf05_guard_detects_monitored_project_and_highs_entry_points`; `test_wf05_verification_reports_failed_when_monitored_call_occurs`; `test_wf05_profile_hook_restoration_and_nested_guards`; `test_wf05_profile_hook_restoration_after_exception`; `test_wf05_unrelated_profile_events_do_not_false_fail` |
| `WF-06` | Two-stage workflow metadata consistency | None | `test_wf06_wf07_two_stage_metadata_failures`; two-stage real test |
| `WF-07` | Two-stage recorded objective metadata finite/valid | None | `test_wf06_wf07_two_stage_metadata_failures` |
| `EB-01` | Full MR-01 balance including `pv_to_battery_kw` | `validation_residual_tolerance_kw` | `test_balance_pv_and_solar_surplus_mutations_fail_expected_checks`; boundary test; real workflows |
| `EB-02` | Simplified diagnostic only when `SC-01` PASSED | `validation_residual_tolerance_kw` (when applicable) | `test_eb02_na_and_failure`; compliant reports |
| `PV-01` | PV allocation balance | `validation_residual_tolerance_kw` | `test_balance_pv_and_solar_surplus_mutations_fail_expected_checks` |
| `PV-02` | PV serves building load first | `validation_residual_tolerance_kw` | same |
| `PV-03` | PV-to-battery <= PV surplus | `validation_residual_tolerance_kw` | same (surplus profile) |
| `SC-01` | Solar Surplus charging equality | `validation_residual_tolerance_kw` | same |
| `SC-02` | No grid import/discharge when PV covers load | `validation_residual_tolerance_kw` | same (surplus profile); `test_sc02_no_surplus_not_applicable_and_surplus_pass` |
| `NG-01` | Non-negativity of power flows | `validation_residual_tolerance_kw` | same |
| `PV-04` | Optional PV inverter limit when configured; N/A when null | `validation_residual_tolerance_kw` | `test_optional_inverter_limit_pass_and_structural_grid_export_failure`; mutation test |
| `GR-01` | Grid import non-negative | `validation_residual_tolerance_kw` | mutation test |
| `GR-02` | Grid import limit | `validation_residual_tolerance_kw` | mutation test |
| `GR-03` | No grid export structural absence | None | `test_optional_inverter_limit_pass_and_structural_grid_export_failure` |
| `GR-04` | Derived no-grid-charging cross-check | Status-derived from `EB-01`/`PV-03`/`SC-01` | `test_balance_pv_and_solar_surplus_mutations_fail_expected_checks` |
| `SOC-01` | Exact initial SOC configuration bounds | None (exact config; validator rejects invalid) | Compliant reports; `test_soc01_configuration_failure_rejected` |
| `SOC-02` | Per-interval SOC transition using derived `tau_kW * delta_t` | Derived from `validation_residual_tolerance_kw` | `test_derived_soc_interval_tolerance_and_state_tolerance_are_separate`; mutations |
| `SOC-03` | Stored-energy SOC bounds | `validation_residual_tolerance_kwh` | mutation test; missing-tolerance test |
| `BAT-01` | Charge power limit using binary mode | `validation_residual_tolerance_kw` | mutation test |
| `BAT-02` | Discharge power limit using binary mode | `validation_residual_tolerance_kw` | mutation test |
| `BAT-03` | Exact binary membership `y_t in {0,1}` | None (exact; tolerance 0.0 reported) | mutation test |
| `BAT-04` | Charge/discharge exclusivity | `validation_residual_tolerance_kw` | mutation test |
| `BAT-05` | Cyclic/minimum/target terminal SOC; valid/invalid terminal outcomes and config/state rejection | `validation_residual_tolerance_kwh` | `test_battery_terminal_policy_minimum_and_target`; mutation test; derived/state separation; real cyclic solve |
| `BAT-06` | Disabled battery fixed-zero flows | `validation_residual_tolerance_kw` | `test_disabled_battery_fixed_zero_and_null_reporting_failures` |
| `BAT-07` | Disabled battery absent SOC/mode/terminal and null SOC reporting | None (structural; optional processed null check) | same; real disabled-battery test |
| `OBJ-01` | Independent grid cost calculation reconciled against required processed interval/summary reference; missing processed/reference field → `NOT_RUN`; malformed interval row, invalid/non-finite/boolean/negative or mixed missing+invalid → `FAILED`; no self-comparison/artificial zeros | `validation_residual_tolerance_rm` | `test_missing_processed_reference_makes_obj01_obj02_not_run`; `test_obj01_obj02_reference_boundaries_and_missing_reference_fields`; `test_obj01_obj02_invalid_or_nonfinite_reference_fails`; `test_obj01_obj02_malformed_missing_invalid_and_tolerance_semantics`; `test_no_processed_results_never_emits_zeros_or_passed_obj01_obj02`; `test_primary_cost_reconciliation_and_processed_output_checks` |
| `OBJ-02` | Independent degradation cost calculation reconciled against required processed interval/summary reference; same fail-closed reference semantics as OBJ-01 | `validation_residual_tolerance_rm` | same OBJ-01/OBJ-02 reference tests; `test_primary_cost_reconciliation_and_processed_output_checks` |
| `OBJ-03` | Primary-stage recalculated cost vs recorded Stage 1 objective; scalar residual diagnostic, no fabricated interval index; malformed processed summary returns FAILED | `validation_residual_tolerance_rm` | same; fallback real test; `test_tolerance_boundaries_for_remaining_numeric_checks`; `test_malformed_processed_results_structured_failures` |
| `OBJ-04` | Stage 2 primary-cost limit check (separate from objective reconciliation); scalar residual diagnostic, no fabricated interval index | `validation_residual_tolerance_rm` + epsilon for limit only | `test_two_stage_real_highs_separates_cost_limit_and_curtailment`; `test_tolerance_boundaries_for_remaining_numeric_checks` |
| `OBJ-05` | Stage 2 curtailment objective reconciliation [kWh]; scalar residual diagnostic, no fabricated interval index | `validation_residual_tolerance_kwh_aggregate` | same; boundary test |
| `OBJ-06` | Cost component scope only grid + degradation; malformed/missing processed cost mapping handled | None (structural; optional processed keys) | `test_primary_cost_reconciliation_and_processed_output_checks`; `test_malformed_processed_results_structured_failures` |
| `EA-01` | Optional daily aggregate load/PV totals vs processed summary; N/A without processed; aggregate diagnostic no fabricated interval index; malformed summary/energy mapping returns FAILED | `validation_residual_tolerance_kwh_aggregate` (when applicable) | `test_primary_cost_reconciliation_and_processed_output_checks`; `test_malformed_processed_results_structured_failures` |
| `EA-02` | Daily aggregate PV allocation energy accounting; scalar diagnostic, no fabricated interval index | `validation_residual_tolerance_kwh_aggregate` | `test_tolerance_boundaries_for_remaining_numeric_checks`; `test_daily_aggregate_energy_mutations_fail`; missing-tolerance test |
| `EA-03` | Daily aggregate electrical energy accounting; scalar diagnostic, no fabricated interval index | `validation_residual_tolerance_kwh_aggregate` | same |
| `EA-04` | Daily aggregate battery energy transition; scalar diagnostic, no fabricated interval index; N/A disabled | `validation_residual_tolerance_kwh_aggregate` | `test_tolerance_boundaries_for_remaining_numeric_checks`; `test_daily_aggregate_energy_mutations_fail`; real enabled/disabled tests |
| `EA-05` | Optional structural/field-completeness reconciliation of supplied full-precision processed fields (`unit="status"`, no mixed-unit numeric residual); numeric booleans/numeric strings/non-finite/negative rejected; interval fields, summary energy totals incl. `pv_energy_utilized`, summary `cost_rm.total_operating` (components via OBJ-01/02), summary SOC endpoints and Phase 10 `validation_status` reconciled; serialized exports and non-model metadata explicitly out of scope; malformed input returns structured FAILED; N/A without processed | `kw` + `kwh_state` (enabled) + `kwh_aggregate` + `rm` as applicable | `test_primary_cost_reconciliation_and_processed_output_checks`; `test_malformed_processed_results_structured_failures`; `test_ea05_rejects_boolean_and_string_numeric_fields`; `test_ea05_rejects_nonfinite_and_negative_numeric_fields`; `test_ea05_reconciles_required_processed_field_coverage` |

---

## 4. Tolerance Handling Evidence

- Approved configuration keys are read exactly: `validation_residual_tolerance_kw`, `validation_residual_tolerance_kwh`, `validation_residual_tolerance_kwh_aggregate`, `validation_residual_tolerance_rm`.
- Derived `tau_kWh,interval = tau_kW * delta_t` applies only to `SOC-02`; state checks `SOC-03`/`BAT-05` use separate `validation_residual_tolerance_kwh`; aggregate checks `EA-01`–`EA-04`/`OBJ-05` use `validation_residual_tolerance_kwh_aggregate`; RM checks `OBJ-01`–`OBJ-04` use `validation_residual_tolerance_rm`.
- Missing/null/omitted tolerance → dependent checks `NOT_RUN`; no hidden default, no solver tolerance substitution, no epsilon reuse for RM, no kW-to-kWh/RM reuse except approved interval derivation for `SOC-02`.
- OBJ-01/OBJ-02 require an independent processed interval/summary cost reference. Missing `processed_results` or missing reference fields → `NOT_RUN`; invalid/non-finite/malformed reference values → `FAILED`; mixed missing+invalid reference fields → `FAILED` (fail-closed precedence); valid matching/sub-tolerance reference → `PASSED`; residual above tolerance → `FAILED`; no artificial zero residuals or self-comparison. Missing/null RM tolerance → `NOT_RUN`.
- Distinguished test-only tolerances are used in boundary and key-substitution tests (kW/state/aggregate/RM); no identical tolerance fixture is relied upon to distinguish unrelated keys.
- Individual missing-key tests confirm checks not requiring the missing key still run (e.g., missing kW leaves state/aggregate/RM checks executing; missing RM leaves kW/kWh checks executing).
- With the example configuration (all four verification tolerance keys present and explicitly `null`), structural checks (`WF-*`, `SOC-01`, `BAT-03`, `GR-03`, `OBJ-06`, etc.) run and pass as applicable, all tolerance-dependent checks are `NOT_RUN`, and overall status is `NOT_RUN` — never silent `PASSED`.
- Tests use explicit test-only numeric tolerance constants to exercise PASSED/FAILED/boundary behavior; these are test fixtures only and are not approved OD-3 production values. No numeric OD-3 values were added to source code or configuration.
- Invalid/negative/non-finite/string values for each tolerance key are rejected by configuration validation (`ValidationError`).

---

## 5. Tests Executed and Results

Command:

```bash
.venv/bin/python -m unittest discover -s tests -v
```

Result:

```text
Ran 141 tests in 15.256s
OK
```

- Total executed: **141**
- Passed: **141**
- Failed: **0**
- Skipped: **0**
- Existing 97 Phase 07–10 tests remain passing (no weakened/changed expectations).
- Phase 11 tests: **44** in `tests/test_optimization_constraints.py`, including real HiGHS integration for Stage 1-only, two-stage optimal, Stage 1 fallback and disabled-battery LP verification; pure/manual dispatch mutation and boundary tests; distinct-tolerance key-substitution tests; missing/null/invalid tolerance tests; OBJ-01/OBJ-02 independent reference/boundary/malformed-reference tests; processed output reconciliation/type/non-finite tests; Stage 2 ±Infinity metadata; WF-05 trace/profile-hook tests; and Step 6B/6D/6F additions:
  - `test_battery_terminal_policy_minimum_and_target` (extended with minimum/target state-tolerance boundaries)
  - `test_tolerance_boundaries_for_remaining_numeric_checks` (extended to distinct key tolerances and remaining kW/state/aggregate/RM checks)
  - `test_tolerance_key_substitution_detection`
  - `test_obj04_nonzero_epsilon_cost_limit_boundaries`
  - `test_ea05_rejects_boolean_and_string_numeric_fields`
  - `test_ea05_rejects_nonfinite_and_negative_numeric_fields`
  - `test_ea05_reconciles_required_processed_field_coverage`
  - `test_obj01_obj02_malformed_missing_invalid_and_tolerance_semantics`
  - `test_stage2_positive_and_negative_infinity_objective_metadata`
  - `test_wf05_guard_detects_monitored_project_and_highs_entry_points`
  - `test_wf05_verification_reports_failed_when_monitored_call_occurs`
  - `test_wf05_profile_hook_restoration_and_nested_guards`
  - `test_wf05_profile_hook_restoration_after_exception`
  - `test_wf05_unrelated_profile_events_do_not_false_fail`
  - `test_eb02_na_and_failure`
  - `test_sc02_no_surplus_not_applicable_and_surplus_pass`
  - `test_soc01_configuration_failure_rejected`
  - `test_wf06_wf07_missing_and_nonfinite_metadata`
  - `test_wf05_runtime_trace_guard_detects_builder_call`
  - `test_malformed_processed_results_structured_failures`

`pip check` result: **No broken requirements found.** Tests did not generate production CSV/JSON outputs and did not regenerate or modify synthetic datasets. Pyomo `W1001`/`W1002` warnings remain visible from intentional out-of-domain mutation tests.

### 5.1 Checks that passed during technical tests with test tolerances
Using test-only tolerance values (not OD-3 approved production values) and valid processed reference results, verification `PASSED` for:
- real HiGHS Stage 1-only `daily_input.csv` (all applicable checks PASSED including OBJ-01/OBJ-02 with processed reference; Stage 2 checks N/A);
- real HiGHS disabled-battery `scenario_battery_disabled.csv` (SOC/mode/terminal checks N/A; fixed-zero/structural/cost reference checks PASSED);
- real HiGHS two-stage optimal `scenario_solar_surplus.csv` (`OBJ-03` N/A, `OBJ-04`/`OBJ-05` PASSED separately; OBJ-01/OBJ-02 PASSED with processed reference);
- real HiGHS Stage 1 fallback (`OBJ-03` PASSED; Stage 2 checks N/A; OBJ-01/OBJ-02 PASSED with processed reference);
- known manual dispatch and processed reconciliation fixtures.
- Without `processed_results`, OBJ-01/OBJ-02 are `NOT_RUN` (never PASSED/zero residual); overall verification remains `NOT_RUN` even when test tolerances are configured, by approved fail-closed precedence.

### 5.2 Checks remaining `NOT_RUN` under unapproved OD-3 values
With project/example configuration (null tolerances), all tolerance-dependent checks remain `NOT_RUN`, including:
- kW-dependent: `EB-01`, `EB-02` (when applicable), `PV-01`–`PV-04` (when applicable), `SC-01`/`SC-02` (when applicable), `NG-01`, `GR-01`/`GR-02`, `GR-04` (derived), `BAT-01`/`BAT-02`/`BAT-04`/`BAT-06` (when applicable), `SOC-02`;
- state kWh: `SOC-03`, `BAT-05`;
- aggregate kWh: `EA-01`–`EA-05` when applicable, `OBJ-05`;
- RM: `OBJ-01`–`OBJ-04`.
- Additionally, `OBJ-01`/`OBJ-02` are `NOT_RUN` whenever `processed_results` or required processed cost-reference fields are unavailable, even if `validation_residual_tolerance_rm` is configured.
`verification_status` remains `NOT_RUN`; no Phase 11 `PASSED` claim is made under unapproved values or missing references.

---

## 6. Outstanding Calibration Evidence (OD-3 — NOT YET APPROVED)

No numeric OD-3 tolerance values have been approved. The OD-3 calibration plan in `docs/phase-11-verification-design.md` §7.6 requires:
1. solver/backend versions and solver feasibility metadata across representative runs;
2. operating scales and scenario coverage across existing synthetic profiles/configs;
3. full-precision residual distributions/statistics per check ID and unit (including aggregate formulas/horizon);
4. floating-point/solver feasibility analysis;
5. boundary, mutation, cross-unit, missing-tolerance and real-HiGHS test evidence;
6. evidence package with candidate values/rationale/headroom and explicit owner approval/configuration for `validation_residual_tolerance_kw`, `validation_residual_tolerance_kwh`, `validation_residual_tolerance_kwh_aggregate`, `validation_residual_tolerance_rm`.

Until that approval, implementation must remain fail-closed and no verification report may be `PASSED`.

---

## 7. Design Deviations, Known Limitations and Deferred Items

- **F-01 correction (Step 6A) — OBJ-01/OBJ-02 independent reference semantics:** the previous tautological no-processed path (`[0.0] * 24` residual/PASSED) is removed. OBJ-01/OBJ-02 now reconcile independently recalculated grid/degradation interval costs and totals against the processed interval (`grid_cost_rm` / `battery_degradation_cost_rm`) and summary (`summary.cost_rm.grid_import` / `battery_degradation`) reference values using full precision and `validation_residual_tolerance_rm`. Missing `processed_results` or missing reference fields → `NOT_RUN`; invalid, non-finite, negative or malformed reference data → `FAILED`; residual <= tolerance → `PASSED`; residual > tolerance → `FAILED`; missing/null RM tolerance → `NOT_RUN`. No artificial zero residuals/self-comparison remain. `OBJ-03`/`OBJ-04`/`OBJ-05` semantics are unchanged; `EA-01`/`EA-05` remain `NOT_APPLICABLE` when processed results are absent.
- **F-02 remediation applied (Steps 6B/6D/6F; pending owner re-review):** added BAT-05 minimum/target terminal policy valid/invalid/config-rejection/state-missing and exact tolerance-boundary tests; below/equal/above boundary tests for remaining kW/state/aggregate/RM checks with distinct key tolerances; OBJ-04 non-zero epsilon limit boundaries; key-substitution detection; EB-02 pass/fail/N/A; SC-02 no-surplus N/A/surplus pass; SOC-01 config failure rejection; WF-06/WF-07 missing/NaN/±Inf metadata tests.
- **F-03 remediation applied (Step 6D; pending owner re-review):** `WF-05` uses `_CallTraceGuard` (`sys.setprofile`, current thread) monitoring exact verified entry points: `optimization.optimization_model.build_optimization_model`, `optimization.solver.solve_stage`, `optimization.solver.solve_optimization`, `pyomo.contrib.solver.common.persistent.solve` (`Highs.solve` = `PersistentSolverMixin.solve`) and `pyomo.contrib.solver.solvers.highs._solve`. Zero monitored calls → `PASSED`; any monitored call → `FAILED`. Guard preserves/chains existing profile hooks, restores on normal/exception exit, supports nested/repeated use, and does not patch/rebuild/solve. Diagnostics/extra report diagnostics explicitly state current-thread Python-call scope; other threads, native/subprocess paths and unmonitored wrappers are out of scope.
- **F-04 remediation applied (Steps 6B/6D/6F; pending owner re-review):** processed-result consumers validate malformed/missing summary/intervals/mappings and return structured `FAILED`/`NOT_RUN`; scalar/aggregate checks report scalar diagnostics with `failed_intervals=()`; `EA-05` remains `unit="status"` with no mixed-unit numeric residual, rejects booleans/numeric strings/non-finite/negative values for numeric fields, and reconciles interval fields, summary energy totals including `pv_energy_utilized`, summary `cost_rm.total_operating` (components via OBJ-01/02), summary SOC endpoints and Phase 10 `validation_status`. OBJ-01/02 malformed interval rows and mixed missing+invalid reference fields fail closed as `FAILED`; missing required fields remain `NOT_RUN`. EA-05 does not reconcile serialized exports or non-model metadata; this limitation is explicitly documented (including design document) rather than claiming complete export verification.
- **F-05 intact:** all four approved optional verification tolerance keys remain present in `config/system_config.example.yaml` with `null` values only, matching `docs/05`. No numeric OD-3 values exist in source/configuration.
- **Step 6F reconciliation:** NEW-01 malformed OBJ interval row now `FAILED`; NEW-02/03 design document reconciled (implemented tolerance keys, EA-05 processed-only scope vs original serialized export proposal); NEW-04 EA-05 docstring corrected to `cost_rm.total_operating`; NEW-05 Stage 2 ±Infinity and EA-05 NaN/±Inf/negative/boolean/string direct tests added.
- **Remaining LOW items:** intentional Pyomo W1001/W1002 warnings from adversarial mutation tests retained (suppressing could hide solver warnings); timing variance in reports is benign; OD-3 numeric calibration values remain unapproved/outstanding.
- **No mathematical equation/model/solver changes** were introduced in the corrections; all 41 check IDs and overall status precedence remain implemented.
- **Implementation detail — `EA-05` structural reconciliation:** reports status/field completeness and diagnostics rather than a single mixed-unit residual scalar; numeric strings are invalid in the in-memory processed schema and are not silently coerced. Full serialized CSV/JSON export-file reconciliation and non-model summary metadata (indicators/solver/workflow) are outside EA-05 scope and not claimed as verified.
- **`WF-04` structural consistency:** uses exact equality for model parameter/input/config consistency (not a verification residual tolerance); invalid/missing values handled by `WF-03`.
- **Two-stage limitation:** Stage 1 dispatch/objective is not independently recomputed; `Z1_stage1_opt` recorded metadata is used as bound reference in `OBJ-04`. No `solver.py` change.
- **R-07 and D-08 remain deferred:** `PV-04` is mathematical only; no physical topology/inverter engineering validation; no real-world performance/savings/payback claims.
- **`SOC-01` exact config check:** invalid config is rejected by `validate_config` before verification; no flow-derived tolerance is applied.
- **Phase 10 compatibility:** Phase 10 `validation_status` remains `"not_validated"`; Phase 11 report/status is separate; no CSV/JSON schema changes.
- **No numerical tolerance values assigned:** OD-3 remains unresolved; no production PASSED verification claim.
- **No Phase 12 work** started; Phase 11 is not accepted or closed.

---

## 8. Recommendation for Owner Review (Step 6F)

Step 6F low-severity finding reconciliation is complete per `docs/phase-11-step-6f-reconciliation-report.md`. Await owner review of that report before any further step; this step does not perform independent re-review. Before any Phase 11 acceptance or production verification `PASSED` claim, execute the OD-3 calibration plan and obtain explicit owner approval/configuration of numeric tolerance values for all required keys. Retain Phase 11 as Pending Review/not accepted until then; do not start Phase 12. Do not change Phase 10 exports or `validation_status` without separate approval.
