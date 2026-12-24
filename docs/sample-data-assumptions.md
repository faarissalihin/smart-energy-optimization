# Sample Synthetic Data Assumptions

**Document:** `docs/sample-data-assumptions.md`  
**Phase:** 06 — Dataset Specification and Synthetic Data Preparation  
**Status:** Draft — Pending project owner review  
**Date:** 2026-12-24  
**Related documents:** `docs/05-input-dataset-specification.md`, `config/system_config.example.yaml`, `docs/decision-log.md`, `docs/04-optimization-model.md`

---

## 1. Purpose and Scope

This document records the synthetic datasets prepared for V1 development, testing and demonstration. It describes:

- Dataset provenance and synthetic labels.
- Common timestamp, column and unit conventions.
- The synthetic generation approach and assumptions.
- Intended purpose and model checks for each dataset.
- Configuration context and illustrative values.
- Limitations and prohibited interpretations.

**All files in `data/synthetic/` are synthetic test data.** They are not actual measurements from Wisma TNB or any other building. They must not be used to claim measured performance, real energy savings or verified equipment behavior.

No actual building data, equipment specification, tariff structure or site measurement is included.

---

## 2. Synthetic Dataset Inventory

All datasets use the V1 input schema from `docs/05-input-dataset-specification.md` §3:

```text
timestamp,building_load_kw,pv_available_kw,grid_tariff_rm_per_kwh
```

| Dataset file | Classification | Purpose / intended verification |
|---|---|---|
| `data/synthetic/daily_input.csv` | Synthetic | Baseline illustrative day matching the example profile in `docs/05` §4; supports basic load/PV/tariff loading, PV allocation, energy balance and reporting checks. PV remains below load throughout this profile. |
| `data/synthetic/scenario_low_load.csv` | Synthetic | Lower building demand (65% of baseline load) with baseline PV and tariff; supports low-demand scenario and battery/grid comparison. |
| `data/synthetic/scenario_high_load.csv` | Synthetic | Higher building demand (115% of baseline load) with baseline PV and tariff; supports high-demand scenario while remaining below the illustrative grid import limit. |
| `data/synthetic/scenario_low_solar.csv` | Synthetic | Lower PV availability (40% of baseline PV) with baseline load and tariff; supports low-solar scenario and increased grid import/deficit checks. |
| `data/synthetic/scenario_solar_surplus.csv` | Synthetic | Midday PV exceeds building load; supports Solar Surplus Charging, PV served to building first, battery charging from surplus, SOC upper limit and curtailment checks. |
| `data/synthetic/scenario_solar_deficit.csv` | Synthetic | PV remains very low while building load is normal; supports deficit/grid import behavior, zero PV surplus charging and no PV-to-battery allocation. |
| `data/synthetic/scenario_battery_soc_limits.csv` | Synthetic | High-load morning/evening with midday PV surplus; designed to exercise lower/upper SOC limits, charge/discharge behavior and cyclic terminal SOC feasibility/constraint checks. |
| `data/synthetic/scenario_battery_power_limits.csv` | Synthetic | Strong midday PV surplus and high evening load; designed to exercise maximum charging power, maximum discharging power, exclusivity and curtailment under limits. |
| `data/synthetic/scenario_tou_tariff.csv` | Synthetic | Time-varying placeholder energy tariff with midday PV surplus and high evening tariff; supports objective/cost and dispatch comparison under time-varying energy tariffs. |
| `data/synthetic/scenario_battery_disabled.csv` | Synthetic | PV surplus profile intended for testing with `battery.enabled: false`; verifies zero battery flows, `null` SOC/SOC%, no terminal SOC constraint, PV load-first and curtailment. |

---

## 3. Timestamp, Units and Schema Conventions

