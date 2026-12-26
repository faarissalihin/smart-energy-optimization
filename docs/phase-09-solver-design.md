# Phase 09 — Solver Integration Design (Owner Decisions Resolved)

**Document:** `docs/phase-09-solver-design.md`  
**Phase:** 09 — Solver Integration (Step 4 implementation completed; Step 5 accepted and closed)  
**Status:** Completed — accepted by project owner on 2026-12-26 (D-24)  
**Date:** 2026-12-26  
**Scope:** Approved design, Step 4 implementation record and closure follow-ups; Phase 10 Pending and not started  
**Related documents:** `PROJECT-ROADMAP.md`, `docs/04-optimization-model.md`, `docs/05-input-dataset-specification.md`, `docs/optimization-engine.md`, `docs/phase-08-final-review.md`, `docs/decision-log.md`, `docs/project-status.md`

---

## 1. Executive Summary and Decision

**Final decision: `READY_FOR_IMPLEMENTATION`.**

The project owner has resolved the Phase 09 design decisions:

1. **HiGHS is the primary and only supported V1 solver.** GLPK was accepted by the pre-implementation validator at design time; Step 4 implementation now restricts validation to HiGHS only (§9.2/§13).
2. **Adding `highspy` is approved**, subject to selecting a compatible version and pinning it in the dependency specification. Step 4 installed/verified `highspy==1.16.1` and pinned it in `requirements.txt`.
3. **`solver_feasibility_tolerance: null` means do not set solver tolerance options explicitly; use HiGHS defaults.** Result metadata must clearly record this configured mode; no arbitrary numeric value is invented.
4. **If a numeric solver tolerance is supplied, document the exact mapping to HiGHS option(s).** A single generic setting must not be assumed to control all solver tolerances; mapping is documented against the pinned `highspy` version and tested.
5. **Stage 2 runs only when `stage2_objective_tolerance_rm` (ε) is configured.**
6. **Only an `OPTIMAL` solution is accepted as a valid optimal result.** `FEASIBLE_NOT_OPTIMAL` is never accepted as an optimal result.
7. **If Stage 1 is `OPTIMAL` but Stage 2 fails to reach `OPTIMAL`, the Stage 1 solution may be used as a valid fallback**, with an explicit outcome/status showing that Stage 2 failed and that the result is a Stage 1 fallback, not a completed two-stage optimum.
8. **Workflow completeness (`complete`) is distinct from two-stage completeness (`two_stage_complete`).** If Stage 2 is not configured and Stage 1 is `OPTIMAL`, the requested Stage 1-only workflow is complete (`complete=True`, `two_stage_complete=False`). If Stage 2 is configured and both stages are `OPTIMAL`, both flags are true. If Stage 2 is configured but fails, `complete=False`, `two_stage_complete=False`, and `fallback_used=True` when Stage 1 is valid. If Stage 1 is not `OPTIMAL`, no valid dispatch is available.
9. **Stage 2 failure diagnostics are categorized** so model-construction failure, solver execution failure and non-optimal Stage 2 outcomes are distinguishable (`stage2_failure_kind` plus preserved status/termination/message); non-`OPTIMAL` solutions are never treated as a valid optimum.

These decisions resolve the Step 1 blockers and Step 3 metadata clarification. The design remains consistent with `docs/04-optimization-model.md` §7.2/§9/§12 and D-05 in substance; `docs/solver-configuration.md` records the owner-approved `null` solver-tolerance semantics and the verified numeric option mapping. Step 4 implementation is recorded in §13; Phase 09 was accepted and completed on 2026-12-26 (D-24). Phase 10 remains Pending and not started.

---

## 2. Current State Assessment

### 2.1 Repository and implemented modules

The repository is at the Phase 08 completion baseline (`6bd70a0 feat: complete Phase 08 optimization engine model`). The current optimization source tree contains:

- `src/optimization/__init__.py`
- `src/optimization/data_loader.py`
- `src/optimization/data_validator.py`
- `src/optimization/optimization_model.py`
- `src/optimization/solver.py` (added in Phase 09 Step 4)
- `tests/test_data_loader.py`
- `tests/test_data_validator.py`
- `tests/test_optimization_model.py`
- `tests/test_solver.py` (added in Phase 09 Step 4)
- `docs/solver-configuration.md` (added in Phase 09 Step 4)
- `requirements.txt` (added in Phase 09 Step 4)

No solver is imported or invoked by `optimization_model.py`; solver execution is isolated in `solver.py`.

### 2.2 Model construction boundary

`src/optimization/optimization_model.py` provides:

```python
build_optimization_model(
    intervals: Sequence[ValidatedInterval],
    config: Mapping[str, Any],
    *,
    stage: str = "primary",
    stage1_optimal_cost_rm: float | None = None,
) -> pyomo.environ.ConcreteModel
```

Relevant confirmed behavior:

- It calls `validate_config(config)` before construction.
- It returns a Pyomo `ConcreteModel` in either `"primary"` (Stage 1 cost minimization) or `"curtailment"` (Stage 2 PV-curtailment minimization) mode.
- Stage 2 requires `stage2_objective_tolerance_rm` to be configured; otherwise it raises `ModelBuildError`. It also requires a finite, non-negative `stage1_optimal_cost_rm`.
- It adds the documented Stage 2 constraint `primary_cost_rm <= stage1_optimal_cost_rm + epsilon`.
- It does not import, create or call a solver. This separation is the required foundation for Phase 09.
- Model tests verify structure, bounds, equations, disabled-battery behavior and Stage 2 construction without solving. Current result: **65 tests passed** with Pyomo 6.11.0 (`.venv/bin/python -m unittest discover -s tests`).

### 2.3 Configuration state

`config/system_config.example.yaml` currently contains:

```yaml
optimization:
  solver: "highs"
  objective: "minimize_operating_cost"
  secondary_objective: "minimize_pv_curtailment"
  stage2_objective_tolerance_rm: null
  validation_residual_tolerance_kw: null
  solver_feasibility_tolerance: null
```

`src/optimization/data_validator.py` now recognizes HiGHS only:

```python
SUPPORTED_SOLVERS = frozenset({"highs"})
```

It validates any non-null value of the three tolerance keys as finite and non-negative (lines 350–360), but does not assign a numeric default when a key is null or omitted. The Step 4 implementation change is described in §9.2/§13.

### 2.4 Installed dependencies and environment evidence

Read-only environment inspection:

| Item | Observed state |
|---|---|
| Python | 3.12.3 (`.venv/bin/python`) |
| Pyomo | 6.11.0 installed in `.venv` |
| PyYAML | 6.0.1 (verified) |
| `highspy` | 1.16.1 installed in `.venv` during Step 4 |
| `highs` executable on `PATH` | Not required/not used (highspy provides runtime) |
| `glpsol` / `cbc` executables | Not found; GLPK/CBC not supported |
| `pytest` / `pandas` | Not installed |
| Existing tests | 80 tests passed with real HiGHS integration in Step 4 |

