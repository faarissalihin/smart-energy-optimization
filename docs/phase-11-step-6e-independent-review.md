# Phase 11 — Step 6E Independent Re-Review

**Document:** `docs/phase-11-step-6e-independent-review.md`\
**Phase:** 11 — Energy Balance and Model Verification (Step 6E independent review of Step 6D remediation)\
**Date:** 2026-12-26\
**Mode:** Review-only; no source, test, configuration, dataset, output, solver or mathematical-model changes\
**Final recommendation:** **`NOT_READY_FOR_OD3_CALIBRATION`**\
**Phase state:** Phase 11 remains **unaccepted**; Phase 12 has **not started**.

---

## 1. Review Scope and Methodology

This review independently verified the Step 6D remediation reported in `docs/phase-11-step-6d-remediation-report.md` against the implementation, tests, approved design, existing review findings and configuration. Scope covered:

- F-03 `WF-05` runtime trace guard identity, behavior, hook restoration and limitations;
- F-02 boundary/key-substitution tests and remaining coverage gaps;
- F-04 `EA-05` type validation, field coverage, units and documentation exclusions;
- F-01 OBJ-01/OBJ-02 reference semantics and malformed-row classification;
- OBJ-04/OBJ-05 Stage 2 edge cases, especially non-zero epsilon and non-finite metadata;
- F-05/F-06/F-07 regression checks and documentation consistency;
- all 41 verification checks, mathematical units and status precedence;
- OD-3 calibration readiness.

Method:

1. Static inspection of `_CallTraceGuard`, `_check_output_reconciliation`, `_cost_component_reference_check`, Stage 2 checks, report status logic and all 41 check definitions.
2. Code-level inspection of new/changed tests and their assertions, not only test names/counts.
3. Runtime introspection of `Highs.solve`/`PersistentSolverMixin.solve` and runtime profile evidence from real HiGHS calls.
4. Documentation/config cross-checks for stale claims, explicit exclusions and Phase acceptance/status wording.
5. Full test-suite execution and `pip check`; test results were used as evidence, not as standalone proof of mathematical correctness.

No corrections were implemented and no OD-3 numeric value or calibration evidence was produced.

---

## 2. Files Inspected

### Implementation/configuration
- `src/optimization/model_verification.py`
- `src/optimization/data_validator.py`
- `src/optimization/optimization_model.py`
- `src/optimization/solver.py`
- `src/optimization/result_processor.py`
- `src/optimization/result_exporter.py`
- `config/system_config.example.yaml`
- `config/system_config.yaml` (placeholder inspected only)

### Tests/data
- `tests/test_optimization_constraints.py` (all 41 Phase 11 tests inspected)
- Full existing test suite executed
- `data/synthetic/` inventory and `data/input/` / `data/output/` state

### Documentation
- `docs/phase-11-verification-design.md`
- `docs/phase-11-final-technical-review.md`
- `docs/phase-11-implementation-report.md`
- `docs/model-verification-report.md`
- `docs/phase-11-step-6c-independent-review.md`
- `docs/phase-11-step-6d-remediation-report.md`
- `docs/05-input-dataset-specification.md`
- `docs/sample-data-assumptions.md`
- `docs/decision-log.md` (relevant Phase 11/OD references)
- `docs/project-status.md`
- `PROJECT-ROADMAP.md`
- `docs/project-inventory.md`

### Files changed by this review
- **Created only:** `docs/phase-11-step-6e-independent-review.md`
- No source, test, configuration, dataset, output or other documentation file was modified.

---

## 3. Test Command and Result

Command executed:

```bash
.venv/bin/python -m unittest discover -s tests -v
```

Result:

```text
Ran 138 tests in 14.322s
OK
```

- Executed: **138**; passed: **138**; failed: **0**; skipped: **0**.
- Phase 11 tests: **41**; existing Phase 07–10 tests: **97**.
- `pip check`: **No broken requirements found.**
- Pyomo `W1001`/`W1002` warnings remain visible (**21 occurrences** in the run: 11 `W1001`, 10 `W1002`) from intentional adversarial mutation tests; not suppressed.
- `data/output/` remained empty; no datasets or outputs modified.

---

## 4. Finding-by-Finding Status

