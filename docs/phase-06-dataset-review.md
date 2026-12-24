# Phase 06 — Synthetic Dataset and Configuration Technical Review

**Document:** `docs/phase-06-dataset-review.md`  
**Phase:** 06 — Dataset Specification and Synthetic Data Preparation  
**Status:** Accepted by project owner on 2026-12-24 — Phase 06 Completed; F-01 and F-02 resolved  
**Date:** 2026-12-24  
**Scope reviewed:** `data/synthetic/*.csv`, `config/system_config.example.yaml`, `docs/sample-data-assumptions.md`  
**Reference documents:** `docs/05-input-dataset-specification.md`, `docs/04-optimization-model.md`, `docs/decision-log.md`, `PROJECT-ROADMAP.md`

**Review limitation:** This review did not run an optimization solver. All CSV checks, configuration parsing and analytical scenario-feasibility calculations were performed using read-only inspection and standard-library Python/PyYAML checks. No CSV, YAML, model, decision-log entry, source code or dataset file was changed in this review.

---

## 1. Summary Decision

**Recommendation: READY_TO_ACCEPT.** The project owner accepted this recommendation and Phase 06 deliverables on 2026-12-24; Phase 06 is Completed. The two previous BLOCKING findings — **F-01** and **F-02** — remain resolved and were re-verified; see §9.

The synthetic dataset set and example configuration are technically sound at schema level:

- All 10 CSV files have the required header/order, exactly 24 hourly records, consecutive timestamps with `+08:00` offset, and finite non-negative values.
- `config/system_config.example.yaml` parses and matches the documented example configuration and schema; it was not changed.
- The scenario set covers the baseline, low/high load, low solar, solar surplus, solar deficit, SOC limits, power limits, time-of-use tariff and battery-disabled cases.
- The baseline `daily_input.csv` now exactly matches the `docs/05-input-dataset-specification.md` §4 example; `scenario_low_solar.csv` was regenerated from that corrected baseline.
- `scripts/generate_synthetic_data.py` deterministically regenerates all 10 CSV files using explicit baseline/scaled/hand-designed definitions and half-up rounding `floor(x + 0.5)`.
- `docs/sample-data-assumptions.md` now documents deterministic regeneration, scaling formulas, rounding and hand-designed array sources.
- No hidden numeric defaults were introduced for epsilon/tau; all synthetic/illustrative disclaimers remain; no real building or savings claims are made.

No mathematical-model change was proposed or applied.

---

## 2. CSV Validation Results

All files were parsed with the required schema:

`timestamp,building_load_kw,pv_available_kw,grid_tariff_rm_per_kwh`

Common schema validation results for all 10 files:

| Check | Result |
|---|---|
| Header and column order | **Pass** — exact required names/order in all files |
| Record count | **Pass** — exactly 24 records per file |
| Timestamp convention | **Pass** — `2026-01-01T00:00:00+08:00` through `2026-01-01T23:00:00+08:00`, interval-start convention |
| Ordering and spacing | **Pass** — chronological, one-hour spacing, no duplicates |
| Timezone | **Pass** — consistent `+08:00` offset |
| Empty/NaN/infinity | **Pass** — no missing, NaN or infinite values |
| Negative values | **Pass** — none; load, PV and tariff are non-negative |
| Units/ranges | **Pass** — kW for load/PV, RM/kWh for tariff; values are plausible synthetic magnitudes |
| Filename inventory | **Pass** — all 10 filenames match `docs/sample-data-assumptions.md` |

### Per-file validation summary

