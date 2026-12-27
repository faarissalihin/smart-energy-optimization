# Smart Energy Optimization System for Office Building

**Official V1 positioning:** **Simulation-Based Engineering Proof of Concept** (owner decision D-28, 2026-12-26).  
**Current acceptance:** **Track 1 PoC — ACCEPTED** under owner decision **D-44** (2026-12-26, simulation-based PoC scope only); see [docs/phase-11-track-1-owner-acceptance-record.md](docs/phase-11-track-1-owner-acceptance-record.md). Production Phase 11 remains **NOT_ACCEPTED**; OD-3 remains **NOT_CALIBRATED**; Track 2 remains **DEFERRED**; Phase 12 remains **NOT_STARTED and UNAUTHORIZED**.

This repository is an early-stage, offline energy optimization software project for a **conceptual** office building. It demonstrates a documented mathematical model, a Pyomo/HiGHS optimization engine, result processing/export and software/model verification using **synthetic or clearly documented illustrative/open data**. It is **not** a real-building-calibrated system, a physical/engineering validation, or a production control or savings tool.

## 1. Project Overview

Smart Energy Optimization System V1 is a simulation-based engineering proof of concept for coordinating solar photovoltaic (PV) generation, battery energy storage, utility grid import and building electrical demand over a 24-hour horizon. The accepted V1 scope is an offline optimization and analysis project using supplied hourly data; it is not a real-time building control system and does not claim verified real-world savings.

The project is being developed in documented phases under `PROJECT-ROADMAP.md`. V1 is the implemented and accepted simulation-based PoC. A proposed **V2 conceptual extension** adds a gas-engine Combined Heat and Power (CHP) system with thermal recovery and thermal balance. V2 CHP is **conceptual documentation only** in the current repository: it is not implemented, tested, calibrated or physically validated.

See [docs/decision-log.md](docs/decision-log.md) and [docs/project-scope-owner-decision-record.md](docs/project-scope-owner-decision-record.md) for approved scope decisions (D-28 to D-33 and D-44).

## 2. Project Objectives

The project aims to demonstrate how a transparent mathematical model and optimization software can coordinate office-building energy resources:

- Model hourly solar PV availability and self-consumption.
- Model battery charging, discharging, state of charge (SOC) and operating constraints.
- Model utility grid electricity import with no grid export and no grid-to-battery charging.
- Minimize modeled grid electricity cost and configured battery degradation cost.
- Preserve explicit solar allocation, curtailment and energy-balance accounting.
- Produce traceable, reproducible results with solver/status metadata and documented limitations.
- Provide a clear conceptual foundation for a possible future V2 CHP/thermal extension.
- Maintain a clear distinction between conceptual/mathematical correctness, software/solver verification, simulation evaluation, real-building calibration and physical/engineering validation.

## 3. V1 Proof of Concept

**Status:** Track 1 — PoC Software and Model Verification is **ACCEPTED** under D-44 for simulation-based PoC scope only (T1-01 through T1-17 SATISFIED; owner self-review, not independent review, with limitation accepted under D-37). Production Phase 11 remains **NOT_ACCEPTED**.

V1 scope:

- **Solar PV self-consumption:** available PV serves building load first; excess PV may charge the battery or be curtailed.
- **Grid electricity import:** import only; no electricity export to the grid.
- **Battery energy storage:** SOC tracking, limits, charge/discharge limits, mutual exclusivity and terminal-SOC policies; battery-disabled configuration supported.
- **No grid-to-battery charging:** battery charging is limited to PV surplus under the approved Solar Surplus Charging policy.
- **Deterministic MILP optimization:** implemented with Pyomo and solved with HiGHS over 24 hourly intervals.
- **Synthetic input data:** `data/synthetic/` contains explicitly labeled synthetic/illustrative datasets, not actual building measurements.

V1 does **not** include CHP, thermal systems, boilers, grid export, AI/ML forecasting, real-time equipment control or multi-building optimization. It has **not** been deployed on an actual building and has **not** undergone physical/engineering validation. Results are simulated/modeled outputs, not measured performance, measured savings or verified payback.

V1 uses deterministic MILP optimization based on supplied hourly input profiles; it does **not** use AI/ML forecasting.

## 4. System Architecture

