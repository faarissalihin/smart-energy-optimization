# Phase 11 — Step 6D Targeted Remediation Report

**Document:** `docs/phase-11-step-6d-remediation-report.md`\
**Phase:** 11 — Energy Balance and Model Verification (Step 6D targeted remediation of Step 6C findings)\
**Date:** 2026-12-26\
**Status:** Targeted remediation implemented and tested; pending owner/independent review (Step 6E/owner review not started)\
**Scope:** F-02, F-03, F-04 residual edge findings and F-07 documentation inconsistencies; F-01, F-05 and F-06 preserved\
**Phase state:** OD-3 remains **uncalibrated**; Phase 11 remains **unaccepted**; Phase 12 has **not started**.

---

## 1. Files Changed and Why

### Changed
- `src/optimization/model_verification.py`
  - Corrected `WF-05` runtime instrumentation (`_CallTraceGuard`, `_wf05_check`, `_CHECK_SPECS["WF-05"]`) to monitor the verified actual HiGHS/Pyomo entry points and precise project builder/solver functions, with current-thread Python-call scope explicitly documented.
  - Made prior profile-hook preservation/restoration and nested/repeated guard usage safe.
  - Added `_numeric_check` failure diagnostics naming failed interval indices.
  - Hardened `EA-05` (`_check_output_reconciliation`): rejects booleans and numeric strings for numeric processed fields, rejects negative/non-finite values, validates non-negative finite int/float values without silent coercion, expands field coverage (including `pv_energy_utilized`, summary total operating cost, summary SOC endpoints) and explicitly documents the exclusion of serialized exports/non-model metadata.
  - Changed `OBJ-01`/`OBJ-02` mixed missing+invalid reference-field precedence to fail closed as `FAILED` (invalid takes precedence over missing).
- `tests/test_optimization_constraints.py`
  - Extended BAT-05 minimum/target tests with exact state-tolerance boundaries and distinct test-only key values.
  - Extended remaining numeric-check boundaries with distinct test-only tolerances per key, added remaining kW checks (EB-02, PV-02, PV-04, SC-02, GR-01, NG-01, BAT-04, BAT-06), and asserted diagnostics/failed intervals.
  - Added `OBJ-04` non-zero epsilon cost-limit boundary coverage.
  - Added tolerance-key substitution detection across kW/state/aggregate/RM keys and `OBJ-05` vs RM/epsilon.
  - Added EA-05 boolean/string type rejection and field-coverage tests.
  - Added WF-05 tests for exact project/Highs entry points, verification FAILED integration, profile-hook preservation/restoration, exception restoration, nested/repeated guards and unrelated profile events.
  - Added mixed missing+invalid OBJ-01 reference precedence assertion.
- `docs/phase-11-implementation-report.md` — corrected stale statements (`config/system_config.example.yaml` updated with null keys, not unchanged; keys present not absent), updated test evidence/counts (138 total / 41 Phase 11), WF-05/EA-05 semantics and Step 6D status.
- `docs/model-verification-report.md` — corrected null-key wording, updated test evidence/counts, WF-05 scope and EA-05 type/field/limitation documentation, Step 6D status.
- `docs/phase-11-verification-design.md` — corrected stale “schema not yet implemented” status cells to implemented-in-Phase-11 with OD-3 values still pending, and clarified supporting API implementation status while preserving historical OD-1/OD-2/OD-3 decision records.
- `docs/project-status.md` — updated Phase 11 current status/counts and Step 6D pending-review wording; retained historical sections.
- `PROJECT-ROADMAP.md` — updated Phase 11 status row to 138 tests / 41 Phase 11 tests and Step 6D pending owner/independent review.
- `docs/project-inventory.md` — updated Phase 11 inventory/status paragraph to Step 6D pending owner/independent review.
- `docs/phase-11-step-6d-remediation-report.md` — this report (new).

### Inspected and left unchanged
- `config/system_config.example.yaml` — verified all four verification tolerance keys remain present with explicit `null` values; no Step 6D change was needed. No numeric production tolerance value was added or changed.
- `src/optimization/data_validator.py` — existing validation of the four tolerance keys remains intact; not changed in Step 6D.
- `src/optimization/solver.py`, `src/optimization/optimization_model.py` — not modified (no essential change required).
- `src/optimization/result_processor.py`, `src/optimization/result_exporter.py` — Phase 10 export schemas and `validation_status="not_validated"` unchanged.
- `data/synthetic/*`, `data/input/`, `data/output/` — not modified; `data/output/` remained empty.

