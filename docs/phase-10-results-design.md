# Phase 10 — Results Processing and Export Design (Owner Decisions Resolved)

**Document:** `docs/phase-10-results-design.md`  
**Phase:** 10 — Results Processing and Export  
**Status:** Completed — accepted by project owner on 2026-12-26 (D-26); Phase 10 closed; Phase 11 not started  
**Date:** 2026-12-26  
**Scope:** Finalized design plus implementation and owner-decision record references; Phase 11 not started  
**Related documents:** `PROJECT-ROADMAP.md`, `docs/project-status.md`, `docs/decision-log.md`, `docs/phase-09-final-review.md`, `docs/phase-09-solver-design.md`, `docs/04-optimization-model.md`, `docs/05-input-dataset-specification.md`, `docs/optimization-engine.md`, `docs/solver-configuration.md`

---

## 1. Executive Summary and Decision

**Final decision: `READY_FOR_IMPLEMENTATION`.**

The project owner has resolved all Phase 10 design decisions. This design now specifies:

1. **Filenames:** retain approved D-03 format `optimization_results_YYYYMMDD_HHMMSS_<run_id>.csv` and `optimization_summary_YYYYMMDD_HHMMSS_<run_id>.json`; filename timestamp uses `project.timezone`; both files share one `run_id`. The shorter `YYYYMMDD` naming in the earlier request is not used.
2. **Numeric precision:** all internal calculations use full solver-solution precision; rounding occurs only during serialization/export, with maximum 6 decimal places for every numeric CSV/JSON value. Rounded values are never used for further calculations; CSV and JSON use identical rounded values.
3. **Export flags:** `save_interval_results` controls 24-hour interval-result storage; `save_daily_summary` controls daily-summary storage; `export_csv` controls CSV format only. Disabled output types produce no files; if both output types are disabled, no files are produced.
4. **Dataset metadata:** explicit required `dataset_id` (stable identifier) and `dataset_type` using the documented classification vocabulary (`synthetic`, `historical`, `forecast`, `scenario` from `docs/05` §7); no inference from CSV values; missing/invalid metadata raises a clear error. Owner decision D-25 (2026-12-26) confirmed retaining only these four classifications, confirmed `historical` represents actual recorded historical operational data, and directed that `real` is not introduced or aliased and must continue to be rejected.
5. **`NO_VALID_DISPATCH`:** no extraction, no CSV/JSON files, clear error; never create empty or apparently valid output files.
6. **MEDIUM-01:** owner approved `OptimizationSolveResult.accepted_solution`, referencing the actual accepted solved Pyomo model:
   - `OPTIMAL_TWO_STAGE` → solved Stage 2 model;
   - `STAGE1_ONLY_STAGE2_NOT_CONFIGURED` → solved Stage 1 model;
   - `STAGE1_FALLBACK` → solved Stage 1 model;
   - `NO_VALID_DISPATCH` → `None`.
   No model rebuild/re-solve for extraction; never serialize a Pyomo model directly into JSON.
7. **Validation status:** `validation_status` remains `"not_validated"` in Phase 10 outputs; solver `OPTIMAL` status does not imply Phase 11 residual validation passed.

The implementation is recorded in `docs/phase-10-implementation-report.md`; Phase 11 residual validation is still not implemented, so exported `validation_status` remains `not_validated`. No production output files are stored in `data/output/` by tests (tests use temporary directories); `data/output/` remains empty.

---

## 2. Current Repository Assessment

### 2.1 Existing modules and result API

The current repository contains:

- `src/optimization/data_loader.py` — raw CSV/YAML loading.
- `src/optimization/data_validator.py` — validation and `ValidatedInterval`.
- `src/optimization/optimization_model.py` — Pyomo model construction.
- `src/optimization/solver.py` — HiGHS integration and Stage 1/Stage 2 workflow.
- `tests/test_data_loader.py`, `tests/test_data_validator.py`, `tests/test_optimization_model.py`, `tests/test_solver.py` — 80 tests passing at Phase 09 closure.

There is no `src/optimization/result_processor.py`, `src/optimization/result_exporter.py`, or `tests/test_results.py` yet. `data/output/` is empty.

`solve_optimization()` currently returns `OptimizationSolveResult` (`src/optimization/solver.py` lines 108–122):

```python
@dataclass(frozen=True)
class OptimizationSolveResult:
    outcome: RunOutcome
    stage1: StageSolveResult | None
    stage2: StageSolveResult | None
    selected_stage: str | None
    fallback_used: bool
    complete: bool
    two_stage_complete: bool
    valid_dispatch_available: bool
    stage2_skipped_reason: str | None
    stage2_failure_kind: Stage2FailureKind | None
    stage2_failure_message: str | None
```

