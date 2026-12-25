# Phase 07 — Focused Review and Validation Hardening

**Document:** `docs/phase-07-review.md`  
**Phase:** 07 — Data Loader and Data Validator  
**Status:** Accepted by project owner on 2026-12-25 — Phase 07 Completed; R-04/R-05/R-06 resolved; R-07/R-08 deferred  
**Date:** 2026-12-25  
**Reviewed files:** `src/optimization/__init__.py`, `src/optimization/data_loader.py`, `src/optimization/data_validator.py`, `tests/test_data_loader.py`, `tests/test_data_validator.py`  
**Reference specifications:** `docs/05-input-dataset-specification.md`, `docs/04-optimization-model.md`, `docs/decision-log.md`, `PROJECT-ROADMAP.md`

---

## 1. Summary Decision

**Status: ACCEPTED — PHASE 07 COMPLETED.** The project owner reviewed this report and accepted Phase 07 on 2026-12-25 based on the technical review and test result `54 tests executed, 54 passed, 0 failed, 0 skipped`. Owner decisions R-04 (full local calendar day), R-05 (positive enabled battery capacity) and R-06 (disabled battery only with cyclic terminal policy) were approved and implemented; R-07 and R-08 remain deferred non-blocking items for later phases.

The focused review confirmed that the original validator checked only the first row's column structure; later rows with extra or missing columns could escape detection. This was fixed. Additional hardening addressed blank CSV column names and clearer timezone-database-unavailable errors. Per owner decisions, the validator now enforces a full local calendar day in `project.timezone`, positive nominal capacity for enabled batteries, and `cyclic`-only terminal SOC policy for disabled batteries. Ten regression tests were added in each hardening round; the current suite has **54 tests, all passing**. All 10 synthetic CSV files and `config/system_config.example.yaml` still validate successfully.

No optimization engine, solver integration, mathematical model, synthetic CSV or YAML configuration was changed by this review.

---

## 2. Issues Found

| ID | Severity | Issue | Resolution / status |
|---|---|---|---|
| **R-01** | **High** | `validate_dataset()` checked required/unexpected columns only against the first row. A later row with an extra column or missing required column could be missed or produce only a misleading value error. With CSV rows containing a trailing extra cell, `csv.DictReader` can expose a `None` key that was previously not checked on later rows. | **Fixed:** every row's keys are now checked for exact required columns and column order. Clear row-specific error messages are raised. Regression tests added. |
| **R-02** | **Medium** | Blank/whitespace-only CSV header column names were not explicitly rejected by the loader; a blank header column could produce a generic unexpected-column message (or be obscured by empty strings). | **Fixed:** `data_loader.py` rejects empty/blank column names at load time with position and file path; `data_validator.py` also reports blank/whitespace column names explicitly for direct row input. Tests added. |
| **R-03** | **Low/Medium** | When the IANA timezone database is unavailable, `ZoneInfo` failure was reported as “project.timezone is not a valid timezone”, making an environment problem look like a configuration error. | **Fixed:** validator checks timezone database availability and gives a clear “Timezone database is unavailable” error distinct from invalid timezone names. Test added with mocked unavailable database. |
| **R-04** | **Medium — resolved by owner decision 2026-12-25** | Audit of 24 records crossing two calendar dates: validator must cover one full local calendar day in `project.timezone`, starting 00:00 local time, ending 23:00 local time, same local calendar date; cross-date datasets rejected; local checks must not use UTC date/time. | **Fixed:** specification `docs/05` updated; validator enforces local calendar day, 00:00/23:00 boundaries and same-date rule using `project.timezone`; timestamp regression tests added. |
| **R-05** | **Medium — resolved by owner decision 2026-12-25** | Battery enabled with `nominal_capacity_kwh: 0`: enabled battery must have positive nominal capacity; zero capacity rejected even when all SOC bounds/initial are zero; use `battery.enabled: false` when battery is unused. | **Fixed:** specification `docs/05` updated; validator requires `nominal_capacity_kwh > 0` when enabled; tests added for all-zero capacity rejection and negative capacity rejection. |
| **R-06** | **Low — resolved by owner decision 2026-12-25** | Battery disabled with non-cyclic terminal SOC policy: disabled battery allows only `terminal_soc_policy: cyclic`; `minimum`/`target` rejected; terminal min/target values must remain null/omitted; numeric battery parameters not required when disabled. | **Fixed:** specification `docs/05` updated; validator enforces cyclic-only policy and null/omitted terminal values when disabled; clear contradiction messages; tests added. |
| **R-07** | **Low — non-blocking** | Optional `solar.max_ac_output_kw` comparison uses strict `pv_available_kw <= max_ac_output_kw` because no numerical validation tolerance is configured; specification §6.3 refers to an “agreed tolerance”. | **No change made.** Existing config uses `null`; no tolerance value may be invented. See §6. |
| **R-08** | **Low — non-blocking** | `solver_feasibility_tolerance: null` operational semantics remain to be defined for solver integration. | **No change made.** Deferred to Phase 09. |