- **Date:** `2026-01-01` is a synthetic placeholder date.
- **Timezone:** all timestamps use consistent `+08:00` UTC offset (Malaysia time convention) and represent the **start of each hourly interval**.
- **Records:** each file has 24 consecutive hourly records from `2026-01-01T00:00:00+08:00` through `2026-01-01T23:00:00+08:00`.
- **Column names:** exactly `timestamp`, `building_load_kw`, `pv_available_kw`, `grid_tariff_rm_per_kwh`.
- **Units:** building load and PV availability in kW; tariff in RM/kWh; timestamps ISO 8601.
- **Missing values:** none; missing values are not silently replaced with zero in implementation.
- **Duplicates/ordering:** no duplicate timestamps; records are chronologically ordered with one-hour spacing.
- **Negative values:** none; load, PV availability and tariff values are non-negative.
- **Tariff:** energy-only placeholder tariff in RM/kWh; no demand charges, fixed charges or taxes are included. The time-of-use profile is synthetic and not an actual utility tariff.

---

## 4. Synthetic Generation Approach and Assumptions

All datasets were generated deterministically for software development. They are illustrative, rounded and simplified, and do not represent measured building behavior.

### 4.1 Baseline profile

`daily_input.csv` uses the illustrative synthetic baseline values from `docs/05-input-dataset-specification.md` §4:

- Building load ranges from 380 to 820 kW with a daytime office pattern.
- PV availability ranges from 0 to 95 kW with zero output at night and a midday peak.
- Tariff is a flat placeholder of 0.50 RM/kWh.

### 4.2 Scaled variants

All non-negative scaled values use the explicit half-up rounding rule `floor(x + 0.5)`, implemented in `round_half_up_nonnegative` in `scripts/generate_synthetic_data.py`:

- `scenario_low_load.csv`: `building_load_kw = floor(0.65 × baseline_load_kw + 0.5)`; PV and tariff are unchanged.
- `scenario_high_load.csv`: `building_load_kw = floor(1.15 × baseline_load_kw + 0.5)`; PV and tariff are unchanged.
- `scenario_low_solar.csv`: `pv_available_kw = floor(0.40 × baseline_pv_available_kw + 0.5)`; load and tariff are unchanged. The corrected baseline PV values matching `docs/05` §4 are used.

Examples of the half-up rule: `410 × 0.65 = 266.5 → 267`; `390 × 1.15 = 448.5 → 449`.

### 4.3 Hand-designed test profiles

The remaining profiles use explicit, complete hourly arrays defined as named constants in `scripts/generate_synthetic_data.py`:

- **Solar surplus profile:** `SOLAR_SURPLUS_LOAD_KW` and `SOLAR_SURPLUS_PV_KW`. Midday PV up to 100 kW while midday building load is reduced (40–50 kW), creating PV surplus greater than the illustrative battery charging limit in some intervals; night/evening load remains present to allow discharge/cyclic checks.
- **Solar deficit profile:** `SOLAR_DEFICIT_LOAD_KW` and `SOLAR_DEFICIT_PV_KW`. PV output limited to 0–15 kW while normal baseline load is present; PV remains below load in every interval.
- **SOC limits profile:** `SOC_LIMITS_LOAD_KW` and `SOC_LIMITS_PV_KW`. High morning load with zero PV, strong midday PV surplus, and high evening load; intended to encourage discharge toward `E_min`, charging toward `E_upper`, and return toward initial SOC under a cyclic policy where feasible.
- **Battery power limits profile:** `POWER_LIMITS_LOAD_KW` and `POWER_LIMITS_PV_KW`. Strong midday surplus and high evening load designed to make maximum charging and discharging power limits relevant.
- **Time-of-use tariff profile:** uses `SOLAR_SURPLUS_LOAD_KW`, `SOLAR_SURPLUS_PV_KW` and the explicit `TOU_TARIFF_RM_PER_KWH` array ranging from 0.20 to 0.85 RM/kWh (low overnight/midday, higher evening). This tariff is a placeholder only and is not a verified utility tariff.
- **Battery disabled profile:** uses `SOLAR_SURPLUS_LOAD_KW`, `SOLAR_SURPLUS_PV_KW` and the flat placeholder tariff; intended to be run with `battery.enabled: false`.

The baseline arrays `BASELINE_LOAD_KW` and `BASELINE_PV_KW` in the script exactly match the example in `docs/05-input-dataset-specification.md` §4; `FLAT_TARIFF_RM_PER_KWH = 0.50` is the placeholder flat tariff.