`StageSolveResult` contains solver/status/termination/objective/runtime metadata and `solver_tolerance_config`/`applied_solver_options`, but **no model reference**. `solve_optimization()` builds `stage1_model` and, when ε is configured, `stage2_model` locally (lines 418 and 448), loads variable values only for accepted `OPTIMAL` stages (`solve_stage` lines 363–377), and returns only metadata. This is the Phase 09 **MEDIUM-01** handoff gap.

Outcome/status evidence in `solver.py`:

- `NO_VALID_DISPATCH` returns `stage1` metadata only, `selected_stage=None`, `valid_dispatch_available=False`.
- `STAGE1_ONLY_STAGE2_NOT_CONFIGURED` returns `selected_stage="primary"` and `complete=True`, `two_stage_complete=False`.
- `OPTIMAL_TWO_STAGE` returns `selected_stage="curtailment"` and `two_stage_complete=True`.
- `STAGE1_FALLBACK` returns `selected_stage="primary"`, `fallback_used=True`, `stage2` failure metadata.

### 2.2 Pyomo model variables and parameters available to extraction

The accepted model exposes the required quantities (`src/optimization/optimization_model.py`):

| Mathematical/output quantity | Pyomo component |
|---|---|
| Building load | `building_load_kw[t]` |
| Available PV | `pv_available_kw[t]` |
| Grid tariff | `grid_tariff_rm_per_kwh[t]` |
| PV to building load | `pv_to_load_kw[t]` |
| PV to battery | `pv_to_battery_kw[t]` |
| PV curtailment | `pv_curtailed_kw[t]` |
| Grid import | `grid_import_kw[t]` |
| Battery charging | `battery_charge_kw[t]` |
| Battery discharging | `battery_discharge_kw[t]` |
| Battery stored energy | `battery_soc_kwh[t]` (enabled only) |
| Battery mode | `battery_mode[t]` (enabled only, not an output column) |
| Interval duration | `delta_t_hours` |
| Battery degradation price | `battery_degradation_cost_rm_per_kwh` |
| Primary cost expression | `primary_cost_rm` |

When `battery.enabled: false`, `optimization_model.py` fixes `pv_to_battery_kw`, `battery_charge_kw`, `battery_discharge_kw` to bounds `(0, 0)` and omits `battery_soc_kwh`, `battery_mode` and battery terminal constraints (lines 134–165, 214–263). The nominal capacity used for SOC% is in validated configuration (`battery.nominal_capacity_kwh`), not a model variable; it is required to be positive when enabled (R-05).

Model `T` is `1..N` (V1 N=24); interval `t` corresponds to `intervals[t-1]` and begins at its timestamp (R-04). `delta_t_hours` is derived as `simulation.interval_minutes / 60` (V1 = 1.0).

### 2.3 Input and configuration structure

`ValidatedInterval` (from `data_validator.py`) provides:

- `timestamp: datetime` — timezone-aware local interval start (V1: 00:00 through 23:00 on one local calendar day).
- `building_load_kw: float`
- `pv_available_kw: float`
- `grid_tariff_rm_per_kwh: float`

Configuration sections validated by `data_validator.py`:

- `project`: name, version, timezone.
- `simulation`: horizon_hours, interval_minutes, terminal_soc_policy and policy-specific terminal values.
- `solar`: installed_capacity_kwp, input_power_boundary, max_ac_output_kw.
- `battery`: enabled, capacity/SOC/power/efficiency/degradation fields.
- `grid`: import_enabled, maximum_import_power_kw, export_enabled.
- `optimization`: solver, objectives, stage2 epsilon, validation residual tau, solver tolerance.
- `output`: `save_interval_results`, `save_daily_summary`, `export_csv` (all booleans).

No dataset identifier or dataset type field exists in the input CSV/YAML schema. Summary metadata requires explicit caller-supplied `dataset_id` and `dataset_type` (`docs/05` §7/§8.2; FR-008/FR-032; NFR-007); these must never be inferred from CSV values or filenames and must not be silently defaulted.

### 2.4 Existing output specification and approved naming

`docs/05-input-dataset-specification.md` §8 defines:

- Required interval CSV columns in this order: `timestamp`, `building_load_kw`, `pv_available_kw`, `pv_to_load_kw`, `pv_to_battery_kw`, `pv_curtailed_kw`, `grid_import_kw`, `battery_charge_kw`, `battery_discharge_kw`, `battery_soc_kwh`, `battery_soc_percent`, `grid_cost_rm`, `battery_degradation_cost_rm`.
- Daily JSON summary fields including `run_id`, dataset identifier/classification, start/end, interval count, all energy/cost totals, initial/final SOC, terminal policy, solver metadata and validation status.
- Disabled battery: `battery_soc_kwh` and `battery_soc_percent` are `null` (D-06), never zero/0%.

**Filename conflict resolved by owner decision:** The earlier request text referred to `optimization_results_YYYYMMDD.csv` and `optimization_summary_YYYYMMDD.json`; the project owner confirmed retaining approved decision **D-03**, `docs/05` §8.1–§8.2 and `PROJECT-ROADMAP.md` Phase 10:

- `optimization_results_YYYYMMDD_HHMMSS_<run_id>.csv`
- `optimization_summary_YYYYMMDD_HHMMSS_<run_id>.json`

The timestamp in the filename must use `project.timezone` (not UTC unless the project timezone itself is UTC). Both files share the same `run_id` and timestamp. The shorter `YYYYMMDD` pattern is not used.

### 2.5 Existing tests and output directory

- Current full suite: 80 tests passed, including real HiGHS integration tests (`tests/test_solver.py`) and Phase 08 model tests.
- No Phase 10 tests exist yet.
- `data/output/` exists and is empty; `.gitignore` already ignores `.venv/`, `venv/`, `.pytest_cache/`, Python caches, and internal review docs. Generated output files are not currently generated by any test or application code.

---

## 3. MEDIUM-01 — Accepted Solution Handoff Design

### 3.1 Approved design: explicit accepted-solution handoff on `OptimizationSolveResult`

The project owner approved adding `OptimizationSolveResult.accepted_solution` for MEDIUM-01. Phase 10 must extract values from the **actual solved model that was accepted**, not from a rebuilt or re-solved model. Additive change to `src/optimization/solver.py`:

```python
@dataclass(frozen=True)
class AcceptedSolution:
    stage: str                         # "primary" or "curtailment"
    model: Any                         # solved ConcreteModel with loaded variable values
    stage_result: StageSolveResult     # accepted OPTIMAL stage metadata
    outcome: RunOutcome

@dataclass(frozen=True)
class OptimizationSolveResult:
    # ... existing fields unchanged ...
    accepted_solution: AcceptedSolution | None = None
```

Additive default preserves existing callers/tests that construct or read the existing fields. `solve_optimization()` retains the local model reference and populates `accepted_solution` only after Stage 1/Stage 2 acceptance:

| `outcome` | Model handed off | `stage` | `fallback_used` | `complete` | `two_stage_complete` | `valid_dispatch_available` |
|---|---|---|---|---:|---:|---:|
| `OPTIMAL_TWO_STAGE` | solved Stage 2 model | `"curtailment"` | `False` | `True` | `True` | `True` |
| `STAGE1_ONLY_STAGE2_NOT_CONFIGURED` | solved Stage 1 model | `"primary"` | `False` | `True` | `False` | `True` |
| `STAGE1_FALLBACK` | solved Stage 1 model | `"primary"` | `True` | `False` | `False` | `True` |
| `NO_VALID_DISPATCH` | `None` | n/a | `False` | `False` | `False` | `False` |

Implementation constraints:

- Stage 1 handoff is only created when `stage1.accepted` is true and `stage1.solution_loaded` is true (`status == OPTIMAL`).
- `OPTIMAL_TWO_STAGE` handoff uses `stage2_model` (the selected `"curtailment"` stage), never the Stage 1 model.
- `STAGE1_FALLBACK` handoff uses `stage1_model`; the failed/non-optimal Stage 2 model is never selected or loaded for extraction.
- `NO_VALID_DISPATCH` must not hand off any model. Extraction must reject this outcome even if a model object exists internally.
- No rebuild/resolve during extraction: Phase 10 consumes `accepted_solution.model` directly.
- For Stage 1-only and fallback, the Stage 1 model has already been loaded with accepted optimal variable values by `solve_stage`; no solution mutation is needed.
- The Pyomo model object is an internal in-memory handoff only. It must never be passed to `json.dump` or included in exported CSV/JSON structures.

### 3.2 Extraction API contract

Because interval timestamps, dataset provenance and nominal battery capacity are not all model variables, the processor receives the original validated inputs and explicit dataset metadata alongside the solve result:

```python
@dataclass(frozen=True)
class DatasetMetadata:
    dataset_id: str
    dataset_type: str

def extract_results(
    solve_result: OptimizationSolveResult,
    intervals: Sequence[ValidatedInterval],
    config: Mapping[str, Any],
    dataset_metadata: DatasetMetadata,
) -> ProcessedOptimizationResults: ...
```

Validation in the extractor:

1. Reject/no-extract if `solve_result.outcome == NO_VALID_DISPATCH`, `solve_result.valid_dispatch_available` is false, or `solve_result.accepted_solution is None`.
2. Require `accepted_solution.outcome == solve_result.outcome`, `accepted_solution.stage == solve_result.selected_stage`, and `accepted_solution.stage_result.accepted is True`.
3. Require `len(intervals) == len(accepted_solution.model.T)` and matching model horizon/config; use the same validated `intervals` and `config` used to build/solve the run (no timestamp or tariff reconstruction from external data).
4. Verify every referenced variable value exists and is finite/non-null where required; missing model values raise `ResultProcessingError` rather than becoming zero.
5. Use `accepted_solution.model` for all dispatch values, preserving `STAGE1_FALLBACK` selection without silently switching to a discarded Stage 2 result.
6. Require explicit valid `dataset_metadata.dataset_id` and `dataset_metadata.dataset_type`; missing/empty/invalid values raise a clear metadata error (no inferred/default classification).

