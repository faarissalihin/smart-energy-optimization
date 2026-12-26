# Phase 11 — Step 9 OD-3 Protocol Remediation Report

**Document:** `docs/phase-11-step-9-remediation-report.md`\
**Phase:** 11 — Energy Balance and Model Verification (Step 9 documentation-only remediation of Step 8 protocol findings)\
**Date:** 2026-12-26\
**Mode:** Documentation-only remediation; no calibration executed\
**Related:** `docs/phase-11-od3-calibration-protocol.md`, `docs/phase-11-step-8-independent-review.md`, `docs/phase-11-verification-design.md`, `docs/phase-11-step-6g-final-independent-review.md`, `docs/phase-11-implementation-report.md`, `docs/model-verification-report.md`

---

## 1. Files Modified

### Modified
- `docs/phase-11-od3-calibration-protocol.md`
  - Added explicit EA-05 mapping under §§2.1–2.3 (in addition to existing §2.4 total operating cost mapping).
  - Added exact combined residual maximum rules for `OBJ-01`, `OBJ-02`, `OBJ-03` and `EA-01`.
  - Corrected evidence-matrix item 1 citations and item 3 current test-scope claims; added evidence-level column and corrected/added residual-capture, timestamp/interval and grid-import clarifications.
  - Replaced/expanded §6 with a six-category uncertainty-separation matrix and subsections for solver numerical, floating-point/decimal, measurement/input/timestamp/interval, and model/physical-system uncertainty, including the critical rule against absorbing model/physical mismatch into τ.
  - Clarified calibration-only residual-capture harness prerequisite with null production OD-3 keys; ordinary software tests remain null-key/test-fixture based.
  - Clarified grid import as optional supporting evidence for scenario execution and required only when validating metered boundary/tariff/cost behavior; distinguished model-required scenario inputs from independently measured evidence.
  - Clarified governance evidence-package completeness/archive/reviewer-independence expectations.
- `docs/phase-11-verification-design.md`
  - Corrected §7.6.2 dataset ID/type/classification wording to distinguish synthetic software/method validation from approved real-building production calibration evidence.
  - Corrected §7.6.3 representative operating scales to state synthetic-only records do not establish production calibration evidence; real-building operational data and engineering/meter metadata are required for production calibration.
  - Qualified synthetic scale/boundary/real-HiGHS wording in §§7.6.5–7.6.6 as software/methodology evidence only, not a substitute for real-building production evidence.
  - Updated §7.6.7 evidence package to include uncertainty-separation analysis, approved real-building provenance/confidentiality and engineering-validation approvals/limitations; synthetic-only evidence insufficient for production approval.
  - No approved mathematical equations or OD-1/OD-2/OD-3 owner decisions were changed.

### Created
- `docs/phase-11-step-9-remediation-report.md` — this report.

### Inspected and preserved unchanged
- `docs/phase-11-step-8-independent-review.md` — retained as historical independent review record; its findings were not rewritten or erased.
- `docs/phase-11-step-6g-final-independent-review.md` — retained as historical independent review record.
- `docs/phase-11-implementation-report.md`, `docs/model-verification-report.md` — checked for consistency; no changes required.
- `config/system_config.example.yaml` — all four OD-3 keys remain present and `null`; no numeric tolerance values changed.
- `src/optimization/model_verification.py`, `tests/test_optimization_constraints.py`, other source/tests, `config/system_config.yaml`, datasets and optimization outputs — unchanged.

---

## 2. Step 8 Finding Resolution Summary