### 4.4 Illustrative configuration context

`config/system_config.example.yaml` contains synthetic/development values only:

- 100 kWp solar reference, 150 kWh nominal battery, 15 kWh minimum SOC, 135 kWh maximum SOC, 75 kWh initial SOC.
- 50 kW maximum charge and discharge power, 0.95 charge/discharge efficiencies.
- 1,000 kW illustrative grid import limit; grid export disabled.
- `degradation_cost_rm_per_kwh: 0.0` for initial technical tests only.
- Terminal SOC policy `cyclic` with null optional keys.
- Stage 2 objective tolerance, validation residual tolerance and solver feasibility tolerance are `null` with no hidden defaults; they must be explicitly configured before the corresponding operation is run.

These values are not specifications for an actual building or equipment. A local `config/system_config.yaml` should be created from the example for local runs and must not be committed.

### 4.5 Intended configuration context for specific profiles

The CSV files contain only time-series data. Some test purposes require explicit configuration overrides, which must be documented when used and must not be treated as approved engineering values:

| Profile | Intended configuration context |
|---|---|
| `scenario_battery_disabled.csv` | Set `battery.enabled: false`; expect zero battery flows, `null` SOC/SOC%, no terminal SOC constraint, no SOC-0 interpretation. |
| `scenario_solar_deficit.csv` | Default battery enabled with cyclic policy may keep the battery idle if no recharge is possible; use an approved terminal SOC policy/configuration (for example minimum/target or scenario-specific initial SOC) if battery discharge testing is intended. |
| `scenario_battery_soc_limits.csv` | Designed with the illustrative battery bounds/initial SOC; actual solver dispatch depends on objective, tolerance and terminal SOC policy. If cyclic terminal SOC cannot restore the required energy, the model must report infeasibility rather than relax constraints. |
| `scenario_tou_tariff.csv` | Uses synthetic time-varying tariff; Stage 2 must not run unless `stage2_objective_tolerance_rm` is explicitly configured. |
| All profiles | Stage 2 requires configured `stage2_objective_tolerance_rm`; validation pass requires configured `validation_residual_tolerance_kw`. No hidden defaults. |

### 4.6 Deterministic regeneration

All 10 CSV files are generated by the standard-library script `scripts/generate_synthetic_data.py`:

```bash
python3 scripts/generate_synthetic_data.py
```

To choose an output directory explicitly:

```bash
python3 scripts/generate_synthetic_data.py --output-dir data/synthetic
```

The script:

- Uses only the Python standard library; no network, external APIs, external files or random seed are required.
- Contains the fixed baseline arrays, fixed scaling factors and complete hand-designed arrays as module constants.
- Writes fixed timestamps `2026-01-01T00:00:00+08:00` through `2026-01-01T23:00:00+08:00` at one-hour spacing.
- Writes exactly the 10 filenames inventoried in §2 to the output directory (default `data/synthetic/`).
- Produces byte-identical CSV output on repeated runs.

---

## 5. Expected Model Behavior and Verification Use

These files support the test scenarios required by `docs/04-optimization-model.md` §12.6 and Roadmap Phase 11/16:

- Basic input loading and schema/timestamp validation.
- Energy balance, PV allocation balance and Solar Surplus Charging checks:
  - PV serves building load first.
  - Battery charging only from PV surplus; no grid charging in V1.
  - Grid import and battery discharge are zero when PV covers full load (under the common AC modeling boundary).
  - Excess PV is curtailed; actual charging may be below the maximum feasible value depending on objective, SOC, terminal SOC, degradation cost and Stage 2 tolerance.
- Battery SOC progression, SOC limits, charge/discharge power limits and binary exclusivity.
- Disabled battery behavior and reporting (`null` SOC/SOC%, no SOC-0 interpretation).
- Time-varying energy tariff and cost calculation.
- Infeasibility scenarios (for example unreachable terminal SOC or insufficient grid import limit) when run with appropriate configuration overrides.

No solver outputs or optimization results are included in Phase 06; those belong to later phases.

### 5.1 Per-profile testability and validation limits