| File | Basic schema | Scenario-specific validation summary | Result |
|---|---|---|---|
| `daily_input.csv` | Pass | **F-01 resolved**: all 24 rows match the `docs/05` §4 example exactly (load, PV, tariff, timestamps) after correction | **Pass** |
| `scenario_low_load.csv` | Pass | Load equals round-half-up 0.65 × `daily_input` load for all 24 hours; PV/tariff baseline unchanged; PV < load throughout | Pass |
| `scenario_high_load.csv` | Pass | Load equals round-half-up 1.15 × `daily_input` load for all 24 hours; PV/tariff baseline unchanged; max load 943 kW; max deficit 856 kW (< illustrative 1,000 kW grid limit) | Pass |
| `scenario_low_solar.csv` | Pass | PV equals `floor(0.40 × corrected baseline PV + 0.5)` for all 24 hours; load/tariff unchanged; PV < load throughout | **Pass** |
| `scenario_solar_surplus.csv` | Pass | Seven surplus intervals (hours 09–15); maximum surplus 60 kW > 50 kW charge limit; total surplus 271 kW·h-equivalent across intervals; night/evening deficits exist | Pass |
| `scenario_solar_deficit.csv` | Pass | PV 0–15 kW, PV < load in all 24 hours; max deficit 808 kW; no PV surplus | Pass |
| `scenario_battery_soc_limits.csv` | Pass | Morning deficits, seven midday surplus hours (max 70 kW), evening deficits; both SOC limits and cyclic SOC are analytically reachable under illustrative config (see §3) | Pass |
| `scenario_battery_power_limits.csv` | Pass | Midday surplus max 75 kW (> 50 kW charge limit) and deficits up to 140 kW (> 50 kW discharge limit); both power limits analytically reachable under illustrative config (see §3) | Pass |
| `scenario_tou_tariff.csv` | Pass | Tariff varies from 0.20 to 0.85 RM/kWh; low overnight/midday, higher evening, matching documented synthetic TOU pattern | Pass |
| `scenario_battery_disabled.csv` | Pass | Uses solar-surplus load/PV shape; enabled-battery config default would not test disabled behavior unless explicit override is applied | Pass with documented override requirement |

No CSV file was modified.

---

## 3. Scenario-Specific Verification

### 3.1 `daily_input.csv`

- **Testable constraints:** schema/timestamp validation, baseline load/PV/tariff, PV-first allocation, energy balance, grid import deficit.
- **Reachable conditions:** PV is below load in every interval (max PV 95 kW, min load 380 kW; maximum interval deficit 735 kW; total deficit energy sum 13,315 kWh over the hourly intervals), so no PV surplus or curtailment occurs under the default profile. Under the illustrative cyclic SOC policy the battery can remain idle.
- **Solver-dependent outcomes:** with flat tariff and degradation cost 0, cyclic SOC permits an idle-battery optimum; the solver may have degenerate solutions within the tariff/objective but cannot charge from PV surplus in this profile.
- **Potential infeasibility:** none expected for the illustrative cyclic config with the 1,000 kW grid limit; grid import always covers the deficit.
- **Finding F-01 (resolved):** earlier review found the PV series differed from the `docs/05` example by a one-hour shift at hours 05–17. The dataset was corrected to exactly match `docs/05` §4; see §9. `scenario_low_solar.csv` was regenerated from this corrected baseline.

### 3.2 `scenario_low_load.csv`

- **Testable constraints:** low-demand scenario, PV allocation and energy balance; no PV surplus because PV remains below load.
- **Reachable conditions:** load is exactly 65% (round-half-up) of baseline for every hour; load range 247–533 kW; PV < load all intervals.
- **Solver-dependent outcomes:** no PV charging/curtailment in default profile; battery likely idle under cyclic SOC/flat tariff.
- **Potential infeasibility:** none expected under illustrative config; grid import covers deficits within 1,000 kW.

### 3.3 `scenario_high_load.csv`

- **Testable constraints:** high-demand scenario, energy balance and grid import; no PV surplus.
- **Reachable conditions:** load is exactly 115% (round-half-up) of baseline; range 437–943 kW; maximum grid deficit 856 kW, remaining below the illustrative 1,000 kW import limit.
- **Solver-dependent outcomes:** no PV charging/curtailment; battery likely idle under cyclic/flat tariff.
- **Potential infeasibility:** none expected with illustrative grid limit. Reducing `maximum_import_power_kw` below 856 kW would create infeasibility in the peak interval unless battery discharge is available/allowed; no such override is included in the example.

### 3.4 `scenario_low_solar.csv`