### Confirmed existing behaviors (no change required)

- Battery disabled with minimal configuration `battery: {enabled: false}` is accepted; numeric battery fields are required only when enabled per `docs/05` §6.5. Existing test confirms this.
- Zero grid tariff is accepted; only negative tariffs are rejected per `docs/05` §6.4. Regression test added.
- 24 records, 60-minute interval, chronological order, duplicate detection, timezone offset consistency and project timezone offset check work as documented.
- All 10 synthetic CSVs and the example YAML config still validate.
- Missing/empty values are rejected and never silently replaced with zero.

---

## 3. Changes Made

### `src/optimization/data_loader.py`
- Added explicit rejection of empty/blank column names in the CSV header, including whitespace-only names, with column positions and file path in `DataLoadError`.

### `src/optimization/data_validator.py`
- Added per-row exact column structure validation:
  - each row must have exactly `REQUIRED_CSV_COLUMNS` in the required order;
  - missing required columns, unexpected columns, blank column names and order mismatches produce a clear `Row N: inconsistent CSV column structure ...` error;
  - first-row header errors remain reported without duplicate noise for identical malformed rows.
- Added explicit blank/whitespace header column reporting for direct row input.
- Added timezone database availability check and distinct clear error message when IANA timezone data is unavailable.
- Implemented owner decisions R-04/R-05/R-06:
  - local calendar-day validation in `project.timezone` (first 00:00, last 23:00, same local date; no UTC-date dependency);
  - enabled battery `nominal_capacity_kwh` must be greater than zero;
  - disabled battery allows only `cyclic` terminal policy and requires terminal minimum/target values to be null/omitted.
- Updated `docs/05-input-dataset-specification.md` before code changes for R-04/R-05/R-06.
- No new engineering values, hidden defaults or model/data/config changes were introduced; no mathematical-model contradiction was found.

### `tests/test_data_loader.py`
- Added blank column name and whitespace column name header tests.

### `tests/test_data_validator.py`
- Added regression tests for:
  - later row with extra column rejected;
  - middle row missing required column rejected with clear row-specific message;
  - later row inconsistent column order rejected;
  - real CSV file with extra field on second row rejected through loader + validator;
  - 24 consecutive hours crossing midnight accepted (documents current literal specification behavior);
  - zero grid tariff accepted;
  - nominal capacity zero with positive bounds rejected;
  - unavailable timezone database gives clear error.

---

## 4. Audit Details

### 4.1 Timestamp rules audit (R-04)

Referenced specification:
- `docs/05-input-dataset-specification.md` §3.2: timestamps represent interval start; dataset must use one consistent timezone; no silent mixing of timezone conventions.
- `docs/05-input-dataset-specification.md` §3.3: V1 hourly intervals; full 24-hour daily simulation must contain **24 consecutive records with one-hour spacing**; missing hour/duplicate/irregular interval must be detected.
- `docs/05-input-dataset-specification.md` §6.1: parseable, consistent timezone, chronological, expected spacing, selected simulation horizon covered, no null/missing required values.
- `docs/05-input-dataset-specification.md` §6.7: V1 daily simulation must use 60-minute intervals and 24 records.
- `docs/04-optimization-model.md` §4: `T = {1,...,24}`, `Δt = 1 hour`; V1 daily optimization validates intended 24-hour horizon.

Audit result:

| Rule | Current validator |
|---|---|
| 24 records | Enforced against configured/expected daily horizon (24 in valid V1 config). |
| 60-minute interval | Enforced from `simulation.interval_minutes`; valid V1 config requires 60. |
| Chronological order | Enforced (`current > previous`). |
| Consistent timezone | Enforced: timestamps must be timezone-aware; offsets must be consistent and match project timezone offset. |
| Single 24-hour simulation horizon | 24 consecutive hourly records enforced. **No explicit same-calendar-date or midnight-start requirement exists in the referenced specification text.** |