Step 1 initial read-only checks returned `highs`/`appsi_highs` unavailable and `Highs().available()` `Availability.NotFound` because `highspy` was not yet installed. Step 4 installed `highspy==1.16.1` in `.venv`, verified `Highs().available()` = `Availability.FullLicense`, solver version `(1, 16, 1)`, and actual HiGHS solves (see §13 and `docs/solver-configuration.md`). Pinned dependencies are in `requirements.txt`.

### 2.5 Relevant approved requirements and deferred decisions

- `docs/04-optimization-model.md` §7.2 requires two-stage optimization with explicit ε; Stage 2 must not run without ε and no hidden default may substitute.
- `docs/04-optimization-model.md` §9 requires distinguishing optimal, feasible-but-not-proven-optimal, infeasible, unbounded and solver-error outcomes; failed/infeasible results must not be presented as valid dispatch.
- `docs/04-optimization-model.md` §12 requires post-solve validation using τ (kW), separate from ε (RM) and solver feasibility tolerance.
- `docs/05-input-dataset-specification.md` §5.2 states that no numeric tolerance value is fixed and no hidden default may substitute for an unset tolerance.
- `docs/decision-log.md` D-05 records the separate-tolerance policy; **R-08** was deferred to Phase 09 and is resolved by the owner decisions in §1/§8.3. D-08 (common AC bus/topology) and R-07 (`max_ac_output_kw` tolerance) remain separate follow-ups and are not solver-selection decisions.
- Consistency note: `docs/05-input-dataset-specification.md`, D-05/D-23 and related documentation now record the owner-approved `solver_feasibility_tolerance: null` semantics and verified numeric mapping; see `docs/solver-configuration.md` and §13.

---

## 3. Solver Selection Assessment — HiGHS

### 3.1 Compatibility with the current Pyomo version

Pyomo 6.11.0 in the project environment provides a HiGHS interface under:

```python
from pyomo.contrib.solver.solvers.highs import Highs
```

Inspection of the installed Pyomo 6.11.0 source shows:

- The interface is persistent and uses `attempt_import("highspy")`.
- `Highs.available()` returns `Availability.FullLicense` when the `highspy` Python package is available and `Availability.NotFound` otherwise.
- `Highs.version()` returns a `(major, minor, patch)` tuple when highspy is available.
- Pyomo also exposes the legacy/APPSI names `"highs"` and `"appsi_highs"` through `SolverFactory`; both depend on `highspy`. The implementation uses the new `pyomo.contrib.solver.solvers.highs.Highs` interface.
- The new `pyomo.contrib.solver` `Results` object exposes `termination_condition`, `solution_status`, `incumbent_objective`, `objective_bound`, `solver_name`, `solver_version`, `timing_info` and solution-loader facilities.

**Assessment:** HiGHS is compatible with Pyomo 6.11.0 for a V1 MILP. The cleanest integration is the Pyomo 6.11 `pyomo.contrib.solver.solvers.highs.Highs` interface backed by the `highspy` Python package, rather than relying on an external `highs` executable. The implementation must verify the selected pinned `highspy` version against the installed Pyomo 6.11.0 interface and the V1 MILP test cases.

### 3.2 Additional package requirement

Adding `highspy` was approved by the project owner, subject to selecting a compatible version and pinning it in the dependency specification. Step 4 selected and verified `highspy==1.16.1` against Pyomo 6.11.0/Python 3.12, installed it only in the project `.venv`, and pinned it in `requirements.txt`.

Implementation record:

- `requirements.txt` pins `Pyomo==6.11.0`, `highspy==1.16.1`, `numpy==1.26.4` and `PyYAML==6.0.1`;
- `highspy` provides the solver runtime through `highspy.Highs()`;
- Pyomo remains required for model construction (Pyomo 6.11.0 tested in Phase 08 and Phase 09);
- no unverified solver package is treated as verified; integration tests run against the pinned version.

### 3.3 Solver availability detection

Recommended preflight sequence:

1. Read configured `optimization.solver` from validated config.
2. Only `"highs"` is accepted for V1; any other value (including `"glpk"`) must be rejected with a clear configuration error before solver creation.
3. For `"highs"`, instantiate the HiGHS adapter and inspect `available()`.
4. Treat only a truthy availability state (expected `Availability.FullLicense` for `highspy`) as available.
5. Call `version()` only after availability succeeds.
6. If unavailable, raise a domain-specific `SolverUnavailableError` with:
   - configured solver name;
   - missing dependency/executable explanation;
   - no silent fallback to another solver;
   - no partial dispatch result.

For an unexpected or unavailable configured solver, the error must be explicit and must not mark the run as accepted.

### 3.4 Behavior when solver is unavailable

Recommended behavior:

- Fail before model solving with a clear error (for example `SolverUnavailableError`).
- Do not switch to GLPK or any other solver silently (GLPK is not a supported V1 solver under the owner decision).
- Do not create a result object claiming an optimal or feasible dispatch.
- Preserve the configured solver name and failure reason so Phase 10 cannot export fabricated values.
- A later user-facing error should tell the user the required package/installation action without hiding the technical cause.

---

## 4. Proposed Integration Architecture

### 4.1 Module boundary

Create a dedicated solver module in Phase 09 implementation:

```text
src/optimization/solver.py
```

Responsibilities of `solver.py`:

- Validate/check solver configuration and availability.
- Create the configured Pyomo solver adapter.
- Configure only approved solver options.
- Execute one model stage and capture solver status/termination/runtime.
- Enforce the V1 solution-acceptance policy.
- Orchestrate Stage 1 → Stage 2.
- Return structured solve results for later phases.

It must **not**:

- contain mathematical model construction equations (stay in `optimization_model.py`);
- modify data inputs or fill missing values;
- implement Phase 10 result extraction/export;
- implement Phase 11 residual validation;
- relax constraints or tolerances to force a feasible/optimal outcome.

### 4.2 Proposed conceptual flow

```text
validated intervals + validated config
                |
                v
     build Stage 1 model
     build_optimization_model(..., stage="primary")
                |
                v
     check solver availability
                |
                v
     execute Stage 1 solve
                |
      accepted optimal?
          /             \
        no               yes
        |                 |
  return rejected/     capture Z* from
  status/error         accepted Stage 1 objective
                          |
                 epsilon configured?
                    /             \
                  no               yes
                  |                 |
        Stage 1-only workflow    build Stage 2 model with
        complete: complete=True  stage1_optimal_cost_rm=Z*
        two_stage_complete=False                |
        (Stage 2 not run)                       v
                                      execute Stage 2 solve
                                                |
                                      accepted optimal?
                                         /              \
                                       yes               no
                                       |                 |
                         OPTIMAL_TWO_STAGE     STAGE1_FALLBACK
                         complete=True         complete=False
                         two_stage_complete=True  two_stage_complete=False
                         selected_stage=       fallback_used=True
                         "curtailment"         selected_stage="primary"
                                               preserve Stage 2 failure
                                               diagnostics
```

