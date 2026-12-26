# Phase 11 — Step 12 OD-3 Calibration Data Readiness Assessment

**Document:** `docs/phase-11-step-12-data-readiness-assessment.md`\
**Phase:** 11 — Energy Balance and Model Verification (Step 12 data-readiness and evidence-inventory assessment for future OD-3 calibration)\
**Date:** 2026-12-26\
**Mode:** Read-only repository assessment; no calibration, data collection, solver experiment or file modification\
**Decision reference:** OD-3 calibration protocol approved under **D-27** (2026-12-26) for future calibration methodology and evidence requirements only\
**Repository data state:** No real-building operational dataset or meter/instrument documentation is present in this repository; organizational availability outside the repository is unconfirmed.

---

## 1. Scope and Methodology

### Objective
Assess whether the project has the repository evidence, real-building operational data, measurement metadata and engineering documentation required to begin future OD-3 tolerance calibration under the approved protocol (`docs/phase-11-od3-calibration-protocol.md`, D-27), and distinguish software/solver evidence from production calibration evidence.

### Method
1. Read-only inventory of repository files and data directories (`find`, file listing, headers, line/byte counts, checksums).
2. Inspected all ten synthetic CSV datasets and generation/provenance documentation.
3. Inspected configuration templates/local placeholder, dataset specification, mathematical model, architecture/diagrams, solver/dependency records, verification implementation/reports, Phase 11 protocol/approval records and conceptual illustration/reference material.
4. Checked decision-log references D-08/INV-07, D-09, D-MR-07, D-25, D-27 and Phase 11 status documents.
5. Classified evidence using the required categories: `REAL_BUILDING_OPERATIONAL_DATA`, `SYNTHETIC_SOFTWARE_TEST_DATA`, `ENGINEERING_DOCUMENTATION`, `METER_OR_INSTRUMENT_DOCUMENTATION`, `MODEL_OR_SOLVER_DOCUMENTATION`, `NOT_AVAILABLE`.
6. No external data, connected accounts, network retrieval, solver runs, tests, calibration or modifications were performed. The report reflects **repository evidence only**; absence from this repository does **not** establish absence of organizational data outside it.

### Current preserved statuses
- OD-3 protocol: **OWNER_APPROVED** (D-27, 2026-12-26; methodology/evidence requirements only)
- OD-3 calibration: **NOT_CALIBRATED**
- Numeric tolerance values: **NOT_APPROVED**
- Phase 11: **NOT_ACCEPTED**
- Phase 12: **NOT_STARTED**

---

## 2. Repository Evidence Inventory

### 2.1 Existing repository evidence

| Evidence item/file(s) | Classification | Actual content / scope | Calibration evidence assessment |
|---|---|---|---|
| `data/input/` | `NOT_AVAILABLE` | Empty directory; expected user-provided dataset path `data/input/office_building_24h.csv` in `docs/05` is absent. | No real-building operational data in repository. Organizational availability outside repository requires owner confirmation. |
| `data/synthetic/daily_input.csv` and 9 `scenario_*.csv` files (10 files total) | `SYNTHETIC_SOFTWARE_TEST_DATA` | 24 hourly records each (25 lines including header), columns `timestamp,building_load_kw,pv_available_kw,grid_tariff_rm_per_kwh`; placeholder date `2026-01-01+08:00`; generated deterministically by `scripts/generate_synthetic_data.py`. | Software-test/demonstration only; explicitly synthetic in `docs/sample-data-assumptions.md`; not real-building measurements or production calibration evidence. |
| `scripts/generate_synthetic_data.py` | `SYNTHETIC_SOFTWARE_TEST_DATA` | Deterministic standard-library synthetic generator; fixed arrays/scaling/timestamps. | Documents synthetic provenance only; not measurement evidence. |
| `config/system_config.example.yaml` | `SYNTHETIC_SOFTWARE_TEST_DATA` | Illustrative development values: 100 kWp solar reference, 150 kWh battery, 15/135/75 kWh SOC bounds/initial, 50 kW limits, 0.95 efficiencies, 1000 kW grid limit, 0.0 degradation cost; all four OD-3 keys `null`. | Not verified building/equipment specs; cannot be used as real equipment or tariff evidence. |
| `config/system_config.yaml` | `NOT_AVAILABLE` | Local placeholder only (1 byte; empty/newline); no effective local configuration. | No real-site configuration available. |
| `data/output/` | `NOT_AVAILABLE` | Empty directory; no optimization outputs generated/present. | No real dispatch/residual evidence in repository. |
| `docs/05-input-dataset-specification.md` | `ENGINEERING_DOCUMENTATION` | Input schema, timestamp/interval conventions, configuration schema/validation rules, required columns, illustrative example. | Specification only; identifies what real data must supply; contains no real dataset. |
| `docs/04-optimization-model.md`, `docs/mathematical-model-review.md`, `docs/optimization-engine.md` | `MODEL_OR_SOLVER_DOCUMENTATION` / `ENGINEERING_DOCUMENTATION` | Mathematical V1 model, assumptions (common AC bus/INV-07/D-08, AC-side degradation basis/D-09, no export/grid charging, billing scope D-MR-07), variable/equation definitions and limitations. | Model/specification evidence; not real-building measurements or physical validation. |
| `docs/solver-configuration.md`, `requirements.txt`, `src/optimization/solver.py` | `MODEL_OR_SOLVER_DOCUMENTATION` | Pinned Pyomo/highspy/numpy/PyYAML versions; Python 3.12.3 verified environment; HiGHS-only solver; solver metadata/feasibility settings; no real calibration run data. | Solver/software configuration evidence available; per-run calibration metadata/repeated-run stability not collected. |
| `src/optimization/model_verification.py`, `tests/test_optimization_constraints.py` and other `tests/` | `SYNTHETIC_SOFTWARE_TEST_DATA` / `MODEL_OR_SOLVER_DOCUMENTATION` | 41 verification checks, Phase 11 tests using synthetic/test fixtures and test-only tolerances; all four production OD-3 values remain `null`. | Software verification evidence only; passing tests do not constitute real-building calibration evidence. |
| `docs/phase-11-od3-calibration-protocol.md`, `docs/decision-log.md` (D-27), `docs/phase-11-step-10-final-independent-review.md`, `docs/phase-11-step-11-owner-approval-record.md` | `ENGINEERING_DOCUMENTATION` | Approved OD-3 methodology/evidence requirements, governance, uncertainty separation, real-data requirements and D-27 owner approval. | Protocol approved for methodology/evidence requirements only; not data or numeric values. |
| `docs/phase-11-implementation-report.md`, `docs/model-verification-report.md`, `docs/phase-11-final-technical-review.md`, `docs/phase-11-step-6c`–`6g` review/remediation reports | `ENGINEERING_DOCUMENTATION` / `MODEL_OR_SOLVER_DOCUMENTATION` | Verification implementation/evidence/status, test reports (44 Phase 11/141 total recorded), known limitations and historical reviews. | Software/solver verification documentation; no real-building calibration evidence. |
| `docs/architecture/system-architecture.md`, `diagrams/system-architecture.mmd`, `diagrams/energy-flow.mmd` | `ENGINEERING_DOCUMENTATION` | Logical/reference architecture; explicitly provisional and not a verified physical design or engineering drawing; common AC bus temporary assumption; inverter topology unverified. | Conceptual logical design only; not physical topology/meter validation evidence. |
| `assets/images/office-building-concept.svg/.png`, `docs/illustration-notes.md`, `assets/reference/office-solar-sketch.jpg` | `ENGINEERING_DOCUMENTATION` (conceptual/reference only) | Generic conceptual illustration; reference JPEG includes Wisma TNB/CHP concept and is explicitly reference-only, not an engineering drawing or evidence of installed equipment. | Must not be used to infer building layout, single-line topology, inverter configuration, meter locations or equipment specifications. |
| `docs/sample-data-assumptions.md`, `docs/phase-06-dataset-review.md`, `docs/05-input-dataset-specification.md` | `ENGINEERING_DOCUMENTATION` | Synthetic provenance, deterministic generation, schema validation and prohibited interpretations. | Confirms all repository CSV data are synthetic; no real operational dataset. |
| `docs/project-status.md`, `docs/project-inventory.md`, `PROJECT-ROADMAP.md` | `ENGINEERING_DOCUMENTATION` | Project status/inventory/roadmap; Phase 11 pending/unaccepted, OD-3 protocol approved under D-27, calibration/values not approved. | Governance/status context only. |

