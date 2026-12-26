# Phase 11 — Independent Final Technical Review

**Document:** `docs/phase-11-final-technical-review.md`\
**Phase:** 11 — Energy Balance and Model Verification (Step 5 independent technical review)\
**Date:** 2026-12-26\
**Mode:** Review-only; no source, test, configuration, dataset or output modifications\
**Final recommendation:** `NOT_READY_TO_ACCEPT`

---

## 1. Executive Recommendation

The Phase 11 implementation substantially follows the approved design and passes all existing automated tests, including real HiGHS workflow tests. Most physical checks (`WF`, `EB`, `PV`, `SC`, `NG`, `GR`, `SOC`, `BAT`), tolerance handling, status precedence, Stage 2 cost-limit/curtailment separation and Phase 10 isolation are implemented correctly.

However, the review found a **BLOCKING verification-correctness issue** in `OBJ-01` and `OBJ-02`:

- When `processed_results` is not supplied, the implementation calculates grid/degradation costs and then reports a synthetic zero vector `[0.0] * 24` as the residual for `OBJ-01` and `OBJ-02`, yielding `PASSED` whenever `validation_residual_tolerance_rm` is configured.
- This is a **tautological self-comparison**, not independent reconciliation against a reference value. It can contribute to an overall `PASSED` report without any external reference or solver-objective comparison for those individual component checks, contrary to the design's fail-closed/status semantics and the implementation report's own admission that no external target existed.
- `OBJ-03` (primary-stage cost vs recorded solver objective), `OBJ-04` (Stage 2 primary-cost limit) and `OBJ-05` (Stage 2 curtailment objective vs recorded solver objective) are genuine independent reconciliations when their references/tolerances are present; `OBJ-01`/`OBJ-02` must not present self-comparison as independent verification.

In addition, OD-3 numeric tolerance values remain unapproved and full calibration evidence has not been collected; several required coverage/edge cases are missing; and `WF-05` is a hard-coded PASSED marker rather than runtime instrumentation.

Because a BLOCKING issue exists, plus OD-3 calibration and material test-coverage conditions remain, the final recommendation is:

**`NOT_READY_TO_ACCEPT`**

---

## 2. Reviewed Files and Method

**Implementation inspected**
- `src/optimization/model_verification.py` (2230 lines; all public types/checks)
- `src/optimization/data_validator.py` (tolerance schema validation)
- `src/optimization/optimization_model.py` (actual variables/constraints/units)
- `src/optimization/solver.py` (accepted outcomes/workflow metadata)
- `src/optimization/result_processor.py` (Phase 10 processed values/validation status)
- `src/optimization/result_exporter.py` (Phase 10 unchanged boundary/status enforcement)

**Tests inspected**
- `tests/test_optimization_constraints.py` (20 Phase 11 tests)
- Existing Phase 07–10 tests: `tests/test_data_loader.py`, `test_data_validator.py`, `test_optimization_model.py`, `test_solver.py`, `test_results.py`

**Documentation/config inspected**
- `docs/phase-11-verification-design.md`
- `docs/phase-11-implementation-report.md`
- `docs/model-verification-report.md`
- `docs/04-optimization-model.md`, `docs/05-input-dataset-specification.md`
- `docs/optimization-engine.md`, `docs/solver-configuration.md`
- `docs/phase-08-final-review.md`, `docs/phase-09-final-review.md`, `docs/phase-10-final-review.md`
- `docs/decision-log.md`, `docs/project-status.md`, `PROJECT-ROADMAP.md`, `docs/project-inventory.md`
- `config/system_config.example.yaml`

Review method: static inspection of implementation/formulas/status logic; adversarial trace of missing/null/invalid values, missing processed references, workflow outcomes, boundary conditions and dimensional units; execution of the existing full test suite without modifying files; no solver experiments beyond the existing tests.

---

## 3. Complete 41-Check Coverage Matrix

Legend: `Impl` = `src/optimization/model_verification.py`; test file is `tests/test_optimization_constraints.py` unless noted. “Positive” means a passing path asserted/executed; “Negative/boundary” lists explicit failing/mutation/boundary tests; “Missing coverage” records gaps found in this review.

