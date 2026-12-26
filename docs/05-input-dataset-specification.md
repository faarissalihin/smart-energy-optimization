# Smart Energy Optimization System for Office Building
## Input Dataset Specification — V1.0

**Document:** `docs/05-input-dataset-specification.md`  
**Version:** 1.0  
**Status:** Draft — Subject to validation  
**Applies to:** V1 Solar PV + BESS + Grid Optimization  
**Decision log:** `docs/decision-log.md`

---

## 1. Purpose

This document defines the input data format, configuration structure, validation requirements and expected output format for the Smart Energy Optimization System.

The specification separates:

1. Time-series operational data.
2. Equipment and optimization configuration.
3. Optimization results.

This separation allows the same dataset to be tested with different PV capacities, battery capacities, tariffs and operating constraints.

## 2. Dataset Structure

V1 uses two main input files plus a tracked configuration template:

| File | Purpose |
|---|---|
| `data/input/office_building_24h.csv` | Hourly building load, PV availability and electricity tariff (user-provided dataset) |
| `config/system_config.example.yaml` | Tracked illustrative configuration template |
| `config/system_config.yaml` | Local/effective equipment specifications and optimization settings; not committed to Git |

Official repository directories are `config/`, `data/input/`, `data/synthetic/` and `data/output/` (INV-01). User-provided datasets belong in `data/input/`; synthetic datasets belong in `data/synthetic/`; generated results belong in `data/output/`.

Suggested project structure:

```text
smart-energy-optimization/
├── config/
│   ├── system_config.example.yaml
│   └── system_config.yaml          # local, not committed
├── data/
│   ├── input/
│   │   └── office_building_24h.csv
│   ├── synthetic/
│   └── output/
├── docs/
│   ├── decision-log.md
│   ├── 04-optimization-model.md
│   └── 05-input-dataset-specification.md
├── src/
└── tests/
```

## 3. Time-Series CSV Specification

### 3.1 Required columns

The V1 input CSV must contain these columns:

| Column | Data type | Unit | Required | Description |
|---|---|---|---|---|
| `timestamp` | ISO 8601 datetime | — | Yes | Start time of the hourly interval |
| `building_load_kw` | Numeric | kW | Yes | Building electrical demand |
| `pv_available_kw` | Numeric | kW | Yes | Available PV output at the AC modeling boundary |
| `grid_tariff_rm_per_kwh` | Numeric | RM/kWh | Yes | Grid energy tariff for the interval |

### 3.2 Timestamp convention

Each timestamp represents the start of the interval.

For example:

```text
2026-01-01T00:00:00+08:00
```

represents the interval from 00:00 to 01:00 in Malaysia time.

The dataset must use one consistent timezone.

For Malaysia-based datasets, use the `+08:00` UTC offset or another explicitly documented equivalent.

The implementation must not silently mix timestamps with different timezone conventions.

### 3.3 Interval convention

V1 uses hourly intervals.

For a full 24-hour daily simulation, the dataset must contain 24 consecutive records with one-hour spacing covering one complete local calendar day in `project.timezone`:

- The first record must start at 00:00 local time.
- The last record must start at 23:00 local time.
- All 24 records must fall on the same local calendar date.
- Each record must have exactly 60-minute spacing.
- Timestamps must use the timezone corresponding to `project.timezone`; local date/time boundaries are evaluated in `project.timezone`, not UTC.
- Datasets spanning two local calendar dates are not accepted for the V1 daily simulation.

A missing hour, duplicated timestamp, irregular interval, non-midnight start, non-23:00 end or cross-date daily dataset must be detected by the validator.

The implementation must not silently fill missing records with zero.

## 4. Example CSV

The following is illustrative synthetic data.

It is not actual building consumption or solar generation data.