No result is passed to Phase 10 as a valid dispatch unless it satisfies the acceptance policy in §6/§7. A Stage 2 failure never uses the Stage 2 solution; when Stage 1 is `OPTIMAL`, the Stage 1 solution is the only valid fallback and the result explicitly marks `fallback_used=True`, `complete=False`, `two_stage_complete=False`, and preserves Stage 2 failure category/status/termination/message. When Stage 2 is not configured, the Stage 1-only workflow is complete (`complete=True`, `two_stage_complete=False`).

### 4.3 Solver adapter boundary

A small internal adapter around Pyomo's HiGHS interface is recommended so the orchestration layer does not depend on solver-library details. The adapter exposes conceptual operations:

- `available() -> SolverAvailability`
- `version() -> tuple[int, ...] | None`
- `solve(model: ConcreteModel) -> RawSolverOutcome`
- `load_accepted_solution()` (only after acceptance)

The adapter should configure Pyomo with:

- `raise_exception_on_nonoptimal_result = False` so non-optimal and failed statuses can be captured and classified instead of being collapsed into one exception;
- `load_solutions = False` so a non-optimal/failed solution is not silently written into the model before our acceptance check;
- explicit `solver_options` only when approved by the tolerance/configuration policy (see §7).

After an accepted optimal result is confirmed, load the solution using the Pyomo solution loader. If loading fails, classify as `SOLVER_ERROR` and do not return an accepted result.

---

## 5. Proposed Solver API

The following is a proposed public API shape for `src/optimization/solver.py`; implementation details may be adjusted without changing the required separation and status semantics.

### 5.1 Status enum

```python
from enum import Enum

class SolveStatus(str, Enum):
    OPTIMAL = "optimal"
    FEASIBLE_NOT_OPTIMAL = "feasible_not_optimal"
    INFEASIBLE = "infeasible"
    UNBOUNDED = "unbounded"
    INFEASIBLE_OR_UNBOUNDED = "infeasible_or_unbounded"
    NO_SOLUTION = "no_solution"
    SOLVER_UNAVAILABLE = "solver_unavailable"
    SOLVER_ERROR = "solver_error"

class RunOutcome(str, Enum):
    OPTIMAL_TWO_STAGE = "optimal_two_stage"
    STAGE1_FALLBACK = "stage1_fallback_stage2_not_optimal"
    STAGE1_ONLY_STAGE2_NOT_CONFIGURED = "stage1_only_stage2_not_configured"
    NO_VALID_DISPATCH = "no_valid_dispatch"

class Stage2FailureKind(str, Enum):
    MODEL_CONSTRUCTION = "model_construction_failure"
    SOLVER_EXECUTION = "solver_execution_failure"
    NON_OPTIMAL = "non_optimal_stage2_result"
```

`INFEASIBLE_OR_UNBOUNDED` is retained as a distinct status because HiGHS can return a combined state; the wrapper must not falsely claim proven infeasibility when the solver did not distinguish it. `RunOutcome` explicitly distinguishes a complete two-stage optimum from an allowed Stage 1 fallback and from a Stage 1-only workflow where Stage 2 was not configured. `Stage2FailureKind` keeps model-construction failure, solver-execution failure and non-optimal Stage 2 completion diagnostically distinct.

### 5.2 Exception hierarchy

```python
class SolverIntegrationError(RuntimeError):
    """Base error for solver integration failures."""

class SolverConfigurationError(SolverIntegrationError):
    """Missing/unsupported/invalid solver configuration."""

class SolverUnavailableError(SolverIntegrationError):
    """Configured solver or backend package is unavailable."""

class SolverExecutionError(SolverIntegrationError):
    """Solver construction/execution/loading failed unexpectedly."""
```

Preflight errors (unsupported/missing solver, unavailable `highspy`) are raised before a run result is created. Once a stage solve is attempted, solver outcomes—including solver errors and solution-loading failures—are represented in a `StageSolveResult` with `status=SOLVER_ERROR`, `accepted=False` and preserved detail; this allows a Stage 2 failure to be reported and permits the owner-approved Stage 1 fallback rather than hiding the failure. The implementation must be consistent and must never produce an accepted result from a failed/unavailable solve.

### 5.3 Result dataclasses

```python
@dataclass(frozen=True)
class SolverAvailability:
    solver_name: str
    available: bool
    version: tuple[int, ...] | None
    reason: str | None = None

@dataclass(frozen=True)
class StageSolveResult:
    stage: str                      # "primary" or "curtailment"
    solver_name: str
    solver_version: tuple[int, ...] | None
    status: SolveStatus
    accepted: bool                  # True only for accepted optimal solution
    termination_condition: str      # normalized Pyomo enum name/string
    raw_termination_condition: str  # original solver/Pyomo detail
    objective_value: float | None
    objective_bound: float | None
    runtime_seconds: float
    solution_loaded: bool
    solver_message: str | None = None
    solver_tolerance_config: str = "highs_defaults"
    applied_solver_options: tuple[tuple[str, float], ...] = ()

@dataclass(frozen=True)
class OptimizationSolveResult:
    outcome: RunOutcome
    stage1: StageSolveResult | None
    stage2: StageSolveResult | None
    selected_stage: str | None      # "primary", "curtailment" or None
    fallback_used: bool             # True only for STAGE1_FALLBACK
    complete: bool                  # requested workflow complete (Stage 1 optimal; Stage 2 optimal if configured)
    two_stage_complete: bool        # True only if Stage 2 configured and Stage 1 + Stage 2 both OPTIMAL
    valid_dispatch_available: bool  # True iff an accepted OPTIMAL Stage 1 solution exists
    stage2_skipped_reason: str | None = None
    stage2_failure_kind: Stage2FailureKind | None = None
    stage2_failure_message: str | None = None
```

**Metadata semantics**

- `complete`: **requested-workflow success**, not a claim that both stages ran. It is true when:
  - Stage 1 is accepted `OPTIMAL` and Stage 2 is not configured (`ε` null/omitted); or
  - Stage 2 is configured and both Stage 1 and Stage 2 are accepted `OPTIMAL`.
  It is false for `STAGE1_FALLBACK` and `NO_VALID_DISPATCH`.