- **Testable constraints:** low PV availability and increased grid deficit; PV allocation balance.
- **Reachable conditions:** PV is exactly 40% (round-half-up) of current `daily_input` PV; range 0–38 kW; load 380–820 kW; PV < load all hours; max deficit 784 kW.
- **Solver-dependent outcomes:** no charging/curtailment; battery likely idle under cyclic/flat tariff.
- **Potential infeasibility:** none expected under illustrative config.
- **Dependency:** if `daily_input.csv` is corrected to match `docs/05`, this profile should be regenerated deterministically from the corrected baseline.

### 3.5 `scenario_solar_surplus.csv`

- **Testable constraints:** PV serves building load first; charging only from PV surplus; no grid import while PV covers load; curtailment accounting; SOC progression.
- **Reachable conditions:** 7 surplus hours (09–15), max surplus 60 kW > 50 kW max charge; total PV surplus energy 271 kWh (sum of hourly kW values × 1 h). With illustrative battery capacity/initial SOC (75 kWh, headroom 60 kWh; η_c = 0.95), reaching the 50 kW charge limit requires SOC room; without prior discharge, headroom limits charging to less than 50 kW in early surplus hours. If the battery discharges during morning deficit hours first, a 50 kW charging interval is feasible. Cyclic SOC is feasible with midday charging and evening discharging (evening deficits are ample).
- **Solver-dependent outcomes:** actual charging magnitude, whether the 50 kW charge limit is reached, whether SOC upper bound is reached, dispatch timing and curtailment depend on objective, degradation cost, tariff, terminal SOC policy and Stage 2 tolerance. Dataset design alone does not prove the limit is exercised.
- **Potential infeasibility:** terminal SOC targets that require more stored energy than feasible surplus/charge capacity can make the model infeasible. With illustrative cyclic and default config, feasibility is expected.

### 3.6 `scenario_solar_deficit.csv`

- **Testable constraints:** PV-first allocation when PV is always insufficient; zero PV-to-battery allocation; zero PV charging and zero curtailment (PV < load in every interval); grid import supplies remaining load.
- **Reachable conditions:** PV 0–15 kW, load 380–820 kW, max deficit 808 kW (< 1,000 kW illustrative limit); no surplus hours; no PV curtailment should occur.
- **Cyclic terminal SOC behavior:** because no PV surplus exists, battery charging is zero under Solar Surplus Charging. With cyclic SOC (`SOC_24 = E0`), any positive discharge would reduce stored energy with no ability to restore it; therefore the only feasible cyclic operation is idle battery (zero charge and zero discharge). Idle battery is feasible if initial SOC is within bounds.
- **Solver-dependent outcomes:** battery discharge magnitude is not testable under cyclic policy; with an approved non-cyclic policy (for example minimum/target) and appropriate config override, battery discharge could be tested. These are validation-context limitations, not dataset errors.
- **Potential infeasibility:** a terminal SOC target above what initial/SOC limits allow or a grid limit below peak load without permitted discharge could be infeasible.

### 3.7 `scenario_battery_soc_limits.csv`

Illustrative configuration values used for the analytical check: initial SOC 75 kWh, minimum 15 kWh, maximum 135 kWh, η_c = η_d = 0.95, charge/discharge limit 50 kW, Δt = 1 hour, cyclic terminal SOC.

- **Stored-energy arithmetic:**
  - From `E0 = 75` to `E_min = 15` requires removing 60 kWh stored energy, i.e. AC discharge energy `60 × η_d = 57 kWh` (minimum two intervals due to 50 kW limit).
  - From `E_min = 15` to `E_upper = 135` requires adding 120 kWh stored energy, i.e. AC charging energy `120 / η_c = 126.32 kWh` (at least three intervals at ≤50 kW).
  - Returning from `E_upper = 135` to `E0 = 75` requires removing 60 kWh stored energy = 57 kWh AC discharge.
- **Reachable limits:** a feasible cyclic schedule exists under the illustrative config and Solar Surplus Charging:
  - Morning deficit hours (00–01) permit discharging 75 → 15 kWh (e.g. 50 kW then about 7 kW AC discharge across the two hours).
  - Total midday PV surplus energy is 365 kWh across hours 09–15 (hourly sum × 1 h); with charge limit 50 kW, the maximum available charge energy before SOC/curtailment limits is 35+50+50+50+50+47+15 = 297 kWh, enough to supply 126.32 kWh AC charging to go 15 → 135 kWh (subject to SOC upper bound; excess surplus is curtailed).
  - Evening high-load deficit hours (18–19) permit 135 → 75 kWh discharge (e.g. 50 kW then about 7 kW AC).
  - Therefore **both SOC bounds and cyclic terminal SOC are analytically reachable** under illustrative config; no inherent infeasibility is found for this profile under that config.
