# Phase 11 — OD-3 Calibration Protocol and Evidence Requirements

**Document:** `docs/phase-11-od3-calibration-protocol.md`\
**Phase:** 11 — Energy Balance and Model Verification (Step 7 design and evidence-planning activity; Step 9 remediation applied)\
**Date:** 2026-12-26\
**Mode:** Design and evidence planning only; calibration is **not executed** in this step\
**Owner approval:** OD-3 calibration protocol **OWNER_APPROVED** under decision **D-27** (2026-12-26) for future calibration methodology and evidence requirements only — no numeric tolerance values approved, no calibration executed, no physical/engineering validity established, Phase 11 not accepted, Phase 12 not started. See `docs/decision-log.md`.\
**Related:** `docs/phase-11-verification-design.md`, `docs/model-verification-report.md`, `docs/phase-11-implementation-report.md`, `docs/phase-11-step-6g-final-independent-review.md`, `docs/05-input-dataset-specification.md`, `docs/solver-configuration.md`, `docs/decision-log.md`

---

## 1. Purpose and Scope

This protocol defines how the four OD-3 verification tolerances will be derived, tested, justified, reviewed and approved in a future authorized calibration activity:

- `optimization.validation_residual_tolerance_kw`
- `optimization.validation_residual_tolerance_kwh`
- `optimization.validation_residual_tolerance_kwh_aggregate`
- `optimization.validation_residual_tolerance_rm`

The protocol is limited to defining calibration targets, required evidence, real-building data requirements, methodology, approval governance and the Phase 11 acceptance gate. It does **not**:

- assign numeric production tolerance values;
- modify the four `null` tolerance values in `config/system_config.example.yaml`;
- change verification equations or implementation;
- modify Phase 10 exports or `validation_status`;
- generate synthetic data and present it as production calibration evidence;
- claim calibration is complete;
- declare Phase 11 accepted; or
- start Phase 12.

Current state for this protocol:

- All Phase 11 implementation findings F-01 through F-07 and NEW-01 through NEW-05 are resolved within documented scope; 141 automated tests pass (44 Phase 11 tests).
- The Step 6G independent review recommended `NOT_READY_FOR_PHASE_11_OWNER_ACCEPTANCE` because the documented OD-3 gate remains unmet.
- All four OD-3 keys remain present and explicitly `null` in `config/system_config.example.yaml`.
- No real-building operating dataset is currently available (`data/input/` is empty); all repository CSV files under `data/synthetic/` are synthetic software-test/demonstration data only.
- Phase 11 remains unaccepted and Phase 12 has not started.
- The OD-3 calibration protocol is OWNER_APPROVED under D-27 (2026-12-26) for future calibration methodology and evidence requirements only. This does not approve numeric tolerance values, execute calibration, establish physical-system/engineering validity, accept Phase 11 or authorize Phase 12; all four OD-3 keys remain `null` and OD-3 calibration remains NOT_CALIBRATED.

---

## 2. Mathematical Definitions of All Four Residual Tolerances

### 2.1 `optimization.validation_residual_tolerance_kw` — power residual tolerance

- **Unit:** kW (power).
- **Key:** `optimization.validation_residual_tolerance_kw` (`τ_kW`).
- **General acceptance rule:** absolute equality residual `|lhs - rhs|` or non-negative bound violation `max(0, expression)` is evaluated at full precision; acceptance requires maximum absolute residual/violation `<= τ_kW`.
- **Checks using τ_kW directly:**
  - `EB-01`: full MR-01 electrical energy balance:
    `r_t = Ppv_to_load_t + Ppv_to_battery_t + Pgrid_t + Pdischarge_t - L_t - Pcharge_t` [kW].
  - `EB-02`: simplified diagnostic only when `SC-01` passes:
    `r_t = Ppv_to_load_t + Pgrid_t + Pdischarge_t - L_t` [kW].
  - `PV-01`: `Ppv_to_load_t + Ppv_to_battery_t + Ppv_curtailed_t - Ppv_available_t` [kW].
  - `PV-02`: `Ppv_to_load_t - min(L_t, Ppv_available_t)` [kW].
  - `PV-03`: `max(0, Ppv_to_battery_t - max(0, Ppv_available_t - L_t))` [kW].
  - `SC-01`: `Pcharge_t - Ppv_to_battery_t` [kW].
  - `SC-02`: for intervals where `Ppv_available_t >= L_t`, `max(0, Pgrid_t, Pdischarge_t)` [kW].
  - `NG-01`: non-negativity violation across all six power flows (`Ppv_to_load`, `Ppv_to_battery`, `Ppv_curtailed`, `Pgrid`, `Pcharge`, `Pdischarge`) [kW].
  - `PV-04`: optional configured inverter limit `max(0, Ppv_to_load_t + Ppv_to_battery_t - max_ac_output_kw)` [kW].
  - `GR-01`: `max(0, -Pgrid_t)` [kW].
  - `GR-02`: `max(0, Pgrid_t - grid_maximum_import_power_kw)` [kW].
  - `BAT-01`: `max(0, Pcharge_t - Pcharge_max * y_t)` [kW] (enabled battery).
  - `BAT-02`: `max(0, Pdischarge_t - Pdischarge_max * (1 - y_t))` [kW].
  - `BAT-04`: `min(Pcharge_t, Pdischarge_t)` [kW] exclusivity.
  - `BAT-06`: disabled-battery fixed-zero flows `max(|Ppv_to_battery_t|, |Pcharge_t|, |Pdischarge_t|)` [kW].
  - `EA-05` (optional structural processed-field reconciliation): uses `τ_kW` for processed interval power fields (`building_load_kw`, `pv_available_kw`, `pv_to_load_kw`, `pv_to_battery_kw`, `pv_curtailed_kw`, `grid_import_kw`, `battery_charge_kw`, `battery_discharge_kw`) as independent unit-specific comparisons; emits `unit="status"` with no mixed-unit numeric residual.
  - `SOC-02` uses the derived interval energy tolerance `τ_kWh,interval = τ_kW × Δt`, not a separate stored-energy tolerance; if τ_kW is null, `SOC-02` is `NOT_RUN`.
- **Not using τ_kW:** `BAT-03` is exact binary membership (`y_t ∈ {0,1}`, tolerance `0.0`, no configurable dimensionless tolerance); status/structure checks (`GR-03`, `GR-04`, `OBJ-06`, `BAT-07`, `WF-*`) do not use τ_kW; `SOC-01` is exact configuration validation.
- **Relationship to solver feasibility tolerances:** solver feasibility settings govern whether HiGHS accepts a solution as feasible/optimal/integral. They are not the same as independent verification tolerance. See §6.

### 2.2 `optimization.validation_residual_tolerance_kwh` — stored-energy state tolerance

- **Unit:** kWh (stored energy).
- **Key:** `optimization.validation_residual_tolerance_kwh` (`τ_kWh,state`). It applies to stored-energy state residuals, not interval power-flow residuals.
- **Checks using `validation_residual_tolerance_kwh`:**
  - `SOC-03`: stored-energy bound violation
    `v_t = max(0, E_min - SOC_t, SOC_t - E_upper)` [kWh].
  - `BAT-05`: terminal SOC policy residual [kWh]:
    - cyclic: `abs(SOC_N - E0)`;
    - minimum: `max(0, E_terminal,min - SOC_N)`;
    - target: `abs(SOC_N - E_terminal,target)`.
  - `EA-05` (optional structural processed-field reconciliation, enabled battery only): uses `τ_kWh,state` for processed interval `battery_soc_kwh`, converted `battery_soc_percent` tolerance, and summary `soc.initial_kwh`/`soc.final_kwh` comparisons; disabled battery requires null SOC fields; emits `unit="status"`.