| Finding | Status | Basis |
|---|---|---|
| **F-01** — OBJ-01/OBJ-02 reference semantics | **RESOLVED** | Step 6A semantics remain intact: missing processed/reference fields → `NOT_RUN`; invalid/bool/non-finite/negative/mixed missing+invalid → `FAILED`; summary residual included in maximum; no artificial zeros/self-comparison. Malformed row-object classification remains a LOW edge finding (NEW-01), not a regression and never a `PASSED`. |
| **F-02** — Boundary and tolerance-key tests | **RESOLVED** | BAT-05 minimum/target exact state-tolerance boundaries, remaining kW boundaries, OBJ-04 non-zero epsilon boundaries, distinct per-key tolerances and substitution detection are implemented and pass. Remaining low test gaps (Stage 2 `Inf` metadata; direct EA-05 NaN/Inf/negative assertions) are non-blocking and listed under NEW-05. |
| **F-03** — WF-05 runtime trace guard | **RESOLVED (scoped current-thread instrumentation)** | Monitored identities match actual callable/runtime frames including `pyomo.contrib.solver.common.persistent.solve` and `pyomo.contrib.solver.solvers.highs._solve`; detection, non-detection, hook preservation/restoration, exception and nested/repeated guard tests pass. WF-05 does not prove absence of model/solver activity outside current-thread monitored Python entry points; scope is explicit in code/diagnostics/docs. |
| **F-04** — EA-05 structural validation | **RESOLVED (declared processed-results scope; residual LOW findings)** | Boolean/string/negative/non-finite rejection and unit-specific field comparisons are implemented; `unit="status"`, no mixed numeric residual/max, no fabricated interval indices; `pv_energy_utilized`, summary total cost, SOC endpoints and `validation_status` covered. Residual issues: design-document EA-05 export scope inconsistency (NEW-02), minor docstring wording (NEW-04), direct EA-05 non-finite/negative test gap (NEW-05). |
| **F-05** — Optional tolerance keys | **RESOLVED** | All four OD-3 keys remain present and explicitly `null` in `config/system_config.example.yaml`; validator/config docs aligned; null behavior fail-closed. |
| **F-06** — Pyomo mutation warnings | **RESOLVED / ACCEPTABLE INTENTIONAL LIMITATION** | W1001/W1002 warnings remain visible and originate only from intentional out-of-domain mutation tests; production verifier contains no `.value =` mutations. |
| **F-07** — Documentation reconciliation | **PARTIALLY RESOLVED** | Most stale statements were corrected and current status tables no longer prematurely accept Phase 11. However `docs/phase-11-verification-design.md` still contains stale/imprecise statements: §7.1 line 530 says new keys “not yet in schema” (implemented); EA-05 design row/§4.5 still require rounded serialized export reconciliation without documenting the implementation exclusion; line 706 says “approved future keys.” See NEW-02/NEW-03. |

---

## 5. Evidence by Finding

### 5.1 F-01 — OBJ-01/OBJ-02 reference semantics

Inspected `_cost_component_reference_check` (`src/optimization/model_verification.py:540-700`) and tests:

- Missing RM tolerance → `NOT_RUN` before reference access.
- `processed_results is None` → `NOT_RUN`, `residuals=None`, `maximum_absolute_residual=None`, diagnostic requiring processed reference; no synthetic zero vector.
- Missing `intervals`/`summary`, non-sized intervals, interval-count mismatch, non-mapping summary/cost mapping → structured `FAILED`.
- Invalid interval/summary reference values: bool, non-int/float, NaN, Inf, negative → `FAILED`.
- Mixed missing+invalid reference fields now return `FAILED` (invalid checked before missing); test added (`grid_cost_rm=NaN` plus missing summary `grid_import`) asserts OBJ-01 `FAILED`.
- Missing individual interval cost fields or missing summary cost fields (with no invalid fields) → `NOT_RUN`; tests assert no residual and overall not `PASSED`.
- Interval costs independently recomputed `tariff * grid_import * dt` / degradation rate × `(charge + discharge) * dt`; summary total independently summed; residuals are `abs(calc - reference)`; `maximum_absolute_residual = max(max(interval_diffs), summary_diff)`.
- Null RM tolerance test returns OBJ-01/02 `NOT_RUN`, no residuals.
- No artificial zero references/self-comparison found.