| Step 8 finding | Status | Resolution in this step |
|---|---|---|
| **MEDIUM-01** Model and physical-system uncertainty not explicitly separated/handled | **RESOLVED** | Added §6.1 structured six-category uncertainty-separation table covering solver numerical, floating-point/decimal, meter/measurement, input/timestamp/interval, model-structure assumptions and physical-system/engineering uncertainty. Each row states source, representation in V1 model, required evidence, whether it affects numerical verification/physical validation/both, and required action before approval. Added explicit model assumptions (common AC bus, AC-side degradation basis, constant efficiencies, unmodelled losses, weather/aging/equipment performance, inverter/meter boundaries, billing/tariff scope) in §6.1/§6.5. Added critical separation rule: do not absorb model-structure mismatch or physical-system uncertainty into numerical verification tolerances; unverified assumptions remain explicit limitations or require engineering validation/owner approval. |
| **MEDIUM-02** Cross-document synthetic-calibration contradiction | **RESOLVED** | Updated `docs/phase-11-verification-design.md` §7.6.2/§7.6.3/§7.6.5/§7.6.6/§7.6.7 to distinguish synthetic software/methodology/boundary-validation evidence from required approved real-building production calibration data and engineering/meter metadata. Synthetic-only records explicitly insufficient for production OD-3 value approval. Historical/approved OD decisions untouched. |
| **MEDIUM-03** Evidence accuracy (overstated test coverage/citations) | **RESOLVED** | Corrected protocol evidence matrix item 1 to cite `docs/solver-configuration.md`/`requirements.txt` (with actual verified versions; `docs/requirements.md` is requirement history only). Corrected item 3 to state actual Phase 11 real-HiGHS test coverage: `daily_input.csv` (Stage 1-only/fallback), `scenario_solar_surplus.csv` (two-stage optimal), `scenario_battery_disabled.csv` (disabled battery); explicitly notes `scenario_solar_deficit.csv`/`scenario_tou_tariff.csv` are not currently covered by Phase 11 real-HiGHS tests and remain scenarios to collect/validate. Added residual-capture prerequisite note in item 4 and current-coverage wording in item 12. |
| **LOW-01** EA-05 tolerance mapping incomplete | **RESOLVED** | Added `EA-05` bullets under §2.1 (τ_kW for processed interval power fields), §2.2 (τ_kWh,state for processed interval SOC/SOC% and summary SOC endpoints, enabled battery; disabled null), §2.3 (τ_kWh,aggregate for summary energy fields including `pv_energy_utilized`), retaining §2.4 (τ_RM for `cost_rm.total_operating`); all note `unit="status"` and no mixed-unit numeric residual. |
| **LOW-02** Combined residual max rules not explicit | **RESOLVED** | Added explicit rules: OBJ-01/02 `maximum_absolute_residual = max(max_t |Ccalc_t - processed_t|, |sum Ccalc - summary|)` with both comparisons <= τ_RM and genuine interval failed indices only; OBJ-03 `max(|Z_primary_calc - stage1.objective_value|, |Z_primary_calc - summary.cost_rm.total_operating|)` when processed supplied; EA-01 `max(r_load, r_pv)` with both <= τ_kWh,aggregate; OBJ-04 scalar no interval tuple. |
| **LOW-03** Evidence matrix lacks explicit evidence-level classification | **RESOLVED** | Added `Evidence level` column to all 12 items using `SOFTWARE`, `SOLVER`, `MEASUREMENT`, `ENGINEERING` (combinations where justified), with a legend defining each level and noting multiple levels may apply. |
| **LOW-04** Timestamp/interval/input uncertainty qualitative only | **RESOLVED** | Added §6.4 timestamp/interval/input-uncertainty approach: timestamp/timezone/ordering/interval-spacing/local-day validation, source sampling/averaging/resolution documentation, sensitivity/bounding analysis of alignment/resampling/quantization/missing-data treatment, reject/supplement unresolved data, no silent fill/resample/timezone change, no arbitrary numeric threshold, do not hide input uncertainty in τ. Added §5 step 1 requirement to apply this validation/uncertainty approach. |
| **LOW-05** Calibration residual-capture harness/tooling prerequisite not explicit | **RESOLVED** | Added in §5 step 3, §9 and §10 item 9: production verifier with all OD-3 keys `null` returns `NOT_RUN`/no numeric residuals for tolerance-dependent checks; an authorized non-production calibration residual-capture harness/diagnostic configuration must be specified/approved before evidence collection; ordinary software tests continue using null production keys/test-only fixtures and no production `PASSED` claim from diagnostic values. |
| **LOW-06** Grid-import required/optional wording ambiguous | **RESOLVED** | Updated §4.1 grid-import row and added §4.2 model-required-inputs vs independently-measured-evidence distinction: model-required inputs are timestamp/timezone, building load, available PV, tariff information and approved battery config for enabled battery; grid import is a solved output; measured grid import is optional supporting scenario evidence and required only when validating metered boundary/tariff/cost behavior. |
| **OBSERVATION-03/04** Synthetic scale/boundary design wording and citation | **RESOLVED** | Design §7.6.5/§7.6.6 clarifies synthetic scale/boundary evidence is software/method validation only; protocol item 1 citation corrected to `docs/solver-configuration.md`/`requirements.txt`. |
| **OBSERVATION-01/02/05/06** Solver metadata defaults, test count, governance gate consistency | **PRESERVED / VERIFIED** | Existing solver-default references are existing metadata (not OD-3 candidates); 141/44 test count matches current reports; six-state governance/acceptance gate remains intact; no numeric values introduced. |

