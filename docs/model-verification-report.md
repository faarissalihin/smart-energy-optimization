# Phase 11 — Model Verification Report

**Document:** `docs/model-verification-report.md`\
**Phase:** 11 — Energy Balance and Model Verification\
**Date:** 2026-12-26\
**Status:** Implementation and Step 6F low-severity reconciliation complete; pending owner review; OD-3 numeric tolerance values NOT APPROVED; Phase 11 not accepted\
**Related:** `docs/phase-11-verification-design.md`, `docs/phase-11-implementation-report.md`, `src/optimization/model_verification.py`

---

## 1. Purpose and Scope

This report records independent post-solve verification capability implemented in Phase 11 for accepted optimization results:
- electrical balance (MR-01 full equation including PV-to-battery);
- PV allocation and Solar Surplus Charging;
- grid import/export;
- battery charge/discharge limits, exclusivity, mode, SOC transition/bounds and terminal policy;
- optional PV inverter limit;
- primary objective/cost reconciliation (`OBJ-01`–`OBJ-03`, `OBJ-06`), with `OBJ-01`/`OBJ-02` requiring independent processed interval/summary cost references (missing reference → `NOT_RUN`; invalid/malformed → `FAILED`; no tautological zero/PASSED);
- Stage 2 primary-cost limit (`OBJ-04`) separated from Stage 2 curtailment solver-objective reconciliation (`OBJ-05`);
- workflow metadata consistency (`WF-01`–`WF-07`);
- daily aggregate energy accounting (`EA-01`–`EA-05`);
- battery-disabled `NOT_APPLICABLE` and disabled fixed-zero/null semantics.

The verifier consumes `OptimizationSolveResult.accepted_solution.model` values, original validated intervals/configuration and optional Phase 10 processed results. It does not rebuild or re-solve the model and does not evaluate Pyomo constraint bodies as verification arithmetic. It produces a separate `VerificationReport`/`verification_status`; Phase 10 CSV/JSON schemas and `validation_status="not_validated"` are unchanged.

---

## 2. Implementation Evidence

- `src/optimization/model_verification.py` implements all 41 approved check IDs with structured `CheckResult`/`VerificationReport` objects, unit-aware residual maxima, failed check diagnostics, plain-Python `DispatchSnapshot`, eligibility errors and fail-closed tolerance handling.
- `src/optimization/data_validator.py` validates the approved optional tolerance keys (`validation_residual_tolerance_kw`, `_kwh`, `_kwh_aggregate`, `_rm`) as finite non-negative or null when present; missing/null allowed.
- `tests/test_optimization_constraints.py` implements 44 tests covering check-level calculations/mutations, exact boundaries with distinct key tolerances, tolerance-key substitution detection, full precision, missing/null/invalid tolerances, non-finite/missing/±Infinity values, workflow metadata, two-stage separation, OBJ-04 non-zero epsilon boundaries, disabled battery N/A, independent OBJ-01/OBJ-02 reference reconciliation, malformed/missing/invalid reference rows, BAT-05 minimum/target terminal policies and state-tolerance boundaries, malformed processed-result handling, EA-05 type/field/non-finite validation, `WF-05` current-thread runtime call-trace guard/profile-hook tests and real HiGHS integration.
- Detailed check-by-check status and test references are in `docs/phase-11-implementation-report.md` §3; Step 6D evidence is in `docs/phase-11-step-6d-remediation-report.md`; Step 6F low-severity reconciliation is in `docs/phase-11-step-6f-reconciliation-report.md`.

---

## 3. Test Evidence

Command:

```bash
.venv/bin/python -m unittest discover -s tests -v
```

Result:

```text
Ran 141 tests in 15.256s
OK
```

- 141 executed, 141 passed, 0 failed, 0 skipped.
- Existing 97 Phase 07–10 tests remain passing.
- Phase 11 tests: 44, including real HiGHS Stage 1-only, two-stage optimal, Stage 1 fallback and disabled-battery verification; test-only tolerance values were used to exercise PASSED/FAILED/boundary behavior (not OD-3 approved production values).
- `pip check`: `No broken requirements found.` Intentional mutation-test Pyomo W1001/W1002 warnings remain visible.

---

## 4. Verification Status under Current Configuration

Current project/example configuration contains all four verification tolerance keys with explicit `null` values (`validation_residual_tolerance_kw`, `validation_residual_tolerance_kwh`, `validation_residual_tolerance_kwh_aggregate`, `validation_residual_tolerance_rm`). With null tolerances:
- structural checks not requiring tolerances may run/pass (for example `WF-*`, `SOC-01`, `BAT-03`, `GR-03`, `OBJ-06`, disabled `BAT-06`/`BAT-07` where applicable);
- all required tolerance-dependent checks are `NOT_RUN`;
- overall `verification_status` is `NOT_RUN`, never `PASSED`.