**Malformed interval row distinction:** A row such as `object()` lacks the expected attribute, so `getattr(row, interval_field, _MISSING)` records a missing field and returns `NOT_RUN` in OBJ-01/02; EA-05 treats the same row as malformed and returns `FAILED`. This distinguishes unavailable data (missing field → `NOT_RUN`) from present-but-invalid data (malformed row should arguably be `FAILED` under the Step 6A/6C wording). Current behavior is fail-closed (never `PASSED`), was present before Step 6D, and is recorded as NEW-01 LOW for owner/implementation clarification. It does not regress F-01's core no-tautology semantics.

### 5.2 F-02 — Boundary and tolerance-key tests

Verified test bodies and assertions:

- **BAT-05:** `test_battery_terminal_policy_minimum_and_target` tests minimum and target policies with residual deltas `0.25`, `0.5`, `0.5001` against state tolerance `0.5`, distinct other test tolerances (`0.11`/`0.77`/`1.23`), asserts status, 24-element residual tuple, max residual, `(24,)` failed interval on failure, and failure diagnostic. Valid/invalid config rejection and missing terminal state `WF-03` failure retained.
- **Remaining kW boundaries:** `test_tolerance_boundaries_for_remaining_numeric_checks` uses distinct test-only tolerances (`kW=0.5`, state `0.75`, aggregate `1.25`, RM `1.5`) and tests below/equal/above (`0.25`/`0.5`/`0.5001`) for `EB-02`, `PV-01`, `PV-02`, `PV-03`, `SC-01`, `SC-02`, `BAT-01`, `BAT-02`, `BAT-04`, `BAT-06`, `PV-04`, `GR-01`, `GR-02`, `NG-01`. It asserts status, max residual, genuine interval indices or scalar empty indices, and diagnostics.
- **State/aggregate/RM boundaries:** `SOC-03` uses `0.375`/`0.75`/`0.7501`; `EA-02`/`EA-03`/`EA-04` use `0.625`/`1.25`/`1.2501`; `OBJ-03`/`OBJ-04` use `0.75`/`1.5`/`1.5001`; `OBJ-05` uses aggregate `0.625`/`1.25`/`1.2501`.
- **OBJ-04 non-zero epsilon:** `test_obj04_nonzero_epsilon_cost_limit_boundaries` uses ε `2.0`, τ_RM `0.5`, distinct other keys, and checks below limit, equal limit, above limit within τ (`0.25`/`0.5`), and above τ (`0.5001`), asserting RM unit, scalar residual, empty failed intervals and scalar diagnostics. Confirms ε shifts the limit but is not a tolerance.
- **Tolerance-key substitution:** `test_tolerance_key_substitution_detection`:
  - `EB-01`: config A (`kw=1.0`, state `0.2`, agg `0.3`, rm `0.4`) admits residual `0.5`, so wrong state/agg/RM keys (all <0.5) would fail; config B (`kw=0.1`, state `1.0`, agg `1.5`, rm `2.0`) rejects residual `0.5`, so wrong larger keys would pass. Together detect all three substitutions plus intended kW key.
  - `SOC-03`: same two-sided construction with intended state key; wrong kW/agg/RM keys would fail the pass case or wrongly pass the fail case.
  - `EA-02`: same two-sided construction for aggregate key; wrong kW/state/RM keys detected.
  - `OBJ-03`: same two-sided construction for RM key; wrong kW/state/agg keys detected.
  - `OBJ-05`: two-stage config with ε `3.0`, RM `2.0`; pass config agg `1.0` (others kW `.2`, state `.3`, rm `2.0`, ε `3.0`) admits `0.5`; fail config agg `0.1` (others kw `1.0`, state `1.5`, rm `2.0`, ε `3.0`) rejects `0.5`, so wrong kW/state/RM/ε substitutions are detected.
- **EB-02/SC-02/SOC-01/WF-06/WF-07** existing tests remain as previously added; `WF-06/WF-07` covers stage1/stage2 missing, stage1 NaN/Inf, stage2 NaN/None.

Remaining meaningful gaps (LOW): Stage 2 `Inf` objective metadata not separately tested (same `math.isfinite` code branch as NaN, but an explicit test would be cleaner); no direct EA-05 test for NaN/Inf/negative values (code uses `checked_number` and inspection confirms rejection); malformed-row OBJ classification noted above; `BAT-05` target/minimum boundaries covered but not negative-side target difference from initial? Current target uses above-target residual; absolute equality also covered by existing target 80 fail, so adequate.