---

## 2. F-02 Test Coverage Added

All new numeric fixtures use deliberately distinct test-only tolerance values per configuration; no test-only numeric values were inserted into production configuration.

### 2.1 BAT-05 terminal SOC tolerance boundaries
Extended `test_battery_terminal_policy_minimum_and_target`:
- State tolerance `validation_residual_tolerance_kwh = 0.5` with distinct kW/aggregate/RM test values.
- Minimum policy: terminal minimum `75 + delta` for delta `0.25`, `0.5`, `0.5001` → `PASSED`, `PASSED`, `FAILED`.
- Target policy: terminal target `75 + delta` for the same deltas → `PASSED`, `PASSED`, `FAILED`.
- Asserts status, 24-element residual tuple, maximum absolute residual, `failed_intervals=(24,)` on failure, and residual-exceeds diagnostic on failure.
- Existing valid/invalid/config-rejection/missing-state assertions retained.

### 2.2 Remaining numeric boundary coverage
Extended/reworked `test_tolerance_boundaries_for_remaining_numeric_checks` with distinct key values (`kW=0.5`, `state kWh=0.75`, `aggregate kWh=1.25`, `RM=1.5`) and below/equal/above boundaries:
- kW checks: `EB-02`, `PV-01`, `PV-02`, `PV-03`, `SC-01`, `SC-02`, `BAT-01`, `BAT-02`, `BAT-04`, `BAT-06`, `PV-04`, `GR-01`, `GR-02`, `NG-01`.
- State kWh: `SOC-03` (`0.375`/`0.75`/`0.7501`).
- Aggregate kWh: `EA-02`, `EA-03`, `EA-04` (`0.625`/`1.25`/`1.2501`).
- RM: `OBJ-03`, `OBJ-04` (`0.75`/`1.5`/`1.5001`), and `OBJ-05` uses aggregate `0.625`/`1.25`/`1.2501` (not RM/epsilon).
- Asserts expected status, residual/maximum residual, genuine interval vs empty `failed_intervals`, and diagnostics where applicable.

### 2.3 OBJ-04 non-zero epsilon boundaries
Added `test_obj04_nonzero_epsilon_cost_limit_boundaries`:
- `stage2_objective_tolerance_rm = 2.0`, `tau_RM = 0.5`, other test keys distinct (`kW=0.17`, `state=0.31`, `aggregate=0.63`).
- Tests Stage 2 primary cost below the `Z1 + 2.0` limit, equal to the limit, above the limit by `0.25`/`0.5` within `tau_RM`, and above by `0.5001` failing.
- Confirms ε shifts the constraint limit but is not substituted for `tau_RM`; asserts RM unit, residual, empty `failed_intervals`, scalar diagnostic.

### 2.4 Tolerance-key substitution detection
Added `test_tolerance_key_substitution_detection` with deliberately different key values in each configuration:
- For `EB-01` (kW), `SOC-03` (state kWh), `EA-02` (aggregate kWh), `OBJ-03` (RM), and `OBJ-05` (aggregate kWh vs RM/epsilon), residuals of `0.5` are tested in two configurations where only the intended key admits or rejects the residual.
- Confirms each check reads its designated key and would fail under plausible wrong-key substitution.

### 2.5 Other retained/added assertions
- Existing `test_eb02_na_and_failure`, `test_sc02_no_surplus_not_applicable_and_surplus_pass`, `test_soc01_configuration_failure_rejected`, `test_wf06_wf07_missing_and_nonfinite_metadata`, `test_malformed_processed_results_structured_failures`, OBJ-01/02 reference tests and all prior tests remain present and passing.
- Added mixed missing+invalid OBJ-01 reference assertion (`FAILED` precedence).
- Added EA-05 and WF-05 tests detailed in §§3–6.

---

## 3. F-03 Exact Monitored Function/Module Identities and Evidence

Runtime introspection against the installed environment (`Pyomo 6.11.0`, `highspy 1.16.1`) established:

- `Highs.solve` is inherited from `PersistentSolverMixin.solve`:
  - class: `pyomo.contrib.solver.solvers.highs.Highs`
  - `Highs.solve.__module__` = `pyomo.contrib.solver.common.persistent`
  - `Highs.solve.__qualname__` = `PersistentSolverMixin.solve`
  - `Highs.solve.__name__` = `solve`
  - `Highs.solve is PersistentSolverMixin.solve` = `True`
- A runtime `sys.setprofile` trace over a real `solve_optimization` / `Highs().solve` call observed these actual frames:
  - `optimization.solver :: solve_optimization`
  - `optimization.optimization_model :: build_optimization_model`
  - `optimization.solver :: solve_stage`
  - `pyomo.contrib.solver.common.persistent :: solve`
  - `pyomo.contrib.solver.solvers.highs :: _solve`

`_CallTraceGuard._MONITORED_ENTRY_POINTS` now contains exactly:

```python
("optimization.optimization_model", "build_optimization_model")
("optimization.solver", "solve_stage")
("optimization.solver", "solve_optimization")
("pyomo.contrib.solver.common.persistent", "solve")
("pyomo.contrib.solver.solvers.highs", "_solve")
```

The old incorrect predicate `module.startswith("pyomo.contrib.solver.solvers.highs") and function == "solve"` was removed and replaced with exact `(module, function)` tuple matching. `WF-05` diagnostics/applicability and report extra diagnostics now list the monitored entry points and state the current-thread Python-call scope.

### 3.1 Detection tests
- `test_wf05_runtime_trace_guard_detects_builder_call` — direct `build_optimization_model`.
- `test_wf05_guard_detects_monitored_project_and_highs_entry_points` — direct `solve_stage`, direct `Highs().solve(model)` and direct `solve_optimization`, asserting observed exact entry points including `pyomo.contrib.solver.common.persistent.solve` and `pyomo.contrib.solver.solvers.highs._solve`.
- `test_wf05_verification_reports_failed_when_monitored_call_occurs` — injects a monitored builder call during verification via test-only patch of `_verify_optimization_result_impl`; asserts `WF-05 FAILED`, overall `FAILED`, `WF-05` in `failed_constraints`, and diagnostic identifies the captured call.
- `test_no_rebuild_or_resolve_during_verification` — normal verification with patched builder/HiGHS solve remains `WF-05 PASSED`.

---

## 4. Profile-Hook Restoration and Nested-Guard Test Results

Implemented `_CallTraceGuard` with a per-guard stack of previous profile hooks and a stable callback reference; `__enter__` saves `sys.getprofile()` and installs the callback; `__exit__` restores the saved hook on normal or exceptional exit. The callback chains to a previous hook unless it is the same callback, preserving events for prior hooks.

Tests added and passing:
- `test_wf05_profile_hook_restoration_and_nested_guards`
  - Pre-installed custom profile hook receives events through guard chaining.
  - Nested separate guards: inner exit restores outer guard; outer exit restores original hook.
  - Builder call inside inner guard is observed by both guards.
  - Repeated/same-instance nested guard exits restore original hook and retain observed calls.
  - Normal completion leaves the original hook installed.
- `test_wf05_profile_hook_restoration_after_exception`
  - Exception inside guard restores the pre-installed hook.
  - Exception inside guard with `sys.getprofile() is None` restores `None`.
- `test_wf05_unrelated_profile_events_do_not_false_fail`
  - Unrelated Python calls/events produce empty `observed` list, prior hook receives events, and hook is restored.
  - Normal verification (`test_no_rebuild_or_resolve_during_verification`) does not produce a false `WF-05 FAILED`.

---

## 5. WF-05 Limitations and Final Semantics

Final semantics implemented:

- `WF-05` monitors current-thread Python `call` events via `sys.setprofile` for the five exact `(module, function)` entry points listed in §3.
- Zero monitored calls during verification → `PASSED` with diagnostic: “No monitored Python builder/solver entry-point calls observed in the current thread during verification.”
- Any monitored call during verification → `FAILED` with diagnostic listing captured call identities; trace failures are never suppressed.
- Eligibility/verification report includes extra diagnostic: “WF-05 uses current-thread sys.setprofile Python call tracing over monitored builder/solver entry points; other threads, native/subprocess paths and unmonitored wrappers are outside its scope.”