### 2.2 Required evidence categories with no repository evidence

| Missing evidence category | Repository classification | Finding |
|---|---|---|
| Real-building operational time-series data (load, PV, grid import, tariff, battery measurements) | `NOT_AVAILABLE` | No files under `data/input/`; no real dataset referenced/committed; all CSV files are under `data/synthetic/`. |
| Meter or instrument documentation | `NOT_AVAILABLE` | No meter models, accuracy class, resolution, calibration records, meter locations, boundary diagrams or sub-metering data. |
| Real PV/inverter equipment specifications | `NOT_AVAILABLE` | No verified installed DC/AC capacity, inverter rating/topology, AC/DC boundary, curtailment/availability measurement or weather data. |
| Real battery specifications/measurements | `NOT_AVAILABLE` | No manufacturer/installation specs, usable capacity, verified efficiency, SOC measurement method/accuracy, measured charge/discharge/SOC or degradation/throughput records. |
| Real grid/tariff/billing evidence | `NOT_AVAILABLE` | No real import meter data, tariff contract/schedule, effective-period/TOU/billing reconciliation or demand/fixed-charge documentation; only synthetic placeholder tariffs exist. |
| Real engineering/topology documentation | `NOT_AVAILABLE` | No single-line diagram, confirmed PV/battery inverter topology, AC/DC coupling, protection/operational constraints, meter locations or confirmation of common AC bus. |
| Calibration residual distributions/statistics, repeated-run stability, candidate values | `NOT_AVAILABLE` | No real-data residual dataset/statistics; calibration protocol approval did not execute collection/calibration; candidate values none. |
| Calibration-only residual-capture harness | `NOT_AVAILABLE` | Approved protocol requires an authorized non-production harness/diagnostic configuration; current production verifier with null OD-3 keys returns `NOT_RUN`/no numeric residuals for tolerance-dependent checks. |

**Important:** No file in the repository is classified `REAL_BUILDING_OPERATIONAL_DATA` or `METER_OR_INSTRUMENT_DOCUMENTATION`. Absence from the repository does not prove the organization does not hold such data; those items are marked `REQUIRES_OWNER_CONFIRMATION` in §6.

---

## 3. Detailed Operational Data Requirements

### A. Time and interval

| Requirement | Minimum requirement | Repository evidence | Status / note |
|---|---|---|---|
| Timestamp | ISO-8601 timestamp at declared interval start; explicit timezone offset; chronological ordering; consistent format. | `docs/05` §3; synthetic CSV timestamps `2026-01-01T...+08:00`; validator enforces format/order. | Specification/synthetic only; real timestamp data absent. |
| Project timezone | Consistent project timezone (example `Asia/Kuala_Lumpur`); compare local date/time in project timezone; no silent mixed offsets. | `config/system_config.example.yaml` project.timezone; `docs/05` §3.2; validator tests. | Example only; real project timezone/authorization requires owner confirmation. |
| Sampling interval | Declared sampling/averaging interval; V1 requires hourly (`interval_minutes: 60`, `Δt = 1 h`) or approved mapping. | `docs/05` §3.3; example config; synthetic 24 hourly records. | Real sampling interval/aggregation method absent. |
| Interval start/end convention | Each timestamp represents start of interval; document interval end convention/averaging window. | `docs/05` §3.1–3.2; synthetic conventions start-of-hour. | Real meter interval convention/clock alignment requires confirmation. |
| Clock synchronization | Document source clock/synchronization/alignment accuracy; identify timestamp shifts/uncertainty. | Protocol §6.4 requires audit; no real clock/meter documentation in repo. | NOT_AVAILABLE; owner/meter confirmation required. |
| Missing and duplicate records | Detect and document gaps, duplicates, out-of-order records; no silent zero-fill/deduplication; document approved handling. | Validator/loader enforce V1 schema behavior; synthetic files have no missing/duplicates; protocol §4.1/§6.4. | Real missing/duplicate policy/provenance absent. |
| DST/timezone transitions | Where applicable, define transition handling; V1 Malaysia `+08:00` has no DST, but validate any source timezone/DST transitions and local-day coverage. | `docs/05` §3.2–3.3; protocol §6.4; timezone tests exist for V1. | Real site timezone/DST applicability requires owner confirmation. |

### B. Electrical load

| Requirement | Minimum requirement | Repository evidence | Status / note |
|---|---|---|---|
| Building load measurement | Verified building electrical demand time series [kW] at defined measurement boundary; no synthetic/estimated substitution unless explicitly approved/labeled. | `data/synthetic/` load columns are illustrative synthetic values; `docs/05` schema defines column only. | Real measured load time series **NOT_AVAILABLE** in repo; requires owner confirmation. |
| Meter location and boundary | Identify meter(s), location, AC/DC side, upstream/downstream boundary, whether building load includes/excludes PV/battery/grid paths. | No meter documentation; architecture says physical meter locations outside verified scope. | **NOT_AVAILABLE** / owner/engineering confirmation required; do not infer from sketch. |
| Measurement unit | Explicit unit (kW; or convert documented energy/power with timestamp interval; no silent unit conversion). | `docs/05` requires kW; synthetic kWh/kW conventions documented; real documents absent. | Schema available; real measurement units require source confirmation. |
| Meter accuracy class | Meter model/class/accuracy/uncertainty statement; calibration status where relevant. | No meter documentation. | **NOT_AVAILABLE**; owner/meter documentation required. |
| Resolution | Resolution/quantization/decimal precision of measurements and rounding conventions. | No meter documentation; protocol §6.4 requires documentation. | **NOT_AVAILABLE**; required metadata. |
| Sampling and aggregation method | Raw sampling rate, averaging/integration method, timestamp aggregation, missing-data treatment, aggregation window. | No real metadata; synthetic hourly values generated directly. | **NOT_AVAILABLE**; required metadata. |
| Independence from optimization model | Measured load must be independent historical/operational evidence, not model output or simulation generated for the optimization. | Synthetic datasets are generated test profiles; no real operational source. | Real independence/provenance cannot be confirmed; owner confirmation required. |