```csv
timestamp,building_load_kw,pv_available_kw,grid_tariff_rm_per_kwh
2026-01-01T00:00:00+08:00,420,0,0.50
2026-01-01T01:00:00+08:00,400,0,0.50
2026-01-01T02:00:00+08:00,390,0,0.50
2026-01-01T03:00:00+08:00,380,0,0.50
2026-01-01T04:00:00+08:00,390,0,0.50
2026-01-01T05:00:00+08:00,410,0,0.50
2026-01-01T06:00:00+08:00,450,5,0.50
2026-01-01T07:00:00+08:00,520,20,0.50
2026-01-01T08:00:00+08:00,620,40,0.50
2026-01-01T09:00:00+08:00,700,65,0.50
2026-01-01T10:00:00+08:00,760,80,0.50
2026-01-01T11:00:00+08:00,800,90,0.50
2026-01-01T12:00:00+08:00,820,95,0.50
2026-01-01T13:00:00+08:00,810,90,0.50
2026-01-01T14:00:00+08:00,790,75,0.50
2026-01-01T15:00:00+08:00,760,55,0.50
2026-01-01T16:00:00+08:00,720,30,0.50
2026-01-01T17:00:00+08:00,680,10,0.50
2026-01-01T18:00:00+08:00,620,0,0.50
2026-01-01T19:00:00+08:00,580,0,0.50
2026-01-01T20:00:00+08:00,540,0,0.50
2026-01-01T21:00:00+08:00,500,0,0.50
2026-01-01T22:00:00+08:00,470,0,0.50
2026-01-01T23:00:00+08:00,440,0,0.50
```

The example tariff is a placeholder only. It must not be interpreted as an actual applicable electricity tariff.

## 5. Equipment Configuration

### 5.1 YAML configuration example

The following is illustrative content for `config/system_config.example.yaml`. It contains development/synthetic values only; copy it to `config/system_config.yaml` for local use and replace values with approved configuration. Local configuration must not be committed.

```yaml
project:
  name: "Smart Energy Optimization System for Office Building"
  version: "1.0"
  timezone: "Asia/Kuala_Lumpur"

simulation:
  horizon_hours: 24
  interval_minutes: 60
  terminal_soc_policy: "cyclic"        # cyclic | minimum | target
  terminal_soc_minimum_kwh: null       # required only for policy: minimum
  terminal_soc_target_kwh: null        # required only for policy: target

solar:
  installed_capacity_kwp: 100
  input_power_boundary: "ac"
  max_ac_output_kw: null

battery:
  enabled: true
  nominal_capacity_kwh: 150
  minimum_soc_kwh: 15
  maximum_soc_kwh: 135
  initial_soc_kwh: 75
  maximum_charge_power_kw: 50
  maximum_discharge_power_kw: 50
  charging_efficiency: 0.95
  discharging_efficiency: 0.95
  degradation_cost_rm_per_kwh: 0.0   # initial technical tests only

grid:
  import_enabled: true
  maximum_import_power_kw: 1000
  export_enabled: false

optimization:
  solver: "highs"                            # only supported V1 solver
  objective: "minimize_operating_cost"
  secondary_objective: "minimize_pv_curtailment"
  stage2_objective_tolerance_rm: null                  # epsilon, unit RM
  validation_residual_tolerance_kw: null               # interval power residual, unit kW
  validation_residual_tolerance_kwh: null              # stored-energy state residual, unit kWh
  validation_residual_tolerance_kwh_aggregate: null    # horizon-summed energy/objective residual, unit kWh
  validation_residual_tolerance_rm: null               # cost/objective reconciliation residual, unit RM
  solver_feasibility_tolerance: null                   # null = do not set HiGHS tolerance options; use HiGHS defaults

output:
  save_interval_results: true
  save_daily_summary: true
  export_csv: true
```

### 5.2 Configuration interpretation

**Solar**

- `installed_capacity_kwp` represents installed PV nameplate capacity.
- `input_power_boundary` describes the boundary used by `pv_available_kw`.
- `max_ac_output_kw` is an optional equipment limit.
- The hourly available PV profile must remain consistent with the selected boundary.
- The common AC bus is a temporary mathematical modeling assumption (INV-07); `max_ac_output_kw` must remain `null`/disabled unless verified PV topology and equipment specifications are provided.

**Battery**

- `nominal_capacity_kwh` represents nominal battery capacity \(E^{max}\) and is the denominator for SOC% reporting; it is not the upper operating SOC limit. When `battery.enabled: true`, `nominal_capacity_kwh` must be greater than zero. If no battery is used, set `battery.enabled: false`.
- `minimum_soc_kwh` and `maximum_soc_kwh` define permitted stored energy (\(E^{min}\) and \(E^{upper}\)) and may define an operating range narrower than the nominal capacity (INV-09).
- `initial_soc_kwh` defines the starting stored energy.
- Charging and discharging power limits are expressed in kW.
- Efficiency values must be between 0 and 1, excluding zero.
- `degradation_cost_rm_per_kwh` is an estimated cost per kWh of AC-side battery throughput under the current formula. A value of `0.0` is for initial technical tests only and is not evidence that battery cycling has no cost (INV-08).
- When `battery.enabled: false`, battery flows are zero, SOC and SOC% are reported as `null`, and battery terminal SOC constraints are not applied (INV-05; see model §8.12). Reports and dashboard must not interpret disabled battery as SOC zero or `null` as 0% SOC.
- Solar surplus charging policy (approved 2026-12-24, MR-02): PV serves building load first; battery charging is permitted only from PV surplus after serving building load (`P_charge = P_PV_charge` with `0 <= P_PV_charge <= max(0, PV_avail - L)` and `P_PV,load = min(L, PV_avail)`). Grid charging is not permitted in V1 under this policy. Actual charging may be below the maximum feasible value depending on objective, SOC/terminal SOC and degradation cost; surplus not charged is curtailed. This is a mathematical policy on the common AC modeling boundary, not a verified physical topology (see model §8.3; D-07 / INV-06).