- **Approved OD-1 interval relationship:** per-interval SOC transition `SOC-02` uses the **derived** tolerance:
  `τ_kWh,interval = τ_kW × Δt`
  because the SOC transition residual is a per-interval energy-flow residual with `Δt` in hours (`kW × h = kWh`). This derived value is **not** a separate config key and applies **only** to `SOC-02`.
- **Exact interval transition residual used for `SOC-02`:**
  `r_t = SOC_t - SOC_{t-1} - η_c Pcharge_t Δt + Pdischarge_t Δt / η_d` [kWh], with `SOC_0 = E0`; acceptance `|r_t| <= τ_kWh,interval`.
- **Separation requirement:** `τ_kWh,state` must not be automatically replaced by `τ_kWh,interval`; stored-energy state checks are not per-interval flow residuals. If `validation_residual_tolerance_kwh` is null, `SOC-03` and `BAT-05` are `NOT_RUN`; `SOC-02` depends only on `τ_kW`.
- **Battery/operating-scale considerations:** nominal capacity, minimum/maximum operating SOC, initial/final SOC, charging/discharging efficiencies, battery power limits, charge/discharge exclusivity, disabled-battery behavior (SOC checks `NOT_APPLICABLE`; null SOC not 0%), cyclic/minimum/target terminal policies, and accumulated SOC roundoff across the 24-hour horizon.

### 2.3 `optimization.validation_residual_tolerance_kwh_aggregate` — aggregate energy/objective tolerance

- **Unit:** kWh.
- **Key:** `optimization.validation_residual_tolerance_kwh_aggregate` (`τ_kWh,aggregate`).
- **Checks using aggregate kWh tolerance:**
  - `EA-01`: daily processed load/PV energy totals:
    `r_load = abs(sum_t L_t Δt - summary.energy_kwh.building_load)` and
    `r_pv = abs(sum_t Ppv_available_t Δt - summary.energy_kwh.pv_available)` [kWh], when processed summary is supplied; the check's maximum residual is `max(r_load, r_pv)` and both components must satisfy `<= τ_kWh,aggregate`.
  - `EA-02`: total PV allocation energy:
    `E_PVload + E_PVcharge + E_PVcurt - E_PVavail` [kWh].
  - `EA-03`: total electrical energy accounting:
    `E_PVload + E_PVcharge + E_grid + E_discharge - E_load - E_charge` [kWh].
  - `EA-04`: daily battery energy transition:
    `SOC_N - E0 - (η_c E_charge - E_discharge / η_d)` [kWh], enabled battery only.
  - `OBJ-05`: Stage 2 curtailment solver-objective reconciliation:
    `abs(sum_t Ppv_curtailed_t Δt - stage2.objective_value)` [kWh], two-stage optimal only.
  - `EA-05` (optional summary energy structural reconciliation): uses `τ_kWh,aggregate` for summary `energy_kwh` fields including `pv_energy_utilized`; emits `unit="status"` with no mixed-unit numeric residual.
- **Relationship to interval residuals and horizon:** these are sums over the V1 horizon (`N = 24` intervals, `Δt = 1 h` in the current model) or equivalent aggregate state/objective residuals. Aggregate residuals depend on horizon length, per-interval error accumulation, sign/cancellation behavior and solver-objective scaling.
- **No automatic 24× rule:** `τ_kWh,aggregate` must be calibrated explicitly from aggregate residual evidence; it is **not** automatically `24 × τ_kWh,interval`. A single aggregate value must be justified for all covered checks (daily energy totals and Stage 2 curtailment objective), or evidence must recommend separate scope/owner approval if one value is not defensible.
- **Why separate from interval tolerance:** an aggregate residual can cancel or accumulate interval residuals, and `OBJ-05` compares against a solver-reported objective metadata value rather than a per-interval state/flow constraint; it therefore needs its own distribution/scale/uncertainty evidence.
- **Missing/null behavior:** if null, covered checks are `NOT_RUN`; `OBJ-05` never uses τ_RM or ε.

### 2.4 `optimization.validation_residual_tolerance_rm` — cost/objective reconciliation tolerance

- **Unit:** RM (currency/cost).
- **Key:** `optimization.validation_residual_tolerance_rm` (`τ_RM`).
- **Checks using RM tolerance:**
  - `OBJ-01` (grid import cost):
    interval `Cgrid_t = tariff_t × Pgrid_t × Δt` [RM]; `abs(Cgrid_calc_t - processed.grid_cost_rm)` and
    `abs(sum_t Cgrid_calc_t - summary.cost_rm.grid_import)` [RM].
  - `OBJ-02` (battery degradation cost, approved AC-side throughput basis):
    interval `Cdeg_t = degradation_cost_rm_per_kwh × (Pcharge_t + Pdischarge_t) × Δt` [RM];
    `abs(Cdeg_calc_t - processed.battery_degradation_cost_rm)` and
    `abs(sum_t Cdeg_calc_t - summary.cost_rm.battery_degradation)` [RM].
  - `OBJ-03` (primary-stage objective reconciliation):
    `abs(Z_primary_calc - stage1.objective_value)` [RM], plus optional processed summary total comparison `abs(Z_primary_calc - summary.cost_rm.total_operating)` [RM]; primary-stage outcomes (`STAGE1_ONLY_STAGE2_NOT_CONFIGURED`, `STAGE1_FALLBACK`) only; `NOT_APPLICABLE` for `OPTIMAL_TWO_STAGE`.
  - `OBJ-04` (Stage 2 primary-cost limit):
    `v = max(0, Z2_primary_calc - (Z1_stage1_opt + ε))` [RM], checked against `τ_RM`; `OPTIMAL_TWO_STAGE` only.
  - `EA-05` (optional processed total operating cost structural reconciliation):
    `abs(summary.cost_rm.total_operating - Z_primary_calc)` [RM]. Grid/degradation component summary totals remain reconciled by `OBJ-01`/`OBJ-02`; serialized exports are excluded.