### 5.3 F-03 — WF-05 runtime trace guard

Independently verified identities:

- Runtime introspection showed `Highs.solve.__module__ == "pyomo.contrib.solver.common.persistent"`, `__qualname__ == "PersistentSolverMixin.solve"`, `Highs.solve is PersistentSolverMixin.solve == True`.
- A runtime `sys.setprofile` trace over real `solve_optimization`/`Highs().solve` calls observed frames:
  - `optimization.optimization_model.build_optimization_model`
  - `optimization.solver.solve_optimization`
  - `optimization.solver.solve_stage`
  - `pyomo.contrib.solver.common.persistent.solve`
  - `pyomo.contrib.solver.solvers.highs._solve`

`_CallTraceGuard._MONITORED_ENTRY_POINTS` now matches all five exact `(module, function)` pairs. The old incorrect `highs` module + `solve` predicate was removed.

Guard behavior verified:

- `sys.setprofile` hooks Python `call` events; only exact monitored module/function tuples append `observed_calls`; all other events/functions are ignored (unrelated-profile-events test asserts empty observation list).
- `verify_optimization_result` wraps the entire `_verify_optimization_result_impl` in `_CallTraceGuard`, so trace covers config validation, eligibility, snapshot reading and checks.
- Prior hook is saved in a per-instance stack, chained to on events unless it is the guard's own callback, and restored in `__exit__`; normal and exception tests confirm restoration, including previous hook and `None`.
- Nested separate guards and repeated same-instance nested guards restore the correct hook; tests assert both.
- Detection tests cover direct builder, direct `solve_stage`, direct `Highs().solve`, direct `solve_optimization`, and simulated monitored call during verification yielding `WF-05 FAILED`/overall `FAILED`.
- No code path in review was found to leave the profile hook installed after normal/exception context exit. (If `sys.setprofile` itself failed in `__exit__`, restoration could not be guaranteed, but the restored value is always `None` or a valid previously returned callable.)

**Limitations and false-PASSED risk:** `sys.setprofile` is current-thread, Python-call instrumentation only. Calls in other threads, direct highspy/native solver paths that bypass monitored Python frames, subprocesses, or alternative unmonitored builder/solver implementations would not be detected. `_wf05_check` applicability/diagnostic explicitly list monitored entry points and say “current thread”; normal report extra diagnostics explicitly state other threads/native/subprocess/unmonitored wrappers are outside scope. `_failure_report` paths do not include the extra-scope diagnostic, but their `WF-05` check applicability/diagnostic still carry the monitored/current-thread wording. WF-05 `PASSED` therefore means only “no monitored current-thread Python entry-point calls observed,” not universal no-solver proof. This limitation should continue to be respected in acceptance/calibration claims.

### 5.4 F-04 — EA-05 structural validation

Verified in `_check_output_reconciliation`:

- Numeric helper `checked_number` rejects `_MISSING`/None (missing), booleans, non-int/float including numeric strings, NaN/Inf (non-finite), and negative values (`nonnegative=True`). Tests `test_ea05_rejects_boolean_and_string_numeric_fields` cover bool `False` and numeric string `"0.0"` on a zero-valued interval field and bool/string on SOC field; asserts `unit="status"`, `residuals=None`, `maximum_absolute_residual=None`, failure diagnostic.
- Interval fields compared to snapshot/validated references: timestamp; building load, PV available, PV-to-load, PV-to-battery, PV curtailed, grid import, charge/discharge against snapshot values with `tau_kW`; grid/degradation costs against independently calculated `grid_costs`/`deg_costs` with `tau_RM`; enabled battery SOC vs snapshot SOC with `tau_kWh,state`, SOC% vs `soc / nominal_capacity * 100` with converted tolerance `tau_kWh,state / nominal_capacity * 100`; disabled battery SOC/SOC% must be null.
- Summary `energy_kwh` reconciles all nine Phase 10 keys: `building_load`, `pv_available`, `pv_to_load`, `pv_to_battery`, `pv_energy_utilized`, `pv_curtailed`, `grid_import`, `battery_charge`, `battery_discharge` within aggregate kWh tolerance. `pv_energy_utilized` correctly equals summed `pv_to_load + pv_to_battery`.
- Summary `cost_rm.total_operating` compared to independently recomputed `z_primary_calc` within `tau_RM`; no mixed-unit residual. Grid/degradation component summary totals are reconciled by `OBJ-01`/`OBJ-02` (total cost not double-counted as a single mixed residual in EA-05).
- Summary `soc.initial_kwh` compared to snapshot/model initial SOC; `soc.final_kwh` compared to last snapshot SOC using state tolerance; disabled battery both fields must be present and null.
- `validation_status` checked structurally equal to `"not_validated"`, not numerically.
- `EA-05` unit is `"status"`; residuals/max residual are `None`; diagnostics are text; scalar/aggregate checks keep empty failed intervals; no fabricated interval indices.
- Tests `test_ea05_reconciles_required_processed_field_coverage` cover missing `pv_energy_utilized`, total operating mismatch, SOC final mismatch, missing summary SOC and disabled non-null SOC. Existing malformed tests cover missing/invalid summary/energy/cost/interval structures.