- **Solver-dependent outcomes:** whether an optimizing solver actually visits `E_min`, `E_upper` and the exact cyclic trajectory depends on objective, tariff, degradation cost, Stage 2 tolerance and terminal SOC policy. No solver was run in this review; this is a feasibility/design finding, not a claim that limits have already been tested.
- **Potential infeasibility:** if a target/minimum terminal SOC cannot be reached given available surplus and charge power, or if grid import limit/config prevents serving deficits, the model must report infeasible. With the illustrative cyclic config this profile is feasible at specification level.

### 3.8 `scenario_battery_power_limits.csv`

- **Reachable conditions:** maximum surplus is 75 kW and multiple intervals offer surplus ≥ 50 kW (hours 10–13); maximum deficit is 140 kW and multiple deficit intervals exceed the 50 kW discharge limit. Total surplus energy is 355 kWh; total deficit energy is 1,385 kWh.
- **Analytical reachability:** with illustrative config and cyclic SOC, a feasible trajectory can discharge at 50 kW in morning/evening deficit intervals and charge at 50 kW during midday surplus if SOC headroom is available (for example after morning discharge). Recharging from 15 to 135 kWh requires 126.32 kWh AC and is feasible using h09–h14 surplus; returning to 75 kWh requires 57 kWh AC discharge and is feasible in evening deficits. Thus both 50 kW charge and 50 kW discharge limits are analytically reachable.
- **Solver-dependent outcomes:** actual binding of the 50 kW limits, choice of charging/discharging hours, SOC endpoints and curtailment depend on solver objective/config/Stage 2 tolerance. If the battery is not discharged before the surplus period, SOC upper headroom can cause charging below 50 kW even where surplus exceeds 50 kW.
- **Potential infeasibility:** if terminal SOC requires more stored energy than available surplus permits, or if grid limit is reduced below deficit without permitted discharge; default cyclic/illustrative config is feasible at specification level.

### 3.9 `scenario_tou_tariff.csv`

- **Testable constraints:** time-varying energy tariff and objective/cost calculation; Stage 2 gating by epsilon; Solar Surplus Charging behavior under price variation.
- **Reachable conditions:** uses the solar-surplus load/PV shape (7 surplus hours, max surplus 60 kW) with tariff varying 0.20–0.85 RM/kWh: 0.20 overnight, 0.25–0.35 midday/early afternoon and up to 0.85 in evening hours 18–20. All values match the documented synthetic TOU pattern (placeholder only; not a real tariff).
- **Solver-dependent outcomes:** dispatch timing and battery cycling depend on objective, degradation cost, terminal SOC policy and epsilon; with epsilon unset, Stage 2 must not run; with epsilon explicitly configured, Stage 2 may change dispatch only within the Stage 1 cost tolerance. Dataset does not claim precomputed cost or savings.
- **Potential infeasibility:** terminal SOC target/cyclic constraints or an overly tight epsilon/solver tolerance can cause infeasibility; no default config guarantees are assumed.

### 3.10 `scenario_battery_disabled.csv`

- **Testable constraints (when `battery.enabled: false` is explicitly applied):** zero battery charge/discharge flows, `null` SOC/SOC%, no terminal SOC constraints, no SOC-0 interpretation, PV load-first with surplus PV curtailed, grid supplies deficit.
- **Reachable conditions:** uses solar-surplus profile: 7 surplus hours, max surplus 60 kW, total surplus energy 271 kWh; total deficit energy 902 kWh; all deficits < 1,000 kW illustrative limit.
- **Important test dependency:** the example config has `battery.enabled: true`. Running this dataset with the example config unchanged will exercise an enabled battery (same shape as solar surplus), not disabled-battery behavior. The override is documented in `docs/sample-data-assumptions.md`; test runner must apply it and assert `null` SOC/SOC% and zero battery flows.
- **Potential infeasibility:** none expected with illustrative grid limit; no SOC constraints apply when disabled.