The static architecture diagram below is the primary README visual. It is a **conceptual diagram** showing the proposed system context, including V1 energy components and a **future conceptual V2 CHP/thermal extension**. Components drawn for V2 CHP, heat recovery, boiler/auxiliary heat, natural gas supply and thermal load are **conceptual only** and are not implemented in V1.

![Smart Energy Optimization System — V2 conceptual energy-flow connection plan](assets/images/smart-energy-building-connection-plan-v2-preview.png)

**Understanding the diagram:**

- **Electrical energy flows:** solar PV, smart inverter/PV boundary context, utility grid/meter, battery storage, CHP electrical output and building electrical load.
- **Thermal energy flows:** recovered jacket-water and exhaust-gas heat, auxiliary heat/boiler context, hot-water supply and cold-water return to the building thermal load.
- **Natural gas supply:** fuel input context for the conceptual gas-engine CHP; gas consumption, fuel properties (including LHV conversion) and equipment parameters are not defined in V1 or in the initial conceptual V2 formulation.
- **EMS/data and control connections:** conceptual monitoring/information links. These are not a verified safety system, physical control system or real-time control implementation.
- **Disclaimer:** the diagram is conceptual and is not an engineering drawing, construction-ready design or evidence of installed equipment. Physical topology, inverter arrangement, meter boundaries and equipment specifications remain unverified. Existing animation assets remain in the repository but are not embedded in this README.

For the accepted V1 mathematical model and architecture assumptions, see [docs/04-optimization-model.md](docs/04-optimization-model.md) and [docs/architecture/system-architecture.md](docs/architecture/system-architecture.md).

## 5. Main Energy-System Components

| Component | Role | Current status |
|---|---|---|
| **Solar PV** | Supplies building electrical load first; excess PV may charge the battery or be curtailed. | V1 mathematical/software scope implemented using synthetic inputs; physical PV and inverter topology not verified. |
| **Smart inverter / PV boundary** | Conceptual AC-side interface for PV; topology-dependent inverter limits remain optional and inactive unless verified. | V1 common AC bus is a temporary modeling assumption; no verified smart-inverter control or physical topology. |
| **Utility grid and meter** | Grid import supplies remaining electrical deficit; grid export is disabled. Meter measurements would require defined physical boundaries and data governance. | V1 models grid import only; no grid export, no grid charging; no verified meter integration or real utility data. |
| **Battery Energy Storage System (BESS)** | Stores PV surplus energy and discharges to serve load subject to SOC/operating constraints. | V1 model implemented with synthetic data; battery-disabled behavior supported; no verified installed battery specifications. |
| **Building electrical load** | Exogenous hourly electrical demand. | V1 input requirement using supplied/synthetic profiles; no actual building data assumed. |
| **Energy Management System (EMS)** | Optimization and scheduling concept coordinating sources and storage. | V1 is an offline deterministic MILP optimization prototype; no real-time monitoring, AI/ML forecasting or physical control system is implemented. |
| **Gas-engine CHP** | Conceptual V2 extension producing electricity and recovered heat from fuel input on an LHV basis. | **V2 conceptual only** — not implemented, calibrated, tested or physically validated. |
| **Natural gas supply** | Conceptual fuel input to the gas-engine CHP. | **V2 conceptual only** — fuel specification, LHV conversion, metering and prices are unresolved. |
| **Heat recovery** | Conceptual useful recovery of jacket-water and exhaust-gas heat. | **V2 conceptual only** — only jacket-water and exhaust-gas streams are included; intercooler heat is excluded. |
| **Boiler / auxiliary heat supply** | Conceptual auxiliary thermal source to meet remaining thermal demand. | **V2 conceptual only** — represented as aggregate $Q_t^{aux}$; fuel consumption, efficiency and operating constraints are not defined. |
| **Building thermal demand** | Conceptual thermal load $H_t$ to be met by recovered heat and auxiliary supply, with possible heat rejection/dump. | **V2 conceptual only** — no thermal demand data, network or storage model is implemented. |

## 6. Mathematical Foundation

The mathematical model uses hourly intervals $t\in T=\{1,\ldots,24\}$ with $\Delta t=1$ hour. Power quantities are in kW; stored energy and energy totals are in kWh; electricity tariffs are in RM/kWh; battery degradation cost is in RM/kWh of AC-side throughput. V2 CHP fuel input is expressed on an LHV basis in $\mathrm{kW}_{\mathrm{LHV}}$.

### V1 assumptions and variables