- **Combined residual maximum rules:** For `OBJ-01` and `OBJ-02`, `maximum_absolute_residual = max(max_t |Ccalc_t - processed_t|, |sum_t Ccalc_t - summary_total|)`; both interval and summary residuals must satisfy `<= τ_RM`, and `failed_intervals` reports only genuine interval failures. For `OBJ-03`, the primary-stage residual is `abs(Z_primary_calc - stage1.objective_value)`; when processed results are supplied it is `max(abs(Z_primary_calc - stage1.objective_value), abs(Z_primary_calc - summary.cost_rm.total_operating))`; all comparisons use `τ_RM`. `OBJ-04` is a scalar limit violation and has no interval residual tuple.
- **Stage 2 epsilon separation:** `optimization.stage2_objective_tolerance_rm` (`ε`) [RM] is the allowed Stage 2 primary-cost relaxation limit in `OBJ-04` (`Z <= Z1* + ε`). It is **not** a verification residual tolerance and must never be substituted for `τ_RM`, `τ_kW` or either kWh tolerance. `OBJ-05` curtailment reconciliation uses `τ_kWh,aggregate`, never RM or ε. Phase 10 `math.isclose(..., 1e-9)` is an internal processing guard only and not an approved verification tolerance.
- **Evidence needed for cost precision:** real tariff structure and rate precision (RM/kWh), tariff time resolution, grid import energy reconciliation, actual battery degradation-cost basis and non-zero calibration if applicable (currently example value `0.0` is initial-test-only; D-09 calibration deferred), tariff/billing component inclusions/exclusions (V1 includes grid import energy cost + configured degradation cost only; no demand/fixed/tax/export credits), full-precision cost arithmetic, decimal/decimal-rounding distinction (Phase 10 serialization uses six-decimal `ROUND_HALF_UP`; verification arithmetic uses full precision and does not use rounded outputs), and floating-point accumulation over 24 intervals.
- **EA-05 optional structural reconciliation:** uses the relevant kW, state kWh, aggregate kWh and RM tolerances for its independent processed-field comparisons (interval flows/costs/SOC, summary energy totals, `cost_rm.total_operating`, summary SOC endpoints, `validation_status`) while emitting `unit="status"` and no mixed-unit numeric residual. Serialized CSV/JSON export reconciliation and non-model metadata remain excluded. The tolerances above therefore also supply EA-05's unit-specific thresholds when processed results are supplied.

---

## 3. Evidence Matrix

Columns: **Evidence item**, **Evidence level**, **Availability in current repository**, **Evidence to collect later for OD-3**, and **Applicable tolerances / notes**. Evidence levels: `SOFTWARE` = repository code/test/verification logic; `SOLVER` = solver/version/options/termination/objective metadata; `MEASUREMENT` = meter/measured operational data and accuracy/resolution; `ENGINEERING` = site/topology/equipment/tariff/engineering-assumption evidence. Multiple levels may apply. Current synthetic data and test fixtures are software-test evidence only; they are not production calibration evidence.

| # | Evidence item | Evidence level | Available from current repository | Must be collected later (if not yet available) | Applicability / notes |
|---|---|---|---|---|---|
| 1 | Solver name and version | `SOLVER`, `SOFTWARE` | Yes: verified versions recorded in `docs/solver-configuration.md` (Python 3.12.3, Pyomo 6.11.0, highspy 1.16.1, numpy 1.26.4, PyYAML 6.0.1), pinned in `requirements.txt`; `StageSolveResult` records solver name/version. | Per-run exact runtime versions/environment for every calibration run; confirm pinned versions unchanged. | All tolerances; include OS/backend details relevant to numerical behavior; `docs/requirements.md` is requirement history only, not the version record. |
| 2 | Solver feasibility and numerical tolerance settings | `SOLVER` | Partially: `solver_feasibility_tolerance: null` leaves HiGHS defaults (verified primal `1e-7`, MIP `1e-6` for highspy 1.16.1) per `docs/solver-configuration.md`; `solver_tolerance_config`/`applied_solver_options` fields exist and are reported. | Per-run configured/applied options, termination condition, objective bound, solution_loaded, solver message; document other HiGHS defaults not controlled by the scalar key (dual feasibility, residuals, IPM/KKT, MIP gaps). | All tolerances; solver metadata is diagnostic only and must not be copied into τ values. |
| 3 | Representative optimization dispatch results | `SOFTWARE`, `ENGINEERING` | Partially: synthetic profiles exist in `data/synthetic/`; actual Phase 11 real-HiGHS tests currently use `daily_input.csv` (Stage 1-only and Stage 1 fallback), `scenario_solar_surplus.csv` (two-stage optimal) and `scenario_battery_disabled.csv` (disabled battery). No Phase 11 real-HiGHS tests currently cover `scenario_solar_deficit.csv` or `scenario_tou_tariff.csv`; no real-building dispatch results exist. | Approved real-building scenarios/configs across operating scales, load/PV/tariff conditions, battery enabled/disabled/policies, workflows (including deficit/TOU conditions as applicable); accepted solutions only; preserve scenario metadata. | All tolerances; synthetic results remain software-test evidence only; do not claim deficit/TOU or real-building test evidence that has not been executed. |
| 4 | Full-precision residual distributions | `SOFTWARE`, `SOLVER` | Partially: test-only boundary/mutation assertions in Phase 11 tests; no production calibration residual dataset. With all production OD-3 keys `null`, `verify_optimization_result` returns `NOT_RUN`/no numeric residuals for tolerance-dependent checks; ordinary software tests must keep null production config and use test-only fixtures. | Per-check/per-scenario full-precision residuals/violations (not rounded values), interval arrays, max/argmax, failed intervals; separate by unit (kW/kWh/RM) and check ID; preserve raw data/configuration/package versions. | All tolerances; use an authorized non-production calibration diagnostic/residual-capture harness or clearly labeled calibration-only configuration before evidence collection; never require non-null production OD-3 values for ordinary software tests or claim production `PASSED` before owner approval (see §5 step 3/§9). |
| 5 | Residual statistics (minimum, maximum, mean, median, high-percentile) | `SOFTWARE`, `MEASUREMENT`, `ENGINEERING` | Not available for production calibration. | Compute min/max/mean/median and high percentile(s) (e.g., p95/p99 where sample size supports, documenting chosen percentile and sample count) by check/unit/scenario; report outliers/near-zero/near-boundary values separately. | All tolerances; report full precision and sample size; do not derive production values from synthetic-only data. |
| 6 | Operating power and energy ranges | `SOFTWARE`, `MEASUREMENT`, `ENGINEERING` | Partially: synthetic illustrative ranges (e.g., load/PV/grid/battery profiles, synthetic grid-limit fixture up to ~1000 kW); documented sample-data/design context; not actual building ranges. | Actual measured load/PV/grid/battery operating ranges, daily energy totals, peak/valley values, temporal distribution; verify units/boundaries. | kW (`EB`, `PV`, `SC`, `NG`, `GR`, `BAT`); aggregate kWh (`EA`, `OBJ-05`); RM cost scales (`OBJ`/`EA-05`); SOC state (`SOC-03`, `BAT-05`). |
| 7 | Battery capacity and SOC ranges | `SOFTWARE`, `MEASUREMENT`, `ENGINEERING` | Partially: illustrative synthetic config (nominal capacity, min/max/initial SOC, limits/efficiencies, terminal policies); not verified site data. | Verified battery capacity/usable SOC window, initial/operating SOC observed ranges, charge/discharge power ranges, efficiency data, terminal policy requirements, cycle/standby behavior if relevant. | `validation_residual_tolerance_kwh` (state), derived SOC interval tolerance, aggregate battery transition `EA-04`; `validation_residual_tolerance_kw` for battery power limits; RM for degradation cost if non-zero approved. |
| 8 | Interval duration and time resolution | `SOFTWARE`, `ENGINEERING` | Yes for V1: 24 hourly intervals, `interval_minutes: 60` (`Δt = 1 h`), documented in `docs/05`/model. | Confirm real dataset resolution/timezone matches V1 or document approved aggregation/resampling; audit timestamp/interval alignment and input uncertainty per §6.4; do not silently change interval/timezone; record timestamps and DST/local-day behavior. | All tolerances; horizon/Δt directly affects derived interval kWh and aggregate/horizon scaling; timestamp/interval uncertainty is input-data uncertainty, not solver roundoff. |
| 9 | Meter accuracy and measurement resolution | `MEASUREMENT`, `ENGINEERING` | Not available: no real building meter data or meter specifications in repository. | Meter models/classes, accuracy statements, resolution/quantization, sampling interval/averaging, calibration status, measurement boundary (AC/DC, meter locations, sub-metering), uncertainty treatment. | All tolerances especially power/energy/SOC and cost; separate measurement uncertainty from solver numerical residuals and model/data reconciliation residuals; do not absorb meter error into τ. |
| 10 | Actual tariff and cost calculation precision | `MEASUREMENT`, `ENGINEERING` | Not available for real building: only synthetic placeholder tariffs (e.g., energy-only TOU placeholder in synthetic data); no real tariff/billing data. | Actual tariff schedules/components, rate precision/rounding rules, time-of-use periods, currency/unit conventions, billing inclusions/exclusions, degradation-cost basis/value if applicable; actual measured cost if available. | `validation_residual_tolerance_rm`; `EA-05`/`OBJ-01`–`OBJ-04`; do not use synthetic placeholder tariffs as real cost evidence. |
| 11 | Repeated-run numerical stability | `SOFTWARE`, `SOLVER` | Not systematically recorded. | Repeated identical runs under same solver/version/config/scenario: compare solver status/termination/objective/dispatch variable values and full-precision residuals; use sufficient repeats to characterize solver nondeterminism/threading/precision behavior; document identical vs seeded/parallel settings. | All tolerances; informs headroom above solver numerical noise; record exact repeat protocol/sample count before collection. |
| 12 | Boundary and adversarial test evidence | `SOFTWARE`, `SOLVER` | Yes for software verification: 44 Phase 11 tests including exact boundaries, tolerance-key substitution, missing/null tolerances, malformed/missing/invalid references, disabled battery, two-stage separation, ±Infinity metadata, WF-05 trace tests; real HiGHS tests against currently covered synthetic scenarios. | Re-run candidate-value boundary/mutation/sensitivity tests on representative real-building-derived scenarios (or owner-approved evidence scenarios) with candidate tolerances; demonstrate meaningful violations fail, valid residuals pass, cross-unit separation holds; include calibration evidence package. | All tolerances; software test evidence is complementary and cannot replace production calibration evidence; synthetic known-dispatch fixtures are methodology/boundary tests only. |