**Observed behavior:** 24 consecutive hourly records crossing midnight (for example `2026-01-01T18:00:00+08:00` through `2026-01-02T17:00:00+08:00`) are accepted by the current validator and documented by a regression test.

**Proposed decision for project owner:** If V1 daily simulation is intended to mean one local calendar day (for example all timestamps on one date in `project.timezone` or starting at local midnight), specify that rule in `docs/05` and approve adding validation. Otherwise, current behavior matches the literal “24 consecutive hourly records” specification and no timestamp rule change is needed. **No rule was changed in this review.**

### 4.2 Configuration/authored-edge-case audit (R-05, R-06, plus confirmed cases)

| Case | Classification | Audit result |
|---|---|---|
| Battery enabled, nominal capacity zero with positive other SOC bounds | **Clear specification error** | Rejected because `maximum_soc_kwh > nominal_capacity_kwh`, violating `0 <= E_min <= E_upper <= E_max` (`docs/05` §6.5). Test added. |
| Battery enabled, zero nominal capacity with all SOC bounds/initial zero, valid efficiencies/power limits | **Requires owner/project decision** | Current validator accepts because `0 <= 0 <= 0 <= 0` and other rules pass. `docs/05` §6.5 does not state `E_max > 0`; `docs/04` §12.6 refers to zero battery capacity “if supported”. No rule change made; owner should decide whether enabled zero-capacity battery is supported or rejected. |
| Battery disabled minimal config (`battery: {enabled: false}`) | **Correct — no change** | Accepted; numeric battery values required only when enabled (`docs/05` §6.5). Existing test covers it. |
| Grid tariff zero (`0.00`) | **Correct — no change** | Accepted; only negative tariffs are rejected (`docs/05` §6.4; INV-10). Regression test added. |
| Empty CSV file/header | **Clear specification/data error** | Empty file/header rejected by `data_loader.py` (“no header row”). |
| Blank/whitespace CSV column name | **Clear specification/data error** | Rejected by loader and validator with explicit empty/blank column name error; tests added. |
| Timezone database unavailable | **Environment/tooling error, not config validity** | Now reported distinctly as “Timezone database is unavailable; cannot validate project.timezone …” with test. |
| Battery disabled with non-cyclic terminal SOC policy | **Needs owner decision / existing D-MR-03** | Validator still validates terminal SOC schema/keys; model documentation says terminal constraints not applied when battery disabled. No change made; see §6. |

---

## 5. Tests Added and Overall Results

### Regression tests added

Earlier hardening round (10 new tests; 34 → 44):
- `tests/test_data_loader.py`:
  - `test_blank_column_name_in_csv_header_raises`
  - `test_whitespace_column_name_in_csv_header_raises`
- `tests/test_data_validator.py`:
  - `test_later_row_with_extra_column_rejected`
  - `test_middle_row_missing_required_column_rejected`
  - `test_later_row_with_inconsistent_column_order_rejected`
  - `test_csv_file_with_extra_field_on_second_row_rejected`
  - `test_zero_grid_tariff_accepted`
  - `test_zero_nominal_battery_capacity_with_positive_bounds_rejected`
  - `test_timezone_database_unavailable_gives_clear_error`
  - cross-midnight test updated in the owner-decision round below

Owner-decision hardening round (10 net new tests; 44 → 54):
- Timestamp R-04:
  - `test_daily_dataset_00_to_23_same_local_day_accepted`
  - `test_dataset_starting_at_01_00_rejected`
  - `test_cross_midnight_18_to_17_rejected`
  - `test_24_records_with_changed_local_date_rejected`
  - `test_local_calendar_date_uses_project_timezone_not_utc`
- Battery capacity R-05:
  - `test_enabled_positive_battery_capacity_accepted`
  - `test_enabled_zero_capacity_with_all_zero_soc_rejected`
  - negative nominal capacity case added to `test_invalid_battery_config_rejected`
- Terminal SOC R-06:
  - `test_disabled_battery_with_cyclic_policy_accepted`
  - `test_disabled_battery_with_minimum_policy_rejected`
  - `test_disabled_battery_with_target_policy_rejected`
  - `test_disabled_battery_with_non_null_terminal_values_rejected`

### Test execution

```bash
python3 -m unittest discover -s tests -v
```

**Result: 54 tests executed — 54 passed, 0 failed, 0 skipped (OK).**