Explicit limitations (documented in code/docstrings and report):
- `sys.setprofile` observes Python calls in the current thread only.
- Other threads, native extensions/highspy direct API bypassing Pyomo entry points, subprocesses, or alternate unmonitored wrappers can escape detection.
- The guard does not perform a model object identity comparison beyond reading the accepted model handoff; it is not proof that no model-building or solver activity can occur under all execution conditions.
- `WF-05` therefore attests only the monitored entry points/current-thread Python trace, not universal absence of solver activity.

---

## 6. F-04 EA-05 Type and Field-Coverage Decisions

### 6.1 Type decisions implemented
- **Booleans rejected:** all numeric interval fields, SOC fields and summary numeric fields reject `bool` (`True`/`False`) rather than accepting `float(True)`/`float(False)`.
- **Numeric strings rejected:** numeric strings (e.g., `"0.0"`, `"75.0"`) are not valid in the in-memory `ProcessedOptimizationResults` numeric schema and are rejected as invalid type rather than silently coerced. Serialization to CSV/JSON occurs later in Phase 10; EA-05 does not accept serialized strings as full-precision processed values.
- **Non-numeric/unsupported types rejected** without silent coercion.
- **Finite, non-negative required** for reconciled interval flows/costs/SOC/SOC% and summary energy/cost/SOC fields; NaN/Inf/negative values produce structured errors.
- **No mixed-unit numeric residual:** `EA-05` remains `unit="status"`, `residuals=None`, `maximum_absolute_residual=None`; diagnostics are text strings. Scalar/aggregate checks still use empty `failed_intervals` and scalar diagnostics with no fabricated interval indices.

### 6.2 Fields reconciled by EA-05
When `processed_results` is supplied:
- Every processed interval row: timestamp match; `building_load_kw`, `pv_available_kw`, `pv_to_load_kw`, `pv_to_battery_kw`, `pv_curtailed_kw`, `grid_import_kw`, `battery_charge_kw`, `battery_discharge_kw` within `tau_kW`; `grid_cost_rm` and `battery_degradation_cost_rm` within `tau_RM`; enabled battery `battery_soc_kwh` within `tau_kWh,state` and `battery_soc_percent` within converted state tolerance; disabled battery SOC/SOC% must be null.
- Summary `energy_kwh`: `building_load`, `pv_available`, `pv_to_load`, `pv_to_battery`, `pv_energy_utilized` (new), `pv_curtailed`, `grid_import`, `battery_charge`, `battery_discharge` within `tau_kWh,aggregate`.
- Summary `cost_rm.total_operating` within `tau_RM` (grid/degradation component summary totals are reconciled by `OBJ-01`/`OBJ-02`).
- Summary `soc.initial_kwh`/`final_kwh`: enabled battery numeric finite non-negative within `tau_kWh,state`; disabled battery fields required present and null.
- `validation_status` must remain `"not_validated"`.

### 6.3 Explicitly out of EA-05 scope / limitation
EA-05 reconciles supplied in-memory full-precision `ProcessedOptimizationResults` fields only. It does **not** reconcile:
- rounded CSV/JSON serialized export files or exported rounded values (no export-file input is accepted by Phase 11 verifier);
- non-model summary metadata (`indicators`, `solver`, `workflow`, run metadata, `pv_energy_utilized` is now included in energy checks; other non-model metadata remains outside);
- omitted fields not listed above.

This limitation is documented in the EA-05 docstring/applicability text, implementation report, model verification report and this report; no complete export-verification claim is made. Tests `test_ea05_rejects_boolean_and_string_numeric_fields` and `test_ea05_reconciles_required_processed_field_coverage` verify the type and included-field behavior.

---

## 7. F-07 Documentation Corrections

- `docs/phase-11-implementation-report.md`
  - Removed contradictory “example configuration remains unchanged” statement; now records all four tolerance keys present with explicit `null` values (no numeric OD-3 values).
  - Updated test counts to 138 total / 41 Phase 11 and timing to `14.082s`; added Step 6D test names; `pip check` result recorded.
  - Updated WF-05 row/limitations, EA-05 type/field/scope, F-02/F-03/F-04 statuses as remediation applied pending owner review; corrected recommendation to Step 6E/owner review.
- `docs/model-verification-report.md`
  - Corrected “new keys absent/unset” to all four keys present and explicitly `null`.
  - Updated test evidence to 138/41 and timing `14.082s`; `pip check` clean.
  - Updated WF-05 monitored identities/scope limitation, EA-05 type/field/scope limitation, Step 6D status and remaining limitations.