---

## 4. Real-Building Data Requirements

The conceptual office sketch/reference image does **not** establish actual electrical topology, inverter configuration, measurement boundaries or equipment specifications. Actual topology/tariff/measurement-boundary assumptions (including D-08/R-07) must be verified or explicitly approved before using real data for engineering or calibration claims.

### 4.1 Minimum dataset and fields

| Requirement | Minimum content | Required for which tolerance(s) / purpose |
|---|---|---|
| Timestamp and timezone | ISO-8601 timestamps with explicit consistent timezone; 24-hour local-day coverage and ordering for V1 (or approved resolution mapping); no ambiguous/naive timestamps; no duplicates/gaps unless documented and quality-reviewed. | All: scenario construction, interval alignment, Δt/horizon validation; required. |
| Building load | Measured/approved building electrical demand [kW] at defined AC measurement boundary; numeric finite non-negative; no silent zero fill. | All: primary optimization input; required for real-scenario dispatch and energy/cost/SOC residual calibration. |
| Available PV generation | Available PV output [kW] at defined boundary (AC/DC boundary documented; no silent conversion), finite non-negative; distinguish available vs curtailed/exported if relevant. | All: optimization input and PV allocation/curtailment checks; required. |
| Grid import | Measured grid import power [kW] and/or interval energy [kWh] with defined meter boundary; consistent units/interval. Optional supporting evidence for scenario execution (optimization inputs are load/PV/tariff; grid import is a solved variable); required only when validating metered boundary/tariff/cost behavior or making measured-operation claims. | Optional supporting evidence for scenario execution and required supporting evidence when validating boundary/tariff/cost behavior; record metered values where available; distinguish measured grid import from model-required scenario inputs. |
| Battery charge/discharge power | Battery charge and discharge power [kW] (or signed power with documented sign convention), where battery exists; interval-aligned. | Supporting/model-validation evidence; required if validating battery operation/topology/model behavior. For enabled-battery calibration scenarios, model battery config (capacity/limits/efficiency/initial SOC/terminal policy) is required; measured battery flows are optional supporting evidence otherwise. |
| Battery SOC | Stored energy [kWh] or SOC% with conversion basis/capacity documented; timestamps consistent; where available. | Supporting evidence for SOC operating ranges/battery transition realism; required if validating measured SOC behavior or state accuracy. Mathematical SOC checks use accepted solved model SOC values, not measured SOC as reference unless separately defined/approved. |
| Tariff information | Tariff schedule/rate(s) [RM/kWh], time periods, tariff precision/rounding, effective dates/timezone, included/excluded components (V1 models only grid import energy cost + configured degradation cost; no demand/fixed/tax/export credits). | `validation_residual_tolerance_rm` and cost/energy reconciliation; required real cost evidence. |
| Meter accuracy/resolution | Meter class/accuracy, resolution/quantization, averaging interval, calibration status, measurement boundary/location, uncertainty notes. | All: measurement uncertainty and detectability assessment; required metadata before treating residual measurements as production evidence. |
| Data collection interval | Declared sampling interval, aggregation/averaging method, missing-record policy, timestamps. V1 expects hourly 24-interval day; any other interval requires approved mapping. | All: Δt, aggregation horizon, energy conversion; required. |
| Missing data and quality control | Explicit missing-data/quality report: no silent filling with zero, no silent duplicate removal, no silent unit/timezone change, no unverified AC/DC mixing; rules for gaps, duplicates, outliers, timestamp order, range checks, battery SOC validity, meter faults; retain provenance/audit trail. | All: data integrity for calibration; required. |

### 4.2 Optional supporting fields and boundaries

- Optional supporting: measured grid import (for boundary/tariff/cost comparison), measured battery charge/discharge/SOC (for battery-model/topology validation), on-site irradiance/temperature/weather (for PV realism checks), sub-metered load/HVAC/lighting breakdown, utility bills for tariff/cost reconciliation, maintenance/degradation records for degradation cost if non-zero calibration is later approved.
- **Model-required scenario inputs versus independently measured evidence:** model-required inputs are timestamp/timezone, building load, available PV generation, tariff information and (for enabled-battery scenarios) approved battery configuration (capacity/limits/efficiency/initial SOC/terminal policy); grid import is a solved output, not an optimization input. Independently measured grid import, battery flows/SOC, irradiance/weather, sub-metering and utility bills are supporting/validation evidence used where stated above; they must not be silently substituted for missing model inputs or treated as verification reference values unless explicitly approved.
- Required engineering metadata when relevant: actual AC/DC measurement boundaries, PV inverter topology/limits (R-07/D-08), battery capacity/usable SOC window/power limits/efficiencies, grid import limit, tariff structure and bill determinants. These must be verified/approved; they must not be inferred from the reference sketch or synthetic example config.
- Data classification/provenance: use documented dataset classification per D-25 (`historical`, `forecast`, `scenario`, etc. as appropriate; generic `real` is not an approved schema label) and explicit dataset ID/type; protect confidential operational data.

---

## 5. Proposed Calibration Methodology (Future Authorized Procedure)

This is a documented procedure only; none of these steps are executed in Step 7.