| Profile | Testable at data/schema level | Reachable/analytical design limits | Solver-dependent or infeasibility notes |
|---|---|---|---|
| `daily_input.csv` | Schema/timestamp, PV-first allocation, energy balance, grid import deficit | PV < load every interval; baseline matches `docs/05` §4 | Cyclic SOC/flat tariff allows idle battery; no charging/curtailment |
| `scenario_low_load.csv` | Low-demand scaling and energy balance | 65% baseline load (half-up); PV < load | No PV surplus; battery idle under cyclic/flat tariff |
| `scenario_high_load.csv` | High-demand scaling and grid import | 115% baseline load; max grid deficit 856 kW < 1,000 kW illustrative limit | Lowering grid limit could cause infeasibility; no default-grid-limit violation |
| `scenario_low_solar.csv` | Low-solar scaling and grid import | 40% corrected baseline PV (half-up); PV < load | No PV surplus; cyclic battery idle; regenerate from corrected baseline |
| `scenario_solar_surplus.csv` | Solar Surplus policy; PV load-first; charging from surplus; curtailment accounting | 7 surplus intervals; max surplus 60 kW > 50 kW charge limit; cyclic SOC feasible | Actual charging/curtailment and whether 50 kW limit binds depend on solver/objective/SOC room; no solver run in Phase 06 |
| `scenario_solar_deficit.csv` | PV always below load; zero PV-to-battery allocation; zero PV curtailment; grid deficit | PV 0–15 kW; max deficit 808 kW < 1,000 kW limit | With cyclic SOC, battery must idle (no surplus to restore discharge); discharge testing needs non-cyclic override |
| `scenario_battery_soc_limits.csv` | SOC dynamics/bounds under high morning load, midday surplus and evening load | Both 15 kWh minimum and 135 kWh maximum and cyclic 75 kWh are analytically reachable under illustrative config | Actual binding/visit depends on solver/objective; target/cyclic infeasibility possible under other configs |
| `scenario_battery_power_limits.csv` | Charge/discharge power limits, exclusivity, curtailment | Surplus up to 75 kW and deficits up to 140 kW make 50 kW charge/discharge limits analytically reachable | Actual binding depends on solver/SOC headroom; no solver run in Phase 06 |
| `scenario_tou_tariff.csv` | Time-varying energy tariff and cost calculation | Synthetic tariff 0.20–0.85 RM/kWh with midday surplus and high evening tariff | Stage 2 requires explicitly configured epsilon; dispatch depends on solver/objective |
| `scenario_battery_disabled.csv` | Disabled-battery behavior when override applied | PV surplus shape; zero battery flows, `null` SOC/SOC%, no terminal SOC constraint | Requires explicit `battery.enabled: false` override; default example config would otherwise exercise enabled battery |

These are intended test conditions, not claims that solver behavior or limit binding has already been verified.

---

## 6. Limitations and Prohibited Interpretations

- All data are **synthetic**. They are not measured building data and must not be presented as such.
- The synthetic building load and PV shapes are illustrative development assumptions; they do not represent Wisma TNB or any actual office building.
- The battery and equipment values in the example configuration are illustrative only, not verified equipment specifications.
- The time-of-use tariff is a placeholder and not an actual electricity tariff.
- The datasets do not establish real-world savings, payback periods or engineering feasibility.
- Scenario filenames/purposes describe intended tests; they do not guarantee a particular solver outcome. Actual dispatch depends on configuration, objective and solver results.
- These datasets are not a substitute for verified metered data or engineering validation of AC/DC topology and measurement boundaries.

---

## 7. Acceptance and Provenance Notes

- **Dataset type for all files:** Synthetic.
- **Generation date:** 2026-12-24.
- **Source:** Generated deterministically by `scripts/generate_synthetic_data.py` from the documented illustrative baseline, scaling factors and hand-designed arrays in this repository; no external/real building dataset was used.
- **Schema verification:** each file has 24 consecutive hourly records, required columns, consistent timezone, no missing/duplicate timestamps and non-negative finite values.
- **Synthetic labeling:** this document and filenames/paths under `data/synthetic/` identify the data as synthetic; the CSV schema itself contains no provenance column in V1.