- Electrical power variables are measured at a **common AC electrical bus** — a temporary modeling assumption, not a verified physical topology.
- $L_t$: building electrical load [kW].
- $PV_t^{avail}$: available PV power at the AC modeling boundary [kW].
- $P_t^{PV,load}, P_t^{PV,charge}, P_t^{PV,curt}$: PV allocated to load, battery charging and curtailment [kW].
- $P_t^{grid}$: utility grid import [kW].
- $P_t^{charge}, P_t^{discharge}$: battery charging and discharging power [kW].
- $SOC_t$: battery stored energy at end of interval $t$ [kWh].
- $y_t\in\{0,1\}$: battery operating mode.
- $C_t^{grid}$: energy-only hourly grid tariff [RM/kWh]; $C^{deg}$: degradation cost per kWh of AC-side battery throughput [RM/kWh]. Demand charges, fixed charges, taxes and complex billing components are excluded from the V1 energy-only objective.

Other model details are documented in [docs/04-optimization-model.md](docs/04-optimization-model.md) and [docs/05-input-dataset-specification.md](docs/05-input-dataset-specification.md).

## 7. Integrated Energy Balance

### V1 electrical balance (approved MR-01 formulation)

$$
P_t^{PV,load}+P_t^{PV,charge}+P_t^{grid}
+P_t^{discharge}=L_t+P_t^{charge}
$$

Under the approved **Solar Surplus Charging** policy, PV serves building load first, battery charging is limited to PV surplus, and PV-to-battery charging equals battery charging:

$$
P_t^{charge}=P_t^{PV,charge}
$$

Therefore the electrical balance simplifies to:

$$
P_t^{PV,load}+P_t^{grid}+P_t^{discharge}=L_t
$$

The PV allocation balance is $P_t^{PV,load}+P_t^{PV,charge}+P_t^{PV,curt}=PV_t^{avail}$, with $P_t^{PV,load}=\min(L_t,PV_t^{avail})$ and $0\le P_t^{PV,charge}\le\max(0,PV_t^{avail}-L_t)$. Grid import is non-negative and limited by a configured maximum; grid export and grid-to-battery charging are not permitted.

### Battery state of charge

With $SOC_0=E^0$:

$$
SOC_t=SOC_{t-1}+\eta_c P_t^{charge}\Delta t-\frac{P_t^{discharge}\Delta t}{\eta_d}
$$

Battery operating range $E^{min}\le SOC_t\le E^{upper}$, power limits and a binary mode variable prevent simultaneous charging and discharging. Terminal-SOC policies (`cyclic`, `minimum`, `target`) are configurable; battery-disabled behavior sets battery flows to zero and reports SOC/SOC% as `null` (never as 0% SOC).

### V2 conceptual CHP extension

The proposed V2 extension adds CHP electrical output to the common AC electrical balance and adds a separate thermal balance; equations are given in §9. V1 equations and assumptions remain unchanged unless a future explicit owner decision approves a documented extension.

## 8. Optimization Concept

V1 is a deterministic MILP optimization model implemented with **Pyomo 6.11.0** and solved using **HiGHS** through `highspy 1.16.1`:

- **Stage 1:** minimize modeled operating cost over the 24-hour horizon.
- **Stage 2:** minimize PV curtailment subject to the Stage 1 cost limit $Z\le Z^*+\epsilon$ when `stage2_objective_tolerance_rm` ($\epsilon$) is explicitly configured. If $\epsilon$ is unset, Stage 2 does not run; no hidden default is substituted.
- **Tolerances are distinct:** $\epsilon$ is a Stage 2 optimization tolerance [RM], not a verification residual tolerance. The four OD-3 production verification tolerances remain `null`/NOT_APPROVED; production verification with unset tolerances is fail-closed (`NOT_RUN`), and no production `PASSED` calibration claim is made.
- **Inputs and outputs:** validated hourly CSV and YAML configuration; interval CSV and daily JSON summary exports. `validation_status="not_validated"` is intentionally preserved in Phase 10 exports; Phase 11 verification is a separate report/status.

The accepted Track 1 PoC demonstrates conceptual/mathematical model correctness, software/solver verification and simulation-based evaluation using synthetic data. Real-building calibration (Track 2) and physical/engineering validation remain deferred.

## 9. V2 Conceptual CHP Extension

**V2 CHP is conceptual documentation only.** It has not been implemented as optimization code, tested against a CHP model, calibrated with equipment data, or physically validated. It does not change V1 acceptance or current project statuses.