1. **Collect and validate representative evidence.**
   - Obtain owner authorization for calibration scope, data use and confidentiality handling.
   - Collect approved real-building data/fields and engineering metadata per §3–§4; validate timestamps/timezone/interval/units/ranges/missing/duplicates/quality; run existing `data_validator` schema checks and document any data-quality limitations.
   - Apply the timestamp/interval/input-uncertainty validation approach in §6.4 (audit alignment/resolution/aggregation, quantify uncertainty/sensitivity, reject/supplement unresolved data); separate measurement/input uncertainty from solver numerical noise and model/physical assumptions per §6.1.
   - Do not silently fill, filter, resample or reinterpret data; any preprocessing must be documented, reversible/traceable and approved.
2. **Record solver and software versions.**
   - Record Python runtime, Pyomo/highspy/HiGHS versions, repository/build identifier, configuration identifier/values (with OD-3 keys still null until approval), environment details, solver settings and `StageSolveResult` metadata (`solver_tolerance_config`, `applied_solver_options`, versions, termination, objective/bound, runtime, solution_loaded, solver_message).
3. **Run representative optimization scenarios.**
   - Define a scenario/config matrix covering real-building operating conditions and approved variants: Stage 1-only (`stage2_objective_tolerance_rm` null), two-stage optimal (with explicitly documented ε), Stage 1 fallback where relevant, battery enabled/disabled, cyclic/minimum/target terminal policies where appropriate, solar surplus/curtailment, deficit/grid import, tariff/TOU variations, high/low load and grid-limit conditions; use accepted solved outcomes only.
   - Keep datasets/configs/results under controlled evidence storage; do not generate production output files or commit confidential data. Use a clearly labeled **calibration-only diagnostic configuration/harness** (not production config) to expose raw residuals while production OD-3 keys remain `null`; any candidate/diagnostic tolerance must be labeled non-production and must never support a production `PASSED` claim before owner approval. Because the production verifier with all OD-3 keys `null` returns `NOT_RUN`/no numeric residuals for tolerance-dependent checks, an authorized non-production residual-capture harness/diagnostic configuration must be specified and approved before evidence collection; ordinary software tests must continue to run with null production OD-3 keys and test-only fixtures, without requiring non-null production values.
4. **Independently recalculate relevant residuals.**
   - Use the approved Phase 11 independent verifier/equations (full precision from accepted solved model values and validated inputs; no Pyomo constraint-body arithmetic; no rebuild/re-solve).
   - Capture per-check residuals/violations, interval arrays, maximum absolute residual, failed intervals, diagnostics, and recomputed energy/cost summaries per scenario/check/unit.
   - For processed-result reconciliation (`OBJ-01`/`OBJ-02`/`EA-05`/`EA-01`), ensure processed results are derived from the same accepted solution and Phase 10 full-precision pipeline; do not use rounded serialized exports as verification arithmetic.
5. **Separate solver numerical residuals from model/data reconciliation residuals.**
   - Group checks: solver/model numerical residuals (`EB`, `PV`, `SC`, `NG`, `GR`, `SOC`, `BAT`), solver-objective reconciliation (`OBJ-03`, `OBJ-04`, `OBJ-05`), processed-output/energy reconciliation (`OBJ-01`, `OBJ-02`, `EA-01`–`EA-05`).
   - Identify solver feasibility/integrality/metadata effects separately from input-data, measurement, model-structure and physical-system uncertainty; do not use a large tolerance to mask data errors or equation defects; do not mix units. Keep model-structure assumptions and physical-system uncertainty as explicit limitations/engineering-validation items and never absorb them into numerical τ (see §6.1/§6.5).
6. **Analyze distributions and operating-scale dependencies.**
   - Compute minimum, maximum, mean, median, and high-percentile residual statistics by check/unit/scenario (document percentile choice/sample size) with full precision.
   - Analyze dependence on load/PV/grid/battery scale, SOC/capacity/terminal policy, horizon, tariff/cost scale, near-zero values, noise/sign/cancellation, solver settings and scenario subsets.
   - Retain outlier rationale; do not discard data silently.
7. **Evaluate boundary behavior.**
   - Test candidate thresholds below/equal/above residual scales on representative and adversarial fixtures; confirm meaningful constraint/data violations fail and valid numerical noise passes; verify per-interval/aggregate/state/RM/derived relationships; ensure cross-unit/tolerance-key separation (kW vs interval kWh vs state kWh vs aggregate kWh vs RM vs ε).
8. **Propose candidate tolerance values with documented justification.**
   - For each of the four keys, provide a candidate numeric value (only after evidence collection), unit/scope, residual definition, observed distribution/headroom over numerical/measurement noise, rationale, detectability of meaningful violations, limitations/risks, and any recommendation for split scope if one aggregate value is not defensible (e.g., daily totals vs Stage 2 curtailment).
   - Candidate proposals do not modify production config or claim `PASSED`.
9. **Conduct sensitivity and regression tests.**
   - Evaluate sensitivity to tolerance choices, scenario mix, solver versions/settings, repeated-run variability and boundary perturbations; re-run full automated suite and relevant real-scenario evidence; confirm fail-closed null behavior and no false `PASSED` on malformed/missing references or cross-unit substitutions; document test evidence.
10. **Obtain explicit owner approval.**
    - Assemble evidence package per §7; independent technical review; record explicit owner decision with exact key values, scope, conditions, approval date and re-approval triggers in `docs/decision-log.md`/approved governance record. No inferred approval from tests or silence.
11. **Only then update production configuration values.**
    - After recorded owner approval, apply exact approved values to the authorized production/local configuration (`config/system_config.example.yaml` template/docs as appropriate and local config, without committing secrets/confidential data); update documentation and decision log; re-run verification/tests on approved configuration; verify all required tolerance-dependent checks execute and fail-closed behavior remains for any unset/non-applicable keys; do not modify Phase 10 `validation_status`.

---

## 6. Uncertainty Separation and Handling Considerations

### 6.1 Uncertainty categories and separation matrix

Uncertainty sources must be kept distinct; solver/numerical residual noise must not be combined with measurement, input-data or model-structure/physical-system uncertainty in a way that hides errors or absorbs assumptions into numerical tolerances.