**Scope/exclusion assessment:** Within the declared Phase 11 processed-results scope, EA-05 field coverage is complete for the supplied interval/energy/cost/SOC/status fields listed above. It does not reconcile `summary.indicators`, `summary.solver`, `summary.workflow`, run metadata, or serialized CSV/JSON export files/rounded values. The exclusion is explicit in the EA-05 docstring/applicability, implementation report, model verification report and Step 6D report, but **not** in `docs/phase-11-verification-design.md`: §4.5 and EA-05 design row still require comparing rounded serialized values to exported values, and do not state the implementation exclusion. This is a documentation/scope inconsistency (NEW-02). Also the EA-05 code docstring says “summary cost components/total” although only `total_operating` is reconciled there (components are handled by OBJ-01/02) — minor wording issue (NEW-04). No complete serialized export verification is implemented or claimed by implementation/model reports.

### 5.5 OBJ-04 / OBJ-05 Stage 2 edge-case assessment

- **OBJ-04:** `violation = max(0, z_primary_calc - (z1 + epsilon))`; compared against `tau_RM` using `_scalar_check`; `epsilon` is only in the cost limit, never the residual tolerance. Non-zero epsilon boundary test verifies below/equal/above limit with τ_RM boundary, unit `RM`, empty `failed_intervals`, scalar diagnostics. Missing/invalid epsilon or Stage 1 objective yields `NOT_RUN`; Stage 1 invalid metadata also fails `WF-07`/overall `FAILED`; `OBJ-03` is `NOT_APPLICABLE` in two-stage mode.
- **OBJ-05:** `z_curt = sum(pv_curtailed * dt)` compared with `stage2.objective_value` using `tau_kWh,aggregate`, unit kWh; never compared with RM or epsilon. Missing/bool/non-numeric/non-finite Stage 2 objective returns `NOT_RUN` for OBJ-05; `WF-07` fails non-finite/missing stage2 metadata, making overall `FAILED`. Tests cover Stage 2 NaN/None; Stage 2 `Inf` is not separately unit-tested, but code uses `math.isfinite` in the same branch as NaN, so this is a LOW test-completeness gap (NEW-05), not a logic defect.
- No cross-unit RM/kWh/epsilon comparison was found. Stage 1/Stage 2 objective metadata is otherwise checked for finite/valid values by `WF-03`/`WF-07`; Stage 2 dispatch cost/curtailment remain separate.

### 5.6 F-05 / F-06 / F-07 regression

- **F-05:** `config/system_config.example.yaml` contains all four keys (`validation_residual_tolerance_kw`, `_kwh`, `_kwh_aggregate`, `_rm`) with explicit `null`; no numeric production value anywhere. Null tolerance tests show dependent checks `NOT_RUN` and overall `NOT_RUN`.
- **F-06:** 21 W1001/W1002 warning occurrences originate from intentional out-of-domain mutations in `tests/test_optimization_constraints.py`; production `model_verification.py` has no `.value =` assignments; warnings not suppressed.
- **F-07:** Current status docs correctly state Phase 11 Pending Review/unaccepted, OD-3 unapproved, Phase 12 not started, and Step 6D pending owner review. Historical sections remain marked historical. However stale design statements remain:
  - `docs/phase-11-verification-design.md:530` says new energy keys “not yet in schema; no Phase 08–10 code uses them” — schema is implemented in Phase 11 (`data_validator.py`/example config), though no Phase 08–10 code uses them.
  - `docs/phase-11-verification-design.md:517` and §4.5 (line 427) still describe rounded serialized export reconciliation as part of EA-05 without the implementation exclusion.
  - `docs/phase-11-verification-design.md:706` says read kW key “(and approved future keys)” despite all keys now implemented.
  - EA-05 docstring says “summary cost components/total” while only total is checked there (components handled in OBJ-01/02).
  These are LOW documentation/scope items (NEW-02/03/04), not acceptance or production-claim violations.