**Grid**

- Grid import is enabled in V1.
- Grid export must remain disabled.
- `maximum_import_power_kw` is a configured operational limit, not necessarily the building's contracted demand limit unless verified.

**Optimization**

- `highs` is the only supported V1 solver; `glpk` and unknown solver names are rejected by configuration validation.
- The primary objective minimizes operating cost.
- The secondary objective minimizes PV curtailment while preserving the primary optimum within a numerical tolerance.
- Tolerances are separate and must not be interchanged (INV-04; Phase 11 record):
  - `stage2_objective_tolerance_rm`: \(\epsilon\), absolute tolerance for the primary objective `Z ≤ Z* + ε`, unit **RM**. If unset, Stage 2 must not be run. This is an optimization constraint parameter, not a verification residual tolerance.
  - `validation_residual_tolerance_kw`: \(\tau_{kW}\), absolute tolerance for all power residuals/violations (MR-01 electrical balance, PV allocation/Solar Surplus, grid import limit, battery power limits, optional PV inverter limit), unit **kW**. If null/omitted, dependent required checks are `NOT_RUN` and residual validation must not report `PASSED`.
  - `validation_residual_tolerance_kwh`: \(\tau_{kWh,state}\), explicit separate tolerance for stored-energy state checks (`SOC-03` SOC bounds and `BAT-05` terminal SOC), unit **kWh**. It is not automatically replaced by the derived interval tolerance; if null/omitted, those required checks are `NOT_RUN`.
  - `validation_residual_tolerance_kwh_aggregate`: \(\tau_{kWh,aggregate}\), explicit tolerance for horizon-summed energy/objective checks (`EA-01`–`EA-04` and Stage 2 curtailment objective `OBJ-05`), unit **kWh**. Defined from the actual residual calculation and horizon; do not automatically multiply a single-interval tolerance by 24. If null/omitted, dependent required checks are `NOT_RUN`.
  - Per-interval SOC transition (`SOC-02`) uses the approved derived tolerance \(\tau_{kWh,interval} = \tau_{kW} \times \Delta t\).
  - `validation_residual_tolerance_rm`: explicit fail-closed cost/objective reconciliation tolerance for RM checks (`OBJ-01`–`OBJ-04`), unit **RM**. If null/omitted/unavailable, relevant required checks are `NOT_RUN`; it must not reuse Stage 2 ε or kW/kWh tolerances.
  - `solver_feasibility_tolerance`: solver-specific feasibility tolerance; its unit and semantics are defined by the solver and must be documented separately; it must not be interchanged with ε (RM) or any verification tolerance (kW/kWh/RM). If `null`/omitted, no explicit HiGHS tolerance option is set and HiGHS defaults apply. If numeric, the exact verified HiGHS option mapping and bounds are documented in `docs/solver-configuration.md`; one generic key is not assumed to control all solver tolerances.
- No numeric tolerance value is fixed by this specification; each must be explicitly calibrated and approved later (Phase 11 OD-3 pending). No hidden default may substitute for an unset tolerance (except the explicitly documented owner-approved `null` semantics for `solver_feasibility_tolerance`, which leaves HiGHS defaults unmodified). A missing/null required verification tolerance must never silently produce `PASSED`: the relevant check is `NOT_RUN` and overall verification is `NOT_RUN`.

**Output**

