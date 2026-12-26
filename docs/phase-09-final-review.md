# Phase 09 — Final Technical Review

**Document:** `docs/phase-09-final-review.md`  
**Phase:** 09 — Solver Integration (Step 5 final technical review)  
**Review date:** 2026-12-26  
**Status:** Final technical review completed — readiness decision below  
**Reviewed files:** `src/optimization/solver.py`, `src/optimization/optimization_model.py`, `src/optimization/data_validator.py`, `tests/test_solver.py`, `tests/test_data_validator.py`, `docs/phase-09-solver-design.md`, `docs/solver-configuration.md`, `docs/optimization-engine.md`, `docs/04-optimization-model.md`, `docs/05-input-dataset-specification.md`, `docs/decision-log.md`, `docs/project-status.md`, `PROJECT-ROADMAP.md`

---

## 1. Summary Decision

**Decision: `READY_TO_ACCEPT` for Phase 09.**

No **BLOCKING** or **HIGH** issue was found. Real HiGHS execution through `highspy==1.16.1` was verified by actual solver runs, not mocks alone. Status/termination/runtime handling, tolerance separation, Stage 1/Stage 2 behavior, Stage 1 fallback metadata, and GLPK rejection are implemented and tested.

One **MEDIUM** Phase 10 handoff issue and three **LOW** coverage/documentation issues are recorded below. MEDIUM-01 does not invalidate the Phase 09 solver/status/tolerance behavior, but it must be resolved before Phase 10 result extraction is implemented. No source code, configuration, dataset or existing documentation was modified by this review; only this report was created.

---

## 2. Scope and Method

This was a read-only technical review against the Phase 09 design and implementation. No solver code, configuration, dataset or documentation was edited. No package was installed or updated, no Phase 10 work was started, and no commit/push was performed.

Commands and environment evidence used:

```text
.venv/bin/python -m unittest discover -s tests -v
Ran 80 tests in 1.321s
OK
```

```text
.venv/bin/python -m pip check
No broken requirements found.
Pyomo 6.11.0
highspy 1.16.1
numpy 1.26.4
PyYAML 6.0.1
```

Actual HiGHS integration tests (not mock-only):

- `test_highs_available_and_real_solver_returns_optimal_stage1` — real availability/version/optimal Stage 1 solve.
- `test_stage2_optimal_returns_real_two_stage_result` — real Stage 1 + Stage 2 optimal solve with ε configured.
- `test_stage2_not_configured_returns_stage1_only_complete` — real Stage 1-only solve with ε null.
- `test_stage1_infeasible_returns_no_valid_dispatch_real_solver` — real HiGHS infeasible outcome.
- `test_solver_feasibility_tolerance_null_does_not_set_highs_options` — real solve with null tolerance metadata path.
- `test_numeric_solver_feasibility_tolerance_maps_to_verified_highs_options` — real solve with numeric solver tolerance mapping.

Stage 2 failure tests use a real Stage 1 solve and deliberately simulated Stage 2 failure paths to cover constructs that otherwise require a failing solver/solver wrapper; these are correctly identified as mock/unit tests in the report, alongside the real HiGHS tests above.

---

## 3. Technical Findings and Evidence

### 3.1 Solver Integration

**Result: SATISFIED.**

