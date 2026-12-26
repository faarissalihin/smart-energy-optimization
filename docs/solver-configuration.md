# V1 Solver Configuration and HiGHS Integration

**Document:** `docs/solver-configuration.md`  
**Phase:** 09 — Solver Integration (completed)  
**Status:** Completed — accepted by project owner on 2026-12-26 (D-24)  
**Date:** 2026-12-26  
**Implementation:** `src/optimization/solver.py`  
**Dependency specification:** `requirements.txt`

---

## 1. Purpose

This document records the approved V1 solver configuration, the verified Python/HiGHS dependency set, the HiGHS integration boundary, solver result semantics and tolerance mapping.

V1 supports **HiGHS only**. GLPK is not a supported V1 solver; configuration validation rejects `optimization.solver: "glpk"` and any unknown solver before solver creation.

The solver module constructs no mathematical equations. Model construction remains in `src/optimization/optimization_model.py`; solver execution, status handling and Stage 1/Stage 2 orchestration live in `src/optimization/solver.py`.

---

## 2. Dependencies and Installation

The integration was verified with the project virtual environment using:

| Package / runtime | Verified version |
|---|---|
| Python | 3.12.3 |
| Pyomo | 6.11.0 |
| highspy | 1.16.1 |
| numpy | 1.26.4 |
| PyYAML | 6.0.1 |

The pinned dependency specification is `requirements.txt`:

```text
Pyomo==6.11.0
highspy==1.16.1
numpy==1.26.4
PyYAML==6.0.1
```

Installation/use must be inside the project virtual environment:

```bash
python -m pip install -r requirements.txt
```

No system-wide package installation is required. HiGHS is accessed through Pyomo 6.11.0's highspy-backed interface (`pyomo.contrib.solver.solvers.highs.Highs`); no separate `highs` executable is required when `highspy` is installed. `highspy==1.16.1` provides HiGHS runtime version `(1, 16, 1)` and exposes `Highs.available()` as `Availability.FullLicense` in the verified environment.

---

## 3. Solver Module and Public API

### 3.1 Availability

```python
from optimization.solver import check_solver_availability

availability = check_solver_availability("highs")
```

- `solver_name` must be `"highs"`; any other name raises `SolverConfigurationError`.
- If `highspy` is unavailable, `SolverAvailability.available` is `False` with a clear reason.
- `version` is a tuple such as `(1, 16, 1)` when available.
- Preflight unavailability raises `SolverUnavailableError` before solving; no fallback solver is attempted.

### 3.2 Solving one stage

```python
from optimization.optimization_model import build_optimization_model
from optimization.solver import solve_stage

model = build_optimization_model(intervals, config, stage="primary")
result = solve_stage(model, config, stage="primary")
```

`solve_stage` uses HiGHS only, records status, termination condition, runtime and diagnostic metadata, and loads variable values only for an accepted `OPTIMAL` result.

### 3.3 Two-stage workflow

```python
from optimization.solver import solve_optimization

result = solve_optimization(intervals, config)
```

Workflow behavior:

1. Build and solve Stage 1.
2. If Stage 1 is not `OPTIMAL`, return `outcome=NO_VALID_DISPATCH`; do not build or solve Stage 2.
3. If Stage 1 is `OPTIMAL` and `stage2_objective_tolerance_rm` is null/omitted, do not build or solve Stage 2; return `STAGE1_ONLY_STAGE2_NOT_CONFIGURED`, `complete=True`, `two_stage_complete=False`, `selected_stage="primary"`, `valid_dispatch_available=True`.
4. If Stage 1 is `OPTIMAL` and ε is configured, build Stage 2 using the accepted Stage 1 objective \(Z^*\) and solve Stage 2.
5. If Stage 2 is `OPTIMAL`, return `OPTIMAL_TWO_STAGE`, `complete=True`, `two_stage_complete=True`, `selected_stage="curtailment"`, `valid_dispatch_available=True`.
6. If Stage 2 fails to reach `OPTIMAL`, retain the Stage 1 `OPTIMAL` solution as `STAGE1_FALLBACK`; return `complete=False`, `two_stage_complete=False`, `selected_stage="primary"`, `fallback_used=True`, `valid_dispatch_available=True`, and preserve Stage 2 failure diagnostics. A non-`OPTIMAL` Stage 2 solution is never loaded or used.

### 3.4 Result metadata and outcomes

`OptimizationSolveResult` fields:

- `outcome`: `OPTIMAL_TWO_STAGE`, `STAGE1_FALLBACK`, `STAGE1_ONLY_STAGE2_NOT_CONFIGURED` or `NO_VALID_DISPATCH`.
- `stage1`, `stage2`: `StageSolveResult` objects (or `None` where not applicable).
- `selected_stage`: `"curtailment"`, `"primary"` or `None`.
- `fallback_used`: true only for `STAGE1_FALLBACK`.
- `complete`: requested-workflow success (Stage 1-only with ε unset, or full two-stage optimal).
- `two_stage_complete`: true only when Stage 2 is configured and both stages are `OPTIMAL`.
- `valid_dispatch_available`: true iff an accepted `OPTIMAL` Stage 1 solution exists.
- `stage2_skipped_reason`: reason when Stage 2 was not run because ε is unset.
- `stage2_failure_kind`: `MODEL_CONSTRUCTION`, `SOLVER_EXECUTION` or `NON_OPTIMAL` when Stage 2 failed; otherwise `None`.
- `stage2_failure_message`: preserved diagnostic message for Stage 2 failure.

| Outcome | `selected_stage` | `fallback_used` | `complete` | `two_stage_complete` | `valid_dispatch_available` |
|---|---|---|---|---|---:|---:|
| `OPTIMAL_TWO_STAGE` | `"curtailment"` | `False` | `True` | `True` | `True` |
| `STAGE1_FALLBACK` | `"primary"` | `True` | `False` | `False` | `True` |
| `STAGE1_ONLY_STAGE2_NOT_CONFIGURED` | `"primary"` | `False` | `True` | `False` | `True` |
| `NO_VALID_DISPATCH` | `None` | `False` | `False` | `False` | `False` |

Stage 2 failure diagnostics:

| `stage2_failure_kind` | Meaning | Stage 2 result presence |
|---|---|---|
| `MODEL_CONSTRUCTION` | Stage 2 model construction failed before solve | `stage2=None`; `stage2_failure_message` preserved |
| `SOLVER_EXECUTION` | Solver execution/loading raised or returned `SOLVER_ERROR` | `stage2` contains `SOLVER_ERROR` status/message |
| `NON_OPTIMAL` | Solver completed with a non-`OPTIMAL` status | `stage2` contains the non-optimal status/termination |

Only an accepted `OPTIMAL` stage is treated as a valid optimal result. `FEASIBLE_NOT_OPTIMAL` is never accepted as an optimum.

---

## 4. Solver Status Mapping

Pyomo's solver `Results` enums are mapped to `SolveStatus` as follows:

| Pyomo outcome | `SolveStatus` | Accepted as optimal? |
|---|---|---:|
| `solution_status.optimal` + `termination_condition.convergenceCriteriaSatisfied` | `OPTIMAL` | Yes, only after finite objective and successful solution loading |
| Feasible solution with non-optimal termination (e.g. time/iteration limit) | `FEASIBLE_NOT_OPTIMAL` | No |
| `provenInfeasible` or infeasible solution status | `INFEASIBLE` | No |
| `unbounded` | `UNBOUNDED` | No |
| `infeasibleOrUnbounded` | `INFEASIBLE_OR_UNBOUNDED` | No |
| Time/iteration/objective/min-step limit or unknown termination with no solution | `NO_SOLUTION` | No |
| Error, licensing failure, interruption, solver exception | `SOLVER_ERROR` | No |
| Solver unavailable before solve | `SOLVER_UNAVAILABLE` / `SolverUnavailableError` | No |

Solver execution exceptions and solution-loading failures are returned as `StageSolveResult` with `status=SOLVER_ERROR`, `accepted=False`, and preserved message; preflight unsupported/unavailable solver errors raise `SolverConfigurationError` / `SolverUnavailableError`. No failure triggers constraint relaxation or solver fallback.

---

## 5. Tolerance Handling and Verified HiGHS Mapping

The three tolerances remain separate and are never interchanged.

| Tolerance | Key | Unit | Behavior |
|---|---|---|---|
| ε | `optimization.stage2_objective_tolerance_rm` | RM | Used only in Stage 2 cost constraint `Z <= Z* + ε`. If null/omitted, Stage 2 does not run; Stage 1-only workflow can still be complete. No hidden default. |
| τ | `optimization.validation_residual_tolerance_kw` | kW | Reserved for Phase 11 residual validation. Phase 09 solver does not use it; if unset, residual validation cannot be reported as passed. |
| Solver feasibility tolerance | `optimization.solver_feasibility_tolerance` | Solver-specific | See mapping below; null leaves HiGHS options unset; numeric maps explicitly to named HiGHS options. |

### 5.1 `solver_feasibility_tolerance: null`

When `solver_feasibility_tolerance` is `null` or omitted:

- **Do not set any HiGHS tolerance option explicitly.**
- HiGHS defaults apply.
- Stage result metadata records `solver_tolerance_config="highs_defaults"` and `applied_solver_options=()`.
- No numeric value is fabricated or recorded as a configured tolerance.

### 5.2 Numeric `solver_feasibility_tolerance` mapping (verified with highspy 1.16.1)

When a numeric value is supplied, it is validated as finite and non-negative and must be at least `1e-10` (the verified lower bound for the mapped HiGHS options). The value is mapped explicitly to both of these HiGHS options with the same value:

| Config field | Mapped HiGHS option | Verified highspy 1.16.1 range | Verified HiGHS default |
|---|---|---:|---:|
| `solver_feasibility_tolerance` | `primal_feasibility_tolerance` | `[1e-10, inf)` | `1e-7` |
| `solver_feasibility_tolerance` | `mip_feasibility_tolerance` | `[1e-10, inf)` | `1e-6` |

Why both options: HiGHS uses `mip_feasibility_tolerance` for MIP feasibility/integrality, and `primal_feasibility_tolerance` for LP primal feasibility. V1 can be a MILP when the battery is enabled (binary `battery_mode`) or an LP when the battery is disabled. The scalar is therefore explicitly mapped to these two named feasibility controls only; it does **not** control every solver tolerance.

The following HiGHS options are **not** set by this mapping and remain at HiGHS defaults: `dual_feasibility_tolerance`, `primal_residual_tolerance`, `dual_residual_tolerance`, `ipm_optimality_tolerance`, `kkt_tolerance`, `mip_rel_gap`, `mip_abs_gap`. The verified highspy 1.16.1 defaults for `primal_feasibility_tolerance` (`1e-7`) and `mip_feasibility_tolerance` (`1e-6`) were inspected directly; `setOptionValue` accepted `1e-10` and rejected `1e-12`. Numeric configuration metadata records `solver_tolerance_config="configured"` and `applied_solver_options` as sorted `(option_name, value)` pairs.

No assumption is made that a different `highspy` version has the same option names/range; re-verify the mapping if the pinned version changes.

---

## 6. Configuration Example Relevant Keys

```yaml
optimization:
  solver: "highs"                         # only supported V1 solver
  stage2_objective_tolerance_rm: null     # epsilon, RM; required for Stage 2
  validation_residual_tolerance_kw: null  # tau, kW; Phase 11 residual validation
  solver_feasibility_tolerance: null      # null = leave HiGHS tolerance options unset
```

`optimization.solver: "glpk"` is rejected by configuration validation. Optional solver controls such as time limits, thread counts or log levels are not part of the approved V1 schema and are not invented by the solver module.

---

## 7. Execution, Testing and Evidence

Verified with the project virtual environment:

```bash
.venv/bin/python -m unittest discover -s tests -v
```

Result at Phase 09 implementation: **80 tests passed, 0 failed, 0 skipped**.

Real HiGHS integration tests use `highspy==1.16.1` and cover:

- HiGHS availability/version and actual optimal Stage 1 solve;
- actual two-stage optimal solve with configured ε;
- actual Stage 1-only workflow with ε null;
- real infeasible Stage 1 returning `NO_VALID_DISPATCH`;
- real numeric and null solver-tolerance paths.

Mock/unit tests separately cover unavailable solver, non-optimal Stage 1, Stage 2 model-construction failure, Stage 2 solver-execution failure, Stage 2 non-optimal results, fallback metadata and status mapping. Mock tests are not reported as real solver integration.

Additional verification commands:

```bash
.venv/bin/python -m pip check
.venv/bin/python - <<'PY'
import importlib.metadata as md
for name in ("Pyomo", "highspy", "numpy", "PyYAML"):
    print(name, md.version(name))
PY
```

Observed: `Pyomo 6.11.0`, `highspy 1.16.1`, `numpy 1.26.4`, `PyYAML 6.0.1`; `pip check` reported no broken requirements.

---

## 8. Limitations and Deferred Items

- No result extraction, daily summary, CSV/JSON export or performance indicator calculation is implemented in Phase 09 (Phase 10).
- No post-solve residual verification with τ is implemented in Phase 09 (Phase 11).
- Solver status optimal is necessary but not sufficient for physical validity; Phase 11 still verifies energy balance, PV allocation, SOC, battery mode, grid limits and terminal SOC.
- D-08 (common AC bus and physical PV/battery/inverter topology) and R-07 (optional PV output limit/tolerance) remain deferred/pending engineering validation; solver output is not evidence of real-world savings or verified physical dispatch.
- No new optional solver controls (time limit, threads, log level) are introduced without owner-approved schema changes.