### C. Solar PV

| Requirement | Minimum requirement | Repository evidence | Status / note |
|---|---|---|---|
| PV generation measurement | Measured AC (or documented DC converted with explicit efficiency/boundary) PV output/availability time series [kW]; distinguish available generation vs curtailed/exported values. | Synthetic `pv_available_kw` is generated illustrative availability, not measured PV. | Real PV generation/availability measurements **NOT_AVAILABLE**. |
| Inverter AC output | Measured/verified inverter AC output [kW], timestamp-aligned; meter boundary/aggregation documented. | No inverter measurements/documentation; example `input_power_boundary: ac` is illustrative assumption. | **NOT_AVAILABLE**; owner/inverter documentation required. |
| Installed DC capacity (kWp) | Verified installed PV DC nameplate capacity [kWp], separate from hourly AC output [kW]. | Example `installed_capacity_kwp: 100` is illustrative/synthetic; docs warn not a site spec. | Real installed capacity **NOT_AVAILABLE**; manufacturer/commissioning evidence required. |
| AC rated capacity (kW) | Verified inverter AC rating/model/limit and whether limit is active; separate from DC capacity. | Example `max_ac_output_kw: null`; no inverter specs; R-07/D-08 unresolved. | **NOT_AVAILABLE**; engineering/equipment confirmation required; do not activate constraint without verified data. |
| Meter location | PV meter location/side, boundary, instrument details, measurement chain. | No PV meter documentation. | **NOT_AVAILABLE**; owner/engineering confirmation required. |
| PV curtailment or availability evidence | If available, measured curtailment/inverter dispatch/availability evidence distinguishing available vs used vs curtailed; document if unavailable. | No real curtailment evidence; synthetic profiles are software-test profiles. | Optional supporting evidence where available; not present in repo; owner confirmation required. |
| Weather data | Where relevant, irradiance/temperature/weather data and source/resolution/timezone; used for PV realism/uncertainty assessment, not a substitute for PV measurement. | No weather data in repository. | Optional supporting evidence where relevant; **NOT_AVAILABLE**. |

**Distinction:** Measured PV generation/inverter AC output is operational data; installed DC capacity/inverter AC rated capacity are manufacturer/engineering specifications; `installed_capacity_kwp: 100`/`input_power_boundary: ac` in example config are model/illustrative assumptions, not verified historical facts.

### D. Battery

| Requirement | Minimum requirement | Repository evidence | Status / note |
|---|---|---|---|
| Charge/discharge power measurements | Measured battery charge and/or discharge power [kW] (or signed power with sign convention) timestamp-aligned at defined AC/DC boundary; where available. | No real battery measurements; values in `data/synthetic/` contain no battery columns; solved battery flows in tests are model outputs, not operational measurements. | Supporting/validation evidence not in repo; required if validating measured battery operation/topology/model behavior. |
| SOC measurements | Measured stored energy [kWh] or SOC% with capacity/conversion method documented, timestamp-aligned; accuracy/method. | No real SOC data; example battery SOC values are illustrative model config; tests use solved SOC. | Supporting/validation evidence not in repo; required if validating measured SOC/state accuracy. |
| Nominal and usable energy capacity | Verified nominal capacity (SOC% denominator) and operating SOC minimum/maximum/usable window [kWh]; distinguish manufacturer nominal vs configured operating limits. | Example config 150 kWh nominal, 15/135 kWh min/max is illustrative, not site specification; docs distinguish nominal vs usable. | Real equipment specification **NOT_AVAILABLE**; manufacturer/engineering documentation required. |
| Charge/discharge efficiency | Verified charging/discharging efficiencies/efficiency model (constant vs varying with power/SOC/temperature) and measurement basis. | Example 0.95/0.95 are illustrative; no test/measurement report. | Real efficiency evidence **NOT_AVAILABLE**; engineering/manufacturer validation required. |
| Battery/inverter power limits | Verified maximum charge/discharge power [kW], converter/inverter limits, AC/DC boundary and whether shared/separate inverter topology; distinguish measured/config vs nameplate. | Example 50/50 kW illustrative; no inverter specs; topology unverified; D-08/INV-07 pending. | Real equipment/topology **NOT_AVAILABLE**; owner/engineering confirmation required. |
| SOC measurement method and accuracy | Method (BMS reported, amp-hour integration, voltage-based, etc.), resolution/accuracy, calibration/temperature/ageing effects, missing/invalid behavior. | No BMS/SOC documentation. | **NOT_AVAILABLE**; required metadata/supporting evidence. |
| Degradation or throughput information | Ageing/degradation data, AC-side throughput records, replacement/warranty/economic basis for `degradation_cost_rm_per_kwh`; non-zero calibration if applicable. | Example `degradation_cost_rm_per_kwh: 0.0` explicitly initial-test-only; D-09 says non-zero calibration deferred/pending engineering validation; no cycle/throughput records. | Real degradation evidence **NOT_AVAILABLE**; required before non-zero degradation cost/economic claims. |

**Distinction:** Measured charge/discharge/SOC are operational data; capacity/efficiency/power limits are manufacturer/engineering specifications; example config values are illustrative model assumptions. Solved optimizer battery flows/SOC are model outputs, not measured battery operation.

### E. Grid and tariff