- `src/optimization/solver.py` imports `Highs` from `pyomo.contrib.solver.solvers.highs` (lines 17–18) and creates it only in `check_solver_availability`/`_create_highs_solver` (lines 152–228). Pyomo 6.11.0 uses `highspy` as its HiGHS backend.
- Real verification: `check_solver_availability("highs")` returns `available=True`, version `(1, 16, 1)`; actual HiGHS solves complete with `SolveStatus.OPTIMAL` in the integration tests.
- No hidden fallback: `SOLVER_NAME = "highs"` (line 24); `check_solver_availability` rejects any other name with `SolverConfigurationError` (lines 158–161); `solve_stage` also defensively rejects any non-`"highs"` config (lines 311–315). There is no GLPK import, adapter, or fallback path in `solver.py`; `SUPPORTED_SOLVERS` in `data_validator.py` line 22 is `frozenset({"highs"})`.
- Solver status mapping (`_map_result_status`, lines 231–265):
  - `solution_status.optimal` + `convergenceCriteriaSatisfied` → `OPTIMAL`.
  - `unbounded` → `UNBOUNDED`; `provenInfeasible`/infeasible status → `INFEASIBLE`; `infeasibleOrUnbounded` → `INFEASIBLE_OR_UNBOUNDED`.
  - Feasible-but-not-optimal solution status → `FEASIBLE_NOT_OPTIMAL`; no-solution limits/unknown/locally-infeasible → `NO_SOLUTION`.
  - `error`/`licensingProblems`/`interrupted` or unrecognized outcome → `SOLVER_ERROR`.
  - `test_status_mapping_distinguishes_required_solver_outcomes` exercises these mappings.
- Termination and runtime are captured in `StageSolveResult` (`termination_condition`, `raw_termination_condition`, `runtime_seconds`, `objective_value`, `objective_bound`) at lines 345–394; runtime is measured with `time.perf_counter()` around `solver.solve` (lines 332–345). Solver exceptions produce `SOLVER_ERROR` with exception detail via `_stage_exception_result` (lines 268–293, 333–344).
- Solver unavailable: preflight raises `SolverUnavailableError` before model solving (`solve_stage` lines 317–319; `solve_optimization` lines 414–416); `test_highs_unavailable_raises_clear_error` verifies the clear error and no fallback.
- Solver execution errors: exceptions from `solver.solve` are converted to `SOLVER_ERROR`; solution-loading failure is also caught and converted to `SOLVER_ERROR` (lines 363–377); Stage 2 execution/loading errors produce fallback metadata rather than an accepted result.
- `StageSolveResult.solution_loaded` and `accepted` are true only after optimal objective verification and successful solution loading (lines 363–377); rejected/non-optimal results do not load values into the model.

**Diagnostic note:** `solver_message` is populated for `SOLVER_ERROR`/exceptions (lines 352–361, 366–374), but remains `None` for non-`OPTIMAL` statuses such as `INFEASIBLE`, `UNBOUNDED`, `FEASIBLE_NOT_OPTIMAL` and `NO_SOLUTION`; those results still carry status, normalized/raw termination condition, objective/bound metadata and runtime. Stage 2 fallback synthesizes `stage2_failure_message` from status/termination (lines 493–497). See LOW-01.

### 3.2 Tolerance Mapping

**Result: SATISFIED; verified against HiGHS/highspy 1.16.1 and documented accurately.**

- `_solver_tolerance_configuration` (`solver.py` lines 191–214):
  - `solver_feasibility_tolerance` null/omitted → `("highs_defaults", {})`; `_create_highs_solver` only sets `solver_options` when options are non-empty (lines 217–228), so no explicit HiGHS tolerance option is sent.
  - Numeric value must be finite and at least `1e-10` (lines 199–209); it is mapped to both `primal_feasibility_tolerance` and `mip_feasibility_tolerance` via `SOLVER_FEASIBILITY_TOLERANCE_OPTIONS` (lines 25–28, 211–214).
- Verified with installed `highspy==1.16.1`: option names exist; defaults are `primal_feasibility_tolerance=1e-7` and `mip_feasibility_tolerance=1e-6`; `setOptionValue` accepted `1e-10` and rejected `1e-12`; actual solves with numeric mapping succeeded.
- `docs/solver-configuration.md` §5 accurately documents:
  - null means unset/use HiGHS defaults and metadata records `solver_tolerance_config="highs_defaults"` / `applied_solver_options=()`;
  - numeric mapping is explicit to the two named feasibility options, with verified range `[1e-10, inf)`;
  - other HiGHS options (`dual_feasibility_tolerance`, residual/optimality/KKT tolerances, `mip_rel_gap`, `mip_abs_gap`) are not set by this mapping and remain defaults.