Even when test-only tolerances are configured, `OBJ-01`/`OBJ-02` remain `NOT_RUN` whenever `processed_results` or required reference fields are unavailable (no artificial zero residual/PASSED); overall status remains `NOT_RUN`. With valid independent processed references and test-only tolerances, compliant real/manual solutions pass and mutated/boundary-violating/invalid-reference cases fail, confirming corrected check behavior without approving production numeric values.

---

## 5. Tolerances and OD-3 Status

- `validation_residual_tolerance_kw` — power residuals (kW); null → dependent checks `NOT_RUN`.
- `validation_residual_tolerance_kwh` — stored-energy state checks `SOC-03`/`BAT-05` (kWh); null → `NOT_RUN`.
- `validation_residual_tolerance_kwh_aggregate` — daily aggregate/`OBJ-05` (kWh); null → `NOT_RUN`; no automatic 24× multiplication.
- `validation_residual_tolerance_rm` — RM cost/objective reconciliation (`OBJ-01`–`OBJ-04`); fail-closed null → `NOT_RUN`; distinct from Stage 2 ε.
- `OBJ-01`/`OBJ-02` require independent processed interval/summary references (`grid_cost_rm`/`summary.cost_rm.grid_import`, `battery_degradation_cost_rm`/`summary.cost_rm.battery_degradation`); missing processed/reference fields → `NOT_RUN`; malformed interval rows, invalid/non-finite/negative values, malformed structures or mixed missing+invalid reference fields → `FAILED`; valid reference residual <= tolerance → `PASSED`, > tolerance → `FAILED`; no zero self-comparison residuals.
- Derived `tau_kWh,interval = tau_kW × delta_t` applies only to `SOC-02`.
- Numeric values remain **NOT APPROVED** (OD-3). Calibration evidence required by `docs/phase-11-verification-design.md` §7.6 is outstanding; no verification may report `PASSED` or be accepted until owner-approved values are configured.

---

## 6. Limitations and Deferred Items

- Mathematical verification only; no physical engineering validation, topology/inverter verification or real-world savings/payback claim.
- R-07 and D-08 remain deferred; `PV-04` is mathematical only.
- Stage 1 dispatch feasibility/objective is not independently recomputed for `OPTIMAL_TWO_STAGE`; recorded Stage 1 objective metadata is used for `OBJ-04`.
- Phase 10 `validation_status` remains `"not_validated"`; verification status is separate.
- No numeric OD-3 tolerance values assigned; no Phase 12 work started; Phase 11 not accepted/closed.
- Step 6D targeted remediation: F-02 coverage extended (BAT-05 min/target exact state-tolerance boundaries, remaining kW residual boundaries, OBJ-04 non-zero epsilon boundaries, distinct-tolerance key-substitution detection, diagnostics assertions); F-03 `WF-05` monitors exact verified entry points (`optimization.optimization_model.build_optimization_model`, `optimization.solver.solve_stage`/`solve_optimization`, `pyomo.contrib.solver.common.persistent.solve`, `pyomo.contrib.solver.solvers.highs._solve`) via current-thread `sys.setprofile` with prior-hook preservation/restoration and nested/repeated guard tests; F-04 EA-05 rejects booleans and numeric strings for numeric fields, validates non-negative finite values, reconciles interval fields, summary energy incl. `pv_energy_utilized`, summary `cost_rm.total_operating` (components via OBJ-01/02), summary SOC endpoints and Phase 10 `validation_status` as `unit="status"`; F-05 example config keys remain present and null; F-07 stale documentation corrected in Step 6F. F-01 independent reference reconciliation remains protected.
- Step 6F low-severity reconciliation: malformed interval rows now `FAILED` in OBJ-01/OBJ-02 (missing required fields remain `NOT_RUN`); Stage 2 ±Infinity and EA-05 NaN/±Infinity/negative/boolean/string direct tests added; EA-05 docstring corrected; design document distinguishes original serialized-export proposal from current full-precision processed-only EA-05 scope and implemented optional tolerance keys. F-01/F-02/F-03/F-05/F-06 remain intact.
- WF-05 scope limitation: current-thread Python-call instrumentation only; it does not claim detection of calls in other threads, native extensions, subprocesses or unmonitored wrappers. Diagnostics state this scope.
- EA-05 limitation: reconciles supplied in-memory `ProcessedOptimizationResults` full-precision fields only; serialized CSV/JSON export files and non-model summary metadata (indicators/solver/workflow) are outside scope and not claimed as verified. `unit="status"` remains; no mixed-unit numeric residual.
- Remaining limitations: intentional Pyomo mutation warnings retained for visibility; timing variance in reports is benign; OD-3 numeric tolerance calibration/approval outstanding. No production `PASSED` claim or Phase 11 acceptance.

**Next step:** owner review of Step 6F reconciliation report and OD-3 calibration; no acceptance until review passes and owner-approved OD-3 values are configured.