| Requirement | Minimum requirement | Repository evidence | Status / note |
|---|---|---|---|
| Grid import measurement | Measured grid import power [kW]/interval energy [kWh] timestamp-aligned at defined metered boundary; distinguish model-solved grid output from metered data. | No real grid import data; synthetic grid import is solved/generated in test contexts, not measured. | Real metered grid import **NOT_AVAILABLE**; optional supporting scenario evidence vs required for metered boundary/tariff validation per protocol §4. |
| Import meter boundary | Utility meter location/side, voltage/point of supply, sub-metering, aggregation/averaging, accuracy/resolution/calibration. | No meter/billing boundary documentation. | **NOT_AVAILABLE**; owner/utility/meter confirmation required. |
| Import tariff and effective period | Actual tariff schedule/rates [RM/kWh], effective dates/time periods, timezone/local-day alignment, rate precision/rounding; documented source/contract. | Only synthetic flat placeholder 0.50 RM/kWh and synthetic TOU placeholder 0.20–0.85 RM/kWh in `data/synthetic/`; explicitly not actual tariffs. | Real tariff **NOT_AVAILABLE**; owner/utility evidence required. |
| Time-of-use periods | Actual TOU period definitions/local timezone/holidays/effective schedule; map to hourly intervals. | Synthetic TOU profile is placeholder only. | Real TOU **NOT_AVAILABLE**; owner/utility confirmation required. |
| Billing data and reconciliation | Utility bills/interval data supporting tariff/cost validation, taxes/levies/rounding/billing period, reconciliation method. | No bills/real billing data. | **NOT_AVAILABLE**; owner/utility documentation required for cost calibration evidence. |
| Demand charges or fixed charges | Identify demand/fixed/tax/other charges separately; they are outside V1 objective/model scope unless formally approved otherwise (D-MR-07). | Docs/model state V1 includes only grid import energy cost + configured battery degradation cost; no demand/fixed/tax/export credits; no real billing data. | Must be documented/excluded from V1 cost evidence unless owner approves scope change; not assumed absent from real bill without confirmation. |

### F. Engineering and topology

| Requirement | Minimum requirement | Repository evidence | Status / note |
|---|---|---|---|
| Single-line electrical diagram | Actual site single-line diagram/electrical schematic with sources, buses, inverters, batteries, loads, meters, grid interface, protection. | No single-line diagram; `diagrams/system-architecture.mmd` and `diagrams/energy-flow.mmd` explicitly logical/mathematical, not physical/construction design; illustration conceptual. | Real single-line diagram **NOT_AVAILABLE**; qualified engineering documentation required. |
| PV inverter topology | Actual PV inverter arrangement (string/central/micro/hybrid), DC/AC coupling, shared/separate inverter status, ratings/limits. | No inverter documentation; architecture/model state inverter topology not selected/unverified; R-07/D-08 pending. | **NOT_AVAILABLE**; engineering verification required; do not infer from sketch. |
| Battery inverter topology | Actual battery converter/inverter arrangement, shared vs separate with PV, AC/DC coupling, conversion efficiency/loss path, grid-forming/grid-following/protection constraints. | No battery/inverter topology documentation; common AC bus temporary assumption. | **NOT_AVAILABLE**; engineering verification required. |
| AC/DC coupling information | Explicit AC/DC boundary, conversion path/efficiencies/losses, whether variables/model are AC-side or DC-side, measurement point mapping. | Model assumes common AC modeling boundary temporarily; docs warn actual DC-coupled/hybrid requires review; no site data. | **NOT_AVAILABLE**; engineering confirmation required. |
| Meter locations | Actual meter positions/sides/boundaries and mapping to model variables; single-line integration. | No meter locations; architecture says physical meter locations outside verified scope. | **NOT_AVAILABLE**; engineering/utility confirmation required. |
| Protection and operational constraints | Protection settings, interlocks, curtailment/export limitations, import limits, battery operating constraints, safety/operational rules relevant to model scope. | No protection/operational documentation; example limits illustrative; no verified grid import limit. | **NOT_AVAILABLE**; engineering confirmation required. |
| Confirmation of assumed common AC bus | Formal confirmation/change record that actual installation matches the temporary common AC bus assumption, or approved model adaptation/limitations. | Decision D-08/INV-07 remains Pending Engineering Validation; architecture explicitly says temporary modeling assumption, not verified shared physical bus/inverter. | **NOT_AVAILABLE** (only temporary assumption documentation exists); owner/engineering confirmation required. |

**Do not infer physical topology from the conceptual office illustration or reference sketch.** Neither is an engineering drawing, and the reference sketch includes V2 CHP outside V1 scope.

---

## 4. Four-Key OD-3 Evidence Mapping

Preserve approved definitions/units/check mappings from `docs/phase-11-od3-calibration-protocol.md` and D-27; no numeric values are proposed.

### 4.1 `optimization.validation_residual_tolerance_kw` [kW]
- **Checks:** EB-01, EB-02 (when SC-01 passes), PV-01–PV-04, SC-01/SC-02, NG-01, GR-01/GR-02, BAT-01/BAT-02/BAT-04/BAT-06; `SOC-02` uses derived `τ_kWh,interval = τ_kW × Δt`; EA-05 uses per-field unit thresholds for processed interval power fields.
- **Required raw evidence:** approved real-building 24-hour hourly load/PV/tariff input scenarios (and battery/grid configuration), accepted solver dispatch results/solution values at full precision, per-interval power residual arrays/statistics for each check, solver versions/status/termination/objective bound/runtime/loaded flags/applied options, repeated-run stability data.
- **Required metadata:** timestamp/timezone/interval alignment, sampling/averaging/clock details, meter accuracy/resolution/boundaries, measurement units/independence, project/config IDs, battery/PV/grid equipment limits and topology status, horizon/Δt, scenario coverage provenance.
- **Quality requirements:** full precision (not rounded serialized values), valid/quality-controlled representative data, no hidden zero filling, documented uncertainty/measurement resolution, sufficient scenario/scale coverage, boundary/mutation detection evidence; calibration values must not be copied from solver feasibility tolerance/ε.
- **Evidence types:** software (verifier/check computation), solver (metadata/behavior), measurement (real data/meter uncertainty), engineering (site topology/equipment assumptions).
- **Assessable without real-building data:** definitions/equations/units/check mapping, software tests (boundary/mutation/null fail-closed), synthetic profile behavior, solver metadata schema; **not sufficient for tolerance value approval**.
- **Cannot calibrate without real-building data:** real operating-scale/measurement-uncertainty-residual distributions, realistic boundary/limit behavior, input/timestamp quality effects and real-system model mismatch.
- **Dependencies/unresolved questions:** owner data authorization/custodian, real load/PV/grid/battery measurements and meter metadata, verified equipment limits/topology, calibration residual-capture harness, representative operating scenarios, resolution/accuracy uncertainty and whether observed real residuals include unmodeled losses/model assumptions.