### Gas-engine CHP and heat recovery

Fuel energy input on an LHV basis $F_t$ [$\mathrm{kW}_{\mathrm{LHV}}$]:

$$
F_t \quad [\mathrm{kW}_{\mathrm{LHV}}]
$$

$$
P_t^{CHP}=\eta_e F_t
$$

Available jacket-water and exhaust-gas heat before recovery:

$$
Q_t^{jacket,avail}=\eta_{jacket}F_t
$$

$$
Q_t^{exhaust,avail}=\eta_{exhaust}F_t
$$

Useful recovered heat:

$$
Q_t^{jacket,use}=\eta_{jacket,rec}Q_t^{jacket,avail}
$$

$$
Q_t^{exhaust,use}=\eta_{exhaust,rec}Q_t^{exhaust,avail}
$$

$$
Q_t^{recovered,use}=Q_t^{jacket,use}+Q_t^{exhaust,use}
$$

Only jacket-water and exhaust-gas heat recovery are included in the initial V2 formulation. **Intercooler heat recovery is excluded.** Available heat is not automatically useful heat; recovery losses and unused heat are distinguished from $Q_t^{recovered,use}$. No numerical efficiencies, recovery fractions, capacities or fuel properties are assumed.

### Extended electrical balance and CHP output limit

$$
P_t^{PV,load}+P_t^{PV,charge}+P_t^{grid}
+P_t^{discharge}+P_t^{CHP}=L_t+P_t^{charge}
$$

Preserving V1's Solar Surplus equality $P_t^{charge}=P_t^{PV,charge}$ gives:

$$
P_t^{PV,load}+P_t^{grid}+P_t^{discharge}+P_t^{CHP}=L_t
$$

Because grid import and battery discharge are non-negative and $P_t^{PV,load}=\min(L_t,PV_t^{avail})$, initial conceptual V2 limits CHP electrical output to remaining on-site demand after PV-to-load:

$$
0\le P_t^{CHP}\le L_t-P_t^{PV,load}
=\max\left(0,L_t-PV_t^{avail}\right)
$$

No CHP export to the grid, no CHP-to-battery charging and no CHP electrical curtailment/dump variable are included in the initial conceptual model. Excess CHP electrical output is avoided by reducing fuel input/output (including CHP off); under preserved V1 Solar Surplus constraints, CHP electrical output is zero when PV covers the building load. Separate future owner approval would be required to permit minimum-load/heat-only operation, electrical curtailment/dumping, CHP battery charging or export.

### Thermal balance

$$
Q_t^{recovered,use}+Q_t^{aux}=H_t+Q_t^{dump}
$$

- $H_t$: building thermal demand [kW thermal].
- $Q_t^{aux}$: aggregate auxiliary thermal supply [kW thermal], potentially a boiler or other backup heat source; its fuel consumption, efficiency, capacity and operating constraints are **not defined** in this initial conceptual formulation.
- $Q_t^{dump}$: unused/rejected heat [kW thermal]. Recovered heat is not assumed to be always usable.

No thermal storage, CHP start-up/shutdown, ramping, minimum/maximum output, part-load efficiency curve or CHP on/off/heat-only operating constraints are included in the initial conceptual model; no numerical CHP or boiler parameters are defined. Overall CHP efficiency is only meaningful when all efficiency terms share a consistent LHV fuel basis without double counting useful electrical and recovered thermal energy.

## 10. Scope and Limitations

### V1 vs V2 scope distinction

- **V1 — implemented simulation-based PoC:** solar PV self-consumption, grid import only, battery storage, deterministic MILP, synthetic inputs, hourly intervals, no grid export and no grid-to-battery charging. V1 is not a real-building validation or production control system.
- **V2 — conceptual CHP/thermal extension:** gas-engine CHP electricity, jacket-water and exhaust-gas heat recovery, and auxiliary thermal supply; no intercooler recovery; conceptual documentation only, not implemented or physically validated.

### Data, engineering and claim limitations