| Category | Source | Represented in current V1 mathematical model? | Required evidence | Affects numerical verification, physical validation, or both? | Required action before production approval |
|---|---|---|---|---|---|
| 1. Solver feasibility and numerical residual uncertainty | Solver feasibility/integrality/optimality settings, termination/objective bound, LP vs MILP behavior, scaling, solver version, repeated-run nondeterminism. | Solver constraints are represented in the optimization model; solver numerical error/feasibility tolerance is not a verification tolerance. | Solver/version metadata, applied options/defaults, termination/objective bound/solution metadata, repeated-run stability, full-precision residual distributions (evidence matrix items 1, 2, 4, 11). | Numerical verification. | Record solver metadata; analyze numerical residual noise/headroom; select independent τ from evidence; never copy solver tolerance or ε into τ; re-approve on solver/settings changes. |
| 2. Floating-point calculation and decimal serialization effects | IEEE floating-point additions/multiplications, efficiency division, SOC accumulation, near-zero/cancellation/large-scale effects; decimal tariff precision; Phase 10 six-decimal `ROUND_HALF_UP` serialization. | Mathematical equations are defined in real arithmetic; floating/serialization effects are implementation/numerical effects, not physical-model terms. | Full-precision vs rounded/roundoff analysis, scale/horizon sensitivity, decimal/tariff precision records, serialization boundary tests; no residual arithmetic from rounded outputs. | Numerical verification. | Use full-precision solved/input values for residual arithmetic; keep serialized CSV/JSON export reconciliation excluded; analyze accumulation/cancellation; do not assume `24 ×` interval tolerance; document numerical headroom. |
| 3. Meter accuracy, resolution and measurement uncertainty | Meter class/accuracy, quantization/resolution, averaging interval, calibration status, meter locations/AC-DC boundaries, sub-metering; battery SOC estimation/rounding. | Only indirectly through measured input profiles and assumed AC/common-bus boundary; meter errors/uncertainty are not modeled. | Meter specs/calibration/resolution/boundary records, measurement uncertainty budget, data-quality/provenance records (evidence matrix item 9). | Measurement validity and physical validation; affects scenario input quality entering numerical verification. | Document measurement uncertainty separately; test detectability; require engineering/data-quality review; if measurement uncertainty/resolution prevents meaningful detection, obtain better data or restrict/decline calibration scope; never absorb meter error into τ. |
| 4. Input data quality, timestamp and interval uncertainty | Timestamps/timezone, sampling/averaging interval, alignment/resampling, missing/duplicate/out-of-order records, outliers, unit/AC-DC consistency, sensor faults. | V1 assumes validated 24-interval hourly data (`Δt = 1 h`) and defined input values; timestamp/input errors are not modeled. | Data-validation report, timestamp/timezone/interval audit, source sampling/averaging documentation, missing/duplicate/outlier rules, provenance and uncertainty/sensitivity analysis (evidence matrix item 8 and §6.4). | Input validity for numerical verification and physical validation. | Validate/approve data; quantify timestamp/interval/averaging/resampling uncertainty per §6.4; reject or supplement data if unresolved; no silent fill/resample/timezone change; do not hide input uncertainty in τ. |
| 5. Model-structure assumptions | Common AC-bus topology; AC-side battery degradation throughput basis; constant charging/discharging efficiencies; unmodelled electrical losses/auxiliary loads; weather, aging and equipment-performance effects; no grid export/grid charging; energy-only tariff/billing scope; simplified battery/SOC model. | Explicitly assumed/encoded as V1 model assumptions (common AC bus D-08/INV-07; AC-side degradation D-09 provisional; constant efficiencies; no unmodelled losses/export/grid charging; D-MR-07 energy-only billing; simplified SOC model), but not physically validated. | Assumption register, sensitivity analysis, engineering review/validation for material assumptions, explicit limitations, evidence from meter/equipment/operational conditions where applicable. | Physical validation and interpretation of numerical verification; not eliminated by numerical residual tolerance. | Preserve explicit limitations; require engineering validation/owner approval before claiming physical validity; do not absorb model-structure mismatch into numerical τ or widen τ to compensate; do not claim physical/engineering validation from synthetic/test evidence. |
| 6. Physical-system and engineering uncertainty | Actual AC/DC topology, inverter arrangement/ratings/limits (D-08/R-07), meter locations/boundaries, battery capacity/usable SOC/efficiency/ageing, grid import limit, equipment/installation specs, weather/environment, actual tariff/billing conditions. | Not fully represented: V1 uses temporary common AC-bus assumption and illustrative config/equipment; topology/ratings/meter boundaries unverified; D-08/R-07/D-09/D-MR-07 remain deferred/qualified. | Verified site/equipment specifications, engineering review, meter/inverter/battery documentation, measurement-boundary confirmation, commissioning/performance data, approved tariff/billing records. | Physical/engineering validation and applicability; not numerical residual arithmetic. | Require engineering validation/owner approval before physical/engineering claims or production value approval relying on those assumptions; keep deferred assumptions explicit; never compensate with larger numerical τ. |

**Critical separation rule:** Do not absorb model-structure mismatch or physical-system/engineering uncertainty into numerical verification tolerances. If an engineering assumption is unverified, preserve it as an explicit limitation in the verification/calibration report or require engineering validation/owner approval; do not compensate by increasing a tolerance. Numerical verification tolerances address solver/numerical residual noise for defined mathematical relationships and, where applicable, processed-result reconciliation; they do not convert unverified physical assumptions into validated engineering behavior.

### 6.2 Solver numerical uncertainty
- `optimization.solver_feasibility_tolerance` is `null` by default and leaves HiGHS options unset (HiGHS defaults verified for highspy 1.16.1: `primal_feasibility_tolerance = 1e-7`, `mip_feasibility_tolerance = 1e-6`, documented in `docs/solver-configuration.md`). A numeric config value maps only to those two HiGHS options; it does not control all HiGHS tolerances. Other solver options (dual feasibility/residuals, IPM/KKT tolerances, MIP gap/absolute gap) remain at solver defaults unless explicitly changed under separate authority.
- Solver feasibility/integrality tolerances and `OPTIMAL` status are necessary solver conditions, not independent verification tolerances or proof of mathematical correctness. Verification tolerances must be calibrated from observed full-precision independent residuals plus justified numerical headroom, not copied from solver settings or ε.
- MILP binary-mode integrality (`battery_mode ∈ {0,1}` exact in verifier), LP vs MILP behavior for enabled/disabled battery, solver scaling, near-zero variables, objective value/bound metadata, termination condition and solution loading are relevant solver-behavior evidence. Repeated-run stability and solver version/setting changes must be recorded as potential tolerance review triggers.
- Solver metadata must be recorded per run and kept separate from τ values; `stage2_objective_tolerance_rm` ε is an optimization constraint relaxation limit, not solver feasibility or verification tolerance.

### 6.3 Floating-point, decimal precision and aggregation
- Verification uses full-precision floating-point values from accepted solved model/dispatch and validated inputs; summation over 24 intervals, efficiency division (`/η_d`), cost products, tariff multiplication, SOC accumulation, near-zero residuals and large/small operating scales can introduce roundoff/cancellation effects.
- Phase 10 serialization rounds to at most six decimal places using `ROUND_HALF_UP` only at CSV/JSON export; verification residual arithmetic must not use rounded/serialized values. Serialized export reconciliation is outside current Phase 11 scope and is not claimed.
- Tariff/cost decimal precision and billing rounding must be documented; candidate RM tolerance must account for numerical noise while remaining far below meaningful cost errors. For aggregate energy, cancellation/accumulation across horizon must be analyzed; do not assume `24 ×` interval tolerance.