---

## 4. Configuration Review

`config/system_config.example.yaml` successfully parses with PyYAML and is semantically identical to the YAML example in `docs/05-input-dataset-specification.md` §5.1 (same keys and values). No values were changed.

| Item | Review result |
|---|---|
| Documented schema consistency | **Pass** — all expected sections/keys present; values match `docs/05` example; illustrative/synthetic disclaimers present at top. |
| Timezone consistency | **Pass** — `Asia/Kuala_Lumpur` matches CSV `+08:00` convention (no DST in Malaysia). |
| Terminal SOC (`cyclic`) | **Pass** — `terminal_soc_policy: cyclic`; `terminal_soc_minimum_kwh: null` and `terminal_soc_target_kwh: null` are correct for cyclic policy and must be non-null/required only for `minimum`/`target`. |
| Battery disabled behavior | **Supported by configuration** — `battery.enabled` exists and can be set `false`; example default is `true`; disabled semantics are documented in model §8.12 and dataset spec §5.2/§8. The disabled dataset requires explicit override; see §3.10. |
| `max_ac_output_kw: null` | **Consistent with model** — means optional PV inverter AC output limit is not configured/inactive; topology-dependent inverter constraint remains disabled until verified topology/equipment exists (D-08). It must not be interpreted as a zero rating. |
| `stage2_objective_tolerance_rm: null` | **Correct no-hidden-default behavior** — ε is unset; Stage 2 must not run until explicitly configured; no numeric default inserted. |
| `validation_residual_tolerance_kw: null` | **Correct no-hidden-default behavior** — τ is unset; validation cannot be reported as passed until explicitly configured; no numeric default inserted. |
| `solver_feasibility_tolerance: null` | **Semantics not yet fully defined for implementation** — null means no solver-specific feasibility tolerance configured; docs specify solver-specific unit/semantics and separation from ε/τ, but the concrete null behavior (block solver run vs solver-specific configuration required) must be defined in Phase 07/09. Non-blocking for Phase 06; no hidden default is assumed. |
| `degradation_cost_rm_per_kwh: 0.0` | **Accepted illustrative initial-test value** — comment and docs state initial technical tests only; not evidence of zero real cycling cost; non-zero calibration deferred (D-09). |
| Solar/battery/grid values | **Illustrative only** — 100 kWp, 150 kWh, 15/75/135 kWh SOC, 50 kW limits, 0.95 efficiencies, 1000 kW import, export disabled; match approved illustrative configuration and are not actual equipment specifications. |
| `solver: highs` | **Consistent with project preference** — preferred initial solver; solver availability/installation remains Phase 09/19; no claim of installed solver. |
| Hidden epsilon/tau defaults | **None found** — both keys are `null`; no numeric default or fallback documented. |

**Configuration conclusion:** Technically consistent with V1 model and documentation; no blocking configuration issue found. `solver_feasibility_tolerance` null semantics should be clarified before solver integration.

---

## 5. Documentation Review (`docs/sample-data-assumptions.md`)

| Requirement | Result | Finding |
|---|---|---|
| List all CSV files with exact names | **Pass** | All 10 relative paths in §2 match actual `data/synthetic/` files. |
| State rounding method | **Pass (F-02 resolved)** | §4.2 now states explicit half-up `floor(x + 0.5)` for non-negative scaled values, with examples (`410 × 0.65 = 266.5 → 267`, `390 × 1.15 = 448.5 → 449`). |
| State deterministic regeneration | **Pass (F-02 resolved)** | §4.6 documents the exact command `python3 scripts/generate_synthetic_data.py` (and `--output-dir` option), standard-library-only deterministic generation, fixed timestamps and output names. |
| Hand-designed profiles and sources | **Pass** | §4.3 names the complete explicit arrays in `scripts/generate_synthetic_data.py` for each hand-designed profile; baseline arrays match `docs/05` §4. |
| Distinguish illustrative vs actual specifications | **Pass** | Strong disclaimers: all synthetic, not Wisma TNB/actual building, not actual tariff/equipment, no savings/payback claims. |
| Explain validation limits per scenario | **Pass (F-03 resolved)** | §4.5 and §5.1 document configuration overrides, testable conditions, analytically reachable limits and solver-dependent/infeasibility notes per profile. |
| Avoid real savings/performance claims | **Pass** | No savings/performance claims; states solver outputs not included and dispatch depends on later runs. |
| Baseline claim accuracy | **Pass (F-01 resolved)** | `daily_input.csv` now matches `docs/05` §4 exactly; `scenario_low_solar.csv` regenerated from corrected baseline. |