---

## 6. New Findings

| ID | Severity | Finding | Evidence / impact | Recommended handling (not implemented in this review) |
|---|---|---|---|---|
| **NEW-01** | **LOW** | Malformed interval row object yields OBJ-01/OBJ-02 `NOT_RUN` while EA-05 yields `FAILED`; semantics of present-but-invalid row vs unavailable reference field are not fully aligned. | `_cost_component_reference_check` uses `getattr(row, field, _MISSING)` → missing_fields → `NOT_RUN`; EA-05 catches AttributeError/malformed row → `FAILED`. Test `malformed_interval_row` asserts OBJ-01 `NOT_RUN`, EA-05 `FAILED`. No false `PASSED`, no Step 6D regression. | Owner/implementation decision: classify present malformed rows as `FAILED` (more consistent with “malformed → FAILED”) or explicitly document that unavailable-field semantics include malformed rows; keep fail-closed behavior. |
| **NEW-02** | **LOW** | EA-05 serialized-export exclusion is not consistent in the design document. | Implementation/report/model docs exclude rounded serialized CSV/JSON export reconciliation; `docs/phase-11-verification-design.md` §4.5 line 427 and EA-05 row line 517 still require it and do not document exclusion. | Reconcile design doc/owner scope statement to explicitly distinguish implemented processed full-precision reconciliation from excluded serialized export-file verification. Do not claim export verification. |
| **NEW-03** | **LOW** | Remaining stale design wording about schema keys. | `docs/phase-11-verification-design.md:530` says new keys not yet in schema; line 706 says “approved future keys.” Keys and validator are implemented; OD-3 values remain null. | Update design wording while preserving historical OD decision record. |
| **NEW-04** | **LOW** | EA-05 docstring slightly overstates cost field coverage. | Docstring says “summary cost components/total”; EA-05 checks `total_operating`; `grid_import`/`battery_degradation` summary components are checked by OBJ-01/OBJ-02. | Clarify docstring to “summary total operating cost” and note component totals are reconciled by OBJ-01/02. |
| **NEW-05** | **LOW** | Small direct test gaps remaining. | Stage 2 `Inf` objective metadata not separately tested (Stage 2 NaN/None and Stage 1 Inf are); EA-05 direct tests cover bool/string/missing/mismatch but not NaN/Inf/negative values directly (code inspection confirms rejection). | Add small unit tests during next authorized test change; not a logic failure or calibration blocker by itself. |

---

## 7. WF-05 Instrumentation Scope and Limitations

- **What is monitored:** exact `(module, function)` pairs:
  - `optimization.optimization_model.build_optimization_model`
  - `optimization.solver.solve_stage`
  - `optimization.solver.solve_optimization`
  - `pyomo.contrib.solver.common.persistent.solve`
  - `pyomo.contrib.solver.solvers.highs._solve`
- **Why these identities:** `Highs.solve` is `PersistentSolverMixin.solve` from `pyomo.contrib.solver.common.persistent`; actual HiGHS backend solve executes `pyomo.contrib.solver.solvers.highs._solve`; runtime profile trace confirmed all project/HiGHS frames.
- **Detection semantics:** direct/indirect Python calls reaching those functions in the current thread are captured; unrelated Python calls/events are ignored; any captured monitored call makes `WF-05 FAILED` with captured identity; zero captured calls yields `WF-05 PASSED`.
- **Restoration:** prior profile hook is preserved/chained and restored on normal and exceptional exit; nested/repeated guards safe in tests; no normal/exception path found leaving hook installed.
- **Limits:** current-thread Python-call trace only; other threads, native/C/highspy-direct paths bypassing monitored Python frames, subprocesses and alternative unmonitored wrappers are not detected; no model object identity check beyond accepted handoff consumption; not a universal proof of no model-building/solver activity.
- **Diagnostics:** `_wf05_check` applicability/diagnostics identify monitored entry points and current-thread scope; normal reports also carry extra scope diagnostic. `_failure_report` paths rely on the check applicability/diagnostic wording for scope (extra diagnostic not added there). Diagnostics do not claim comprehensive global detection.