### 4.2 `optimization.validation_residual_tolerance_kwh` [kWh]
- **Checks:** SOC-03 bound violations and BAT-05 cyclic/minimum/target terminal policies; derived `SOC-02` transition uses `τ_kWh,interval = τ_kW × Δt`; EA-05 uses state tolerance for processed interval SOC/SOC% and summary SOC endpoints (enabled battery).
- **Required raw evidence:** accepted solved SOC trajectory and charge/discharge power for enabled-battery scenarios; initial/final SOC and terminal policy; charging/discharging efficiencies, capacity/limits/SOC bounds; real measured SOC/charge/discharge data and operating SOC ranges if validating actual battery behavior; BMS/SOC measurement method/accuracy.
- **Required metadata:** battery nominal vs usable capacity, SOC measurement method/resolution/accuracy, efficiencies and whether constant/varying, power limits, terminal policy configuration, topology/AC-DC boundary, interval/Δt, scenario/version/config IDs.
- **Quality requirements:** full precision, validated SOC bounds/units, documented missing/invalid SOC handling, representative SOC operating range/capacity scales, measurement/SOC estimation uncertainty, boundary/mutation tests for min/target/cyclic; distinguish model outputs from measured SOC.
- **Evidence types:** software, solver, measurement (if validating measured SOC/battery), engineering (battery specs/topology).
- **Assessable without real-building data:** formula/unit separation, derived vs state tolerance distinction, synthetic disabled/enabled/cyclic/minimum/target tests, software boundary/mutation behavior. **Not production calibration.**
- **Cannot calibrate without real-building data:** real battery operating SOC ranges, capacity/efficiency/ageing/SOC estimation uncertainty, realistic terminal-policy behavior and accumulation/rounding at real scales.
- **Dependencies/unresolved questions:** verified battery capacity/usable window/efficiency/power limits, measured battery data availability/accuracy, terminal policy requirements, actual battery topology/conversion losses, real operating scenarios and battery enabled/disabled status.

### 4.3 `optimization.validation_residual_tolerance_kwh_aggregate` [kWh]
- **Checks:** EA-01 (processed summary load/PV totals), EA-02 (PV allocation total), EA-03 (total electrical energy balance), EA-04 (daily battery energy transition), OBJ-05 (Stage 2 curtailment objective); EA-05 uses aggregate tolerance for summary energy fields including `pv_energy_utilized`. Horizon N=24/Δt=1 h; no automatic 24× interval tolerance.
- **Required raw evidence:** full 24-interval accepted dispatch values/energy sums and SOC endpoints for representative real scenarios, Stage 2 curtailment dispatch/objective metadata where ε is configured, processed full-precision summary values; repeated-run/scenario scale distributions; real tariffs/battery configs/load/PV scenarios.
- **Required metadata:** horizon/interval duration/timezone/interval alignment, scenario/config IDs, solver/version metadata, Stage 2 epsilon configuration and outcome/selected stage, processed-result provenance; energy/cost units and aggregation formulas.
- **Quality requirements:** full precision, complete horizon/no missing intervals, documented accumulation/cancellation behavior, representative operating scales/TOU/surplus/deficit/battery scenarios, no rounded export values, no hidden 24× assumption, clear separation of daily energy vs Stage 2 curtailment objective.
- **Evidence types:** software, solver, measurement (real inputs), engineering (scenario/battery/tariff assumptions).
- **Assessable without real-building data:** formulas/units/check mapping, no-24× policy, synthetic horizon behavior, test boundaries/mutation detection, software fail-closed behavior. **Not production calibration.**
- **Cannot calibrate without real-building data:** real horizon aggregate residual distributions/scales, cancellation/accumulation under real profiles, realistic Stage 2 curtailment objective scale/ε scenario behavior, real input uncertainty effects, whether one value covers both daily totals and OBJ-05.
- **Dependencies/unresolved questions:** approved real-building 24-hour scenarios across seasons/TOU/load/solar/battery conditions; whether Stage 2 ε/curtailment scenarios are in calibration scope; real processed summary pipeline; residual-capture harness; decision whether split aggregate scope is needed.

### 4.4 `optimization.validation_residual_tolerance_rm` [RM]
- **Checks:** OBJ-01 (grid interval/total cost vs processed refs), OBJ-02 (battery degradation interval/total cost vs processed refs), OBJ-03 (primary-stage recalculated cost vs recorded Stage 1 objective and optional processed total), OBJ-04 (Stage 2 primary-cost limit violation vs Stage 1 optimum + ε), EA-05 total operating cost. OBJ-05 uses aggregate kWh, not RM; ε is not τ_RM.
- **Required raw evidence:** real tariff schedule/effective periods/rate precision/TOU definitions, measured/approved grid import/energy data where validating boundary/cost behavior, actual battery degradation-cost basis/non-zero throughput/economic evidence if applicable, billed/utility reconciliation data, full-precision accepted dispatch and cost recomputations, recorded Stage 1/Stage 2 objective metadata, processed cost fields.
- **Required metadata:** tariff source/effective dates/precision/rounding, billing components/inclusions/exclusions (demand/fixed/tax/export credits outside V1 unless approved), meter boundary/accuracy/resolution, degradation-cost basis/provisional status D-09, solver objective metadata, epsilon configuration (limit only), currency/unit conventions.
- **Quality requirements:** full-precision decimal/cost arithmetic; documented tariff rounding vs verification arithmetic; no serialized exported rounded values for residual math; representative cost/tariff/operating scales; boundary/mutation/cross-unit (RM vs kWh vs ε) tests; real billing/tariff reconciliation evidence; no use of `math.isclose(1e-9)`/solver tolerance/ε as τ_RM.
- **Evidence types:** software, solver, measurement (meter/billing data), engineering (tariff/equipment/degradation assumptions).
- **Assessable without real-building data:** cost formulas/units/check mapping, ε separation, synthetic tariff test behavior, software boundary/mutation tests. **Not production calibration.**
- **Cannot calibrate without real-building data:** actual tariff/billing precision/rounding, real cost scales/cost-component distributions, real tariff/TOU/billing reconciliation, non-zero degradation-cost/economic basis, real operating cost residual distributions and Stage 1/Stage 2 objective metadata under real scenarios.
- **Dependencies/unresolved questions:** actual tariff contract/billing data, whether demand/fixed charges exist in real bills but remain outside V1 scope, non-zero degradation-cost engineering calibration (D-09), meter/billing boundary, real costs/baseline, Stage 2 epsilon scenario authorization, residual-capture harness.

---

## 5. Evidence Provenance and Data Governance Requirements

No real data provenance artifacts exist in the repository. Future real data collection must document and retain:

| Governance requirement | Required information/artifact | Current repository status |
|---|---|---|
| Data owner and custodian | Named owner/custodian, authorization/approval record, contact/role, permitted use/scope, confidentiality classification and approval under D-27. | `NOT_AVAILABLE` for real data; requires owner confirmation/authorization. |
| Source system and meter identification | Source system/logger/BMS/utility meter IDs, manufacturer/model/serial where appropriate, meter location/boundary and instrument accuracy/resolution/calibration. | No real meter/source records; `NOT_AVAILABLE` / owner confirmation. |
| Collection period | Start/end timestamps/timezone, calendar-day coverage, sampling/averaging/collection window, season/operational period context, DST/timezone transition notes where applicable. | No real dataset; `REQUIRES_OWNER_CONFIRMATION`. |
| Data extraction method | Extraction/export tool/version/query or API/export path, raw-to-processed transformations, timezone/unit conversions, aggregation/resampling, interpolation/fill rules (or prohibition), script/hash where applicable. | No real extraction artifacts; protocol requires reproducibility. |
| Data integrity and checksums | File hashes/checksums, row counts/schema/units validation, duplicate/missing/order checks, immutable raw copy, versioned archive location outside Git if confidential. | Synthetic hashes exist for current files; no real data/checksums. |
| Missing-data handling | Explicit missing-data rules/quality log; no silent zero-fill/drop; approved treatment/limitations and affected calibration evidence status. | Protocol requires; no real data/quality log. |
| Corrections and transformation history | Versioned correction log: who/what/when/why, before/after values, reprocessing/version IDs, approval of changes; preserve original raw data. | No real data history; required future artifact. |
| Confidentiality and authorization | Data classification (D-25 categories; generic `real` label rejected), access controls, redaction/anonymization of meter IDs/private data, retention/security plan, no secrets/credentials/confidential data committed. | Protocol/docs require confidentiality; no real data authorization/record. |
| Retention and reproducibility | Retention period/location, backup/integrity verification, ability to reproduce residual calculations from archived raw/processed data + config + software/solver versions + scripts. | Protocol requires; no real evidence archive yet. |