- `save_interval_results` controls storage of the 24-hour interval results; `save_daily_summary` controls storage of the daily summary; `export_csv` controls CSV format only.
- CSV is written only when `save_interval_results` and `export_csv` are both true; JSON summary is written only when `save_daily_summary` is true. Disabled output types must produce no file; if both output types are disabled, no files are produced.
- Output filenames use the approved D-03 pattern `optimization_results_YYYYMMDD_HHMMSS_<run_id>.csv` and `optimization_summary_YYYYMMDD_HHMMSS_<run_id>.json`; the filename timestamp uses `project.timezone`, and both files share the same `run_id`.
- Dataset metadata must be supplied explicitly as `dataset_id` and `dataset_type`; use the documented dataset classifications (`synthetic`, `historical`, `forecast`, `scenario`; owner decision D-25). Do not infer classification from CSV contents or filenames. The generic label `real` is not an approved classification or alias and must be rejected.
- Numeric values are calculated at full internal precision and rounded only at CSV/JSON serialization to a maximum of 6 decimal places using the documented deterministic policy. Phase 10 `validation_status` remains `not_validated`; Phase 11 verification results are produced as a separate verification report/status and do not alter Phase 10 CSV/JSON exports. See `docs/phase-10-results-design.md`, `docs/phase-10-implementation-report.md` and `docs/phase-11-verification-design.md` for exact schemas and policies.

**Terminal SOC policy**

Supported policy names:

- `cyclic`
- `minimum`
- `target`

Provisional schema (INV-03; recorded in `docs/decision-log.md`):

- `cyclic`: uses `initial_soc_kwh`; `terminal_soc_minimum_kwh` and `terminal_soc_target_kwh` must be `null`/not supplied.
- `minimum`: requires `simulation.terminal_soc_minimum_kwh`; value must be finite and satisfy \(E^{min}\leq value\leq E^{upper}\).
- `target`: requires `simulation.terminal_soc_target_kwh`; value must be finite and satisfy \(E^{min}\leq value\leq E^{upper}\).
- The implementation must reject missing, unknown or contradictory terminal SOC configuration. No engineering value is pre-set.
- When `battery.enabled: false`, battery terminal SOC constraints are not applied (INV-05). For a disabled battery, only `terminal_soc_policy: cyclic` is allowed; `minimum` and `target` policies are contradictory and must be rejected. `terminal_soc_minimum_kwh` and `terminal_soc_target_kwh` must remain `null` or omitted when the battery is disabled. Numeric battery parameters are not required when disabled.

## 6. Input Validation Rules

The data validator must check the following.

### 6.1 CSV structure

- All required columns exist.
- Column names match the specification.
- No duplicate timestamps exist.
- Timestamps are parseable.
- Timestamps use a consistent timezone.
- Records are ordered chronologically.
- Records have the expected interval spacing.
- The selected simulation horizon is covered: 24 hourly records covering one full local calendar day in `project.timezone`, starting at 00:00 local time and ending at 23:00 local time on the same local date.
- Cross-date datasets for the V1 daily simulation are rejected; local date/time checks use `project.timezone`, not UTC.
- No required field contains null or missing values.

### 6.2 Building load

\[
L_t\geq0
\]

- Building load must be numeric.
- Negative load is invalid for the V1 demand input.
- Missing load is invalid.
- The validator must not silently replace missing load with zero.

### 6.3 PV availability

\[
PV^{avail}_t\geq0
\]

- PV availability must be numeric.
- Negative PV output is invalid.
- Missing PV output is invalid.
- If a verified AC output limit is configured, hourly PV availability must not exceed that limit beyond an agreed tolerance.
- Do not compare AC output directly against DC installed kWp without a documented conversion and modeling boundary.

### 6.4 Grid tariff

- Tariff must be numeric.
- Missing tariff is invalid.
- Negative tariff must be rejected in V1 (INV-10). No negative-tariff opt-in is supported in V1.
- The tariff unit must be RM/kWh.
- Tariff values must not be assumed to include demand charges or other billing components.

### 6.5 Battery configuration

Check that:

\[
0\leq E^{min}\leq E^{upper}\leq E^{max}
\]

\[
E^{min}\leq E^0\leq E^{upper}
\]

\[
P^{charge,max}\geq0
\]

\[
P^{discharge,max}\geq0
\]

\[
0<\eta_c\leq1
\]

\[
0<\eta_d\leq1
\]

Also check:

- Numeric values are finite.
- Required values are present when the battery is enabled.
- When `battery.enabled: true`, `nominal_capacity_kwh` must be greater than zero; zero-capacity enabled battery configurations must be rejected even if all SOC values are zero. Use `battery.enabled: false` when no battery is used.
- A disabled battery is handled consistently: zero battery flows, SOC/SOC% reported as `null`, and terminal SOC constraints not applied (INV-05). Required battery numeric values are only required when the battery is enabled.
- When `battery.enabled: false`, `terminal_soc_policy` must be `cyclic`; `minimum` and `target` policies are contradictory and must be rejected. Terminal SOC minimum/target values must remain `null` or omitted when the battery is disabled.
- Degradation cost is non-negative.
- Battery capacity and power ratings use the correct units.