---

## 8. EA-05 Reconciliation Coverage and Exclusions

**Covered (full-precision `ProcessedOptimizationResults` in memory):**
- All interval row fields: timestamp, building load, PV available, PV-to-load, PV-to-battery, PV curtailed, grid import, battery charge, battery discharge (kW tolerance); grid cost and degradation cost (RM tolerance); enabled battery SOC (state kWh tolerance) and SOC% (converted state tolerance); disabled battery SOC/SOC% must be null.
- All nine `summary.energy_kwh` fields including `pv_energy_utilized = total_pv_to_load + total_pv_to_battery` (aggregate kWh tolerance).
- `summary.cost_rm.total_operating` vs recomputed total operating cost (RM tolerance); component summary costs are reconciled by OBJ-01/OBJ-02.
- `summary.soc.initial_kwh`/`final_kwh` vs model initial/final SOC (state tolerance); disabled battery null requirement.
- `validation_status` structural equality to `"not_validated"`.
- Structural status output only: `unit="status"`, no residuals/max; no mixed-unit numeric scalar; diagnostics text only; scalar/aggregate checks empty failed intervals.

**Excluded / not implemented:**
- Rounded serialized CSV/JSON export files or serialized numeric strings; Phase 10 export schemas/status untouched.
- `summary.indicators`, `summary.solver`, `summary.workflow`, run metadata and other non-model fields.
- Any fields not listed above.

The exclusion is explicit and consistent in implementation docstring/applicability, implementation report, model verification report and Step 6D report; it is **not** consistent in the approved design doc (NEW-02). No document in the implementation/status set claims complete serialized export verification.

---

## 9. Mathematical and Status-Logic Assessment (All 41 Checks)

All 41 IDs are present in stable `_CHECK_ORDER`; formula/unit/tolerance/status logic reviewed:

| Group | IDs | Assessment |
|---|---|---|
| Workflow | `WF-01`–`WF-07` | Eligibility raises on invalid/no-dispatch handoff; outcome/stage mapping; finite/loaded snapshot via `WF-03`; 24/T=1..24/model-input/config/dt consistency via `WF-04`; `WF-05` scoped current-thread Python trace; two-stage flags/stages `WF-06`; Stage 1 non-negative finite/Stage 2 finite objective metadata `WF-07`. |
| Electrical balance | `EB-01`, `EB-02` | `EB-01` matches MR-01 full balance including PV-to-battery `pv_to_load + pv_to_battery + grid + discharge - load - charge`; `EB-02` simplified diagnostic only when `SC-01` passes else N/A; kW/`tau_kW`. |
| PV/Solar Surplus | `PV-01`–`PV-04`, `SC-01`, `SC-02`, `NG-01` | Allocation equality, load-first `min(load, pv_avail)`, surplus limit, surplus charging equality, surplus-only grid/discharge restriction, non-negativity of six flows, optional inverter limit; all kW/`tau_kW`; N/A intervals preserved. |
| Grid | `GR-01`–`GR-04` | Import non-negative/limit; export structural absence; derived no-grid-charging from `EB-01`/`PV-03`/`SC-01` + structural grid-charge names; status/scope handling correct. |
| Battery/SOC | `SOC-01`–`SOC-03`, `BAT-01`–`BAT-07` | SOC-01 exact config bounds (validator rejects invalid before verifier); SOC-02 transition equation with derived `tau_kW*dt` only; SOC-03 state bounds separate `tau_kWh,state`; BAT-01/02 binary-mode power limits; BAT-03 exact binary membership; BAT-04 exclusivity; BAT-05 cyclic/minimum/target state tolerance; BAT-06 disabled fixed-zero; BAT-07 disabled structural/null; disabled SOC/mode/terminal checks N/A, never 0% SOC. |
| Objective/cost | `OBJ-01`–`OBJ-06` | OBJ-01/02 independent cost reconciliation against processed references under `tau_RM`, fail-closed missing/invalid; OBJ-03 primary accepted objective reconciliation under `tau_RM`, two-stage N/A; OBJ-04 Stage 2 primary-cost limit `max(0,Z2-(Z1+epsilon)) <= tau_RM` with epsilon limit only; OBJ-05 Stage 2 curtailment vs stage2 objective under `tau_kWh,aggregate`, never RM/epsilon; OBJ-06 structural billing scope. |
| Energy accounting | `EA-01`–`EA-05` | EA-01 processed daily load/PV totals; EA-02/03/04 aggregate PV allocation/electrical/battery-transition equations under `tau_kWh,aggregate`; EA-05 structural processed field reconciliation, status unit, no mixed residual. Field/exclusion issues recorded separately. |
| Status/report | `_base_report` | `FAILED` > `NOT_RUN` > `PASSED`; `NOT_APPLICABLE` excluded from failure/not-run with reason; null tolerances produce `NOT_RUN`; eligibility failures never `PASSED`; per-unit maxima exclude status/dimensionless/calls; diagnostics deduplicated; Phase 10 `validation_status="not_validated"` separate. |