---

## 6. Inconsistencies and Recommended Corrections

| ID | Finding | Evidence | Recommended correction |
|---|---|---|---|
| **F-01 (RESOLVED 2026-12-24)** | `daily_input.csv` did not match `docs/05` §4 example; `scenario_low_solar.csv` inherited shifted baseline. | Corrected `daily_input.csv` now matches all 24 rows of `docs/05` §4 exactly; `scenario_low_solar.csv` regenerated via `floor(0.40 × corrected baseline PV + 0.5)`. | **Resolved — verify evidence in §9.** |
| **F-02 (RESOLVED 2026-12-24)** | `docs/sample-data-assumptions.md` lacked exact rounding tie-break and deterministic regeneration procedure. | `scripts/generate_synthetic_data.py` added with explicit arrays/scaling/half-up rounding; `docs/sample-data-assumptions.md` §4.2/§4.3/§4.6 updated. Repeated script runs produced byte-identical hashes. | **Resolved — verify evidence in §9.** |
| **F-03 (RESOLVED 2026-12-24)** | Per-scenario validation limitations were not fully explicit per profile. | `docs/sample-data-assumptions.md` §5.1 now provides per-profile testable/reachable/solver-dependent/infeasibility notes. | **Resolved — documentation updated.** |
| **F-04 (NON_BLOCKING)** | `solver_feasibility_tolerance: null` null semantics are not operationally defined. | Config comment and docs/05 say solver-specific semantics/unit documented separately; D-05 separates it from ε/τ; no solver integration yet. | Define in Phase 07/09 whether null blocks solver execution or is invalid until configured; document solver-specific units/semantics; never reuse ε/τ. |
| **F-05 (NON_BLOCKING)** | No dataset reaches an illustrative grid import limit of 1,000 kW; grid-limit infeasibility needs configuration override. | Max deficit across files is 856 kW (`scenario_high_load.csv`); all others lower. | Document that grid-limit-reached/infeasibility tests require an explicit `maximum_import_power_kw` override in Phase 11/16; do not claim grid-limit verification from current CSVs. |
| **F-06 (NON_BLOCKING)** | SOC/power limit reachability is analytically feasible but not verified by a solver run; `scenario_solar_surplus` reaching 50 kW charge limit requires prior discharge for SOC headroom. | See §3.5, §3.7, §3.8 arithmetic; no solver executed. | Keep as design intent; verify actual binding/limit behavior in Phase 08/11 solver tests; do not claim limits tested in Phase 06. |
| **F-07 (ACCEPTED_ASSUMPTION)** | `scenario_battery_disabled.csv` requires explicit `battery.enabled: false` override; example config default is enabled. | Config default `battery.enabled: true`; §4.5 and §5.1 document override. | Test runner must apply the override and assert disabled-battery outputs; keep documented as configuration assumption. |
| **F-08 (ACCEPTED_ASSUMPTION)** | Under cyclic SOC, `scenario_solar_deficit.csv` can only keep battery idle because no PV surplus exists to restore discharged energy. | Solar Surplus policy + cyclic `SOC_24 = E0`; no surplus all day. | Use an approved non-cyclic terminal SOC override if discharge testing is required; documented in §4.5/§5.1. |
| **F-09 (ACCEPTED_ASSUMPTION)** | `scenario_tou_tariff.csv` is a synthetic placeholder; `stage2_objective_tolerance_rm` is null so Stage 2 cannot run with example config until configured. | Tariff range 0.20–0.85 RM/kWh, synthetic; tolerance null. | Treat as synthetic tariff/configuration assumption; set explicit epsilon before Stage 2 runs; no actual tariff/savings claim. |