Additional minor clarification while resolving governance observation: §7.1 “Candidate proposed” now references evidence per §3 plus methodology §§5–9 and uncertainty analysis §6; §7.2 records evidence archive/versioning and reviewer independence/transition rationale expectations.

---

## 3. Evidence References Checked and Actual Scope

- **Phase 11 real-HiGHS test scenarios:** inspected `tests/test_optimization_constraints.py` and existing test files. Actual Phase 11 real-HiGHS tests use:
  - `daily_input.csv` — Stage 1-only baseline and Stage 1 fallback tests;
  - `scenario_solar_surplus.csv` — two-stage optimal / surplus charging/curtailment tests;
  - `scenario_battery_disabled.csv` — disabled-battery real-HiGHS test.
  - No Phase 11 real-HiGHS test currently uses `scenario_solar_deficit.csv`, `scenario_tou_tariff.csv`, `scenario_low_solar.csv`, `scenario_high_load.csv`, `scenario_low_load.csv`, `scenario_battery_soc_limits.csv` or `scenario_battery_power_limits.csv`; the protocol no longer claims deficit/TOU current test coverage.
- **Synthetic dataset inventory:** 10 CSV files exist under `data/synthetic/`; `data/input/` and `data/output/` remain empty; synthetic data remains labeled software-test/demonstration evidence only.
- **Solver/package records:** `docs/solver-configuration.md` records Python 3.12.3, Pyomo 6.11.0, highspy 1.16.1, numpy 1.26.4, PyYAML 6.0.1; `requirements.txt` pins Pyomo==6.11.0, highspy==1.16.1, numpy==1.26.4, PyYAML==6.0.1. `docs/requirements.md` only records dependency planning/history and is not the version record.
- **Verification implementation/test counts:** current reports consistently state 44 Phase 11 tests / 141 total tests; these counts were not changed in Step 9 and no tests were executed or modified here.
- **Implementation check mappings:** cross-checked protocol §2 against `src/optimization/model_verification.py` `_CHECK_SPECS`/`_evaluate_checks`/`_cost_component_reference_check`/`_check_output_reconciliation` for EB/PV/SC/NG/GR/SOC/BAT/OBJ/EA formulas, units and combined residual rules.
- **Configuration state:** `config/system_config.example.yaml` lines 43–46 retain `validation_residual_tolerance_kw`, `_kwh`, `_kwh_aggregate`, `_rm` all `null`.

---

## 4. Cross-Document Consistency Results