- Tests verify null metadata/empty options (`test_solver_feasibility_tolerance_null_does_not_set_highs_options`) and numeric mapping/metadata (`test_numeric_solver_feasibility_tolerance_maps_to_verified_highs_options`), including rejection below `1e-10`.
- ε (`stage2_objective_tolerance_rm`, RM) is used only by Stage 2 model construction/orchestration; τ (`validation_residual_tolerance_kw`, kW) is not read by `solver.py` and remains Phase 11 residual validation; solver tolerance is handled independently. No code path substitutes one for another.

### 3.3 Two-Stage Optimization

**Result: SATISFIED for workflow/status/metadata semantics.**

- Stage 1 is built and solved first; if not accepted, `solve_optimization` returns `NO_VALID_DISPATCH` and does not build Stage 2 (`solver.py` lines 418–430). `test_stage1_non_optimal_returns_no_valid_dispatch` and real `test_stage1_infeasible_returns_no_valid_dispatch_real_solver` verify this.
- If `stage2_objective_tolerance_rm` is null/omitted, Stage 2 is not built or solved (`solver.py` lines 432–445). `test_stage2_not_configured_returns_stage1_only_complete` verifies real Stage 1-only result: `outcome=STAGE1_ONLY_STAGE2_NOT_CONFIGURED`, `complete=True`, `two_stage_complete=False`, `selected_stage="primary"`, `fallback_used=False`, `valid_dispatch_available=True`.
- When ε is configured, Stage 2 is built with the accepted Stage 1 objective value `stage1.objective_value` (`solver.py` lines 447–453), not the objective bound. `build_optimization_model` validates finite/non-negative Stage 1 cost and adds `primary_cost_rm <= stage1_optimal_cost_rm + epsilon` (`optimization_model.py` lines 304–328).
- Stage 2 is accepted only when `stage2.accepted` and `status == OPTIMAL` (`solver.py` line 481). `test_stage2_optimal_returns_real_two_stage_result` verifies real two-stage optimal behavior and all metadata: `complete=True`, `two_stage_complete=True`, `selected_stage="curtailment"`, `fallback_used=False`, `valid_dispatch_available=True`.
- If Stage 2 fails:
  - model-construction exception → `stage2=None`, `stage2_failure_kind=MODEL_CONSTRUCTION`, message preserved, Stage 1 fallback metadata (`solver.py` lines 454–466);
  - solver execution/loading exception or `SOLVER_ERROR` → `stage2` result, `stage2_failure_kind=SOLVER_EXECUTION` (`solver.py` lines 397–400, 469–479);
  - non-optimal status → `stage2` result with status/termination preserved, `stage2_failure_kind=NON_OPTIMAL`;
  - all failure categories return `STAGE1_FALLBACK`, `complete=False`, `two_stage_complete=False`, `selected_stage="primary"`, `fallback_used=True`, `valid_dispatch_available=True` (`solver.py` lines 493–509).
- Tests verify model-construction failure, solver-execution failure, non-optimal Stage 2 and `NO_SOLUTION` fallback via real Stage 1 + controlled Stage 2 failure injection. Stage 1 remains the accepted optimal stage; Stage 2 failure is not attributed to Stage 1.
- `test_stage1_fallback_preserves_metadata_for_all_failure_kinds` and `assertFallbackMetadata` verify fallback metadata invariants; no non-`OPTIMAL` Stage 2 result is loaded or used.

**Handoff issue (MEDIUM-01):** `solve_optimization` builds `stage1_model`/`stage2_model` internally (lines 418, 448) and discards them when returning `OptimizationSolveResult` (lines 421–445, 455–466, 482–509). `StageSolveResult` contains metadata only. Therefore, a caller using `solve_optimization` cannot retrieve the actual Stage 1 dispatch variable values for Phase 10 extraction—even though `stage1.accepted=True` and `valid_dispatch_available=True`. The solution values are loaded into caller-owned models only when using `solve_stage` directly. Phase 10 must either receive model references/selected-stage access from an extended solver API or use a documented extraction path; this must be resolved before Phase 10 implementation.

### 3.4 Solver Failure Handling