### 6.6 Grid configuration

- Grid import must be enabled for normal V1 operation.
- Grid import limit must be numeric and non-negative.
- Grid export must be disabled.
- The validator must not assume that a configured import limit is an actual utility-approved limit.

### 6.7 Simulation configuration

- Horizon must be a positive integer.
- Interval must be positive.
- V1 daily simulation must use 60-minute intervals and 24 records.
- Timezone must be valid.
- Terminal SOC policy must be supported.
- Solver name must be recognized or produce a clear configuration error.

## 7. Data Quality and Provenance

Each dataset should be classified as one of the following:

| Dataset type | Description |
|---|---|
| Synthetic | Generated for software development and testing |
| Historical | Collected from actual building operations |
| Forecast | Estimated future load or PV profile |
| Scenario | Manually defined values for what-if analysis |

The application should record the dataset type and source.

For actual building data, document:

- Data owner.
- Collection method.
- Meter or source identifier, where appropriate.
- Measurement unit.
- Sampling interval.
- Timezone.
- Missing-data treatment.
- Data quality limitations.
- Date range.

Do not label synthetic data as measured building data.

Do not use synthetic results as proof of actual energy savings.

## 8. Output Dataset Specification

The optimization engine should generate an interval-level CSV file.

Exact output schemas, numeric serialization/rounding, output-flag truth table, dataset metadata validation and error handling are defined in `docs/phase-10-results-design.md` and `docs/phase-10-implementation-report.md`; `validation_status` remains `not_validated` in Phase 10 exports. Phase 11 verification produces a separate verification report/status and does not modify Phase 10 export schemas or `validation_status` without separate owner approval.

Generated filenames use `_YYYYMMDD_HHMMSS_<run_id>` before the extension (INV-02/D-03) to avoid collisions between simulations on the same day or same second. `<run_id>` is a unique non-empty identifier for one simulation run; the CSV and JSON files from the same simulation must use the same `run_id`. Suggested filename:

`optimization_results_YYYYMMDD_HHMMSS_<run_id>.csv`

### 8.1 Required output columns

| Column | Unit | Description |
|---|---|---|
| `timestamp` | — | Start time of interval |
| `building_load_kw` | kW | Building electrical demand |
| `pv_available_kw` | kW | Available PV power |
| `pv_to_load_kw` | kW | PV allocated directly to building |
| `pv_to_battery_kw` | kW | PV allocated to battery |
| `pv_curtailed_kw` | kW | Curtailed PV power |
| `grid_import_kw` | kW | Grid electricity imported |
| `battery_charge_kw` | kW | Battery charging power |
| `battery_discharge_kw` | kW | Battery discharging power |
| `battery_soc_kwh` | kWh | Stored battery energy at end of interval |
| `battery_soc_percent` | % | Battery SOC percentage |
| `grid_cost_rm` | RM | Grid electricity cost for interval |
| `battery_degradation_cost_rm` | RM | Estimated degradation cost for interval |

When `battery.enabled: false`, `battery_soc_kwh` and `battery_soc_percent` are reported as `null`; battery power columns are zero (INV-05). Reports and dashboard must not treat these `null` values as SOC 0 or 0% SOC.

### 8.2 Daily summary

Suggested filename:

`optimization_summary_YYYYMMDD_HHMMSS_<run_id>.json`

The CSV and JSON from the same simulation run must share the same `run_id`, and `run_id` must be recorded in the summary.

When `battery.enabled: false`, initial/final SOC fields are reported as `null`, no terminal SOC constraint is applied, and reports/dashboard must not interpret disabled battery as SOC zero (INV-05).

The summary should include:

- Run identifier (`run_id`).
- Dataset identifier.
- Dataset classification.
- Simulation start and end.
- Number of intervals.
- Total building energy demand (kWh).
- Total available PV energy (kWh).
- Total PV energy supplied directly to building (kWh).
- Total PV energy supplied to battery (kWh).
- Total curtailed PV energy (kWh).
- Total grid import energy (kWh).
- Total battery discharge energy (kWh).
- Total grid electricity cost (RM).
- Total estimated battery degradation cost (RM).
- Total modeled operating cost (RM).
- Initial SOC (kWh).
- Final SOC (kWh).
- Terminal SOC policy.
- Solver name.
- Solver status.
- Solver termination condition.
- Optimization runtime.
- Validation status.