| Check ID | Implementation location and formula/logic | Unit | Required tolerance | Automated test names | Positive coverage | Negative/boundary coverage | Missing coverage |
|---|---|---|---|---|---|---|---|
| `WF-01` | `_validate_eligibility` Impl:582–628 + `_evaluate_checks`:1003–1008. Rejects non-result/NO_VALID_DISPATCH/no dispatch/missing accepted handoff/mismatch; reports PASSED after pre-check. | status | None | `test_no_valid_dispatch_and_invalid_handoff_rejected`; all verification tests | Accepted Stage1/2/fallback/disabled tests | Invalid type, NO_VALID_DISPATCH, missing accepted solution | No direct report-level WF-01 FAILED path (eligibility raises instead); no invalid `valid_dispatch_available=true` with NO_VALID_DISPATCH combination test |
| `WF-02` | `_validate_eligibility` Impl:582–628 + `_evaluate_checks`:1010–1016. Outcome-to-stage mapping and accepted OPTIMAL stage result. | status | None | same as WF-01 | All accepted workflows | wrong handoff stage, non-optimal accepted stage | No report-level WF-02 FAILED path (precondition raises); no accepted model/outcome consistency test beyond handoff metadata |
| `WF-03` | `_read_model_snapshot`:489–579; precheck `verify_optimization_result`:2022–2074; normal `_evaluate_checks`:1017–1023. Missing/nonfinite variable/param/objective/loaded failure. | status | None | `test_missing_nonfinite_solution_values_failed` | Stage1/two-stage/fallback/disabled real tests | `None`, NaN, Infinity variable; NaN stage objective | No test for missing model component (as opposed to loaded value None), no test for missing optional battery param when enabled |
| `WF-04` | `_check_workflow_04`:791–883; short-circuit in verify:2078–2109; `_evaluate_checks`:1024–1025. Exact 24/T=1..24/model inputs/config/dt/param checks. | status | None (exact structural comparison) | `test_wf04_model_input_mismatch_failed` | Real/manual compliant reports | 23 intervals, modified load input | No test for mutated `delta_t_hours`, grid limit, degradation cost or battery model parameter; exact float comparison policy not separately documented in design as 0-tolerance structural check |
| `WF-05` | `_evaluate_checks`:1026–1033. Hard-coded PASSED; no runtime call counter. Test patches builder/solver externally. | calls | None | `test_no_rebuild_or_resolve_during_verification` | Prebuilt result with patched builder/solver | No real runtime failure path; check itself always PASSED | Hard-coded structural marker cannot detect future regression inside verifier; no call-count instrumentation; HIGH/MEDIUM diagnostic gap |
| `WF-06` | `_check_workflow_06`:886–935. Two-stage flags/outcomes/Stage1+2 accepted OPTIMAL/Stage2 failure null checks. | status | None | `test_wf06_wf07_two_stage_metadata_failures`; `test_two_stage_real_highs_separates_cost_limit_and_curtailment` | Real `OPTIMAL_TWO_STAGE` | `complete=False`; Stage1 fallback N/A tested | Only one flag mutation; no missing stage1/stage2 metadata, fallback flag true, failure kind/message non-null mutation tests |
| `WF-07` | `_check_workflow_07`:938–979. Two-stage Stage1 accepted/non-negative finite objective; Stage2 finite objective. | status | None | `test_wf06_wf07_two_stage_metadata_failures` | Two-stage real test | Negative Stage1 objective | No NaN/Inf Stage2 objective or missing Stage1/Stage2 metadata test; primary outcomes N/A only implicitly |
| `EB-01` | `_evaluate_checks`:1047–1058. `abs(pv_to_load + pv_to_battery + grid + discharge - load - charge)` per interval. | kW | `validation_residual_tolerance_kw` | `test_balance_pv_and_solar_surplus_mutations_fail_expected_checks`, `test_residual_boundaries_and_full_precision`, real/workflow tests | All compliant real/manual reports | Grid mutation fail; boundary 0.25/0.5/0.5001; 1e-7 precision fail/tight pass | No test for PV-to-battery omission legacy equation specifically (mutation could isolate PV-01 too), no exact boundary test for disabled battery |
| `EB-02` | `_evaluate_checks`:1143–1163. Simplified `pv_to_load+grid+discharge-load` only when SC-01 PASSED; else N/A. | kW | `validation_residual_tolerance_kw` when applicable | Implicit in compliant reports only | Implicit pass when SC-01 passes | No explicit EB-02 failure/N/A test; no mutation of simplified balance diagnostic | Missing positive explicit assertion, missing SC-01-failed → EB-02 N/A test, no diagnostic residual test |
| `PV-01` | `_evaluate_checks`:1060–1070. PV allocation equality residual. | kW | `validation_residual_tolerance_kw` | `test_balance_pv_and_solar_surplus_mutations_fail_expected_checks` | Real/manual passes | Curtailed mutation | No boundary test; mutation also may affect EB/others; no explicit N/A (always applicable) test |
| `PV-02` | `_evaluate_checks`:1071–1082. `pv_to_load - min(load, pv_available)`. | kW | `validation_residual_tolerance_kw` | same | Real/manual passes | `pv_to_load` mutation | No boundary test; no isolated PV-02 mutation that preserves other constraints |
| `PV-03` | `_evaluate_checks`:1083–1094. `max(0, pv_to_battery - max(0, pv_available-load))`. | kW | `validation_residual_tolerance_kw` | same | Surplus/charging manual pass | Surplus mutation | No boundary test; no negative PV-to-battery lower side test beyond NG-01 |
| `SC-01` | `_evaluate_checks`:1095–1102. `charge - pv_to_battery`. | kW | `validation_residual_tolerance_kw` | same | Real/manual passes | Charge mutation | No boundary test; battery-disabled fixed-zero case only implicit |
| `SC-02` | `_evaluate_checks`:1103–1122. For PVavail>=L: max(0, grid, discharge) else None/N/A. | kW | `validation_residual_tolerance_kw` | same | Surplus profile with N/A non-surplus intervals | Surplus grid mutation | No explicit no-surplus N/A test; no discharge-on-surplus mutation; no boundary test |
| `NG-01` | `_evaluate_checks`:1123–1142. Max negative violation across six flows. | kW | `validation_residual_tolerance_kw` | same | All real/manual passes | Curtailed `-1` mutation | No boundary test; no mutation for each individual flow (only curtailed) |
| `PV-04` | `_evaluate_checks`:1165–1185. Optional config limit `max_ac_output_kw`; N/A when null. | kW | `validation_residual_tolerance_kw` | `test_optional_inverter_limit_pass_and_structural_grid_export_failure`; surplus mutation test | Configured limit pass; default null N/A in disabled test | Limit violation mutation | No test for configured limit with battery-disabled or no actual violation boundary; R-07/D-08 deferred interpretation noted |
| `GR-01` | `_evaluate_checks`:1187–1195. `max(0, -grid)`. | kW | `validation_residual_tolerance_kw` | mutation test | Real/manual passes | `grid=-1` mutation | No boundary test; no negative grid with other checks isolation |
| `GR-02` | `_evaluate_checks`:1196–1207. `max(0, grid - grid_max)`. | kW | `validation_residual_tolerance_kw` | mutation test | Real/manual passes | `grid=1001` mutation | No zero-limit or exact-boundary test; no arbitrary limit override test |
| `GR-03` | `_evaluate_checks`:1208–1226. Config `export_enabled is False` and no component name containing export. | status | None | `test_optional_inverter_limit_pass_and_structural_grid_export_failure` | Normal model pass | Added `grid_export_kw` component fails | No test for config export true (validator rejects before verifier); no alternate export-like component names |
| `GR-04` | `_evaluate_checks`:1227–1253. Derived from EB-01/PV-03/SC-01 statuses and no grid-charge component names. | status | Status-derived (no own tolerance) | surplus mutation test | Compliant pass | EB-01 mutation causes FAILED | No not-run propagation test (with kw null) or explicit grid-charge component test |
| `SOC-01` | `_evaluate_checks`:1310–1329. Exact config `E_min <= E0 <= E_upper`. | kWh | None (exact config) | Implicit in enabled tests; `test_invalid_tolerance_values_rejected` only config keys not SOC | Enabled passes | No verification-layer failure test (invalid config rejected before verifier) | Missing explicit negative test/diagnostic for invalid initial SOC; disabled N/A only in disabled test |
| `SOC-02` | `_evaluate_checks`:1345–1373. Per-interval transition residual vs derived `tau_kW * dt`. | kWh | Derived from `validation_residual_tolerance_kw` | `test_derived_soc_interval_tolerance_and_state_tolerance_are_separate`, mutation test | Real/manual passes; boundary 0.25/0.5 pass, 0.5001 fail | SOC mutation; missing-kw NOT_RUN | No multi-interval discharge/charge efficiency boundary fixture; no disabled N/A explicit assertion in this test (covered in disabled test) |
| `SOC-03` | `_evaluate_checks`:1374–1387. Bound violations against `E_min/E_upper`. | kWh | `validation_residual_tolerance_kwh` | battery mutation test; missing-tolerance test | Real/manual passes | `SOC=136` out-of-bounds mutation; null state key NOT_RUN | No boundary tests (below/equal/above state tolerance with in-bound values), no zero-width bounds test |
| `BAT-01` | `_evaluate_checks`:1388–1396. `max(0, charge - max_charge*mode)`. | kW | `validation_residual_tolerance_kw` | battery mutation test | Real/manual passes | `charge=1` with mode=0 fails | No boundary test; mutation also changes balance; no mode=1 charge-limit boundary |
| `BAT-02` | `_evaluate_checks`:1397–1408. `max(0, discharge - max_discharge*(1-mode))`. | kW | `validation_residual_tolerance_kw` | battery mutation test | Real/manual passes | `discharge=60` with mode=0 fails | No mode=1 discharge-limit test/boundary; mutation also affects balance |
| `BAT-03` | `_evaluate_checks`:1409–1429. Exact `min(abs(y), abs(1-y)) == 0`. | dimensionless | Exact 0 (no key) | battery mutation test | Real/manual passes | `mode=0.5` fails | No test with tiny fractional mode; no test confirming no dimensionless tolerance key |
| `BAT-04` | `_evaluate_checks`:1430–1438. `min(charge, discharge)`. | kW | `validation_residual_tolerance_kw` | battery mutation test | Real/manual passes | Both flows positive with mode=0.5 fails | No exact boundary/one-flow-zero test; mutation may also fail BAT-01/02/03 |
| `BAT-05` | `_evaluate_checks`:1439–1460. Cyclic/target abs residual; minimum max violation; terminal residual only at N. | kWh | `validation_residual_tolerance_kwh` | battery mutation test; derived/state separation; real cyclic tests | Cyclic real/manual pass | Cyclic final SOC+0.2 fails; missing-state-key NOT_RUN | **No minimum or target terminal-policy tests**; no boundary test; no invalid/contradictory policy test at verifier (validator owns config rejection) |
| `BAT-06` | `_evaluate_checks`:1265–1281. Disabled flows fixed-zero check vs kw. | kW | `validation_residual_tolerance_kw` | disabled mutation test; real disabled test | Disabled real pass | `pv_to_battery=0.5` mutation fails; null kw NOT_RUN tested generally | No boundary test; no enabled N/A explicit assertion in that test (other tests implicit) |
| `BAT-07` | `_evaluate_checks`:1282–1308. Component absence flags and processed SOC null check. | status | None | disabled real test; disabled null-reporting failure test | Disabled real pass | Processed non-null SOC fails | No test where disabled model has extra SOC/mode/terminal component; no test with absent processed results explicitly |
| `OBJ-01` | `_evaluate_checks`:1476–1528. Grid cost formula; without processed_results reports `[0.0]*24` and PASSED; with processed compares interval/summary grid costs. | RM | `validation_residual_tolerance_rm` | `test_all_check_ids...` (overall PASSED without processed); `test_primary_cost_reconciliation...` (processed pass/mismatch) | Processed match passes; formula calculation in all tests | Processed grid-cost mutation fails; **no negative test for absent processed reference (it is treated as PASSED zero)** | **BLOCKING F-01:** no processed reference → tautological zero residual/PASSED; summary comparison folded into last interval residual; no boundary test; malformed summary crash risk |
| `OBJ-02` | `_evaluate_checks`:1529–1581. Degradation cost formula; same zero-tautology behavior without processed; processed interval/summary comparison otherwise. | RM | `validation_residual_tolerance_rm` | same as OBJ-01 (degradation processed mismatch not separately tested; positive via processed test) | Processed match passes | Processed mutation not isolated for degradation; absent processed tautology | **BLOCKING F-01:** same tautological zero/PASSED; no dedicated degradation mismatch test; no boundary test |
| `OBJ-03` | `_evaluate_checks`:1583–1641. Primary-stage `abs(Z_primary_calc - stage1.objective_value)` plus optional processed total comparison; two-stage N/A. | RM | `validation_residual_tolerance_rm` | `test_primary_cost_reconciliation...`; `test_stage1_fallback_real_highs_passed` | Stage1/fallback passes | Objective +1 mutation fails; two-stage N/A tested | No missing/nonfinite Stage1 objective report test (WF-03 covers accepted stage objective); no boundary test; scalar `failed_intervals=(time_indices[0],)` not per-interval |
| `OBJ-04` | `_evaluate_checks`:1643–1687. `max(0, Z2_primary_calc - (Z1_stage1_opt + epsilon_rm))`; two-stage only. | RM | `validation_residual_tolerance_rm`; epsilon sets limit | `test_two_stage_real_highs_separates_cost_limit_and_curtailment` | Real two-stage pass | Stage1 optimum lowered -1 fails; OBJ-05 still passes | No exact epsilon boundary test; no invalid/missing epsilon metadata test; no RM null test for two-stage specifically (general missing key test Stage1) |
| `OBJ-05` | `_evaluate_checks`:1689–1729. `abs(sum(pv_curtailed*dt) - stage2.objective_value)`; two-stage only. | kWh | `validation_residual_tolerance_kwh_aggregate` | `test_two_stage_real_highs_separates_cost_limit_and_curtailment` | Real two-stage pass | Stage2 objective +1 fails; OBJ-04 still passes | No boundary test; no missing/invalid Stage2 objective report test (WF-07 covers some); no cross-unit confusion assertion at report level |
| `OBJ-06` | `_evaluate_checks`:1731–1747. Structural allowed cost keys subset; independent formula scope. | status | None | `test_primary_cost_reconciliation_and_processed_output_checks` | Normal/processed pass | Extra `demand_charge` key fails | No test for non-mapping cost_rm; no test with processed absent explicit |
| `EA-01` | `_evaluate_checks`:1759–1801. Optional processed summary load/PV totals; N/A without processed; agg tolerance. | kWh | `validation_residual_tolerance_kwh_aggregate` | `test_primary_cost_reconciliation...` | Processed match pass; N/A without processed asserted in `test_all_check_ids...` | Summary load +1 fails | No boundary test; no missing summary key test; residuals tuple length 2 not interval-aligned; failed index `(1,)` |
| `EA-02` | `_evaluate_checks`:1803–1812. Daily PV allocation energy sum residual. | kWh | `validation_residual_tolerance_kwh_aggregate` | `test_daily_aggregate_energy_mutations_fail`; missing-agg test | Real/manual passes | Curtailed mutation; null agg NOT_RUN | No boundary test; scalar residual tuple `(value,)` and time `(1,)` not 24 intervals; no explicit horizon-scale test |
| `EA-03` | `_evaluate_checks`:1813–1829. Daily electrical energy balance sum residual. | kWh | `validation_residual_tolerance_kwh_aggregate` | same | Real/manual passes | Grid mutation; null agg NOT_RUN | No boundary test; scalar/horizon labeling weakness |
| `EA-04` | `_evaluate_checks`:1830–1851. Daily battery energy transition residual; disabled N/A. | kWh | `validation_residual_tolerance_kwh_aggregate` | same; disabled real test | Enabled real/manual pass; disabled N/A test | Final SOC 76 mutation fails; null agg NOT_RUN | No boundary test; no min/target policy aggregate test; scalar label `(1,)` |
| `EA-05` | `_evaluate_checks`:1853–1874 + `_check_output_reconciliation`:1881–2002. Optional processed interval/summary full-precision reconciliation; N/A without processed; mixed tolerances. | mixed (kW/kWh/RM + % converted) | `kw` + `kwh_state` (enabled) + `kwh_aggregate` + `rm` | `test_primary_cost_reconciliation_and_processed_output_checks`; disabled null-reporting test | Processed match pass; disabled null pass | Grid cost mismatch, summary energy mismatch, validation_status changed fail | `unit="mixed"` and no numeric residuals/max; no boundary tests; missing summary dict keys may crash on non-mapping `cost_rm`; no timestamp/processed-count boundary variants beyond pass |