**Result: SATISFIED for status classification and acceptance policy.**

- `INFEASIBLE`: real HiGHS test returns `NO_VALID_DISPATCH`, accepted false, loaded false, valid false.
- `UNBOUNDED`, `INFEASIBLE_OR_UNBOUNDED`, `FEASIBLE_NOT_OPTIMAL`, `NO_SOLUTION`, `SOLVER_ERROR`: mapping unit test plus Stage 2 fallback tests cover classification; these outcomes are never accepted as `OPTIMAL`.
- `SOLVER_UNAVAILABLE`: preflight returns unavailable availability and raises `SolverUnavailableError`; tested by mocked unavailable backend.
- `SOLVER_ERROR`: solver exception/loading failure paths return `StageSolveResult(status=SOLVER_ERROR, accepted=False, solution_loaded=False)`; preflight config/unavailability errors raise explicit exceptions.
- Only `_map_result_status` result `OPTIMAL` combined with finite objective and successful `solution_loader.load_vars()` sets `accepted=True`; all other outcomes are rejected or explicitly categorized as fallback metadata. No non-optimal solution becomes a valid dispatch.

### 3.5 Regression and Test Coverage

**Result: PASS.**

- Full suite command: `.venv/bin/python -m unittest discover -s tests -v`
- Result: **80 tests executed, 80 passed, 0 failed, 0 skipped (OK)**.
- All Phase 08 model tests remain included and pass; data loader/validator tests also pass.
- Real HiGHS integration tests are present and executed with `highspy==1.16.1`; mock/unit tests cover unavailable solver, Stage 1 non-optimal, Stage 2 model-construction failure, Stage 2 execution failure, Stage 2 non-optimal statuses, fallback metadata and status mapping. Mock tests are not substituted for real solver integration evidence.
- Missing/minor coverage gaps (LOW-02):
  - no real HiGHS optimal solve with battery disabled (the real disabled-battery test covers an infeasible configuration, not an optimal LP path);
  - Stage 2 fallback workflow is not separately exercised for every non-optimal status (`INFEASIBLE`, `UNBOUNDED`, `INFEASIBLE_OR_UNBOUNDED`), though status mapping tests cover classification;
  - no explicit test of solution-loader exception handling or direct assertion that numeric options are present on the configured Highs `solver_options` mapping (actual numeric solve is verified).

### 3.6 Documentation and Consistency

**Result: Current canonical docs are consistent on HiGHS-only scope and tolerance semantics; historical design-step wording has minor stale statements.**

- `docs/04-optimization-model.md` states supported solver HiGHS only and clarifies null solver tolerance; no mathematical equations were changed.
- `docs/05-input-dataset-specification.md` states HiGHS only and null/omitted solver tolerance leaves HiGHS options unset; numeric mapping points to `docs/solver-configuration.md`.
- `docs/solver-configuration.md` accurately documents API, pinned versions, result metadata, status mapping, null behavior and exact numeric option mapping.
- `docs/optimization-engine.md`, `docs/project-status.md`, `docs/project-inventory.md`, `docs/decision-log.md` and `PROJECT-ROADMAP.md` reflect Phase 09 implemented/Pending Review, D-23 decisions and R-08 resolved.
- No current canonical document claims GLPK is supported for V1 or defines ε/τ/solver tolerance interchangeably.
- **LOW-03 stale historical text:** `docs/phase-09-solver-design.md` still contains design-time statements that contradict the implemented state, e.g. line 18 says the validator “still accepts `glpk`”, lines 147/152 say `highspy`/`requirements.txt` are absent, line 576 says it was not installed, and lines 678–679/§12 describe remaining pre-implementation actions. The top status and §13 implementation record clarify that Step 4 is implemented, so this is a historical documentation cleanup issue rather than a current implementation contradiction; update those historical statements to avoid confusion.

---

## 4. Issues and Recommendations

