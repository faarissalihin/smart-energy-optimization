# Smart Energy Optimization System for Office Building

**Official V1 positioning:** **Simulation-Based Engineering Proof of Concept** (owner decision D-28, 2026-12-26).
**Current acceptance:** **Track 1 PoC — ACCEPTED** under owner decision **D-44** (2026-12-26, simulation-based PoC scope only); see [docs/phase-11-track-1-owner-acceptance-record.md](docs/phase-11-track-1-owner-acceptance-record.md). Production Phase 11 remains **NOT_ACCEPTED**; OD-3 remains **NOT_CALIBRATED**; Track 2 remains **DEFERRED**; Phase 12 remains **NOT_STARTED and UNAUTHORIZED**.

This repository is an early-stage, offline energy optimization software project for a **conceptual** office building. It demonstrates a documented mathematical model, a Pyomo/HiGHS optimization engine, result processing/export and software/model verification using **synthetic or clearly documented illustrative/open data**. It is **not** a real-building-calibrated system, a physical/engineering validation, or a production control or savings tool. See [docs/decision-log.md](docs/decision-log.md) and [docs/project-scope-owner-decision-record.md](docs/project-scope-owner-decision-record.md) for the approved scope decisions (D-28 to D-33 and D-44).

## Current Scope (V1)

V1 models:

- Rooftop solar PV generation.
- Battery energy storage (including a battery-disabled configuration).
- Grid electricity import only (no electricity export, no grid battery charging).
- Building electrical load.
- Hourly offline optimization and scheduling over a 24-hour horizon (no real-time equipment control).

V1 excludes CHP, thermal systems, boilers, grid export, AI forecasting/control, real-time control and multi-building optimization.

## Quickstart

> **Quickstart verification status:** The Python API Quickstart was **successfully executed on 2026-12-26** in the existing project virtual environment with verified dependencies: **Python 3.12.3, Pyomo 6.11.0, highspy 1.16.1, numpy 1.26.4, PyYAML 6.0.1**. Verified results: 24 hourly intervals loaded and validated; HiGHS returned **`OPTIMAL` for Stage 1** (`stage1_only_stage2_not_configured`, valid dispatch available); CSV export produced **24 rows and 13 columns**; JSON export succeeded with matching **`run_id="daily_demo"`** and timestamp. Verification used a temporary output directory outside the repository and did not modify repository files. This verifies **software execution only**; it is not production or physical/engineering validation, does not calibrate OD-3 tolerances, and does not demonstrate real-building performance or measured savings.

### Prerequisites and dependencies

- Python **3.12.3** (the verified test environment; see [docs/solver-configuration.md](docs/solver-configuration.md)).
- Pinned Python dependencies in [requirements.txt](requirements.txt): `Pyomo==6.11.0`, `highspy==1.16.1`, `numpy==1.26.4`, `PyYAML==6.0.1`.
- HiGHS is accessed through Pyomo's `highspy` backend; no separate `highs` executable is required with `highspy` installed.

### Virtual environment setup and installation