---

## 4. Objective and Cost Verification Assessment

### 4.1 Per-check evaluation

| Check | Independently recalculated quantity | Formula | Unit | Recorded solver/workflow reference | Residual calculation | Tolerance | Status when reference/processed unavailable |
|---|---|---|---|---|---|---|---|
| `OBJ-01` | Grid energy cost per interval and total | `Cgrid_t = tariff_t * grid_import_t * delta_t`; total sum | RM | When supplied: Phase 10 `processed_results.intervals[i].grid_cost_rm` and `summary.cost_rm.grid_import`. **No solver metadata reference for component grid cost.** | With processed: `abs(calc - processed)` per interval and summary diff folded into last interval. **Without processed: `[0.0] * n` self-consistency residual.** | `validation_residual_tolerance_rm` | **Current: `PASSED` with `[0.0]` if τ_RM configured — tautological and incorrect.** Should be `NOT_RUN` (missing external reference) or owner-approved optional `NOT_APPLICABLE` not PASSED. |
| `OBJ-02` | Battery degradation cost per interval and total | `Cdeg_t = C_deg * (charge_t + discharge_t) * delta_t`; total sum | RM | When supplied: Phase 10 `processed_results.intervals[i].battery_degradation_cost_rm` and `summary.cost_rm.battery_degradation`. **No solver metadata reference for component degradation cost.** | With processed: interval diffs + summary diff folded into last interval. **Without processed: `[0.0] * n`.** | `validation_residual_tolerance_rm` | **Current: `PASSED` with `[0.0]` if τ_RM configured — tautological and incorrect.** Should be `NOT_RUN` or explicit optional N/A, never zero/PASSED. |
| `OBJ-03` | Primary operating cost (grid + degradation) on primary-stage accepted dispatch | `sum(grid_cost_t + degradation_cost_t)` | RM | Recorded `solve_result.stage1.objective_value` for `STAGE1_ONLY_STAGE2_NOT_CONFIGURED` / `STAGE1_FALLBACK`; optional processed summary total also checked | `max(abs(Zcalc - stage1.objective_value), optional processed total diff)` scalar | `validation_residual_tolerance_rm` | `NOT_RUN` if τ_RM null; `NOT_APPLICABLE` for `OPTIMAL_TWO_STAGE` (no primary-cost solver objective; Stage 2 objective is curtailment) |
| `OBJ-04` | Stage 2 primary operating cost from accepted Stage 2 dispatch | `Z2_primary_calc = sum(grid_cost + degradation_cost)` on Stage 2 dispatch | RM | Recorded Stage 1 optimum `solve_result.stage1.objective_value`; $\epsilon$ limit from config | `max(0, Z2_primary_calc - (Z1_stage1_opt + epsilon_rm))` scalar | `validation_residual_tolerance_rm` for residual; ε is constraint limit only | `NOT_RUN` if τ_RM null or epsilon/Stage 1 objective missing/invalid; `NOT_APPLICABLE` if not two-stage |
| `OBJ-05` | Stage 2 curtailment objective energy | `sum(pv_curtailed_t * delta_t)` | kWh | Recorded solver objective `solve_result.stage2.objective_value` [kWh] | `abs(Z2_curtail_calc - stage2.objective_value)` scalar | `validation_residual_tolerance_kwh_aggregate` | `NOT_RUN` if aggregate tolerance null or Stage 2 objective missing/invalid; `NOT_APPLICABLE` if not two-stage |