## 9. Derived Performance Indicators

The application may calculate the following indicators.

### 9.1 PV self-consumption

\[
PV\ Self\text{-}Consumption =
\frac{
E^{PV,load}+E^{PV,charge}
}{
E^{PV,available}
}
\times100\%
\]

This indicator measures the share of available PV energy that is used by the building or stored in the battery.

If available PV energy is zero, the indicator must be reported as not applicable rather than dividing by zero.

### 9.2 Grid energy dependency

\[
Grid\ Dependency =
\frac{
E^{grid}
}{
E^{load}
}
\times100\%
\]

This indicator compares grid-imported energy with total building demand.

It is not necessarily a percentage bounded by 100% under every possible definition of the accounting boundary. Explain the metric clearly in the dashboard.

### 9.3 Grid electricity cost

\[
Cost_{grid}=
\sum_{t\in T}
P^{grid}_t C^{grid}_t\Delta t
\]

### 9.4 PV curtailment ratio

\[
PV\ Curtailment =
\frac{
E^{PV,curtailed}
}{
E^{PV,available}
}
\times100\%
\]

If available PV energy is zero, report not applicable.

### 9.5 Energy balance residual

The application should calculate the absolute electrical balance residual for each interval.

A result should be considered valid only if the residual is within the configured numerical tolerance.

## 10. Baseline Comparison Requirements

When comparing an optimized scenario with a baseline scenario, both scenarios must use:

- The same building load profile.
- The same PV availability profile, unless the scenario explicitly changes PV capacity.
- The same tariff profile.
- The same simulation horizon.
- The same accounting boundary.
- Clearly documented battery assumptions.

The baseline must be defined explicitly.

For example, a grid-only baseline may use:

- No battery.
- No PV, if comparing against the original grid-only building.
- Grid import supplies the entire building load.

A separate PV-only baseline may be useful to isolate the additional contribution of battery storage.

Do not compare results from different load profiles and attribute all cost differences to optimization.

## 11. Future Dataset Extensions

The following fields are not required in V1 but may be introduced in future versions:

| Future field | Purpose |
|---|---|
| `outdoor_temperature_c` | Weather and thermal analysis |
| `humidity_percent` | Building thermal analysis |
| `occupancy_count` | Occupancy-aware load analysis |
| `chp_electric_output_kw` | CHP modeling |
| `chp_thermal_output_kw` | CHP thermal modeling |
| `thermal_load_kw` | Thermal energy demand |
| `boiler_output_kw` | Boiler operation |
| `electricity_demand_charge` | Demand charge modeling |
| `solar_forecast_kw` | Forecasting |
| `building_load_forecast_kw` | Forecasting |
| `electricity_price_scenario` | Tariff scenario analysis |

Future extensions must not break the V1 input format without a documented version change or migration process.

## 12. Acceptance Criteria

The input-data implementation is acceptable when:

1. A valid 24-hour CSV can be loaded.
2. A valid YAML configuration can be loaded.
3. Missing required columns are detected.
4. Missing values are detected.
5. Duplicate timestamps are detected.
6. Irregular intervals are detected.
7. Invalid numerical values are detected.
8. Invalid battery configuration is detected.
9. Invalid terminal SOC configuration is detected.
10. PV boundary and capacity assumptions are checked consistently.
11. Invalid input produces a clear error message.
12. Valid input can be passed to the optimization engine without manual modification.
13. Synthetic and actual datasets are distinguishable.
14. Output files follow the specified naming and column conventions, including the `_YYYYMMDD_HHMMSS_<run_id>` suffix.
15. Negative tariffs are rejected in V1.
16. A disabled battery produces zero battery flows and `null` SOC/SOC% with no terminal SOC battery constraint, and is not reported as 0% SOC.
17. CSV and JSON files from one simulation share the same `run_id`, which is recorded in summary metadata; `run_id` is unique per simulation run.
18. Stage 2 does not run when ε is unset; residual validation is not reported as passed when τ is unset; `solver_feasibility_tolerance: null` leaves HiGHS tolerance options unset (HiGHS defaults apply per the documented owner-approved semantics), and numeric mapping is exact/documented; no undocumented tolerance default is substituted.

The AI agent must implement automated tests for both valid and invalid datasets before this phase is considered complete.