- `two_stage_complete`: true **only** when Stage 2 was configured and both Stage 1 and Stage 2 are accepted `OPTIMAL` (`OPTIMAL_TWO_STAGE`). It is false for Stage 1-only, fallback and no-valid-dispatch outcomes.
- `selected_stage`: the stage whose accepted `OPTIMAL` solution is the chosen dispatch: `"curtailment"` only for `OPTIMAL_TWO_STAGE`; `"primary"` for `STAGE1_FALLBACK` and Stage 1-only; `None` for `NO_VALID_DISPATCH`.
- `fallback_used`: true **only** for `STAGE1_FALLBACK`, where Stage 1 is `OPTIMAL`, Stage 2 was configured but did not reach `OPTIMAL`, and Stage 1 is selected as the valid fallback. It is false for Stage 1-only (Stage 2 was not requested) and for full two-stage optimal.
- `valid_dispatch_available`: true iff an accepted `OPTIMAL` Stage 1 solution exists. It is true for `OPTIMAL_TWO_STAGE`, `STAGE1_FALLBACK` and Stage 1-only; false for `NO_VALID_DISPATCH`. A non-`OPTIMAL` solution is never treated as a valid optimum; in `STAGE1_FALLBACK` the valid solution is the `OPTIMAL` Stage 1 solution, not the failed Stage 2 result.
- `outcome`: the overall classification from `RunOutcome` shown in the table below.

| `outcome` | Stage 1 | Stage 2 | `selected_stage` | `fallback_used` | `complete` | `two_stage_complete` | `valid_dispatch_available` |
|---|---|---|---|---|---|---|---|
| `OPTIMAL_TWO_STAGE` | `OPTIMAL` accepted | configured; `OPTIMAL` accepted | `"curtailment"` | `False` | `True` | `True` | `True` |
| `STAGE1_FALLBACK` | `OPTIMAL` accepted | configured; failed/non-`OPTIMAL` (`stage2_failure_kind` set) | `"primary"` | `True` | `False` | `False` | `True` |
| `STAGE1_ONLY_STAGE2_NOT_CONFIGURED` | `OPTIMAL` accepted | not run (`ε` null/omitted) | `"primary"` | `False` | `True` | `False` | `True` |
| `NO_VALID_DISPATCH` | not `OPTIMAL` (or absent) | not run | `None` | `False` | `False` | `False` | `False` |

**Stage 2 failure diagnostics**

| `stage2_failure_kind` | Trigger | `stage2` field | Preserved diagnostic |
|---|---|---|---|
| `MODEL_CONSTRUCTION` | `build_optimization_model(..., stage="curtailment")` fails before a solve (e.g. `ModelBuildError`/validation error) | `None` (no solver run/result) | `stage2_failure_message` with exception detail; Stage 1 fallback if Stage 1 is `OPTIMAL` |
| `SOLVER_EXECUTION` | Stage 2 solver construction/execution/solution-loading raises, or solver returns `SOLVER_ERROR` | `StageSolveResult` with `status=SOLVER_ERROR` (or preserved failure status) | solver message, raw termination condition, runtime if available; Stage 2 solution not loaded/used |
| `NON_OPTIMAL` | Stage 2 solver completes but status is not `OPTIMAL` (`FEASIBLE_NOT_OPTIMAL`, `INFEASIBLE`, `UNBOUNDED`, `INFEASIBLE_OR_UNBOUNDED`, `NO_SOLUTION`) | `StageSolveResult` with the non-optimal status | status, normalized/raw termination condition, objective/bound metadata; Stage 2 solution not used |

- For `STAGE1_FALLBACK`, Stage 2's returned status/termination/objective metadata and `stage2_failure_kind`/message are preserved for diagnostics, but the Stage 2 solution is not loaded or used; `selected_stage="primary"` identifies the valid Stage 1 fallback dispatch and `complete=False`, `two_stage_complete=False` prevent it being reported as a completed two-stage optimum.
- `StageSolveResult.accepted` is never inferred from “a solver returned without raising.” It is true only for an accepted `OPTIMAL` result under §7.1.
- For Stage 1, `objective_value` is \(Z^*\) in RM when accepted; this exact accepted value is passed to Stage 2.
- For Stage 2, `objective_value` is total curtailed PV energy in kWh; Phase 10 is responsible for final extraction/export.
- `runtime_seconds` is measured around each solve call using a monotonic timer and must be finite and non-negative. Pyomo solver timing details may be preserved as supplementary metadata.
- `solver_message`/status detail is retained for diagnostics; it must not conceal a failed or non-accepted result.

### 5.4 Proposed functions

```python
def check_solver_availability(solver_name: str) -> SolverAvailability: ...

def solve_stage(
    model: pyo.ConcreteModel,
    config: Mapping[str, Any],
    *,
    stage: str,
) -> StageSolveResult: ...

def solve_optimization(
    intervals: Sequence[ValidatedInterval],
    config: Mapping[str, Any],
) -> OptimizationSolveResult: ...
```

`solve_optimization` orchestrates building Stage 1/Stage 2 through `build_optimization_model()`; `solve_stage` handles one already-built model and solver execution. The adapter may be injectable internally for unit tests with fake solver outcomes, while integration tests must use real HiGHS when available.

---

## 6. Stage 1 and Stage 2 Execution Flow

### 6.1 Stage 1

1. Validate configuration and intervals using the existing Phase 07/08 entry points.
2. Check configured solver availability before solving.
3. Build the Stage 1 model with `build_optimization_model(intervals, config, stage="primary")`.
4. Solve with the configured HiGHS adapter.
5. Map solver result to `SolveStatus` and accept only an optimal result satisfying the policy in §7.1.
6. If not accepted, stop; **do not build or solve Stage 2**.
7. If accepted, capture `stage1_optimal_cost_rm = objective_value` (the accepted incumbent objective, not the dual/objective bound). Verify it is finite and non-negative; if not, return/raise a solver-result error and do not run Stage 2.

### 6.2 Stage 2

1. Inspect `optimization.stage2_objective_tolerance_rm` (ε).
2. If ε is null/omitted: **do not build or run Stage 2**; return `outcome=STAGE1_ONLY_STAGE2_NOT_CONFIGURED`, `stage2=None`, `stage2_skipped_reason="stage2_objective_tolerance_rm is not configured"`, `selected_stage="primary"`, `fallback_used=False`, `complete=True`, `two_stage_complete=False`, `valid_dispatch_available=True` (the requested Stage 1-only workflow is complete, but it is not a two-stage completion). No default ε is used.
3. If ε is configured and valid: build a fresh Stage 2 model with `stage="curtailment"` and `stage1_optimal_cost_rm=Z*` from accepted Stage 1, then solve it. Model construction is a distinct pre-solve step so its failure can be diagnosed as `stage2_failure_kind=MODEL_CONSTRUCTION` without invoking the solver.
4. Require the same acceptance policy (`OPTIMAL` only) for Stage 2.
5. If Stage 2 is accepted `OPTIMAL`: return `outcome=OPTIMAL_TWO_STAGE`, `stage2` result, `selected_stage="curtailment"`, `fallback_used=False`, `complete=True`, `two_stage_complete=True`, `valid_dispatch_available=True`. The Stage 2 solution is loaded/used.
6. If Stage 2 does not reach `OPTIMAL`, preserve diagnostics and return the Stage 1 `OPTIMAL` solution as fallback:
   - Stage 2 model construction fails before solve → `stage2=None`, `stage2_failure_kind=MODEL_CONSTRUCTION`, `stage2_failure_message` preserved;
   - Stage 2 solver execution/loading fails or returns `SOLVER_ERROR` → `stage2` result with preserved error status/message, `stage2_failure_kind=SOLVER_EXECUTION`;
   - Stage 2 solver completes non-optimally (`FEASIBLE_NOT_OPTIMAL`, `INFEASIBLE`, `UNBOUNDED`, `INFEASIBLE_OR_UNBOUNDED`, `NO_SOLUTION`) → `stage2` result with that status, `stage2_failure_kind=NON_OPTIMAL`;
   - all of the above return `outcome=STAGE1_FALLBACK`, `selected_stage="primary"`, `fallback_used=True`, `complete=False`, `two_stage_complete=False`, `valid_dispatch_available=True`.
   Stage 2 failure must never be reported as a completed two-stage optimum, and a non-`OPTIMAL` Stage 2 solution must not be loaded or used.