### 4.2 OBJ-01/OBJ-02 finding

**Confirmed tautology:** In `model_verification.py:1476–1486` and `1529–1539`, when `processed_results is None`, the implementation passes `[0.0] * n` to `_numeric_check` for `OBJ-01`/`OBJ-02`. If `validation_residual_tolerance_rm` is configured, `_numeric_check` marks both checks `PASSED` with maximum residual `0.0`; if τ_RM is null they are `NOT_RUN`. The residual is calculated from no comparison at all (zero vector), not from a comparison between independently recomputed cost and any reference value.

This is not a genuine independent reconciliation:
- `OBJ-01`/`OBJ-02` must not report `PASSED` or zero residual without a reference value.
- An overall `PASSED` report with no `processed_results` currently includes `OBJ-01`/`OBJ-02` `PASSED` despite no component-cost reconciliation; this can mislead consumers/calibration that grid/degradation cost components were independently verified.
- The independent total-cost reconciliation for primary-stage outcomes is `OBJ-03` (vs recorded solver objective), and for Stage 2 is `OBJ-04`/`OBJ-05`; those are meaningful checks, but do not make tautological `OBJ-01`/`OBJ-02` acceptable.
- The current test suite's Stage 1 real test (`test_all_check_ids_and_stage1_only_real_highs_passes`) verifies overall `PASSED` without `processed_results`; it does not assert or guard against `OBJ-01`/`OBJ-02` zero-residual semantics. `test_primary_cost_reconciliation_and_processed_output_checks` exercises processed comparison, but the no-processed path remains a false PASS.