- `data/synthetic/` contains synthetic/illustrative datasets only; they are not actual operational data.
- No real building electrical/thermal data, meter records, equipment specifications, verified tariffs or engineering drawings are present or assumed.
- The common AC bus, inverter boundaries, meter locations, equipment ratings and battery/CHP parameters are unverified; D-08, R-07, D-09 and D-MR-07 remain recorded limitations/deferred items in [docs/decision-log.md](docs/decision-log.md).
- **No real-building calibration, physical/engineering validation, measured energy savings, verified payback or production readiness is claimed.**
- OD-3 remains **NOT_CALIBRATED**; all four OD-3 production tolerance keys remain `null`/NOT_APPROVED. Production Phase 11 remains **NOT_ACCEPTED**; Track 2 remains **DEFERRED**; Phase 12 remains **NOT_STARTED and UNAUTHORIZED**.
- AI-based capabilities remain future vision/future development topics; V1 has no AI/ML forecasting or real-time control.
- The static architecture diagram and existing illustration assets are conceptual illustrations, not engineering drawings or evidence of installed equipment.

### Evidence and claim boundaries (A–E)

| Category | Meaning | Current position |
|---|---|---|
| **A. Conceptual and mathematical model correctness** | Internal consistency of documented equations, units, assumptions and model review. | Supported at model/specification level within documented assumptions. |
| **B. Software implementation and solver verification** | Implementation matches the model; loader/validator/model/solver/result/verifier workflows are software-verified. | Supported at software level using synthetic/test evidence. |
| **C. Simulation-based performance evaluation** | Modeled scenario/sensitivity/comparison behavior using synthetic or documented illustrative/open data. | Supported as simulation-based evaluation only; results are simulated/modeled. |
| **D. Real-building calibration** | Production OD-3 numerical tolerance calibration using real operational, meter, engineering and tariff evidence with owner-approved values. | Deferred — OD-3 NOT_CALIBRATED; numeric tolerances NOT_APPROVED; all four keys `null`. |
| **E. Physical and engineering validation** | Verification of actual installed topology, equipment, meter boundaries, protection and site conditions. | Deferred — not established; requires qualified engineering evidence and owner approval. |

Do not treat evidence for A, B or C as proof of D or E.

### Explicit non-claims

This project does not claim:

- that the system has been validated, calibrated or tested on an actual building;
- measured building performance, measured or guaranteed energy/cost savings, payback periods or financial returns;
- use of actual operational, meter, equipment, engineering or utility-billing data;
- verified physical topology, installed equipment, inverter configuration, meter boundaries, safety or construction readiness;
- that passing software tests or solver `OPTIMAL` status is production OD-3 calibration or a production verification `PASSED` result;
- that production Phase 11 or Track 2 is accepted, or Phase 12 has started (Track 1 acceptance under D-44 is limited to the simulation-based PoC scope only);
- that V2 CHP/thermal concepts are implemented operational features.

## 11. Future Development

- **Real-building calibration and validation pathway:** deferred future work requiring authorized real-building operational, meter, engineering and tariff evidence, separate owner authorization and explicit numeric tolerance approval; see [docs/phase-11-od3-calibration-protocol.md](docs/phase-11-od3-calibration-protocol.md) and [docs/phase-11-step-13-evidence-acquisition-plan.md](docs/phase-11-step-13-evidence-acquisition-plan.md).
- **V2 conceptual CHP/thermal extension:** future documentation/engineering work may refine CHP parameters, thermal demand data, auxiliary heat modelling and operating constraints; no CHP implementation, physical validation or Phase 18 authorization is implied.
- **Future AI/ML and advanced features:** AI-based capabilities and CHP are future vision/V2 topics, not current V1 scope. Phase 12 remains NOT_STARTED and UNAUTHORIZED; subsequent phases require separate explicit owner approval.

## 12. Installation / Quickstart

> **Quickstart verification status:** The Python API Quickstart was **successfully executed on 2026-12-26** in the existing project virtual environment with verified dependencies: **Python 3.12.3, Pyomo 6.11.0, highspy 1.16.1, numpy 1.26.4, PyYAML 6.0.1**. Verified results: 24 hourly intervals loaded and validated; HiGHS returned **`OPTIMAL` for Stage 1** (`stage1_only_stage2_not_configured`, valid dispatch available); CSV export produced **24 rows and 13 columns**; JSON export succeeded with matching **`run_id="daily_demo"`** and timestamp. Verification used a temporary output directory outside the repository and did not modify repository files. This verifies **software execution only**; it is not production or physical/engineering validation, does not calibrate OD-3 tolerances, and does not demonstrate real-building performance or measured savings.

### 12.1 Prerequisites and dependencies