| ID | Severity | Finding | Recommendation |
|---|---|---|---|
| MEDIUM-01 | MEDIUM | `solve_optimization` discards the solved Stage 1/Stage 2 model objects; `OptimizationSolveResult.valid_dispatch_available`/`stage1.accepted` are true, but actual variable values cannot be extracted from that result by Phase 10. `solve_stage` can load values into a caller-owned model, but the two-stage high-level API does not return it. | Before Phase 10 result extraction, define an explicit accepted-model/selected-stage handoff (e.g., return model references or an extraction interface) without changing mathematical behavior; do not rely on re-solving or fabricating values. |
| LOW-01 | LOW | `solver_message` is populated for `SOLVER_ERROR`/exceptions, but not for non-`OPTIMAL` outcomes such as `INFEASIBLE`, `UNBOUNDED`, `FEASIBLE_NOT_OPTIMAL` or `NO_SOLUTION`; those preserve status/termination/runtime but not a concise solver-log message. Stage 2 fallback synthesizes a diagnostic message. | Optionally populate `solver_message` for all non-`OPTIMAL` outcomes from a concise solver-log/status detail while retaining raw termination; add a regression assertion. |
| LOW-02 | LOW | Missing/minor test coverage: no real optimal disabled-battery LP solve; not every non-optimal Stage 2 status tested end-to-end (status mapping unit test covers them); no explicit solution-loader failure or direct numeric `solver_options`-mapping assertion. | Add targeted tests in Phase 10/11/16; retain real HiGHS integration tests and do not report mocks as real solver tests. |
| LOW-03 | LOW | `docs/phase-09-solver-design.md` contains stale design-step statements about GLPK still being accepted, missing `highspy`/`requirements.txt` and pre-implementation remaining actions, despite Step 4 implementation record/status. | Update historical wording during documentation maintenance; retain design history but clearly mark Step 1–3 statements as historical and refer to §13/current docs for implementation state. |
| INFO-01 | Deferred / accepted assumption | R-07 (optional PV inverter output limit/tolerance) and D-08 (common AC bus/physical topology) remain unresolved; Phase 10 extraction/export and Phase 11 τ residual validation are intentionally not implemented. | Carry forward to assigned later phases; do not present solver output as verified physical dispatch or real-world financial savings. |

**Severity summary:** BLOCKING: none. HIGH: none. MEDIUM: 1 (MEDIUM-01). LOW: 3 (LOW-01–LOW-03).

---

## 5. Required Fixes vs Deferrable Items

### Should be addressed before Phase 10 extraction
- **MEDIUM-01:** Define and implement how Phase 10 obtains the accepted Stage 1 or Stage 2 model/dispatch values, especially for `STAGE1_FALLBACK`. This is a handoff requirement, not a solver correctness failure.

### Recommended cleanup (non-blocking)
- **LOW-01:** Improve non-optimal `solver_message` diagnostics.
- **LOW-02:** Add missing targeted tests listed above.
- **LOW-03:** Clean stale historical design-doc statements.

### Deferred to later phases
- Phase 10: result extraction, daily summary, CSV/JSON export and shared `run_id`; no fabricated values on failed/rejected results; disabled-battery SOC as `null`.
- Phase 11: residual validation using τ (kW), including energy balance, PV allocation, SOC, battery mode, grid limits and terminal SOC.
- Phase 16: additional automated test coverage from LOW-02.
- R-07 and D-08 remain deferred/pending engineering validation; no solver result is evidence of real building performance or savings.
- No new optional solver controls (time limit/threads/log level) are introduced without approved schema change.

---

## 6. Final Decision

**`READY_TO_ACCEPT`**

Phase 09 solver integration meets the technical requirements: real HiGHS/highspy execution is verified, no hidden solver fallback exists, status/termination/runtime handling is implemented, tolerance separation and verified mapping are documented, Stage 1/Stage 2 metadata semantics are correct, non-`OPTIMAL` solutions are not accepted as optimal dispatch, and the full 80-test suite passes including real HiGHS integration tests. No BLOCKING or HIGH issue is unresolved. MEDIUM-01 must be resolved as the explicit handoff before Phase 10 result extraction; LOW-01–LOW-03 are non-blocking improvements.