**Required semantics recommendation (do not implement in this review):**
- When `processed_results is None`: `OBJ-01`/`OBJ-02` should be `NOT_RUN` with diagnostic “no processed interval/summary reference supplied for component cost reconciliation” (fail-closed), which forces overall `NOT_RUN` under the approved precedence. If the owner instead decides these component checks are optional informational checks when no processed output exists, they must be explicitly `NOT_APPLICABLE` (not `PASSED`, not zero residual) and excluded from required-check PASS logic only by explicit design/owner approval; `OBJ-03`/`OBJ-04`/`OBJ-05` remain required independent objective checks.
- When `processed_results` is supplied: retain interval/summary comparisons; use explicit per-interval residuals plus clearly reported summary residual (avoid mixing a scalar summary difference into the last interval slot; report separate scalar field/diagnostic or add a structured summary-level residual).

---

## 5. Workflow, Tolerance, Status and Scope Assessment

### 5.1 Workflow correctness

- `NO_VALID_DISPATCH`: `_validate_eligibility` raises `VerificationEligibilityError`; no PASSED report; tested.
- `OPTIMAL_TWO_STAGE`: accepted solution is Stage 2 model; `WF-06` checks flags/stages; `OBJ-03` N/A; `OBJ-04` uses Stage 2 recalculated primary cost vs recorded Stage 1 objective + epsilon; `OBJ-05` uses Stage 2 curtailment objective vs recorded Stage 2 objective; tested with real HiGHS and mutated metadata.
- `STAGE1_ONLY_STAGE2_NOT_CONFIGURED`: accepted solution is Stage 1 model; `OBJ-03` reconciles primary cost vs recorded Stage 1 objective; Stage 2 checks N/A; real HiGHS test passes.
- `STAGE1_FALLBACK`: accepted solution is Stage 1 model; Stage 2 checks N/A; real Stage 1 fallback test passes; `solver.py` unchanged.
- **Limitation correctly documented:** Stage 1 dispatch feasibility/objective is not independently recomputed in two-stage workflows; `Z1_stage1_opt` is recorded metadata only. No false claim found in implementation/report; diagnostic says so.