No mathematical equation, unit mapping, Stage 1/Stage 2 separation or status-precedence defect was found in the 41-check implementation. No Pyomo constraint bodies are used as verification arithmetic; snapshot reads values directly; no production model mutation.

---

## 10. OD-3 Readiness Assessment

- **Keys:** all four OD-3 keys `validation_residual_tolerance_kw`, `_kwh`, `_kwh_aggregate`, `_rm` remain `null` in `config/system_config.example.yaml` and `docs/05`.
- **Calibration evidence:** none introduced; no residual distribution/statistics package, scenario/solver metadata matrix, candidate rationale/headroom, or owner approval exists. `docs/phase-11-verification-design.md` §7.6 and implementation report §6 clearly document the evidence/process needed.
- **Data:** `data/input/` is empty; no actual building operating data is available. All repository datasets under `data/synthetic/` are explicitly labeled synthetic and remain software-test/demonstration evidence only; they are not production calibration evidence. Example tariff/load and zero degradation cost are illustrative/test-only (D-09 non-zero degradation calibration remains deferred).
- **Three-level distinction:** no technically proposed candidate, no evidence-supported calibrated value and no owner-approved production value exists for any of the four keys. Test-only fixtures (e.g. `0.25`, `0.5`, `0.75`, `1.25`, `1.5`, `0.5001`) are not candidates.
- **Readiness conclusion:** **OD-3 is NOT_READY.** The implementation is now substantially ready to support a future calibration activity within documented scoped semantics once the LOW documentation/edge items above are addressed, but there is no approved calibration evidence or real operating dataset to justify value selection/approval. All keys must remain `null`, dependent checks `NOT_RUN`, overall verification `NOT_RUN` (no production `PASSED` claim).

---

## 11. Recommendation

**`NOT_READY_FOR_OD3_CALIBRATION`**

Reasons:

1. **No OD-3 calibration evidence or real operating data exists.** Synthetic test data cannot serve as production calibration evidence; keys must remain `null`.
2. **F-07 PARTIALLY RESOLVED:** design doc still contains stale schema status wording (`docs/phase-11-verification-design.md:530`, line 706) and still describes rounded serialized export reconciliation as EA-05 scope without the documented implementation exclusion (`:427`, `:517`); EA-05 docstring has minor cost-field wording imprecision.
3. **Residual LOW findings:** malformed interval row classification remains inconsistent between OBJ-01/02 (`NOT_RUN`) and EA-05 (`FAILED`) and should be resolved by owner/implementation decision; direct Stage 2 `Inf` and EA-05 NaN/Inf/negative test assertions are small coverage gaps.
4. **F-01 through F-06 are functionally resolved within documented scope**, with WF-05/EA-05 limitations explicit; passing 138 tests was not treated as proof of mathematical correctness.

Recommended next step before any calibration: owner review of this Step 6E report and resolution of the LOW documentation/semantics findings (especially design doc EA-05 exclusion and schema-status wording, plus malformed-row status decision). Do not start OD-3 calibration or Phase 12 until those are addressed and calibration evidence/data is authorized.

---

## 12. Phase State and Files Changed

- **Phase 11 remains unaccepted** and Pending Review.
- **Phase 12 has not started.**
- **OD-3 remains uncalibrated/unapproved**; no numeric production tolerance values added or changed.
- No source, tests, configuration, datasets, optimization outputs, solver/model files or other documentation were modified.
- **Files changed by this review:** only `docs/phase-11-step-6e-independent-review.md` (created).
- No commit or push was performed.