The approved protocol (D-27) additionally requires evidence-package archival/versioning, recorded reviewer independence/qualification, state-transition records with date/actor/role/evidence reference, and no confidential data committed to repository. These are governance requirements for future data collection, not evidence already present.

---

## 6. Data Collection Readiness Matrix

Status definitions for this assessment:
- **AVAILABLE** — directly verified in repository.
- **PARTIALLY_AVAILABLE** — some relevant artifact exists but is incomplete for real calibration.
- **NOT_AVAILABLE** — no supporting evidence found in repository.
- **REQUIRES_OWNER_CONFIRMATION** — repository evidence cannot establish availability/validity; organizational evidence may exist outside repository.

| Required evidence item | Needed for tolerance(s) | Status | Exact repository source / reason status cannot be confirmed |
|---|---|---|---|
| OD-3 approved calibration protocol and D-27 owner approval | All | **AVAILABLE** | `docs/phase-11-od3-calibration-protocol.md`, `docs/decision-log.md` D-27, `docs/phase-11-step-11-owner-approval-record.md`; methodology/evidence requirements only. |
| Verification implementation/check definitions and software verification reports/tests | All (software readiness) | **AVAILABLE** (software verification only) | `src/optimization/model_verification.py`, tests/reports; recorded 44 Phase 11/141 total tests; not real calibration evidence. |
| Synthetic datasets | Software/method testing only | **AVAILABLE** (synthetic only) | 10 CSVs under `data/synthetic/`; explicitly synthetic per `docs/sample-data-assumptions.md`; not real operational data. |
| Example configuration template | Model/software config only | **AVAILABLE** (illustrative only) | `config/system_config.example.yaml`; synthetic/development values only; not verified site/equipment specs. |
| Local effective configuration | Site config | **NOT_AVAILABLE** | `config/system_config.yaml` is empty placeholder. |
| Dataset/schema/validation requirements | All | **AVAILABLE** | `docs/05-input-dataset-specification.md`, `docs/data_validator.py`/tests; specification not data. |
| Model/equation/assumption documentation | All | **AVAILABLE** | `docs/04-optimization-model.md`, `docs/optimization-engine.md`, `docs/mathematical-model-review.md`; documents temporary assumptions D-08/R-07/D-09/D-MR-07; no real measurements. |
| Solver/dependency configuration records | kw/kWh/aggregate/RM (solver metadata) | **AVAILABLE** (software/dependency context) | `requirements.txt` pins versions; `docs/solver-configuration.md` records Python/Pyomo/highspy versions and solver settings; per-run calibration metadata not collected. |
| Per-run calibration solver metadata/repeated-run stability evidence | All | **NOT_AVAILABLE** | No real calibration runs/repeated-run evidence; requires future authorized collection after scenario/data readiness. |
| Real-building operational time-series dataset | All | **NOT_AVAILABLE (repository); REQUIRES_OWNER_CONFIRMATION** | `data/input/` is empty; expected `office_building_24h.csv` absent; no real CSV in repository; organization availability unknown. |
| Real time/interval/timezone/clock metadata | All | **NOT_AVAILABLE; REQUIRES_OWNER_CONFIRMATION** | V1 schema/conventions documented, but no real timestamp/timezone/sampling/clock-sync/interval start-end metadata or data. |
| Real building load measurement data | All | **NOT_AVAILABLE; REQUIRES_OWNER_CONFIRMATION** | No real load time series; only synthetic load columns and schema docs; cannot confirm organizational source/meter boundary. |
| Real building load meter location/boundary/accuracy/resolution | All (measurement uncertainty) | **NOT_AVAILABLE; REQUIRES_OWNER_CONFIRMATION** | No meter documentation in repo; must confirm owned/available meter records outside repository. |
| Real PV generation/inverter AC output measurements | All | **NOT_AVAILABLE; REQUIRES_OWNER_CONFIRMATION** | No measured PV data; synthetic `pv_available_kw` is generated not measured. |
| PV installed DC capacity/AC rated capacity/inverter specs | All (kW/PV-04 and scenario/scale metadata) | **NOT_AVAILABLE; REQUIRES_OWNER_CONFIRMATION** | Example `installed_capacity_kwp` illustrative; `max_ac_output_kw: null`; no inverter/manufacturer docs; R-07/D-08 unresolved. |
| PV/inverter meter location/boundary and curtailment/availability evidence | All | **NOT_AVAILABLE; REQUIRES_OWNER_CONFIRMATION** | No meter/inverter/curtailment records; only synthetic profiles. |
| Weather data | PV realism/uncertainty (supporting) | **NOT_AVAILABLE; REQUIRES_OWNER_CONFIRMATION** | No weather/irradiance/temperature files or source metadata. |
| Real battery charge/discharge power measurements | State/SOC/kW/aggregate (battery validation) | **NOT_AVAILABLE; REQUIRES_OWNER_CONFIRMATION** | No real battery measurements; synthetic files have no battery columns; model outputs are not measurements. |
| Real battery SOC measurements and BMS method/accuracy | State/RM (battery validation/uncertainty) | **NOT_AVAILABLE; REQUIRES_OWNER_CONFIRMATION** | No BMS/SOC data or documentation. |
| Battery nominal/usable capacity/efficiency/power limits/specs | State/kW/aggregate/RM | **NOT_AVAILABLE; REQUIRES_OWNER_CONFIRMATION** | Example values are illustrative only; no manufacturer/commissioning/engineering data. |
| Battery degradation/throughput records and non-zero cost basis | RM | **NOT_AVAILABLE; REQUIRES_OWNER_CONFIRMATION** | No records; example degradation cost 0.0 initial-test-only; D-09 non-zero calibration deferred. |
| Real grid import measurement/meter boundary | RM/boundary validation (supporting) | **NOT_AVAILABLE; REQUIRES_OWNER_CONFIRMATION** | No real grid/meter data; synthetic grid values are test/model-derived not measured. |
| Actual tariff schedule/effective periods/TOU/precision/billing data | RM | **NOT_AVAILABLE; REQUIRES_OWNER_CONFIRMATION** | Only synthetic placeholder tariffs; no real tariff/bill data; D-MR-07 V1 energy-only scope. |
| Demand/fixed/tax charges identification | RM scope | **REQUIRES_OWNER_CONFIRMATION** | V1 docs exclude demand/fixed/tax unless approved; no real bills to confirm actual charges/scope. |
| Single-line electrical diagram/inverter topology/AC-DC coupling/meter locations/protection | Engineering/physical validity; scenario metadata | **NOT_AVAILABLE; REQUIRES_OWNER_CONFIRMATION** | No real SLP/topology docs; architecture/diagrams are logical/reference; illustration/reference sketch not engineering drawings; D-08/R-07 pending. |
| Confirmation of common AC bus assumption | All engineering validity | **NOT_AVAILABLE; REQUIRES_OWNER_CONFIRMATION** | D-08/INV-07 explicitly temporary assumption; no site confirmation record; must not infer from sketch. |
| Meter/instrument accuracy/resolution/calibration documentation | All | **NOT_AVAILABLE; REQUIRES_OWNER_CONFIRMATION** | No meter models/calibration/boundary docs; required metadata for uncertainty/detectability. |
| Real-building data provenance/governance/confidentiality/authorization artifacts | All | **NOT_AVAILABLE; REQUIRES_OWNER_CONFIRMATION** | No real data owner/custodian/extraction/checksums/retention/authorization records; protocol §5/§7 requirements apply. |
| Full-precision real-data residual distributions/statistics | All | **NOT_AVAILABLE** | No real data/residual dataset; synthetic test residuals are not production calibration statistics. |
| Calibration-only residual-capture harness/diagnostic configuration | All | **NOT_AVAILABLE** | Protocol requires non-production harness before collection; current production verifier with null OD-3 returns `NOT_RUN`/no numeric residuals for tolerance-dependent checks; ordinary tests use test-only fixtures. |
| Candidate numeric tolerance values / owner numeric approval | All | **NOT_AVAILABLE / NOT_APPROVED** | No candidate values; all four keys `null`; only protocol D-27 approved, not numeric values. |
| Conceptual office illustration/reference sketch | Not valid calibration evidence | **AVAILABLE** (conceptual only) | `assets/images/office-building-concept.*`, `assets/reference/office-solar-sketch.jpg`, `docs/illustration-notes.md`; explicitly not engineering drawings/topology/meter evidence. |