### 5.2 Tolerance and numerical correctness

- Four verification keys supported and validated optional finite non-negative or null; invalid/negative/nonfinite/string/bool rejected (`test_invalid_tolerance_values_rejected`).
- Missing/null/omitted: dependent checks `NOT_RUN`; non-dependent checks execute; overall `NOT_RUN`; no hidden default; no solver-tolerance/ε substitution; `SOC-02` derived `tau_kW * delta_t`; state `validation_residual_tolerance_kwh`; aggregate `validation_residual_tolerance_kwh_aggregate`; RM `validation_residual_tolerance_rm`. Tested individually.
- Dimensional separation: kW/kWh/RM kept distinct except `EA-05` mixed-unit report (`unit="mixed"` no numeric max) and percentage conversion in EA-05 using `state_tol / nominal_capacity * 100`; reasonable dimension conversion but undocumented in design matrix.
- Exact boundary behavior tested only for `EB-01` (0.25/0.5/0.5001) and `SOC-02` (0.25/0.5/0.5001); full precision 1e-7 residual test exists. Other numeric checks are mutation-tested with large deltas, not exact boundaries.
- Solver feasibility tolerance and Stage 2 epsilon are separated from verification tolerances in code; epsilon used only in `OBJ-04` limit; `OBJ-05` uses kWh; no epsilon-as-τ substitution found.
- No rounding before verification; snapshot reads full values; report residuals full precision; Phase 10 rounding not used.
- **Potential robustness gap:** several processed-summary accesses assume mapping types (`summary.get("cost_rm", {}).get(...)`, `summary.get("energy_kwh", {})`); malformed processed objects with `cost_rm=None` or non-mapping `energy_kwh` may raise `AttributeError`/`TypeError` instead of producing a `FAILED`/`NOT_RUN` check result. Not tested.
- **Scalar/interval metadata:** `OBJ-03`/`OBJ-04`/`OBJ-05`/`EA-01` report scalar residuals with synthetic `failed_intervals=(1,)`/`(time_indices[0],)` rather than interval-aligned residuals; `EA-02`/`EA-03`/`EA-04` use `(1,)` for daily scalar residuals; `EA-05` has `residuals=None`/`max=None` with unit `"mixed"`. This is mostly diagnostic/reporting weakness, not arithmetic error.

### 5.3 Overall status correctness

- `_base_report`: any `FAILED` → `FAILED`; else any `NOT_RUN` → `NOT_RUN`; else `PASSED`. `NOT_APPLICABLE` ignored, does not block PASSED. Tested for missing tolerances, workflows, mutations, eligibility failures.
- Missing solution values/nonfinite values produce `WF-03` FAILED with other checks `NOT_RUN`; overall FAILED. Tested.
- Battery disabled: SOC/mode/terminal and related checks N/A; BAT-06/BAT-07 structural/fixed-zero checks run; real disabled HiGHS test passes; `null` SOC not interpreted as 0% in verifier. Tested.
- **Caveat:** because `OBJ-01`/`OBJ-02` return tautological `PASSED` without processed results, a report can be `PASSED` under configured test tolerances even though those component-cost checks did not compare against any reference; this is the BLOCKING F-01 status issue.

### 5.4 Physical/mathematical scope

- Module/report diagnostics explicitly state mathematical verification only, no physical engineering validation, topology/inverter verification or real-world savings claim.
- R-07 and D-08 remain deferred; `PV-04` only mathematical conditional check; no claim of physical AC bus/inverter/meter validation found.
- Phase 10 `validation_status="not_validated"` unchanged; Phase 10 exporter/processor untouched; Phase 11 report separate; `EA-05` explicitly fails if processed summary validation_status != `"not_validated"`. Good.
- No Phase 12 work found.

---

## 6. Test Evidence

Exact command run during this review (no files modified):

```bash
.venv/bin/python -m unittest discover -s tests -v
```