### 6.4 Measurement, input data, timestamp and interval uncertainty
- Real meter accuracy/resolution, sampling/averaging, timestamp alignment, AC/DC and meter boundaries, PV meter/inverter topology, battery SOC estimation/rounding, and tariff/billing rounding/rate precision can affect input/scenario quality and interpretation of reconciliation residuals.
- Phase 11 verification residuals are computed against accepted solved-model dispatch and validated inputs/processed results, not directly against measured building operation unless explicitly defined/approved; nevertheless real-data errors/uncertainty can propagate into scenarios and cost outcomes. Document measurement uncertainty separately from solver numerical residuals; do not hide metering/data errors with larger tolerances.
- **Timestamp/interval/input-uncertainty approach:** validate timestamp format/timezone consistency, uniqueness, chronological ordering, interval spacing and local-day coverage against the declared simulation configuration and V1 `Δt` (24 hourly intervals); reject ambiguous/naive timestamps, unexplained gaps/duplicates, inconsistent timezone/unit conventions or silent resampling. Record source sampling/averaging interval, meter resolution/quantization and any approved aggregation/resampling mapping. Perform a documented sensitivity/bounding analysis of timestamp alignment, averaging/resampling, quantization and missing-data treatment on the relevant residuals/results (using the documented source metadata and approved data-quality criteria; no arbitrary numeric threshold is fixed in this protocol). If data resolution or timestamp/interval uncertainty prevents meaningful violation detection or lacks traceable treatment, reject/flag the dataset or require improved data/owner scope decision rather than widening a verification tolerance. Missing data must not be silently filled or dropped; unresolved gaps remain quality limitations/blockers for affected calibration evidence.
- If measured data resolution/accuracy is coarser than a candidate tolerance or prevents detection of meaningful violations, the owner must review data quality/scope before approving a numeric tolerance; do not claim measured savings/physical validation from synthetic or unverified data.
- Conceptual sketch/reference image is not engineering evidence for electrical topology, inverter configuration, meter boundaries or equipment ratings; R-07/D-08 remain deferred.

### 6.5 Model-structure and physical-system assumptions
- **Model-structure assumptions to keep explicit:** common AC-bus topology (temporary V1 assumption; INV-07/D-08), AC-side battery degradation throughput basis (provisional; D-09), constant charging/discharging efficiencies, no separately modeled electrical losses/auxiliary loads, weather/temperature/aging/equipment-performance effects not modeled, no grid export or grid charging, energy-only grid-import/battery-degradation billing scope without demand/fixed/tax/export credits (D-MR-07), and simplified battery/SOC representation.
- **Physical-system/engineering uncertainty to keep explicit:** actual AC/DC topology, inverter arrangement/ratings/limits (R-07/D-08), meter locations/boundaries/calibration, battery capacity/usable SOC window/power limits/efficiency/ageing, grid import limit, actual equipment/installation specifications and weather/operational conditions.
- These are represented only by documented temporary/illustrative assumptions where applicable and are not established by the conceptual office sketch, synthetic profiles or passing software tests. They must be preserved as explicit limitations or validated through engineering evidence and owner approval. They must not be absorbed into numerical τ values or used to support physical/engineering/savings claims in Phase 11.
- Model/physical uncertainty evidence and validation status must be recorded in the calibration evidence package and clearly separated from solver/rounding residual analysis; unverified assumptions remain explicit limitations even if numerical residuals are within candidate tolerances.

---

## 7. Owner Approval Process and Governance

### 7.1 State model for each tolerance

**Protocol approval (D-27) is separate from tolerance-value approval.** D-27 records owner approval of this calibration protocol (methodology and evidence requirements) only. Each of the four tolerance keys remains in the **Not available** state with production configuration value `null` until future evidence collection, technical review, explicit owner approval and production configuration occur per the six-state process below; no state may skip required evidence/review/decision steps:

| State | Required evidence / action | Approval required to enter state |
|---|---|---|
| **Not available** | No production calibration evidence/candidate; keys remain `null`; dependent checks `NOT_RUN`; default/current state for all four production OD-3 values. | None (initial state); production values remain null. |
| **Evidence collection in progress** | Owner-approved calibration scope/data authorization; evidence matrix population underway: solver/version metadata, approved real/representative scenarios, validated dataset provenance/quality, residual extraction method, draft distribution/statistics/uncertainty analysis. No candidate value; production keys remain `null`. | Project owner authorization to collect/use data and perform calibration activity; confidentiality/scope recorded. |
| **Candidate proposed** | Complete evidence package per §3 and methodology §§5–9 plus uncertainty/model/physical-system analysis §6: documented scenario matrix, full-precision residual distributions/statistics, operating scales, solver metadata, repeated-run stability, input/timestamp/measurement/tariff uncertainty analysis, explicit model/physical assumptions/limitations, boundary/mutation/sensitivity analysis; proposed candidate value(s), unit/scope, rationale/headroom/detectability/limitations; no production config change; keys remain `null`. | Calibration analyst/technical lead records proposal; no owner approval yet; candidate remains proposal only. |
| **Technically reviewed** | Independent technical review of protocol/methodology/evidence/candidate values, boundary/mutation/cross-unit checks, detectability, limitations and reproducibility; review findings resolved or explicitly accepted; review report recorded. | Independent technical review completed and documented; still not owner-approved; production keys remain `null`. |
| **Owner approved** | Explicit recorded owner decision (e.g., decision log/OD-3 decision record) approving exact numeric value(s), key(s), scope, conditions, effective configuration, approval date and review/re-approval triggers; confirmation that no hidden default/solver tolerance substitution occurs. | **Explicit project owner decision record required.** Tests/technical review/candidate proposal alone never constitute approval. Production config still not yet updated until production config step. |
| **Production configured** | Owner-approved exact values written to authorized production/local configuration (and template/docs updated without secrets); full test suite and approved verification evidence rerun; fail-closed behavior verified; traceability to owner decision recorded. | Owner approval plus configuration change control applied; only then may verification reports evaluate tolerance-dependent checks and potentially return overall `PASSED` when all required checks pass. Any subsequent change to solver/model/data/horizon/tariff/units/configuration values triggers review and re-approval as documented. |

### 7.2 Governance rules

- No tolerance value may be marked **Owner approved** without a recorded project owner decision; an automated test, passing suite, synthetic dataset result or reviewer recommendation is not owner approval.
- Production `config/system_config.example.yaml`/local production config must retain `null` for all four keys until **Production configured** state is entered after owner approval; no numeric OD-3 values may appear as hidden defaults in source code.
- Each key has an explicit unit/scope and cannot be substituted by another key, solver tolerance, or Stage 2 ε; approval must state exact key/value/scope.
- Any change to solver/version, model equations/units, horizon/Δt, tariff/equipment assumptions or operating dataset triggers re-evaluation/re-approval of affected tolerance keys.
- Phase 11 acceptance requires all four keys to reach at least **Owner approved** and appropriate production configuration/verification evidence per owner decision; state transitions must remain traceable in `docs/decision-log.md` and reports.
- Evidence packages, analysis scripts/configuration identifiers and review reports must be archived/versioned in an approved evidence location with reviewer independence/qualification and transition rationale recorded; confidential data must remain protected and not committed. State transitions must be recorded with date, actor/role, evidence reference and decision record.

---

## 8. Phase 11 Acceptance Gate

Phase 11 cannot be accepted until its approved OD-3 gate is satisfied:

1. **All four numeric tolerance values are evidence-supported:** calibrated under an authorized evidence-based protocol with documented basis/headroom/detectability, separated uncertainty analysis (solver/floating-point/measurement/input/model/physical-system per §6), and explicit model/physical limitations or engineering validation; not invented, borrowed from solver tolerances/ε, or derived solely from synthetic software tests.
2. **All four values have explicit owner approval:** recorded project owner decision(s) with exact values/scope/date/conditions; no implicit approval via tests or silence.
3. **Production configuration is updated only after approval:** authorized production config reflects approved values; all four keys remain nullable in schema/template for Phase 10 compatibility, but production verification requires configured values for applicable checks.
4. **Null tolerance semantics preserved:** `null`/missing required tolerance → dependent checks `NOT_RUN`; no hidden defaults; no silent `PASSED`; overall `verification_status` cannot be `PASSED` while any required tolerance-dependent check is `NOT_RUN`.
5. **Status precedence preserved:** `FAILED` > `NOT_RUN` > `PASSED`; `NOT_APPLICABLE` excluded with reason; eligibility failures never `PASSED`; Phase 10 `validation_status` remains `"not_validated"` separate.
6. **Phase 11 acceptance remains blocked until all above satisfied:** current state unaccepted; OD-3 not calibrated; all keys null; no production `PASSED` claim; Phase 12 must not start before Phase 11 is separately approved/completed.