This resolves MEDIUM-01 at the design level; implementation must add/verify the handoff before result extraction code is accepted.

---

## 4. Interval Results Extraction Design

### 4.1 Interval result structure

Proposed `IntervalResult` dataclass (one instance per interval, in model `T` order):

| Field | Unit | Source / calculation |
|---|---|---|
| `timestamp` | — | `intervals[t-1].timestamp.isoformat()` (preserve local offset; no UTC conversion) |
| `building_load_kw` | kW | `model.building_load_kw[t]` / validated interval |
| `pv_available_kw` | kW | `model.pv_available_kw[t]` / validated interval |
| `pv_to_load_kw` | kW | `model.pv_to_load_kw[t]` |
| `pv_to_battery_kw` | kW | `model.pv_to_battery_kw[t]` |
| `pv_curtailed_kw` | kW | `model.pv_curtailed_kw[t]` |
| `grid_import_kw` | kW | `model.grid_import_kw[t]` |
| `battery_charge_kw` | kW | `model.battery_charge_kw[t]` |
| `battery_discharge_kw` | kW | `model.battery_discharge_kw[t]` |
| `battery_soc_kwh` | kWh | `model.battery_soc_kwh[t]` when battery enabled; `None` when disabled |
| `battery_soc_percent` | % | `battery_soc_kwh / nominal_capacity_kwh * 100` when enabled; `None` when disabled |
| `grid_cost_rm` | RM | `grid_import_kw * grid_tariff_rm_per_kwh * delta_t_hours` |
| `battery_degradation_cost_rm` | RM | `degradation_cost_rm_per_kwh * (battery_charge_kw + battery_discharge_kw) * delta_t_hours` |

Extraction details:

- Use model variable values after accepted solution loading; do not recompute dispatch via optimization.
- Use `model.delta_t_hours` (validated V1 = 1.0) rather than hard-coding 1 hour.
- All extraction and downstream totals/percentages use full internal floating-point values from the accepted solution; rounding is applied only during CSV/JSON serialization (maximum 6 decimal places).
- `battery_soc_percent` denominator is `battery.nominal_capacity_kwh` from validated configuration; R-05 guarantees > 0 when enabled. If battery disabled, do not divide by missing capacity and do not report `0%`.
- Disabled battery: `battery_soc_kwh=None`, `battery_soc_percent=None`, `battery_charge_kw=0.0`, `battery_discharge_kw=0.0`, `pv_to_battery_kw=0.0`, and `battery_degradation_cost_rm=0.0` (fixed zero flows and zero degradation parameter in model). Never fabricate SOC or SOC% from zero flow.
- Battery enabled: `battery_soc_kwh` is end-of-interval stored energy from model; terminal SOC policy already applied by the model.
- No extra output columns beyond `docs/05` §8.1 required columns; no `battery_mode` column is required or requested.

### 4.2 Timestamp and ordering

- Output rows are ordered by model `T` (`1..24`).
- Timestamp is the interval start, preserving the validated timezone offset (e.g. `2026-01-01T00:00:00+08:00`), not converted to UTC or naive local time.
- Number of rows equals `simulation.horizon_hours` / number of validated intervals; timestamps are consistent with R-04 (00:00–23:00 one local day).

---

## 5. Cost, Energy and Summary Calculation Design

### 5.1 Interval cost formulas

All formulas follow `docs/04` §7.1 and §12.5; only V1 energy-based grid tariff and configured battery degradation cost are included. **Do not include demand charges, fixed charges, taxes or other unmodeled billing components (D-MR-07).**

For interval \(t\) with \(\Delta t = \text{delta\_t\_hours}\):

\[
C^{grid}_t = C^{tariff}_t \cdot P^{grid}_t \cdot \Delta t \quad [\text{RM}]
\]

\[
C^{deg}_t = C^{deg} \cdot (P^{charge}_t + P^{discharge}_t) \cdot \Delta t \quad [\text{RM}]
\]

Daily totals:

\[
C^{grid}_{total}=\sum_t C^{grid}_t,\qquad
C^{deg}_{total}=\sum_t C^{deg}_t,\qquad
C^{total}_{operating}=C^{grid}_{total}+C^{deg}_{total}
\]

The independent sum of interval costs must agree with `model.primary_cost_rm` for the selected stage within numerical precision; if it does not, processing should raise/report a consistency error rather than silently exporting contradictory values (full residual verification with τ is Phase 11).

**Precision policy:** all cost, energy, SOC and indicator calculations are performed from full solver-solution values; no rounded interval value is reused in a subsequent calculation. Serialization rounds every numeric value to at most 6 decimal places using the same rounded numeric value in both CSV and JSON. `delta_t_hours`, tariffs, efficiencies and degradation cost remain full precision internally.