### 6.3 Refusal and failure behavior

- Solver unavailable or unsupported solver (`glpk`): clear preflight error; no solver run; no fallback solver.
- Stage 1 infeasible/unbounded/non-optimal/error: stop immediately; no Stage 2; `outcome=NO_VALID_DISPATCH`, `complete=False`, `two_stage_complete=False`, `valid_dispatch_available=False`.
- Stage 1 accepted but ε unset: no Stage 2; `outcome=STAGE1_ONLY_STAGE2_NOT_CONFIGURED`, `complete=True`, `two_stage_complete=False`, `fallback_used=False`; Stage 1 dispatch remains available and clearly Stage 1-only.
- Stage 2 fails to reach `OPTIMAL`: preserve `stage2_failure_kind` and Stage 2 status/termination/message; use Stage 1 `OPTIMAL` as valid fallback only per §5.3/§6.2; `complete=False`, `two_stage_complete=False`, `fallback_used=True`.
- A Stage 2 fallback must never use a Stage 2 `FEASIBLE_NOT_OPTIMAL` solution, relax constraints, or change solver.
- No model variable values from a rejected/non-optimal Stage 1 or Stage 2 solution are exposed as a valid dispatch result; only the accepted Stage 1 solution is used in `STAGE1_FALLBACK`.

---

## 7. Solver Status, Termination and Failure Handling

### 7.1 Acceptance policy

For V1, an optimization stage is accepted **only if**:

- the configured solver was available;
- the solve call completed without an unhandled exception;
- Pyomo reports `solution_status == SolutionStatus.optimal` and the termination condition indicates optimal convergence (`convergenceCriteriaSatisfied` for the new solver interface);
- the objective/incumbent value is present and finite;
- solution loading succeeded.

`FEASIBLE_NOT_OPTIMAL` (for example a time/iteration-limited incumbent) is explicitly **not accepted** as an optimal result. It may be reported with status, termination, objective bound/incumbent metadata for diagnostics, but it must not be used as a valid optimization optimum. The only permitted fallback is the owner-approved rule: if Stage 1 is `OPTIMAL` and Stage 2 fails to reach `OPTIMAL`, the accepted Stage 1 solution may be returned as `STAGE1_FALLBACK` with `complete=False`, `two_stage_complete=False`, `fallback_used=True` and explicit Stage 2 failure classification; a non-optimal Stage 1 is never replaced or treated as valid.

### 7.2 Proposed status mapping

The implementation must use the enums from the selected Pyomo interface, not string-matching logs. The following mapping is proposed for Pyomo's new `pyomo.contrib.solver.common.results` interface:

| Pyomo outcome (`solution_status`, `termination_condition`) | Proposed `SolveStatus` | Accepted? |
|---|---|---|
| `solution_status.optimal` + `termination_condition.convergenceCriteriaSatisfied` | `OPTIMAL` | Yes (only after finite objective + load success) |
| `solution_status.feasible` + `maxTimeLimit` / `iterationLimit` / `objectiveLimit` / other non-optimal termination | `FEASIBLE_NOT_OPTIMAL` | No |
| `solution_status.noSolution` + `maxTimeLimit` / `iterationLimit` / `unknown` / no feasible solution | `NO_SOLUTION` | No |
| `provenInfeasible` (and no feasible solution) | `INFEASIBLE` | No |
| `unbounded` | `UNBOUNDED` | No |
| `infeasibleOrUnbounded` | `INFEASIBLE_OR_UNBOUNDED` | No |
| `error`, `licensingProblems`, unexpected/unrecognized termination, solver exception | `SOLVER_ERROR` | No |
| `interrupted` / solver failure exception | `SOLVER_ERROR` (with raw termination/message) | No |
| solver unavailable before solve | `SOLVER_UNAVAILABLE` / `SolverUnavailableError` | No |
| configured/unsupported solver such as `"glpk"` | `SolverConfigurationError` (preflight) | No |

Additional handling rules:

- Preserve the raw Pyomo/solver termination string alongside the normalized status.
- Do not classify `infeasibleOrUnbounded` as proven infeasible; retain the ambiguity.
- Do not classify a feasible incumbent under a time limit as optimal.
- Do not suppress exceptions from solver creation, solve or solution loading; wrap them in a clear `SolverExecutionError` with preserved detail.
- Do not run a second solver as a fallback or modify constraints to convert a failure into a solution.

### 7.3 Runtime capture

- Record `runtime_seconds` around the solver call using `time.perf_counter()`.
- Capture solver-reported timing metadata when available (`Results.timing_info`, HiGHS runtime) as supplementary evidence.
- Never fabricate runtime or objective values when no accepted solution exists.

---

## 8. Tolerance Handling

The three values are distinct in meaning, unit and phase. They must not be interchanged, averaged, defaulted or used as fallbacks for each other.

| Tolerance | Configuration key | Unit | Where used | If null/omitted |
|---|---|---|---|---|
| ε (Stage 2 objective tolerance) | `optimization.stage2_objective_tolerance_rm` | RM (cost) | Stage 2 budget constraint `Z <= Z* + ε`; model construction and Stage 2 orchestration | Do **not** build/run Stage 2; Stage 1-only workflow may be `complete=True` with `two_stage_complete=False`; no hidden default |
| τ (validation residual tolerance) | `optimization.validation_residual_tolerance_kw` | kW (power/energy balance residual) | Phase 11 post-solve model verification; **not** a solver-selection option and not used by Phase 09 | Residual validation must not be reported as passed; report incomplete/not validated; no hidden default |
| Solver feasibility tolerance | `optimization.solver_feasibility_tolerance` | Solver-specific; must be documented separately | Internal solver feasibility configuration; **R-08 resolved by owner decision** | Do **not** set explicit tolerance options; use HiGHS defaults and record that mode; no arbitrary numeric value is invented |