From the repository root:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
```

No system-wide installation is required. Use the project virtual environment for all commands. Detailed solver integration and version records are in [docs/solver-configuration.md](docs/solver-configuration.md).

### Configuration

- Use [config/system_config.example.yaml](config/system_config.example.yaml) as the illustrative development template. Its values are synthetic/development values, not verified building or equipment specifications.
- The local `config/system_config.yaml` file is ignored by Git and is not included in a fresh clone. Create it locally by copying `config/system_config.example.yaml` and adjusting the settings as needed.
- The example configuration intentionally leaves all four OD-3 production verification tolerance keys **`null`** (`validation_residual_tolerance_kw`, `validation_residual_tolerance_kwh`, `validation_residual_tolerance_kwh_aggregate`, `validation_residual_tolerance_rm`) and leaves `stage2_objective_tolerance_rm` (`ε`) **`null`**. OD-3 remains **NOT_CALIBRATED** and numeric tolerances remain **NOT_APPROVED**.
- Configuration schema and validation rules are in [docs/05-input-dataset-specification.md](docs/05-input-dataset-specification.md) §5–§6.

### Synthetic dataset selection

All files in `data/synthetic/` are **synthetic/illustrative simulations**, not actual building measurements. See [docs/sample-data-assumptions.md](docs/sample-data-assumptions.md) for all ten profiles and their intended context.

| Dataset | Intended demonstration use |
|---|---|
| `data/synthetic/daily_input.csv` | **Recommended first demonstration:** simple 24-hour baseline compatible with the example configuration as-is (Stage 1-only because ε is `null`; battery remains at initial SOC under cyclic policy). |
| `data/synthetic/scenario_solar_surplus.csv` | PV surplus, battery charging, curtailment and two-stage example; set `stage2_objective_tolerance_rm` in a local/in-memory configuration to run Stage 2. |
| `data/synthetic/scenario_battery_disabled.csv` | Battery-disabled behavior; requires setting `battery.enabled: false` (with cyclic terminal SOC policy). |
| `data/synthetic/scenario_tou_tariff.csv` | Synthetic time-of-use tariff variation; set `stage2_objective_tolerance_rm` for two-stage curtailment. |

Other synthetic scenarios (`low_load`, `high_load`, `low_solar`, `solar_deficit`, `battery_soc_limits`, `battery_power_limits`) are documented in [docs/sample-data-assumptions.md](docs/sample-data-assumptions.md). Full input schema, units, timestamps and validation rules are in [docs/05-input-dataset-specification.md](docs/05-input-dataset-specification.md).

### Quickstart using the existing Python API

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

### Expected outputs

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

## Conceptual and Mathematical Model Assumptions

The documented V1 model ([docs/04-optimization-model.md](docs/04-optimization-model.md)) uses a common AC bus as a temporary modeling assumption, AC-side battery degradation cost basis, energy-only hourly electricity tariffs, and Solar Surplus Charging (PV serves load first; battery charges only from PV surplus). Physical topology, inverter arrangement, meter boundaries and equipment specifications are **not verified**. All provisional/deferred assumptions (including D-08, R-07, D-09 and D-MR-07) remain recorded in [docs/decision-log.md](docs/decision-log.md).

## Data, Examples and Limitations

- `data/synthetic/` contains explicitly labeled **synthetic** datasets for software testing and simulation demonstrations only; they are not actual operational data.
- [config/system_config.example.yaml](config/system_config.example.yaml) is an **illustrative example/template**; engineering values are not verified specifications. The four OD-3 production tolerance keys remain `null`/unapproved.
- [docs/illustration-notes.md](docs/illustration-notes.md) and `assets/images/office-building-concept.*` are conceptual illustrations, not engineering drawings or evidence of installed equipment.

## Software and Solver Verification

Software/model verification covers the implemented loader/validator, Pyomo mathematical model construction, HiGHS solver workflow, result processing/export and the Phase 11 independent verification implementation. Automated tests are recorded as passing under synthetic/test conditions (including real HiGHS workflows); test-only tolerance fixtures are isolated non-production diagnostics and do not constitute production numerical calibration. Production verification with null OD-3 tolerances remains fail-closed (`NOT_RUN`), and no production `PASSED` status is claimed.

## Simulation-Based Performance Evaluation

Optimization runs and scenario demonstrations using synthetic or documented illustrative/open data show **modeled/simulated** behavior under stated assumptions and configurations. They are not measured building performance and do not establish real-world energy or cost savings.

## Evidence and Claim Boundaries (A–E)

Do not treat evidence for A, B or C as proof of D or E.

| Category | Meaning | Current position |
|---|---|---|
| **A. Conceptual and mathematical model correctness** | Internal consistency of documented equations, units, assumptions and model review. | **Supported** at model/specification level within documented assumptions. |
| **B. Software implementation and solver verification** | Implementation matches the model; loader/validator/model/solver/result/verifier workflows are software-verified. | **Supported** at software level using synthetic/test evidence. |
| **C. Simulation-based performance evaluation** | Modeled scenario/sensitivity/comparison behavior using synthetic or documented illustrative/open data. | **Supported** as simulation-based evaluation only; results are simulated/modeled. |
| **D. Real-building calibration** | Production OD-3 numerical tolerance calibration using real operational, meter, engineering and tariff evidence with owner-approved values. | **Deferred** — OD-3 calibration NOT_CALIBRATED; numeric tolerances NOT_APPROVED; all four OD-3 keys remain `null`. |
| **E. Physical and engineering validation** | Verification of actual installed topology, equipment, meter boundaries, protection and site conditions. | **Deferred** — not established; requires qualified engineering evidence and owner approval. |

The current project supports **A, B and C** within documented assumptions and synthetic/simulated scope; **D and E remain deferred**. Software/model verification and simulation results must never be presented as proof of real-building calibration or physical/engineering validation.

## Explicit Non-Claims

This project does **not** claim:

- that the system has been validated, calibrated or tested on an actual building;
- measured building performance, measured or guaranteed energy/cost savings, payback periods or financial returns;
- use of actual operational, meter, equipment, engineering or utility-billing data;
- verified physical topology, installed equipment, inverter configuration, meter boundaries, safety or construction readiness;
- that passing software tests or solver `OPTIMAL` status is production OD-3 calibration or a production verification `PASSED` result;
- that production Phase 11 or Track 2 is accepted, or Phase 12 has started (Track 1 acceptance under D-44 is limited to the simulation-based PoC scope only).

## Acceptance Tracks and OD-3

Under D-29, Phase 11 has two independent acceptance tracks:

- **Track 1 — PoC Software and Model Verification:** conceptual/mathematical correctness within documented assumptions, software implementation/solver verification, and simulation-based evaluation; assessable without real-building data. **ACCEPTED** by the project owner under **D-44 (2026-12-26)** for simulation-based PoC scope only: all criteria T1-01–T1-17 SATISFIED, based on documented synthetic/test evidence and an owner self-review (not an independent review; limitation accepted under D-37). See [docs/phase-11-track-1-owner-acceptance-record.md](docs/phase-11-track-1-owner-acceptance-record.md) and [docs/phase-11-track-1-assessment-report.md](docs/phase-11-track-1-assessment-report.md).
- **Track 2 — Real-Building Calibration and Physical/Engineering Validation:** OD-3 production numerical calibration, real operational/meter evidence, physical topology/equipment/engineering validation. **DEFERRED** until sufficient authorized real-building evidence exists. Track 1 acceptance does not imply Track 2 acceptance, OD-3 calibration/values, physical validation, measured savings, production readiness or production `PASSED`.

OD-3 status: protocol owner-approved under D-27 (methodology/evidence requirements only); calibration **NOT_CALIBRATED**; numeric tolerances **NOT_APPROVED** (all four keys `null`). Existing OD-3 production verification requirements remain unchanged and are not weakened by this positioning.

## Future Real-Building Calibration and Validation Pathway

Future real-building calibration and physical/engineering validation remain deferred, retained future work (D-31). The pathway uses the approved OD-3 calibration protocol ([docs/phase-11-od3-calibration-protocol.md](docs/phase-11-od3-calibration-protocol.md), D-27) and the EV-01–EV-11 evidence acquisition plan ([docs/phase-11-step-13-evidence-acquisition-plan.md](docs/phase-11-step-13-evidence-acquisition-plan.md)), with the Step 14 owner data availability worksheet prepared but uncompleted. Activating this pathway requires separate explicit owner authorization and authorized real-building evidence; no data acquisition or external contact is currently authorized.

## Future Plans (V2)

AI-based capabilities and Combined Heat and Power (CHP) are future vision/V2 topics, not current V1 scope.

> **Status:** V1 is a simulation-based engineering proof of concept under owner decisions D-28 to D-33 and D-44 (2026-12-26). **Track 1 PoC is ACCEPTED** under D-44 for simulation-based PoC scope only (all T1-01–T1-17 SATISFIED; owner self-review, not independent, limitation accepted under D-37). Production Phase 11 remains **NOT_ACCEPTED**; OD-3 calibration **NOT_CALIBRATED**; all four numeric tolerances **NOT_APPROVED** (`null`); Track 2 **DEFERRED**; Phase 12 **NOT_STARTED and UNAUTHORIZED**. Track 1 acceptance does not imply real-building calibration, physical/engineering validation, measured savings, verified payback or production readiness. Details may change only through explicit owner decisions.

## License

Released under the [MIT License](LICENSE). Copyright (c) 2026 Muhammad Faaris Salihin Mohd Firdaus.