### 5.2 Energy totals and derived indicators

With \(E = P \cdot \Delta t\):

- Total building demand: \(\sum_t L_t \Delta t\).
- Total available PV: \(\sum_t PV^{avail}_t \Delta t\).
- Total PV to building: \(\sum_t P^{PV,load}_t \Delta t\).
- Total PV to battery: \(\sum_t P^{PV,charge}_t \Delta t\).
- Total curtailed PV: \(\sum_t P^{PV,curt}_t \Delta t\).
- Total grid import: \(\sum_t P^{grid}_t \Delta t\).
- Total battery charge: \(\sum_t P^{charge}_t \Delta t\).
- Total battery discharge: \(\sum_t P^{discharge}_t \Delta t\).

Derived indicators (`docs/05` §9):

\[
PV\ self\text{-}consumption = \frac{E^{PV,load}+E^{PV,charge}}{E^{PV,available}}\times100\%
\]

\[
PV\ curtailment\ ratio = \frac{E^{PV,curtailed}}{E^{PV,available}}\times100\%
\]

\[
Grid\ dependency = \frac{E^{grid}}{E^{load}}\times100\%
\]

- If denominator is zero, report `null` / not applicable; never divide by zero or fabricate 0%.
- PV energy utilization total (`pv_to_load + pv_to_battery`) is included alongside self-consumption percentage.
- Energy balance residual validation is **not** performed/claimed in Phase 10; Phase 11 owns residual checks with τ. Summary validation status must be `"not_validated"` at Phase 10 (not `"passed"`).

### 5.3 Summary data structure

Proposed `DailySummary` / JSON structure:

```json
{
  "run_id": "<unique-run-id>",
  "dataset_id": "<stable-dataset-identifier>",
  "dataset_type": "<synthetic|historical|forecast|scenario>",
  "export_timestamp": "2026-01-01T00:00:00+08:00",
  "simulation": {
    "start": "2026-01-01T00:00:00+08:00",
    "end": "2026-01-01T23:00:00+08:00",
    "interval_count": 24,
    "interval_minutes": 60,
    "timezone": "Asia/Kuala_Lumpur",
    "project_name": "...",
    "project_version": "1.0",
    "terminal_soc_policy": "cyclic",
    "battery_enabled": true
  },
  "energy_kwh": {
    "building_load": 0.0,
    "pv_available": 0.0,
    "pv_to_load": 0.0,
    "pv_to_battery": 0.0,
    "pv_curtailed": 0.0,
    "grid_import": 0.0,
    "battery_charge": 0.0,
    "battery_discharge": 0.0
  },
  "cost_rm": {
    "grid_import": 0.0,
    "battery_degradation": 0.0,
    "total_operating": 0.0
  },
  "soc": {
    "initial_kwh": 75.0,
    "final_kwh": 75.0
  },
  "indicators": {
    "pv_self_consumption_percent": 0.0,
    "pv_curtailment_percent": 0.0,
    "grid_dependency_percent": 0.0
  },
  "solver": {
    "name": "highs",
    "status": "optimal",
    "termination_condition": "convergenceCriteriaSatisfied",
    "runtime_seconds": 0.0,
    "stage1": {
      "status": "optimal",
      "termination_condition": "convergenceCriteriaSatisfied",
      "runtime_seconds": 0.0
    },
    "stage2": null
  },
  "workflow": {
    "outcome": "stage1_only_stage2_not_configured",
    "complete": true,
    "two_stage_complete": false,
    "selected_stage": "primary",
    "fallback_used": false,
    "valid_dispatch_available": true,
    "stage2_skipped_reason": "stage2_objective_tolerance_rm is not configured",
    "stage2_failure_kind": null,
    "stage2_failure_message": null
  },
  "validation_status": "not_validated"
}
```

(The example values above are structure placeholders; output must always contain the actual calculated values, not fabricated constants.)

Summary rules:

- `dataset_id` and `dataset_type` must come from explicit caller-supplied dataset metadata (`DatasetMetadata`); no filename-derived, CSV-inferred or hardcoded classification is permitted. Missing/empty/invalid metadata raises a clear metadata error. The implemented allowed classifications are the documented `docs/05` §7 categories: `synthetic`, `historical`, `forecast`, `scenario` (case-insensitive input normalized to lower-case). Per owner decision D-25 (2026-12-26), `real` is not an approved classification or alias and is rejected with a clear error.
- `export_timestamp` is the single timestamp used for filename formatting and metadata, expressed as ISO 8601 with offset in the project timezone (`project.timezone`).
- `simulation.start`/`end` are interval start timestamps from validated intervals (first and last; consistent with R-04).
- `soc.initial_kwh` = validated `battery.initial_soc_kwh` when enabled; `soc.final_kwh` = accepted selected model's `battery_soc_kwh[last_time]`; both `null` when disabled. No terminal SOC constraint is claimed for disabled battery.
- `solver.status`/`termination_condition`/selected workflow stage: report selected accepted stage status and termination; include stage1/stage2 metadata and failure details. For `STAGE1_FALLBACK`, `solver.status` reflects selected Stage 1 (`optimal`), while `workflow.outcome`/`stage2_failure_kind` explicitly report Stage 2 failure; it must not be presented as two-stage optimal.
- `runtime_seconds` at top level is total attempted solve runtime (Stage 1 + Stage 2 if attempted); stage-level values remain separately recorded. No fabricated runtime if unavailable; use recorded solver result values.
- `validation_status` must remain `"not_validated"` in Phase 10; Phase 11 may produce a separate validation report/status under τ. Never mark `"passed"/"validated"` merely because solver status is `OPTIMAL` or without Phase 11 checks.
- No Pyomo model object, solver result dataclass or internal object may be serialized into JSON; only the explicit summary fields above are emitted.
- All numeric values in JSON are rounded only at serialization to maximum 6 decimal places and use the same rounded values as CSV. Internal calculations retain full precision.
- Include explicit units in key names and documentation; never write unitless ambiguous values. No demand/fixed/tax charges or real-world savings claims.

---

## 6. Output Specification

### 6.1 Filenames and run identity

**Approved canonical rule (D-03/`docs/05` §8/roadmap):**

```text
data/output/optimization_results_YYYYMMDD_HHMMSS_<run_id>.csv
data/output/optimization_summary_YYYYMMDD_HHMMSS_<run_id>.json
```

- `run_id` is a unique, non-empty, path-safe identifier shared by the CSV/JSON pair and recorded in summary.
- Validate `run_id` against a safe pattern (e.g. letters/digits/underscore/hyphen) and reject path separators or `..`.
- Use one `run_timestamp` for both filenames; both files must share the same timestamp and `run_id`.
- **Filename timestamp timezone:** format `_YYYYMMDD_HHMMSS` in `project.timezone` from validated configuration (owner decision). The same instant is recorded as `export_timestamp` in ISO 8601 with offset in summary. For reproducible tests, allow injecting an explicit `run_timestamp`/clock; when omitted, use one captured current timestamp converted to `project.timezone`.
- If the target CSV or JSON path already exists, raise `OutputFileExistsError` and do not overwrite. Write via temporary files in the output directory and rename after both requested serializations succeed, cleaning up temporary/partial files on failure so no partial success file is left.

### 6.2 CSV specification

- UTF-8; header exactly the 13 columns below, in this order:

```text
timestamp,building_load_kw,pv_available_kw,pv_to_load_kw,pv_to_battery_kw,pv_curtailed_kw,grid_import_kw,battery_charge_kw,battery_discharge_kw,battery_soc_kwh,battery_soc_percent,grid_cost_rm,battery_degradation_cost_rm
```

- One row per interval in chronological order.
- `timestamp`: ISO 8601 interval start with validated local offset.
- Numeric values: power kW, energy kWh, percentage %, cost RM.
- Disabled battery SOC fields: use explicit literal `null` in CSV cells (and JSON `null`), never `0` or `0.0` (D-06).
- Numeric precision/rounding (owner decision): compute from full solver-solution precision; round only at serialization to a maximum of 6 decimal places; do not reuse rounded values for cost, energy or SOC calculations. Implemented serializer: `Decimal(str(value)).quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)`; negative zero normalizes to zero; CSV strips trailing fractional zeros after rounding and JSON emits numeric values (never strings); both use the same rounded value. Tests cover rounding boundaries and null handling.
- Do not add demand/fixed/tariff charges or extra columns not in the specification.

### 6.3 JSON specification

- UTF-8 JSON object containing the `DailySummary` structure in §5.3, including all fields required by `docs/05` §8.2 and metadata for solver/workflow/dataset.
- Use `allow_nan=False` (or equivalent) so NaN/Infinity cannot silently serialize as non-standard JSON; missing/invalid values must raise processing/export errors.
- Include units in field names/groups (`energy_kwh`, `cost_rm`, `_kw`, `_percent`, `runtime_seconds`).
- Numeric precision/rounding: calculate in full precision and serialize every numeric value rounded to at most 6 decimal places, with the same rounded values as the CSV. `validation_status` remains `"not_validated"`.
- Never include a Pyomo model/object in JSON; only the explicit summary schema fields are serialized.
- Key ordering may be deterministic (stable insertion/`sort_keys`) for reproducibility; JSON whitespace does not affect semantic consistency.
- CSV and JSON from one simulation run share `run_id`, same interval timestamps/count, same selected workflow stage and same calculated totals.

### 6.4 `NO_VALID_DISPATCH` and output flags