### 8.1 ε — Stage 2 objective tolerance

- Already implemented in `optimization_model.py`: if ε is `None`, `build_optimization_model(..., stage="curtailment")` raises `ModelBuildError`; when present, Stage 2 adds `primary_cost_rm <= stage1_optimal_cost_rm + epsilon`.
- Solver orchestration must call Stage 2 only when ε is configured; it must not substitute τ or the solver tolerance.
- The accepted Stage 1 objective value \(Z^*\) is passed unchanged to the Stage 2 model builder; the solver wrapper must not broaden the Stage 2 constraint.

### 8.2 τ — Validation residual tolerance

- Phase 09 must not use τ to accept/reject a solver solution or to configure HiGHS.
- Phase 09 may return configuration/status metadata untouched; Phase 11 performs residual checks with τ.
- If τ is unset, any later validation result must remain “not validated/incomplete,” never “passed.”

### 8.3 Solver feasibility tolerance — R-08 (owner decision approved)

The owner has resolved R-08 as follows:

- **When `solver_feasibility_tolerance` is null/omitted:** do **not** set any HiGHS feasibility tolerance option explicitly; use HiGHS defaults. The solver/result metadata must explicitly record the mode (for example `solver_tolerance_config="highs_defaults"`), and the implementation must not invent or report an unverified numeric default value. The local `docs/solver-configuration.md` must document this owner-approved null semantics explicitly.
- **When a numeric value is provided:** validate it as finite and non-negative (and at least `1e-10`, the verified lower bound for the mapped HiGHS options), then apply it through the verified mapping documented in `docs/solver-configuration.md`: the same numeric value is set on `primal_feasibility_tolerance` and `mip_feasibility_tolerance` in `highspy==1.16.1`. Record the option name(s), value and source in solver metadata (`solver_tolerance_config="configured"`, `applied_solver_options=((option, value), ...)`). `null` records `solver_tolerance_config="highs_defaults"` and `applied_solver_options=()`.
- **No generic assumption:** the scalar is mapped only to the two named feasibility options; it does **not** control `dual_feasibility_tolerance`, `primal_residual_tolerance`, `dual_residual_tolerance`, `ipm_optimality_tolerance`, `kkt_tolerance`, `mip_rel_gap` or `mip_abs_gap`, which remain at HiGHS defaults. The mapping was verified against highspy 1.16.1 option names/defaults/ranges and actual solver runs; it must be re-verified if the pinned `highspy` version changes.
- **Consistency requirement:** `docs/05-input-dataset-specification.md` and D-05 are updated in Phase 09 to record that `null` explicitly means “do not set HiGHS tolerance options; use HiGHS defaults,” rather than an undocumented hidden default.
- **Separation preserved:** never reuse ε (RM) or τ (kW) as the solver feasibility tolerance; never use solver tolerance as ε or τ. Do not silently hard-code a numeric tolerance in `solver.py`.

**Consistency with existing documentation:** `docs/05-input-dataset-specification.md` §5.2 and D-05/D-23 now document the owner decision that `null` explicitly leaves HiGHS defaults unmodified, while `docs/solver-configuration.md` records the verified numeric mapping. This avoids an undocumented hidden default while preserving the separation from ε and τ.

---

## 9. Configuration Proposal

### 9.1 Existing configuration keys

No new engineering values are introduced by this design. The existing YAML schema remains the source of truth:

```yaml
optimization:
  solver: "highs"                         # only supported V1 solver
  objective: "minimize_operating_cost"
  secondary_objective: "minimize_pv_curtailment"
  stage2_objective_tolerance_rm: null     # epsilon, RM; required for Stage 2
  validation_residual_tolerance_kw: null  # tau, kW; Phase 11 residual validation
  solver_feasibility_tolerance: null      # null = do not set HiGHS tolerance options; use HiGHS defaults
```

### 9.2 Solver scope: HiGHS only (GLPK rejected)

**Owner decision:** HiGHS is the primary and only supported solver for V1. No GLPK adapter is approved or designed.

Current implementation (Phase 09): `src/optimization/data_validator.py` defines `SUPPORTED_SOLVERS = frozenset({"highs"})`; `"glpk"` and unknown names are rejected before solver creation. `tests/test_data_validator.py` includes `test_glpk_solver_rejected`, and `tests/test_solver.py` includes a solver-preflight rejection test. `solver.py` defensively rejects any configured solver other than `"highs"` with `SolverConfigurationError`; no GLPK fallback exists. Related documentation (`docs/04-optimization-model.md`, `docs/project-status.md`, `docs/project-inventory.md`) has been aligned to HiGHS-only V1.

`config/system_config.example.yaml` already uses `solver: "highs"` and required no solver-name change.

### 9.3 Dependency configuration

- Pyomo is already required for model construction and tested at 6.11.0.
- `highspy` was approved by the owner, subject to compatible version selection and pinning. Step 4 verified `highspy==1.16.1` against Pyomo 6.11.0 and Python 3.12, installed it in `.venv`, pinned it in `requirements.txt`, and documented the verified version/platform/options in `docs/solver-configuration.md`.
- No unverified/unpinned dependency is to be treated as a production requirement.
- `pytest` is not installed; existing tests use standard-library `unittest`. Phase 09 tests should follow the existing `unittest` convention unless the owner approves adding a test framework.

### 9.4 Optional solver controls

Current config has no time-limit, thread-count or log-level keys. Do not invent them in Phase 09 without owner approval. If such controls are later wanted, add them explicitly to the schema/validator and document their units and behavior; do not bury them in code defaults.

---

## 10. Required Tests for Phase 09

### 10.1 Unit tests without executing a real solver

Use a fake/mock solver adapter or mocked Pyomo results so tests are deterministic and do not require `highspy`:

- Unavailable solver produces clear `SolverUnavailableError`/status and never falls back to another solver.
- Configured `"glpk"` and unknown solver names are rejected by configuration validation/solver preflight with a clear error; no GLPK adapter/fallback exists.
- Optimal result is accepted and solution loading is requested.
- `FEASIBLE_NOT_OPTIMAL` (e.g. time/iteration limit with incumbent) is **not accepted** as an optimal result and is distinguished from optimal.
- `INFEASIBLE`, `UNBOUNDED`, `INFEASIBLE_OR_UNBOUNDED`, `NO_SOLUTION`, `SOLVER_ERROR` are mapped distinctly; none is accepted as `OPTIMAL`.
- Solver/loading exception during a stage solve is represented as `SOLVER_ERROR` with preserved detail (preflight configuration/unavailability errors raise the documented exceptions); no failed solve produces an accepted stage result.
- Runtime is recorded as finite/non-negative for every attempted solve; no fabricated objective/runtime on failure.
- Rejected solutions are not loaded/presented as valid dispatch; model values are not silently accepted.
- Stage 1 accepted optimal → Stage 2 receives the exact accepted Stage 1 objective \(Z^*\); Stage 2 uses that value in its cost constraint.
- Stage 1 not accepted → Stage 2 is not built or solved; `outcome=NO_VALID_DISPATCH`, `complete=False`, `two_stage_complete=False`, `selected_stage=None`, `fallback_used=False`, `valid_dispatch_available=False`.
- ε null/omitted and Stage 1 accepted optimal → Stage 2 is not built or solved; `outcome=STAGE1_ONLY_STAGE2_NOT_CONFIGURED`, `complete=True`, `two_stage_complete=False`, `selected_stage="primary"`, `fallback_used=False`, `valid_dispatch_available=True`, explicit skipped reason; Stage 2 failure fields `None`.
- Stage 2 fails to reach `OPTIMAL` → `outcome=STAGE1_FALLBACK`, `complete=False`, `two_stage_complete=False`, `selected_stage="primary"`, `fallback_used=True`, `valid_dispatch_available=True`, Stage 2 failure metadata preserved and Stage 2 solution not loaded/used. Test each `stage2_failure_kind` separately:
  - `MODEL_CONSTRUCTION` with `stage2=None` and preserved construction error message; no Stage 2 solver run;
  - `SOLVER_EXECUTION` with preserved solver/loading error status/message;
  - `NON_OPTIMAL` with each non-`OPTIMAL` `SolveStatus` mapped and preserved.
- Stage 1 is `OPTIMAL` and Stage 2 is `OPTIMAL` → `outcome=OPTIMAL_TWO_STAGE`, `selected_stage="curtailment"`, `complete=True`, `two_stage_complete=True`, `fallback_used=False`, `valid_dispatch_available=True`, no Stage 2 failure fields.
- `complete` and `two_stage_complete` are asserted separately for every outcome; no non-`OPTIMAL` Stage 1 or Stage 2 solution is accepted as a valid optimum.
- ε, τ and solver feasibility tolerance are never interchanged; `solver_feasibility_tolerance: null` leaves HiGHS tolerance options unset and records the `highs_defaults` mode; numeric values use the documented exact HiGHS option mapping.
- Disabled battery model solves through the same interface without fabricating SOC values (Phase 10 must still handle null SOC reporting).

### 10.2 Integration tests with HiGHS/highspy

Once the dependency is approved and installed in a controlled environment:

- HiGHS availability check passes and reports a version.
- Valid V1 synthetic daily input (battery enabled and disabled) solves to accepted optimal results; verify status/termination/runtime fields.
- Stage 1 and Stage 2 both run when ε is configured; Stage 2 honors `Z <= Z* + ε`.
- Stage 2 is not run when ε is unset.
- Stage 2 non-optimal/failed case returns Stage 1 fallback with clear `STAGE1_FALLBACK` outcome, `complete=False`, `two_stage_complete=False`, `fallback_used=True`, and distinct `stage2_failure_kind`; Stage 2 non-optimal solution is not used.
- Stage 2 not configured with Stage 1 `OPTIMAL` returns `STAGE1_ONLY_STAGE2_NOT_CONFIGURED`, `complete=True`, `two_stage_complete=False`, and no Stage 2 solve attempt.
- Infeasible V1 case is classified as infeasible/no-solution as appropriate, with no valid dispatch output.
- Configured `glpk` is rejected before solver creation; only `"highs"` is accepted.
- An unbounded solver outcome is classified correctly using a minimal test model or mocked result; note that the V1 production model has bounded variables/constraints, so an unbounded V1 scenario is not expected and must not be forced by weakening V1 constraints.
- Solver-unavailable path can be tested by environment without `highspy` or by mocking availability; it must fail clearly and not skip pretending to pass.
- Existing 65 model/validator tests remain passing; all new tests are executed and reported with passed/failed/skipped counts. Skipped integration tests must not be reported as passed.

---

## 11. Risks and Project Owner Decisions

### 11.1 Resolved owner design decisions

1. **HiGHS only:** HiGHS is the primary and only supported V1 solver; GLPK is not supported. The validator minimum change is specified in §9.2.
2. **`highspy` dependency:** Adding `highspy` is approved subject to compatible version selection and pinning in the dependency specification.
3. **R-08 null semantics:** `solver_feasibility_tolerance: null` means do not set tolerance options explicitly; use HiGHS defaults, with explicit metadata/documentation.
4. **R-08 numeric mapping:** if numeric, map to exact documented HiGHS option(s) for the pinned `highspy`; do not assume one generic control for all solver tolerances.
5. **Stage 2 gate:** Stage 2 runs only when `stage2_objective_tolerance_rm` is configured.
6. **Optimal acceptance:** only `OPTIMAL` is accepted as a valid optimal result.
7. **Stage 2 fallback:** if Stage 1 is `OPTIMAL` and Stage 2 fails to reach `OPTIMAL`, Stage 1 may be used as a valid fallback with explicit `STAGE1_FALLBACK` outcome, `complete=False`, `two_stage_complete=False`, `fallback_used=True`, and Stage 2 failure status preserved.
8. **Workflow completeness vs two-stage completeness:** `complete` means the requested workflow succeeded (Stage 1 `OPTIMAL` and either Stage 2 is not configured or Stage 2 is also `OPTIMAL`); `two_stage_complete` is true only when Stage 2 is configured and both stages are `OPTIMAL`. Stage 1-only with ε unset therefore has `complete=True`, `two_stage_complete=False`.
9. **Stage 2 failure diagnostics:** model-construction failure (`stage2=None`, `stage2_failure_kind=MODEL_CONSTRUCTION`), solver-execution failure (`stage2` error result, `stage2_failure_kind=SOLVER_EXECUTION`) and non-optimal Stage 2 result (`stage2` non-optimal result, `stage2_failure_kind=NON_OPTIMAL`) are distinguishable in result metadata.

### 11.2 Implementation record and remaining follow-ups

Implementation completed in Step 4 (see §13):

- `highspy==1.16.1` was verified with Pyomo 6.11.0/Python 3.12.3 and pinned in `requirements.txt` with `Pyomo==6.11.0`, `numpy==1.26.4` and `PyYAML==6.0.1`.
- The numeric solver tolerance mapping was verified against highspy 1.16.1 and documented in `docs/solver-configuration.md`.
- `src/optimization/data_validator.py`, tests and related documentation were aligned to HiGHS-only V1.
- Existing documentation wording was reconciled with the owner-approved `null` semantics and HiGHS-only scope.

Remaining boundary: Phase 09 returns structured in-memory results only. Phase 10 owns extraction/export and must not export rejected/failed solver outcomes or mislabel Stage 1 fallback as a complete two-stage optimum. Phase 09 was accepted and completed on 2026-12-26 under D-24; MEDIUM-01 remains a Phase 10 prerequisite.

### 11.3 Technical and engineering risks