Result:

```text
Ran 117 tests in 4.741s
OK
```

- Total: 117; Passed: 117; Failed: 0; Skipped: 0.
- Contains all existing Phase 07–10 tests plus 20 Phase 11 tests in `tests/test_optimization_constraints.py`.
- Pyomo warnings `W1001`/`W1002` appear from intentional negative/out-of-domain mutation assignments in tests (`pv_curtailed=-1`, `grid=-1`, `SOC=136`, `battery_mode=0.5`, disabled fixed var `0.5`, NaN variable); warnings do not fail tests. They are expected from adversarial mutations but add noise to test output.
- Tests use test-only numeric tolerance constants (`TEST_TOL_KW=1e-5`, etc.) in test config copies; production/example config remains null; no OD-3 values approved.
- No solver experiments were run beyond the existing automated suite; `data/output/` not modified.

---

## 7. Findings by Severity

### BLOCKING

- **F-01 — `OBJ-01` and `OBJ-02` tautological zero residual/PASSED without processed results.**\
  Files/functions: `src/optimization/model_verification.py` `_evaluate_checks` lines 1476–1486 (`OBJ-01`) and 1529–1539 (`OBJ-02`).\
  Evidence: passes `[0.0] * n` to `_numeric_check`, which returns `PASSED` with maximum residual `0.0` whenever `τ_RM` is configured. The implementation report explicitly acknowledges “zero self-consistency residuals” and “no external target”; test suite asserts overall `PASSED` without processed results and does not reject this behavior. `OBJ-03`/`OBJ-04`/`OBJ-05` are separate genuine solver-objective checks, but do not justify tautological `PASSED` for `OBJ-01`/`OBJ-02`.\
  Impact: false claim of independent grid/degradation cost verification; can contribute to overall `PASSED`; violates fail-closed reference-availability semantics and independent verification principle.\
  Required action: change no-processed semantics to `NOT_RUN` (fail-closed) or explicit owner-approved optional `NOT_APPLICABLE` (never zero-residual `PASSED`), and update tests to assert this; retain processed-output reconciliation only when reference supplied.

### HIGH

- None beyond the BLOCKING finding; no other mathematical/status defect found.

### MEDIUM

- **F-02 — Missing terminal SOC policy and broad boundary coverage.**\
  `BAT-05` is only tested for cyclic policy; no verifier tests for `minimum` or `target` terminal policies, and no test for invalid/contradictory policy at verification boundary. Exact below/equal/above tolerance boundary tests exist only for `EB-01` and `SOC-02`; other kW/kWh/RM checks rely on large mutations rather than exact boundary checks, and there are no boundary tests for `OBJ-04` epsilon limit, `OBJ-05`, `EA-*`, or state tolerance (`SOC-03`/`BAT-05`). Also no explicit `EB-02` N/A/when SC-01 fails test, no explicit `SC-02` no-surplus N/A test, no `SOC-01` verification-layer failure test, no `WF-06/WF-07` missing Stage1/Stage2 metadata/NaN Stage2 objective tests.\
  Impact: material coverage gap for required terminal policies and numerical boundary behavior; not currently demonstrated by mutation tests alone.

- **F-03 — `WF-05` is a hard-coded PASSED marker, not runtime verification instrumentation.**\
  File/function: `_evaluate_checks` lines 1026–1033. Evidence: check always returns PASSED with unit `calls`, residual `None`; test patch of builder/solver detects current implementation behavior externally, but the report itself has no call counter/guard. A future change introducing a builder/solver call would still report `WF-05` PASSED unless the test catches it.\
  Impact: `WF-05` verification claim is not enforced at runtime; diagnostic/verification weakness.

- **F-04 — Malformed processed results and diagnostic metadata weaknesses.**\
  File/functions: `OBJ-01` lines 1513–1518, `OBJ-02` lines 1566–1571, `OBJ-03` lines 1622–1630, `EA-01` lines 1776–1788, `_check_output_reconciliation` lines 1970–1996. Evidence: if `processed_results.summary["cost_rm"]` is `None`/non-mapping, `.get` access can raise AttributeError rather than a `FAILED`/`NOT_RUN` check result; `EA-05` reports unit `"mixed"` and `residuals=None`/`maximum_absolute_residual=None`; scalar checks use artificial interval index `1`/`time_indices[0]` in `failed_intervals`; `EA-01` has two residuals but failed index `(1,)`.\
  Impact: malformed processed inputs may crash instead of producing structured report; diagnostics are less traceable to actual intervals; not a math error in normal path.

### LOW

- **F-05 — Example configuration vs docs/05 tolerance snippet mismatch.** `docs/05` now documents four new tolerance keys; `config/system_config.example.yaml` still contains only `validation_residual_tolerance_kw` (no new keys). Missing keys are treated as unset/null by validator, so behavior is fail-closed, but template/docs are not aligned (no numeric values should be added without OD-3 approval; optional null keys could be aligned separately).
- **F-06 — Test output warnings from intentional out-of-domain mutations.** `W1001`/`W1002` warnings clutter output; mutations are intentional for negative checks; no failure. Could assign through custom snapshot/mock or suppress intentionally documented warnings (not mandatory).
- **F-07 — Timing/documentation minor inconsistency.** `docs/phase-11-implementation-report.md`/`docs/model-verification-report.md` record prior test timing `4.947s`; review run recorded `4.741s`. Test counts/results match (117 passed); timing differences are expected run variance, not a defect.