Additional acceptance validation:
- All 10 files in `data/synthetic/*.csv` validated successfully against `config/system_config.example.yaml` (24 records each).
- `config/system_config.example.yaml` parsed and validated successfully.
- Invalid datasets (missing/extra/inconsistent columns, missing values, invalid numerics, negative values, duplicate/irregular/out-of-order/naive/inconsistent timestamps, wrong record count, PV exceeding configured limit, non-midnight or cross-date daily data) are rejected with clear messages.
- Zero-capacity enabled battery and disabled battery with minimum/target/non-null terminal SOC configuration are rejected with clear messages.

---

## 6. Matters Still Requiring Project Owner Decision

**Resolved by owner decisions on 2026-12-25 (recorded in `docs/decision-log.md` D-20):**
- **R-04 — Calendar day boundary:** Approved — V1 daily simulation must cover one full local calendar day in `project.timezone` (00:00 → 23:00, same local date; cross-date rejected; no UTC-date dependency). Implemented and tested.
- **R-05 — Enabled zero-capacity battery:** Approved — `battery.enabled: true` requires `nominal_capacity_kwh > 0`; all-zero capacity rejected; use `battery.enabled: false` for no battery. Implemented and tested.
- **R-06 — Disabled battery + non-cyclic terminal SOC:** Approved — disabled battery allows only `terminal_soc_policy: cyclic`; `minimum`/`target` rejected; terminal min/target values must remain null/omitted; numeric battery values not required when disabled. Implemented and tested.

**Still pending (non-blocking):**
1. **R-07 — PV AC output limit tolerance:** If `max_ac_output_kw` is later configured, decide/approve whether non-exceedance uses exact comparison (current behavior) or a documented numeric tolerance (no hidden default). Example config has `null`.
2. **R-08 — `solver_feasibility_tolerance: null`:** Decide/define operational semantics during Phase 09 solver integration; no hidden default introduced.

---

## 7. Recommendation

**Recommendation outcome: ACCEPTED — Phase 07 Completed on 2026-12-25.** Owner decisions R-04, R-05 and R-06 are implemented; R-07 and R-08 remain non-blocking deferred items for later phases.

Acceptance criteria review:
- Invalid datasets are rejected before optimization: **satisfied and hardened**.
- Missing values are not silently zero-filled: **satisfied**.
- All validation behavior is covered by automated tests: **satisfied — 54 tests, all passing**.
- Existing synthetic data and example configuration still validate: **satisfied**.
- Requested review fixes (row structure, header handling, timezone database clarity, R-04/R-05/R-06 rules, regression tests, report) are complete.

No CSV, YAML, generator script, mathematical model, optimization engine or solver integration was changed by this review. Phase 07 is **Completed**; Phase 08 has not started. No commit or push was performed.

---

## 8. Owner Decision Implementation Record (2026-12-25)

| Decision | Specification update | Validator update | Regression coverage |
|---|---|---|---|
| R-04 | `docs/05` §3.3, §6.1: 24 records covering one full local calendar day in `project.timezone`, 00:00–23:00, same local date, exact 60-minute spacing, offset matching project timezone; cross-date rejected; no UTC-date dependency. | `validate_dataset` converts timestamps to `project.timezone` and validates first 00:00, last 23:00 and identical local calendar date; existing count/spacing/chronology/timezone checks retained. | Valid 00–23 same-day accepted; start 01:00 rejected; 18:00 cross-midnight rejected; changed local date rejected; UTC-vs-local date test added. |
| R-05 | `docs/05` §5.2 and §6.5: enabled battery nominal capacity must be >0; zero capacity rejected even with zero SOC; use `enabled: false` when no battery. | `battery.nominal_capacity_kwh` validated with positive rule when enabled; existing SOC bound, power, efficiency and degradation rules unchanged. | Positive capacity accepted; zero capacity with positive bounds rejected; all-zero capacity rejected; negative capacity rejected. |
| R-06 | `docs/05` §5.2 and §6.5: disabled battery allows only `cyclic` terminal SOC policy; `minimum`/`target` rejected; terminal min/target values must remain null/omitted; numeric battery values not required when disabled. | Validator rejects disabled-battery non-cyclic policies and non-null terminal min/target values with clear contradiction messages; disabled cyclic with minimal battery config remains accepted. | Disabled + cyclic accepted; disabled + minimum rejected; disabled + target rejected; disabled cyclic with non-null terminal min/target rejected. |

**Specification consistency check:** `docs/05-input-dataset-specification.md` was updated before code changes. No contradiction was found with `docs/04-optimization-model.md` (the model still defines terminal SOC policies and states battery terminal SOC constraints are not applied when disabled) or with `docs/decision-log.md`; no change to the mathematical model was needed.