- **HiGHS/LP status ambiguity:** HiGHS may report `infeasibleOrUnbounded` when it cannot distinguish; the wrapper must preserve that status rather than claim proven infeasibility.
- **Tolerance mapping:** HiGHS has solver-specific feasibility settings distinct from objective and residual tolerances; an incorrect mapping could silently change optimization behavior or hide infeasibility.
- **Dependency/platform risk:** `highspy` wheel availability and version compatibility with Pyomo 6.11.0/Python 3.12 must be verified when approved; no unverified version should be pinned.
- **Phase 08 deferred assumptions remain:** D-08 (common AC bus and physical PV/battery topology) and R-07 (optional PV inverter output limit/tolerance) are not resolved by solver integration; solver results must not be presented as verified physical dispatch or real-world savings.
- **Numerical verification is not complete in Phase 09:** Solver status optimal is necessary but not sufficient for physical validity; Phase 11 must still perform residual checks with τ when configured. Phase 09 must not claim residual validation passed.
- **No hidden fallback:** A non-optimal/infeasible/failed Stage 1 outcome must never trigger constraint relaxation, solver switching or output fabrication; Stage 2 failure may only use the explicitly represented Stage 1 fallback when Stage 1 itself was accepted `OPTIMAL`.
- **Metadata confusion risk:** `complete` (requested workflow) must not be confused with `two_stage_complete` (both stages optimal); tests must assert both fields for every outcome and Phase 10 must check `outcome`/`selected_stage` before reading dispatch values.

---

## 12. Design-Time Decision and Implementation Closure

**Design-time decision (Steps 2–3): `READY_FOR_IMPLEMENTATION`.** The design was approved and implemented in Step 4 without weakening any mathematical constraint or introducing hidden tolerance defaults.

**Implementation and acceptance:** Phase 09 was implemented in Step 4 and accepted by the project owner on 2026-12-26 under D-24 based on `docs/phase-09-final-review.md` (`READY_TO_ACCEPT`). Phase 09 is **Completed**; Phase 10 is **Pending** and has not started.

- The model boundary builds both stages without solver calls, enforces Stage 2 ε via `ModelBuildError`, and the 80-test suite passes with real HiGHS/highspy 1.16.1 integration.
- HiGHS is integrated through `pyomo.contrib.solver.solvers.highs.Highs`; `highspy==1.16.1` is verified and pinned in `requirements.txt`.
- Owner decisions are implemented: HiGHS-only scope, `solver_feasibility_tolerance: null` semantics (HiGHS defaults untouched), verified numeric mapping, ε-only Stage 2 gate, strict OPTIMAL acceptance and Stage 1 fallback when Stage 2 fails to reach OPTIMAL.
- Outcome/metadata semantics are implemented as described in §5–§7, including `Stage2FailureKind` diagnostics for model-construction, solver-execution and non-optimal Stage 2 outcomes.
- `src/optimization/data_validator.py` restricts `SUPPORTED_SOLVERS` to `{"highs"}`; GLPK rejection tests pass; related documentation is aligned.

Follow-ups remain open (not marked resolved without evidence): **MEDIUM-01** model/solution handoff to Phase 10 is a prerequisite for Phase 10; **LOW-01** solver diagnostic message improvement; **LOW-02** additional tests; **LOW-03** historical documentation cleanup; **R-07** and **D-08** remain deferred/pending engineering validation. See `docs/phase-09-final-review.md`, `docs/project-status.md` and `docs/decision-log.md` D-24.

---

## 13. Step 4 Implementation Record and Step 5 Closure

**Implementation status:** Completed — accepted by project owner on 2026-12-26 under D-24; **Phase 09 Completed**; Phase 10 **Pending**.

### Files created or modified

- Created `src/optimization/solver.py` — HiGHS-only solver availability, one-stage execution, status/termination/runtime/diagnostic capture, Stage 1/Stage 2 workflow and metadata semantics.
- Created `tests/test_solver.py` — 14 solver/workflow/status/tolerance tests, including real HiGHS integration cases.
- Created `docs/solver-configuration.md` — dependency pins, API, tolerance mapping and solver configuration reference.
- Created `requirements.txt` — pinned `Pyomo==6.11.0`, `highspy==1.16.1`, `numpy==1.26.4`, `PyYAML==6.0.1`.
- Created `docs/phase-09-final-review.md` — final technical review (`READY_TO_ACCEPT`) and follow-up findings.
- Modified `src/optimization/data_validator.py` — `SUPPORTED_SOLVERS` restricted to `{"highs"}`.
- Modified `tests/test_data_validator.py` — added `glpk` rejection regression test.
- Updated related documentation (`docs/phase-09-solver-design.md`, `docs/optimization-engine.md`, `docs/04-optimization-model.md`, `docs/05-input-dataset-specification.md`, `docs/project-status.md`, `docs/project-inventory.md`, `docs/decision-log.md`).
- No dataset, mathematical model equation, or operational configuration file was changed; Phase 10 was not started.

### Dependency and real-solver verification

- Project virtual environment: Python 3.12.3, Pyomo 6.11.0.
- Installed only in `.venv`: `highspy==1.16.1`; `pip check` reported no broken requirements.
- Verified `Highs().available()` = `Availability.FullLicense` and HiGHS version `(1, 16, 1)`.
- Verified highspy option names/defaults/ranges and actual HiGHS solves; real integration tests cover optimal Stage 1, optimal two-stage, Stage 1-only (ε unset), infeasible Stage 1, and null/numeric solver-tolerance paths.
- Numeric mapping verified: `solver_feasibility_tolerance` → `primal_feasibility_tolerance` and `mip_feasibility_tolerance` (both same value, verified range `[1e-10, inf)`); other HiGHS tolerance/gap options remain unset/default. `null` leaves all solver tolerance options unset and records `solver_tolerance_config="highs_defaults"`.

### Test result

```text
.venv/bin/python -m unittest discover -s tests -v
Ran 80 tests in 1.284s
OK
```

**80 tests passed, 0 failed, 0 skipped.** Mock/unit tests cover solver-unavailable, non-optimal Stage 1, Stage 2 construction/execution/non-optimal failures, fallback metadata and status mapping; real HiGHS tests are distinct and are not replaced by mocks.

### Remaining open items

- **MEDIUM-01 (Phase 10 prerequisite):** handoff of accepted Stage 1/Stage 2 model-solution values for extraction; must be resolved before Phase 10 result extraction.
- **LOW-01:** improve solver diagnostic messages for non-optimal outcomes.
- **LOW-02:** add targeted disabled-battery and non-optimal Stage 2 tests.
- **LOW-03:** historical documentation consistency cleanup.
- **R-07** and **D-08** remain deferred/pending engineering validation.
- Phase 10 result extraction/export and Phase 11 residual validation with τ have not started; Phase 10 remains Pending.
- No solver was used to claim real-world building performance or savings; synthetic data only.