- Python **3.12.3** (the verified test environment; see [docs/solver-configuration.md](docs/solver-configuration.md)).
- Pinned Python dependencies in [requirements.txt](requirements.txt): `Pyomo==6.11.0`, `highspy==1.16.1`, `numpy==1.26.4`, `PyYAML==6.0.1`.
- HiGHS is accessed through Pyomo's `highspy` backend; no separate `highs` executable is required with `highspy` installed.

### 12.2 Virtual environment setup and installation

From the repository root:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
```

No system-wide installation is required. Use the project virtual environment for all commands. Detailed solver integration and version records are in [docs/solver-configuration.md](docs/solver-configuration.md).

### 12.3 Configuration

- Use [config/system_config.example.yaml](config/system_config.example.yaml) as the illustrative development template. Its values are synthetic/development values, not verified building or equipment specifications.
- The local `config/system_config.yaml` file is ignored by Git and is not included in a fresh clone. Create it locally by copying `config/system_config.example.yaml` and adjusting the settings as needed.
- The example configuration intentionally leaves all four OD-3 production verification tolerance keys **`null`** (`validation_residual_tolerance_kw`, `validation_residual_tolerance_kwh`, `validation_residual_tolerance_kwh_aggregate`, `validation_residual_tolerance_rm`) and leaves `stage2_objective_tolerance_rm` (`ε`) **`null`**. OD-3 remains **NOT_CALIBRATED** and numeric tolerances remain **NOT_APPROVED**.
- Configuration schema and validation rules are in [docs/05-input-dataset-specification.md](docs/05-input-dataset-specification.md) §5–§6.

### 12.4 Synthetic dataset selection

All files in `data/synthetic/` are **synthetic/illustrative simulations**, not actual building measurements. See [docs/sample-data-assumptions.md](docs/sample-data-assumptions.md) for all ten profiles and their intended context.

| Dataset | Intended demonstration use |
|---|---|
| `data/synthetic/daily_input.csv` | **Recommended first demonstration:** simple 24-hour baseline compatible with the example configuration as-is (Stage 1-only because ε is `null`; battery remains at initial SOC under cyclic policy). |
| `data/synthetic/scenario_solar_surplus.csv` | PV surplus, battery charging, curtailment and two-stage example; set `stage2_objective_tolerance_rm` in a local/in-memory configuration to run Stage 2. |
| `data/synthetic/scenario_battery_disabled.csv` | Battery-disabled behavior; requires setting `battery.enabled: false` (with cyclic terminal SOC policy). |
| `data/synthetic/scenario_tou_tariff.csv` | Synthetic time-of-use tariff variation; set `stage2_objective_tolerance_rm` for two-stage curtailment. |

Other synthetic scenarios (`low_load`, `high_load`, `low_solar`, `solar_deficit`, `battery_soc_limits`, `battery_power_limits`) and full input schema, units, timestamps and validation rules are documented in [docs/sample-data-assumptions.md](docs/sample-data-assumptions.md) and [docs/05-input-dataset-specification.md](docs/05-input-dataset-specification.md).

### 12.5 Quickstart using the existing Python API

There is **no optimization CLI** in this repository; optimization is run through the existing Python API. The following example uses `daily_input.csv` and the example configuration. `PYTHONPATH=src` is required because the `src/optimization` package is not installed as a Python package.

```bash
PYTHONPATH=src .venv/bin/python - <<'PY'
from optimization.data_loader import load_csv_dataset, load_yaml_config
from optimization.data_validator import validate_dataset
from optimization.solver import solve_optimization
from optimization.result_processor import DatasetMetadata, extract_results
from optimization.result_exporter import export_results

config = load_yaml_config("config/system_config.example.yaml")
intervals = validate_dataset(load_csv_dataset("data/synthetic/daily_input.csv"), config)
solve_result = solve_optimization(intervals, config)
if not solve_result.valid_dispatch_available or solve_result.accepted_solution is None:
    raise RuntimeError(f"No accepted dispatch: {solve_result.outcome}")