- **NO_VALID_DISPATCH (approved):** do not perform extraction, do not produce CSV or JSON files, and return/raise a clear `NoValidDispatchError` (or equivalent structured error). Never write empty files or files that look like valid optimization results; do not fabricate rows, SOC, costs or solver success.
- **Output flags (approved semantics):**
  - `save_interval_results` controls storage of the 24-hour interval results.
  - `save_daily_summary` controls storage of the daily summary.
  - `export_csv` controls CSV format only; it controls interval CSV writing together with `save_interval_results`. It does not suppress the daily JSON summary.
  - CSV is written only when `save_interval_results == True` **and** `export_csv == True`.
  - JSON summary is written only when `save_daily_summary == True`.
  - If an output type is disabled, create no file for that output; if both output types are disabled, create no files.
  - Return an explicit `ExportResult` with paths (`None` for skipped outputs) and reasons; do not silently ignore flags or create a partial pair.

| `save_interval_results` | `save_daily_summary` | `export_csv` | CSV written | JSON written |
|---:|---:|---:|---:|---:|
| True | True | True | Yes | Yes |
| True | True | False | No | Yes |
| True | False | True | Yes | No |
| True | False | False | No | No |
| False | True | True | No | Yes |
| False | True | False | No | Yes |
| False | False | True/False | No | No |

- **Configuration consistency check:** `config/system_config.example.yaml` and `docs/05` §5.1 both set all three flags to `true`, consistent with these semantics; `data_validator.py` validates each flag as boolean and does not contradict them. `docs/05` did not previously define the behavior of these flags; this design defines it without changing configuration files.
- No production files are to be generated during this design assessment.

---

## 7. Testing Requirements for Phase 10

### 7.1 Extraction and handoff tests

- Stage 1-only accepted solve: extraction uses `stage1_model`, returns 24 rows, correct values/timestamps, `complete=True`, `two_stage_complete=False`.
- Two-stage accepted solve: extraction uses `stage2_model` (`selected_stage="curtailment"`), not Stage 1, and reports Stage 2 solver metadata.
- Stage 1 fallback: inject Stage 2 failure (model construction, execution, non-optimal); extraction uses accepted Stage 1 model, `fallback_used=True`, `complete=False`, `two_stage_complete=False`; Stage 2 non-optimal values never appear.
- NO_VALID_DISPATCH: extraction/export raises/refuses and creates no CSV/JSON.
- Verify extraction does not rebuild or re-solve models (patch builder/solver and assert no calls during extraction).
- Missing/inconsistent handoff (wrong stage/outcome, missing model, absent values) raises a clear error, not zero-filled output.

### 7.2 Values and formulas tests

- Synthetic known-dispatch fixture (or deterministic model values) verifying every output column and units.
- Grid cost, degradation cost, total operating cost independently recomputed from interval rows and compared with model `primary_cost_rm`/summary.
- Energy totals (load, PV available/to-load/to-battery/curtailed, grid import, battery charge/discharge) independently recomputed with `delta_t_hours`.
- SOC kWh and SOC% formula with nominal capacity; disabled battery produces null SOC/SOC% and zero battery flows, not 0%.
- Terminal SOC policy metadata and initial/final SOC behavior (enabled vs disabled).
- Indicator denominator-zero cases return null/not applicable, never division errors or fabricated zero.
- No demand/fixed charges appear; cost fields contain only modeled components.
- Internal full-precision calculations remain unchanged before serialization; totals are not computed from rounded interval values.
- Serialization rounds every CSV/JSON numeric value to at most 6 decimal places; independently verify rounding boundary and CSV/JSON numeric equality.

### 7.3 Export and consistency tests

- Exact CSV header/order and row count; timestamps retain local offset and chronological order.
- JSON schema contains every required `docs/05` §8.2 field, `dataset_id`/`dataset_type`, export timestamp, workflow/solver metadata and `validation_status="not_validated"` in Phase 10; no Pyomo model/object appears in JSON.
- CSV and JSON values agree for the same run (including identical rounded numeric values) and share `run_id`.
- Filename pattern `_YYYYMMDD_HHMMSS_<run_id>` (per D-03) with timestamp formatted in `project.timezone`; shared run timestamp/ID; validate path-safe `run_id`.
- Existing target files cause failure without overwrite; failure during JSON write cleans partial artifacts/temp files.
- Verify the complete output-flag truth table in §6.4; disabled output types produce no file and both outputs disabled produce no files; never a partial pair.
- Missing/empty/invalid `dataset_id` or `dataset_type` raises a clear metadata error and produces no files; no inference from CSV values.
- Reproducibility: repeated processing with identical fixed inputs/run_id/timestamp produces byte-identical CSV/JSON (or deterministic semantic equality if timestamp/run_id fixed); no hidden randomness in calculations.
- No extraction, output JSON/CSV or fabricated fields on `NO_VALID_DISPATCH`; clear error returned.
- Regression: all existing 80 Phase 08/09 tests continue passing; real HiGHS tests remain active.

---

## 8. Risks, Assumptions and Deferred Matters