| Document | Consistency result |
|---|---|
| `docs/phase-11-od3-calibration-protocol.md` | Updated; now includes explicit uncertainty matrix/critical rule, corrected evidence matrix/citations/levels, complete EA-05 mapping, combined residual rules, timestamp/input uncertainty approach, residual-capture harness prerequisite, and clarified grid-import scope. |
| `docs/phase-11-verification-design.md` | Updated §§7.6.2–7.6.7 to remove synthetic-only production calibration implication and align with protocol real-building/engineering evidence requirements; OD-1/OD-2/OD-3 owner decisions unchanged. |
| `docs/phase-11-step-8-independent-review.md` | Preserved untouched as historical independent review record; findings are resolved by this report, not rewritten in the historical review. |
| `docs/phase-11-step-6g-final-independent-review.md` | Preserved untouched; its implementation-readiness findings and `NOT_READY_FOR_PHASE_11_OWNER_ACCEPTANCE`/OD-3 gate remain historical/current consistent. |
| `docs/phase-11-implementation-report.md` | Checked; 44 Phase 11/141 total tests, null OD-3 keys, Step 6F status and EA-05/WF-05 limitations remain consistent; no edits needed. |
| `docs/model-verification-report.md` | Checked; 44/141 tests, null OD-3 values, EA-05 processed-only exclusion, WF-05 scope limitation and OD-3 unapproved status remain consistent; no edits needed. |
| `config/system_config.example.yaml` | All four OD-3 keys remain present and `null`; no numeric production values; no change. |
| `docs/decision-log.md` / approved owner decisions | No owner decision changed; no OD-3 approval claimed. Historical OD-1/OD-2/OD-3 records remain intact. |

No remaining contradiction was found among the current protocol, design, implementation/model reports and configuration regarding:
- four OD-3 keys/units/check scope;
- derived `τ_kWh,interval = τ_kW × Δt` for SOC-02 only;
- aggregate kWh independent calibration (no automatic 24×);
- RM vs Stage 2 ε separation;
- Stage 1/Stage 2 objective separation;
- synthetic vs real-building production calibration evidence distinction;
- EA-05 processed-only scope and serialized export exclusion;
- WF-05 scope limitations;
- fail-closed null tolerance/status precedence and acceptance gate.

---

## 5. Remaining Unresolved Findings

- No unresolved Step 8 findings remain after the documentation corrections above. All MEDIUM and LOW findings and the addressed observations are resolved or preserved as historical records.
- **OD-3 remains uncalibrated and unapproved**; all four numeric tolerance keys remain `null`, no candidate values or calibration evidence exist, no real-building dataset is available, and no owner protocol approval is claimed in this step. The protocol is now ready for owner review/protocol approval consideration, but Step 9 does not grant approval.
- Existing documented engineering/verification limitations remain (WF-05 current-thread Python scope; EA-05 excludes serialized exports/non-model metadata; Stage 1 dispatch not independently recomputed in two-stage mode; R-07/D-08/D-09/D-MR-07 engineering assumptions remain deferred or explicit limitations). These are not Step 8 protocol findings but must remain explicit during future calibration/approval.

---

## 6. No Numeric Tolerances or Calibration Results Introduced

- No numeric OD-3 tolerance values were assigned, proposed, recommended or inserted into configuration/source/docs as approved values.
- All four keys remain `null`: `validation_residual_tolerance_kw`, `validation_residual_tolerance_kwh`, `validation_residual_tolerance_kwh_aggregate`, `validation_residual_tolerance_rm`.
- Existing numeric references in protocol/design are pre-existing solver defaults (primal `1e-7`, MIP `1e-6` for highspy 1.16.1) and existing model/horizon/tariff/example values; none are OD-3 candidate or approved tolerance values.
- No calibration activity, evidence collection execution, residual measurement campaign, owner decision or calibration result was performed or recorded.

---

## 7. No Implementation, Tests, Configuration or Data Modified

- No source code, tests, configuration, datasets, optimization outputs, solver/model files, Phase 10 exports/`validation_status` or approved owner decisions were modified.
- No automated tests were executed in Step 9 (documentation-only); existing test status remains as recorded in prior implementation/Step 6G reports.
- No commit or push was performed.
- No Phase 12 work was started.

---

## Final State

- OD-3: NOT_CALIBRATED
- Numeric values: NOT_APPROVED
- Phase 11: NOT_ACCEPTED
- Phase 12: NOT_STARTED