---

## 8. Required Corrective Actions

1. **Fix F-01 (BLOCKING) before acceptance:** Remove zero self-consistency residuals for `OBJ-01`/`OBJ-02` without processed results. Make them `NOT_RUN` by default (missing required reference) with clear diagnostic; or, only with explicit owner design approval, `NOT_APPLICABLE` optional checks excluded from required PASS aggregation — never `PASSED`/zero residual. Preserve meaningful `OBJ-03`, `OBJ-04`, `OBJ-05` solver-objective/limit checks. Add tests asserting no-processed behavior and processed mismatch isolation for both grid and degradation costs.
2. **Add missing verification tests (F-02):**
   - `BAT-05` minimum and target terminal policies (pass/fail/missing state tolerance); cyclic boundary cases.
   - Exact below/equal/above boundary tests for kW (`EB-01` already), state kWh (`SOC-03`), aggregate kWh (`EA-02`/`EA-03`/`EA-04`, `OBJ-05`), RM (`OBJ-03`, `OBJ-04` including epsilon limit), and derived `SOC-02` boundary (already).
   - `EB-02` pass/N/A when SC-01 fails; `SC-02` no-surplus N/A; `SOC-01` failure handling; `WF-06`/`WF-07` missing/NaN metadata; `BAT-07` extra component presence; failed `BAT-03`/`BAT-04` isolated boundary; `OBJ-06` malformed summary.
   - Malformed processed-results mapping tests and explicit residual/interval reporting tests for scalar checks (`OBJ-*`, `EA-01`).
3. **Strengthen runtime evidence for `WF-05` (F-03)** or document it as an architectural assertion (not runtime instrumentation); preferably instrument call counts/no-call guard inside verification path without rebuilding.
4. **Harden malformed processed-result handling (F-04)** to return structured `FAILED`/`NOT_RUN` checks (not uncaught exceptions) and make scalar/aggregate residual/failed-interval metadata unambiguous; `EA-05` should state applicable unit tolerances in diagnostics.
5. **Sync example config/docs for new keys (F-05)** with null/unset values only; no numeric values without OD-3 approval.
6. **Complete OD-3 calibration (see §9)** and obtain owner-approved numeric values before any `PASSED` verification report or Phase 11 acceptance.

---

## 9. OD-3 Calibration Readiness Assessment

**Status: NOT READY for numeric tolerance recommendation/approval.**

What is ready:
- Required tolerance keys and fail-closed null/omitted handling are implemented and tested (including invalid/negative/non-finite rejection).
- Unit separation and derived/state/aggregate policy are implemented; mutation tests and two boundary tests provide initial evidence that violations above tolerance fail and exact boundary semantics work for `EB-01`/`SOC-02`.
- Real HiGHS integration tests exist for Stage1-only, two-stage, fallback and disabled battery (with test-only tolerance constants).

What is missing before OD-3 values can be recommended:
1. **Fix F-01 first:** calibration of `τ_RM` and overall PASSED semantics must not treat tautological `OBJ-01`/`OBJ-02` PASS as cost-verification evidence.
2. **Calibration evidence package not yet produced:** no documented residual distributions/statistics (min/median/p95/max) across representative existing synthetic profiles/configs; no recorded solver feasibility metadata/version matrix for calibration; no horizon-scaling residual analysis for aggregate kWh key; no systematic floating-point/solver feasibility analysis; no full boundary/mutation evidence across all 41 checks (especially terminal min/target, state/aggregate/RM boundaries, `OBJ-04` epsilon separation).
3. **Test tolerances are arbitrary fixtures only:** constants `1e-5`, `1e-4` in tests are not candidate production values and have no calibration rationale/headroom analysis; test-only passed results must not be used as OD-3 approval evidence.
4. **Owner approval/configuration absent:** all four verification tolerance keys remain unset/null in project configuration; no owner-approved numeric values, no documented review triggers (dataset/config/solver/Δt changes).

OD-3 process required before any `PASSED` or acceptance: fix F-01; collect calibration evidence per `docs/phase-11-verification-design.md` §7.6 across representative scenarios and real HiGHS runs; document candidate values with rationale/headroom and violation detectability; obtain explicit owner approval/configuration; re-run evidence tests with approved values; record approval/scope/review triggers.

---

## 10. Final Recommendation

**`NOT_READY_TO_ACCEPT`**

Reasons:
1. **BLOCKING F-01:** `OBJ-01`/`OBJ-02` test tautological zero residual/PASSED without processed results — must be corrected before the verification layer can be trusted as independent/fail-closed.
2. **MEDIUM coverage/diagnostic gaps:** terminal min/target policies and broad exact-boundary tests missing; `WF-05` hard-coded; malformed processed-result handling/diagnostics weaknesses.
3. **OD-3 calibration not approved/not ready:** no numeric tolerance values are approved; calibration evidence package remains outstanding; no `PASSED` result or Phase 11 acceptance may be claimed until corrected and approved.

After F-01 support is corrected, required tests/coverage added and OD-3 evidence/approval completed, the implementation could be re-reviewed for `READY_TO_ACCEPT_WITH_CONDITIONS`/`READY_TO_ACCEPT`. Phase 11 is **not accepted or closed**; Phase 12 must not start; R-07 and D-08 remain deferred; no source, tests, configuration, datasets or outputs were modified during this review.