No verification report may claim overall `PASSED` while required tolerance-dependent checks remain `NOT_RUN`, and synthetic test evidence must never be presented as real-building production calibration evidence.

---

## 9. Current Evidence Availability Assessment

### Available in repository/current state (software verification evidence)
- Verification implementation and tests: all 41 check IDs implemented; 44 Phase 11 tests and 141 total tests passing; boundary/key-substitution/mutation/WF-05/EA-05/reference-semantics tests; real HiGHS integration tests against synthetic datasets.
- Solver/version metadata capability: `StageSolveResult` records solver name/version, termination/acceptance/objective/runtime/solution_loaded/solver_message, `solver_tolerance_config` and `applied_solver_options`; documented HiGHS/highspy versions/default behavior.
- Existing synthetic profiles (10 CSV files under `data/synthetic/`) and illustrative example config; explicitly software-test/demonstration data only.
- Verification design/equations/units/check matrix, implementation/model reports, Step 6C–6G review history, config keys (all `null`).
- Tooling for independent full-precision residual computation (`verify_optimization_result`/check formulas) and detector semantics for fail-closed/null/malformed reference behavior; note that with all production OD-3 keys `null`, production verification returns `NOT_RUN`/no numeric residuals for tolerance-dependent checks, so a future authorized non-production residual-capture harness/diagnostic configuration is a required prerequisite for calibration evidence collection (ordinary software tests must continue using null production keys/test-only fixtures).

### Not available (required later for production OD-3 calibration/approval)
- Real-building measured operating dataset: `data/input/` empty; no actual building load/PV/grid/battery/SOC measurements.
- Verified real engineering metadata: actual meter accuracy/resolution/boundaries, AC/DC and inverter topology, battery capacity/SOC window/efficiency/operating behavior, grid import/tariff contracts; R-07/D-08 / D-09 / D-MR-07 assumptions (common AC bus, AC-side degradation, constant efficiencies, unmodelled losses/weather/aging, inverter/meter boundaries, energy-only billing scope) remain explicit limitations/engineering-validation items and conceptual sketch is not engineering evidence.
- Real tariff/cost billing data, precision/rounding rules, non-zero degradation-cost calibration evidence (D-09 deferred).
- Production calibration evidence package: full-precision residual distributions/statistics over representative real scenarios, operating-scale/uncertainty analysis, repeated-run numerical stability study, candidate tolerance values with rationale/headroom/detectability, independent technical review of candidate evidence.
- Owner OD-3 approval decision and production configuration update.

### Current calibration status
- **OD-3 calibration protocol: OWNER_APPROVED** under D-27 (2026-12-26) for future calibration methodology and evidence requirements only.
- **OD-3: NOT_CALIBRATED**; no candidate values proposed or approved.
- All four production tolerance keys remain present and explicitly `null`; no production tolerance value exists in source/config/docs as an approved value.
- Software verification implementation readiness is documented separately from production calibration readiness; this protocol does not change that state.

---

## 10. Explicit List of Outstanding Evidence

Before any production OD-3 value can be proposed/approved, the following evidence remains outstanding:

1. **Owner-authorized calibration scope/data access and confidentiality/data-handling approval** for real-building data; no real dataset is currently in repository.
2. **Representative validated real-building dataset(s):** timestamp/timezone, building load, available PV generation, grid import (supporting), battery charge/discharge/SOC where available, tariff information, meter accuracy/resolution/boundary metadata, collection interval, missing-data/QC/provenance records; verify actual electrical topology/inverter/meter boundaries without inferring from sketch.
3. **Scenario/config matrix and accepted solver results** across representative real-building conditions and approved variants (Stage 1-only/two-stage/fallback where applicable, battery enabled/disabled/terminal policies, surplus/deficit/TOU/high-low load/grid-limit, etc.).
4. **Complete solver/software metadata** per run (versions, solver settings/applied options/defaults/termination/objective/bound/metadata; environment/build/config identifiers).
5. **Full-precision residual measurements and statistics** per check/unit/scenario (interval arrays, max/argmax, failed intervals, min/max/mean/median/high-percentile, outliers/scale dependence); separate solver numerical residuals from model/data/processed reconciliation residuals.
6. **Repeated-run numerical stability evidence** under identical and relevant solver settings/scenarios.
7. **Measurement, input/timestamp and engineering/physical uncertainty evidence:** meter accuracy/resolution/boundaries, timestamp/timezone/interval alignment/resampling/averaging uncertainty (§6.4), AC/DC and efficiency basis, tariff rate/rounding precision and billing components, feasible non-zero degradation-cost calibration if applicable, and explicit model-structure/physical-system assumptions validation or limitation records (§6.5); separated from solver numerical/floating-point uncertainty, not absorbed into τ.
8. **Floating-point/decimal precision and aggregation analysis** for power, state/interval energy, horizon aggregate energy (no automatic 24× assumption), and RM costs; document full-precision vs serialized rounding and no use of rounded export values in residual calculations.
9. **Authorized calibration-only residual-capture harness/diagnostic configuration:** non-production mechanism and labeling/controls to expose full-precision residuals while all production OD-3 keys remain `null`; ordinary software tests remain null-key/test-fixture based and no production `PASSED` claim is made from diagnostic values.
10. **Candidate values with justification** for each of the four keys: scope, residual definition/unit, observed residual evidence/headroom over noise, meaningful-violation detectability, limitations, whether aggregate kWh requires split scope; no candidate value is proposed in this protocol.
11. **Boundary/mutation/sensitivity/regression evidence using candidate values** on representative evidence scenarios and, where applicable, real data; confirm fail-closed/null behavior and cross-unit separation; independent technical review report.
12. **Recorded owner OD-3 numeric-value approval decision** with exact values/scope/conditions/date/review triggers (separate from D-27 protocol approval), followed by authorized production configuration update and post-configuration verification/test evidence.

Until these items are completed and approved, OD-3 remains **NOT_CALIBRATED**, numeric values remain **NOT_APPROVED**, Phase 11 remains **NOT_ACCEPTED**, and Phase 12 remains **NOT_STARTED**.

---

## Current Status Summary

No numeric production tolerance values were assigned; all four OD-3 keys remain `null`. No calibration activity was executed. This protocol was created in Step 7, updated by the documentation-only Step 9 remediation (with aligned wording in `docs/phase-11-verification-design.md`), and owner-approved under D-27 (2026-12-26) for future calibration methodology and evidence requirements only. No implementation, equations, Phase 10 exports/`validation_status`, datasets, outputs or prior owner decisions were modified. See `docs/phase-11-step-9-remediation-report.md` and `docs/phase-11-step-11-owner-approval-record.md`.

- OD-3 protocol: OWNER_APPROVED
- OD-3 calibration: NOT_CALIBRATED
- Numeric tolerance values: NOT_APPROVED
- Phase 11: NOT_ACCEPTED
- Phase 12: NOT_STARTED