- `docs/phase-11-verification-design.md`
  - Corrected schema-status cells for `validation_residual_tolerance_kwh`, `_kwh_aggregate` and `_rm` from “schema not yet implemented” to implemented in Phase 11 Step 4 with OD-3 values still pending; clarified supporting API implementation status; preserved historical OD-1/OD-2/OD-3 decision record.
- `docs/project-status.md`, `PROJECT-ROADMAP.md`, `docs/project-inventory.md`
  - Updated Phase 11 current status to 138 tests / 41 Phase 11 tests, Step 6D targeted remediation completed pending owner/independent review, F-01/F-05/F-06 intact, OD-3 unapproved, Phase 11 not accepted, Phase 12 not started.
  - Did not rewrite historical sections to conceal prior states; current vs historical state remains distinguishable.
- `config/system_config.example.yaml` — verified present/null; unchanged in Step 6D.
- No documentation claims Phase 11 acceptance or production verification.

---

## 8. Exact Test Command and Result

Command:

```bash
.venv/bin/python -m unittest discover -s tests -v
```

Result:

```text
Ran 138 tests in 14.082s
OK
```

- Executed: **138**; passed: **138**; failed: **0**; skipped: **0**.
- Phase 11 tests in `tests/test_optimization_constraints.py`: **41**.
- Existing Phase 07–10 tests: **97**, all passing.
- `pip check`: **No broken requirements found.**
- Pyomo W1001/W1002 warnings remain visible from intentional adversarial mutation tests (F-06 preserved); not suppressed.
- `data/output/` remained empty; no datasets or outputs modified.

### Regression protection confirmation
- **F-01 intact:** OBJ-01/OBJ-02 still require independent processed references; missing processed/fields → `NOT_RUN`; invalid/non-finite/negative/malformed → `FAILED`; mixed missing+invalid → `FAILED`; no zero self-comparison; tests pass.
- **F-05 intact:** all four optional tolerance keys remain present and `null` in `config/system_config.example.yaml`; no numeric OD-3 production value exists.
- **F-06 intact:** W1001/W1002 warnings remain visible.
- **Fail-closed null behavior intact:** null tolerances continue to produce `NOT_RUN` for dependent checks; example configuration overall verification remains `NOT_RUN`; no `PASSED` claim.
- **Status precedence intact:** `FAILED > NOT_RUN > PASSED`; `NOT_APPLICABLE` excludes only inapplicable checks; tests cover.
- **Phase 10 unchanged:** export schemas and `validation_status="not_validated"` untouched; Phase 11 report status separate.
- **No Phase 12 work started; no commit or push performed.**

---

## 9. Unresolved Findings and Remaining Limitations

- **OD-3 remains uncalibrated and not approved.** No numeric production tolerance values were added; calibration evidence package and owner approval remain outstanding. All four example keys remain `null`; no production `PASSED` claim or Phase 11 acceptance.
- **Stage 2 infinite objective metadata** is still not separately unit-tested (Stage 1 Inf and Stage 2 NaN/None are tested); code path checks finite via `WF-07` and is covered indirectly.
- **Malformed processed interval row object** in OBJ-01/02 is classified as missing reference field → `NOT_RUN` rather than `FAILED`; mixed missing+invalid fields now return `FAILED`. Neither can produce `PASSED`.
- **EA-05 scope limitation:** serialized CSV/JSON exports and non-model summary metadata are not reconciled; documented explicitly rather than claiming complete export verification.
- **WF-05 scope limitation:** current-thread Python-call tracing only; other threads, native/subprocess/unmonitored wrappers outside scope; explicitly documented in code/diagnostics/report.
- **F-06 warnings:** retained intentionally for visibility from adversarial mutation tests.

---

## 10. Phase State and Explicit Statements

- **OD-3 remains uncalibrated:** no calibration activity was started, no numeric tolerance values were proposed or approved, and all four OD-3 keys remain `null` in configuration.
- **Phase 11 remains unaccepted** and Pending Review.
- **Phase 12 has not started.**
- **No Step 6E was performed**; owner/independent review of this report is required before any Step 6E or further phase work.
- No changes to `solver.py`, `optimization_model.py`, Phase 10 export schemas/`validation_status`, datasets or optimization outputs; no commits or pushes.