---

## 7. Separate Readiness Assessments

No combined readiness percentage is used; the following dimensions are intentionally separate.

### 7.1 Software verification readiness
**Status: READY FOR SOFTWARE VERIFICATION WITHIN APPROVED SCOPE; CALIBRATION CAPTURE TOOLING NOT READY.**
- Approved OD-3 protocol D-27 exists; verification implementation covers 41 checks, structured reports and fail-closed null tolerance behavior; recorded implementation evidence reports 44 Phase 11 tests / 141 total tests passing (not rerun in this assessment).
- Ordinary software tests operate with all four production OD-3 values `null` and test-only fixtures; no production `PASSED` claim is possible.
- **Gap:** no authorized non-production calibration residual-capture harness/diagnostic configuration exists to expose raw residuals for tolerance-dependent checks while production keys remain `null`; this is a prerequisite for future evidence collection. Passing software tests are not production calibration readiness.

### 7.2 Solver evidence readiness
**Status: PARTIALLY_AVAILABLE — capability/metadata schema available; calibration evidence not collected.**
- Solver config/dependency records exist (`requirements.txt`, `docs/solver-configuration.md`, solver metadata fields in `StageSolveResult`/reports); versions and HiGHS defaults/settings semantics documented.
- **Missing:** per-run real-scenario calibration solver metadata records, applied options/termination/objective-bound evidence across representative scales, repeated-run stability experiments, and real scenario outcomes; no solver experiments executed in this step. Solver outputs/tests are not real-building operational evidence.

### 7.3 Real-building operational data readiness
**Status: NOT_AVAILABLE IN REPOSITORY; REQUIRES_OWNER_CONFIRMATION FOR ORGANIZATIONAL DATA.**
- `data/input/` empty; no real CSV; only 10 synthetic CSVs under `data/synthetic/` explicitly software-test/demonstration data.
- Whether real-building operational data exists elsewhere (utility/BMS/EMS/loggers/historical archive) and whether it is authorized/available under confidentiality controls must be confirmed by the project owner/custodian; absence from Git/repository does not prove organizational absence.

### 7.4 Meter and measurement readiness
**Status: NOT_AVAILABLE; REQUIRES_OWNER_CONFIRMATION.**
- No meter models/accuracy classes/resolution/calibration/sampling/averaging/boundary records or meter locations; no measured load/PV/grid/battery data.
- Measurement uncertainty/accuracy/resolution evidence is required to assess detectability and avoid hiding data errors in tolerances; must be obtained/confirmed outside repository.

### 7.5 Engineering and topology readiness
**Status: NOT_AVAILABLE FOR REAL SITE; REQUIRES_OWNER/ENGINEERING CONFIRMATION.**
- Repository architecture/diagrams are explicitly logical/reference; conceptual illustration/reference sketch are not engineering drawings or installed-equipment evidence. D-08/INV-07 common AC bus and inverter topology remain unverified; R-07 optional PV inverter limit/tolerance unresolved; D-09 degradation basis provisional.
- No single-line diagram, PV/battery inverter topology, AC/DC coupling, meter locations, protection/operational constraints, equipment ratings or common AC bus confirmation exists. Physical topology must not be inferred from the sketch/illustration.

### 7.6 Tariff and financial evidence readiness
**Status: NOT_AVAILABLE FOR REAL TARIFF/BILLING; REQUIRES_OWNER/UTILITY CONFIRMATION.**
- Only synthetic placeholder flat/TOU tariffs exist; no real tariff contract/schedule/effective periods/TOU/billing data/precision/rounding; no real cost reconciliation.
- V1 scope includes grid import energy cost + configured degradation cost only; demand/fixed/tax/export-credit charges are outside V1 unless formally approved; real bills must be checked for actual components, not assumed. Non-zero degradation-cost calibration D-09 remains deferred/pending engineering validation.

### 7.7 Overall OD-3 calibration readiness
**Status: NOT_READY_FOR_CALIBRATION.**
- The methodology/evidence requirements are owner-approved (D-27), and software verification capability is available.
- However, production calibration cannot begin/complete without: real-building operational data (all required fields), meter accuracy/resolution/boundary metadata, verified engineering/topology/equipment/tariff evidence, data governance/provenance/confidentiality authorization, an approved non-production residual-capture harness, repeated-run/solver calibration evidence, and pre-registered evidence/statistics protocol. All four OD-3 keys remain `null` and no numeric values are approved.
- **This is not a Phase 11 acceptance or calibration execution statement:** OD-3 remains NOT_CALIBRATED, numeric values NOT_APPROVED, Phase 11 NOT_ACCEPTED, Phase 12 NOT_STARTED.