- **MEDIUM-01 implementation prerequisite:** result extraction requires adding the owner-approved `accepted_solution` handoff to `solver.py`; until that implementation change is complete and tested, extraction cannot access solved dispatch values. No rebuild/re-solve workaround is permitted.
- **Dataset provenance fields:** input schema has no dataset id/type; supplying fabricated/default labels would violate FR-008/NFR-006/NFR-007. Require explicit `dataset_id`/`dataset_type`; reject missing/invalid metadata.
- **Validation status:** Phase 10 cannot claim residual/energy-balance validation passed; Phase 11 owns τ-based checks. Summary must carry `not_validated` until Phase 11.
- **Rounding implementation detail:** max 6 decimal places is approved; implementation must use one deterministic serialization helper shared by CSV/JSON and consistently handle rounding tie-break and negative zero without changing internal calculations. Document exact serializer behavior in tests.
- **Filename conflict is resolved:** D-03 long format is retained; no shorter `YYYYMMDD` option should be introduced without a new owner decision.
- **Battery assumptions:** D-06 disabled-battery semantics and D-09 degradation AC-throughput basis remain subject to their existing provisional/engineering gates; no real-world savings/payback claims.
- **Engineering assumptions:** D-08 common AC bus/topology and R-07 optional PV inverter limit/tolerance remain unresolved/pending; output is illustrative/synthetic unless verified data is used.
- **Deferred:** no Phase 11 verification report or dashboard work; no CHP/thermal/forecast/V2 features; no demand/fixed charge calculations.

---

## 9. Resolved Owner Decisions and Remaining Clarifications

### 9.1 Resolved by project owner (Step 2)

1. Retain D-03 filenames `optimization_results_YYYYMMDD_HHMMSS_<run_id>.csv` / `optimization_summary_YYYYMMDD_HHMMSS_<run_id>.json`; filename timestamp uses `project.timezone`; CSV/JSON share one `run_id`.
2. Internal calculations use full solver-solution precision; serialization rounds all numeric CSV/JSON values to maximum 6 decimal places; rounded values are never reused for calculations; CSV/JSON consistent.
3. `save_interval_results` controls 24-hour interval results; `save_daily_summary` controls daily summary; `export_csv` controls CSV format only; disabled outputs produce no files; both disabled -> no files.
4. Explicit metadata `dataset_id` and `dataset_type`; no CSV-value inference; missing/invalid metadata returns clear error.
5. `NO_VALID_DISPATCH`: no extraction, no CSV/JSON, clear error; never empty/fake result files.
6. `OptimizationSolveResult.accepted_solution` API approved with outcome-to-model mapping; actual solved model only; no rebuild/re-solve; model never serialized directly to JSON.
7. `validation_status` remains `"not_validated"` in Phase 10.

### 9.2 Non-blocking clarifications / implementation details

- **Dataset type vocabulary discrepancy (resolved by owner decision D-25 on 2026-12-26):** implementation uses the four documented `docs/05` §7 categories (`synthetic`, `historical`, `forecast`, `scenario`; case-insensitive normalization) and rejects `real`. The project owner confirmed retaining these four classifications: `historical` represents actual recorded historical operational data, `forecast` represents forecast data, `synthetic` represents generated synthetic data and `scenario` represents hypothetical or scenario-based data. The generic label `real` is not introduced as a separate classification or alias and must continue to be rejected. No source-code change is required or authorized by this decision.
- **Rounding tie-break/formatting:** implemented deterministic policy is `ROUND_HALF_UP` via Decimal(str(value)) on serialization only; tests cover boundary/exact-half values and nulls. No internal calculation uses rounded values.
- **Run ID/export clock injection:** `extract_results` accepts explicit `run_id` and `run_timestamp` for reproducible tests; production defaults generate a unique `run_id` and current timestamp converted to `project.timezone`. No new config keys are required.

---

## 10. Final Decision

**`READY_FOR_IMPLEMENTATION`.**

The owner decisions resolve the filename, timezone, numeric precision, export-flag, dataset-metadata, NO_VALID_DISPATCH, MEDIUM-01 handoff and validation-status questions. The design now has a complete extraction/export contract, exact cost/energy formulas, JSON/CSV schema, failure policies and test plan. Implementation may proceed within Phase 10 without changing the mathematical model or solver decisions; the existing 80 tests remain regression coverage. No source code, configuration, dataset, output file or existing document was modified in this design-resolution step; only this design document was updated.

**Closure update (2026-12-26):** Phase 10 implementation is recorded in `docs/phase-10-implementation-report.md` and reviewed in `docs/phase-10-final-review.md`. The final review recommendation was updated to `READY_TO_ACCEPT` after owner decision D-25 resolved the dataset-classification question. The project owner accepted Phase 10 deliverables and final review under D-26 on 2026-12-26; Phase 10 is Completed. LOW-01–LOW-04 remain non-blocking follow-ups, `validation_status` remains `"not_validated"`, and Phase 11 has not started. No source code, test, configuration, dataset or output file was changed in the closure step; closure documentation only was updated.