---

## 7. Classification Summary

### BLOCKING

- **None remaining.** F-01 and F-02 were resolved on 2026-12-24 and re-verified (see §9).

### NON_BLOCKING

- **F-04:** Define `solver_feasibility_tolerance: null` semantics in Phase 07/09.
- **F-05:** Document explicit grid-import-limit override tests in Phase 11/16.
- **F-06:** Verify SOC/power limit binding with actual solver runs in Phase 08/11.

### ACCEPTED_ASSUMPTION

- **F-07:** Battery-disabled profile requires explicit `battery.enabled: false` override.
- **F-08:** Solar-deficit profile requires non-cyclic override for discharge testing.
- **F-09:** TOU tariff is synthetic placeholder and Stage 2 requires explicit epsilon configuration.
- Illustrative configuration values and all synthetic data remain synthetic/development assumptions, not actual building specifications.

### Resolved

- **F-01:** Baseline alignment resolved.
- **F-02:** Deterministic generation/rounding documentation resolved.
- **F-03:** Per-profile validation limitation documentation resolved.

---

## 8. Recommendation on Dataset Acceptance

**Recommendation: `READY_TO_ACCEPT` — accepted by project owner on 2026-12-24; Phase 06 Completed.**

After resolving F-01 and F-02 and re-running CSV/config validation:
- `daily_input.csv` exactly matches `docs/05` §4; `scenario_low_solar.csv` is regenerated from the corrected baseline using the documented half-up formula.
- `scripts/generate_synthetic_data.py` deterministically regenerates all 10 CSV files; two consecutive runs produced byte-identical files.
- `docs/sample-data-assumptions.md` documents regeneration, exact rounding, scaling formulas, hand-designed array sources and per-profile validation limits.
- All 10 CSV files pass schema/timestamp/timezone/unit/value checks; `config/system_config.example.yaml` remains valid and unchanged.
- No mathematical-model change is needed.
- Phase 07 should start only after project owner approval of Phase 06.

---

## 9. Post-Correction Verification (2026-12-24)

Corrections applied after the initial review:

- Added deterministic generator `scripts/generate_synthetic_data.py` (Python standard library only; no network, APIs, external files or randomness).
- Corrected `data/synthetic/daily_input.csv` to match `docs/05-input-dataset-specification.md` §4 exactly (all 24 rows: timestamp, load, PV, tariff).
- Regenerated `data/synthetic/scenario_low_solar.csv` from the corrected baseline using `floor(0.40 × baseline_pv_available_kw + 0.5)`.
- Updated `docs/sample-data-assumptions.md` with exact regeneration command, formulas, half-up rounding, hand-designed array constant names, per-profile testability limitations and provenance.
- Did not modify `config/system_config.example.yaml`, `docs/04-optimization-model.md`, `docs/decision-log.md` or any source/config file outside the requested dataset/documentation/script scope.

Verification results:

| Check | Result |
|---|---|
| Script syntax (`python3 -m py_compile scripts/generate_synthetic_data.py`) | **Pass** |
| Script regeneration of all 10 CSVs | **Pass** — 10 files written to `data/synthetic/` |
| Determinism across repeated runs | **Pass** — SHA-256 hashes of all 10 files identical between two consecutive runs |
| CSV schema/record count/timestamp/timezone/units/non-negative finite values | **Pass** — 10/10 files, exactly 24 hourly records each, `+08:00`, required columns/order |
| `daily_input.csv` vs `docs/05` §4 example | **Pass** — exact row-by-row match |
| Scaled profile formulas | **Pass** — low load 0.65×, high load 1.15×, low solar 0.40×, all with `floor(x + 0.5)` |
| Scenario characteristics | **Pass** — baseline/surplus/deficit/SOC/power/TOU/battery-disabled properties verified; details in §3 |
| `config/system_config.example.yaml` | **Unchanged; YAML parse/schema still valid** |
| F-01 status | **Resolved** |
| F-02 status | **Resolved** |

No solver, Phase 07 implementation, Git commit or Git push was performed in this correction review.