---

## 8. Missing Evidence and Owner Questions

### Missing evidence (repository only; organizational availability unconfirmed)
1. Real-building operational data: timestamp/timezone/interval metadata, building load, available PV generation, grid import, battery charge/discharge/SOC (where available), and tariff data in an approved V1-compatible or documentedly mapped format.
2. Meter/instrument documentation: meter source/IDs, location/boundary, accuracy class, resolution/quantization, calibration, sampling/averaging/aggregation, measurement uncertainty.
3. Engineering/topology evidence: actual single-line diagram, PV and battery inverter topology, AC/DC coupling, meter locations, protection/operational constraints, verified equipment capacities/limits/efficiencies, confirmation of the common AC bus assumption.
4. Tariff/financial evidence: actual tariff schedule/effective periods/TOU definitions/rate precision/rounding, billing data/reconciliation, identification of any demand/fixed/tax/export components (outside V1 unless approved), non-zero battery degradation/throughput evidence if applicable.
5. Data governance artifacts: owner/custodian authorization, confidentiality/retention plan, source/extraction lineage, checksums/integrity, missing-data/transform/correction history and reproducibility records.
6. Calibration harness and evidence plan: authorized non-production residual-capture harness/diagnostic configuration, pre-registered scenario matrix, sample/percentile/repeat protocol, residual distributions/statistics, repeated-run stability evidence, boundary/mutation evidence using candidate values, and independent technical review.
7. Any real-data baseline/billing/weather/sub-metering supporting evidence as applicable.

### Owner questions (for future decisions; not performed in this step)
- Does the organization already hold an approved/authorized real-building operational dataset for this building? Who is the data owner/custodian, and what confidentiality/authorization rules apply?
- What are the actual measurement boundaries, meter locations, meter models/accuracy/resolution/calibration and clock/sampling/aggregation conventions for load, PV, grid and battery?
- Are real building load, available PV generation, grid import and battery charge/discharge/SOC measurements available, for what period/resolution, and are they independent of the optimization model?
- What verified PV/battery specifications, inverter topology, AC/DC coupling, single-line diagram, protection/operational constraints and common AC bus confirmation are available? Are D-08/R-07/D-09/D-MR-07 assumptions to be validated or explicitly retained as limitations?
- What is the actual electricity tariff contract/schedule/TOU periods/rate precision/billing data, and do demand/fixed/tax/export components exist in the real bill (noting V1 excludes them unless separately approved)?
- What are the actual battery capacity/usable SOC window/efficiency/power limits, BMS SOC method/accuracy and any degradation/throughput/economic data for non-zero degradation-cost calibration?
- Is Stage 2 two-stage calibration in scope, including an approved `stage2_objective_tolerance_rm` epsilon and representative scenarios?
- Is a non-production calibration-only residual-capture harness authorized/specified, and is the owner willing to authorize data collection under D-27 with the required provenance/retention/confidentiality controls?
- Are weather, sub-metering, utility bills or other supporting data available; and what time horizon/season/operating-state coverage is representative?

---

## 9. Recommended Next Actions

1. **Keep the current status unchanged:** OD-3 protocol OWNER_APPROVED (D-27), OD-3 calibration NOT_CALIBRATED, numeric tolerance values NOT_APPROVED, Phase 11 NOT_ACCEPTED, Phase 12 NOT_STARTED.
2. **Owner data-availability confirmation:** Ask the project owner/data custodian to confirm whether approved real-building data and engineering/meter/tariff records exist outside this repository, designate owners/custodians, and record authorization/confidentiality/retention scope.
3. **Collect/verify governance and provenance first:** establish source/meter IDs, extraction method, checksums/integrity, missing-data/duplicate/transform/correction history, data classification (D-25 categories; no generic `real` label), security/retention and reproducibility archive.
4. **Obtain engineering/meter/tariff evidence:** single-line diagram, inverter/battery topology, AC/DC boundary, meter locations/accuracy/resolution/calibration, verified equipment specs/common AC bus confirmation, real tariff schedule/billing precision and degradation-cost basis if non-zero; resolve or explicitly retain D-08/R-07/D-09/D-MR-07 limitations.
5. **Specify/approve calibration capture prerequisite:** an authorized non-production residual-capture harness/diagnostic configuration (while production OD-3 keys stay `null`), pre-registered scenario matrix, sample/percentile/repeat protocol and evidence archive; ordinary software tests remain null-key/test-fixture based.
6. **Only after owner authorization/data readiness:** collect and validate representative real-building data/scenarios per approved D-27 protocol; run future calibration residual collection/sensitivity/boundary/mutation analysis; produce candidate values with rationale/headroom/detectability; independent technical review; explicit owner numeric approval; only then production configuration and verification; never claim production `PASSED` or Phase 11 acceptance beforehand.
7. **Do not start Phase 12** until Phase 11 is formally accepted after the OD-3 acceptance gate is satisfied.

No data retrieval/calibration/test/solver execution or file modification was performed in Step 12.

---

## 10. Explicit Limitations

- This assessment is **repository-only**. It does not access external systems, connected accounts, utility/BMS/EMS databases or organizational document stores and does not claim that data absent from this repository is unavailable within the organization; such availability is marked `REQUIRES_OWNER_CONFIRMATION`.
- All repository CSV data under `data/synthetic/` are explicitly synthetic software-test/demonstration data; realistic-looking values, example config values and conceptual illustrations are not real-building measurements or engineering specifications.
- No real operational data, meter documentation, engineering topology, real tariff/billing data, calibration residual distributions, candidate numeric tolerances or owner numeric approvals are present.
- The conceptual office illustration and reference sketch are not engineering drawings; they do not establish electrical topology, inverter configuration, meter locations or common AC bus validity.
- Software verification tests/reports (44 Phase 11/141 total recorded in prior reports; not rerun in this step) establish software-level behavior only, not production calibration readiness or physical-system validity.
- No numeric tolerance values were assigned or recommended; all four OD-3 keys remain `null`; no calibration or Phase 11 acceptance occurred; Phase 12 has not started.
- R-07, D-08, D-09 and D-MR-07 engineering/assumption matters remain unresolved/deferred and must be explicitly addressed or retained as limitations before any production calibration/engineering claim.

---

## Status Preservation

- OD-3 protocol: OWNER_APPROVED (D-27)
- OD-3 calibration: NOT_CALIBRATED
- Numeric tolerance values: NOT_APPROVED
- Phase 11: NOT_ACCEPTED
- Phase 12: NOT_STARTED

Only `docs/phase-11-step-12-data-readiness-assessment.md` was created; no source code, tests, configuration, datasets, optimization outputs or owner decisions were modified; no solver experiments, tests, calibration or external data access were performed.