processed = extract_results(
    solve_result,
    intervals,
    config,
    DatasetMetadata("daily_input", "synthetic"),
    run_id="daily_demo",
)
exported = export_results(processed, config, output_dir="data/output")
print("CSV:", exported.csv_path)
print("JSON:", exported.json_path)
PY
```

> **Execution verification:** the Python API sequence above was successfully executed on **2026-12-26** as described in the Quickstart verification status. The verification directed `output_dir` to a temporary directory outside the repository (rather than `data/output/`) and made no repository changes. There is no optimization CLI; this is a Python API demonstration. If you run it yourself, use a fresh temporary output directory or unique `run_id` to avoid overwriting previous outputs.

To run the existing automated test suite instead:

```bash
.venv/bin/python -m unittest discover -s tests -v
```

**Known setup notes and limitations:** the example configuration uses `stage2_objective_tolerance_rm: null`, so `daily_input.csv` runs Stage 1-only (`stage1_only_stage2_not_configured`). Setting ε or enabling two-stage curtailment requires an in-memory or local configuration change; do not write production OD-3 tolerance values. `scenario_battery_disabled.csv` requires the battery-disabled override. Generated outputs use unique `run_id` and timestamped filenames and do not overwrite existing files; choose a distinct `run_id` or output directory for repeat runs.

### 12.6 Expected outputs

When both output flags are enabled in the configuration (the example sets `save_interval_results`, `save_daily_summary` and `export_csv` to `true`), `export_results` writes to `data/output/`:

- `optimization_results_YYYYMMDD_HHMMSS_<run_id>.csv` — 24 ordered hourly interval rows with 13 columns.
- `optimization_summary_YYYYMMDD_HHMMSS_<run_id>.json` — daily summary, solver/workflow metadata and indicators; both files share the same `run_id`.

For the example above with `run_id="daily_demo"`, the timestamp comes from the run time in `project.timezone` (`Asia/Kuala_Lumpur` in the example), so exact filenames depend on when it is run. Output schemas are specified in [docs/05-input-dataset-specification.md](docs/05-input-dataset-specification.md) §8–§9 and [docs/phase-10-implementation-report.md](docs/phase-10-implementation-report.md) §4.

**Important CSV fields:** `timestamp`, `building_load_kw`, `pv_available_kw`, `pv_to_load_kw`, `pv_to_battery_kw`, `pv_curtailed_kw`, `grid_import_kw`, `battery_charge_kw`, `battery_discharge_kw`, `battery_soc_kwh`, `battery_soc_percent`, `grid_cost_rm`, `battery_degradation_cost_rm`.

**Important JSON summary fields:** `run_id`, `export_timestamp`, `dataset_id`, `dataset_type` (`synthetic`), `simulation`, `solver`, `workflow`, `energy_kwh` (load, PV, grid, battery and curtailment totals), `cost_rm` (`grid_import`, `battery_degradation`, `total_operating`), `soc` (`initial_kwh`, `final_kwh`), `indicators` and `validation_status`.

- **`validation_status="not_validated"` is intentional** in Phase 10 CSV/JSON exports; it is not an error and does not mean the optimization failed. Phase 11 verification is a separate report/status and does not alter Phase 10 exports.
- **Disabled battery:** `battery_soc_kwh` and `battery_soc_percent` are `null` (and battery flows are zero). `null` SOC must **not** be interpreted or displayed as 0 kWh or 0% SOC.
- **Modeled values:** costs and indicators are modeled simulation results from synthetic inputs; they are not actual utility bills, measured performance, measured savings or verified payback.
- **OD-3 verification:** with all four production verification tolerance keys `null`, production verification remains fail-closed (`NOT_RUN`); no production `PASSED` or calibration claim is made. Test-only diagnostic fixtures are non-production only.

## 13. License

Released under the [MIT License](LICENSE). Copyright (c) 2026 Muhammad Faaris Salihin Mohd Firdaus.

> **Status:** V1 is a simulation-based engineering proof of concept under owner decisions D-28 to D-33 and D-44 (2026-12-26). **Track 1 PoC is ACCEPTED** under D-44 for simulation-based PoC scope only (all T1-01–T1-17 SATISFIED; owner self-review, not independent, limitation accepted under D-37). Production Phase 11 remains **NOT_ACCEPTED**; OD-3 calibration **NOT_CALIBRATED**; all four numeric tolerances **NOT_APPROVED** (`null`); Track 2 **DEFERRED**; Phase 12 **NOT_STARTED and UNAUTHORIZED**. V2 CHP/thermal content is conceptual only. Track 1 acceptance does not imply real-building calibration, physical/engineering validation, measured savings, verified payback or production readiness. Details may change only through explicit owner decisions.
