#!/usr/bin/env python3
"""Generate deterministic synthetic datasets for V1 (Phase 06).

All values are synthetic/illustrative development data, not measured building data.
The script uses only the Python standard library and has no external dependencies.

Usage:
    python3 scripts/generate_synthetic_data.py
    python3 scripts/generate_synthetic_data.py --output-dir data/synthetic
"""

from __future__ import annotations

import argparse
import csv
import datetime
import math
from pathlib import Path

COLUMNS = (
    "timestamp",
    "building_load_kw",
    "pv_available_kw",
    "grid_tariff_rm_per_kwh",
)
NUM_INTERVALS = 24
FLAT_TARIFF_RM_PER_KWH = 0.50
TIMESTAMP_START = datetime.datetime(
    2026, 1, 1, 0, 0, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=8))
)

# Baseline profile exactly matches docs/05-input-dataset-specification.md §4.
BASELINE_LOAD_KW = (
    420, 400, 390, 380, 390, 410, 450, 520, 620, 700, 760, 800,
    820, 810, 790, 760, 720, 680, 620, 580, 540, 500, 470, 440,
)
BASELINE_PV_KW = (
    0, 0, 0, 0, 0, 0, 5, 20, 40, 65, 80, 90,
    95, 90, 75, 55, 30, 10, 0, 0, 0, 0, 0, 0,
)

# Hand-designed synthetic profiles (all arrays are explicit and auditable).
SOLAR_SURPLUS_LOAD_KW = (
    55, 50, 48, 46, 48, 52, 60, 70, 55, 50, 45, 42,
    40, 42, 45, 50, 58, 75, 85, 80, 72, 65, 60, 58,
)
SOLAR_SURPLUS_PV_KW = (
    0, 0, 0, 0, 0, 0, 10, 30, 55, 75, 90, 100,
    100, 90, 75, 55, 30, 10, 0, 0, 0, 0, 0, 0,
)
SOLAR_DEFICIT_LOAD_KW = (
    420, 400, 390, 380, 390, 410, 450, 520, 620, 700, 760, 800,
    820, 810, 790, 760, 720, 680, 620, 580, 540, 500, 470, 440,
)
SOLAR_DEFICIT_PV_KW = (
    0, 0, 0, 0, 0, 0, 2, 5, 8, 10, 12, 15,
    12, 8, 5, 2, 0, 0, 0, 0, 0, 0, 0, 0,
)
SOC_LIMITS_LOAD_KW = (
    120, 120, 80, 70, 70, 75, 80, 85, 70, 45, 35, 30,
    30, 32, 38, 50, 70, 100, 140, 140, 120, 100, 85, 80,
)
SOC_LIMITS_PV_KW = (
    0, 0, 0, 0, 0, 0, 10, 25, 50, 80, 100, 100,
    100, 95, 85, 65, 40, 15, 0, 0, 0, 0, 0, 0,
)
POWER_LIMITS_LOAD_KW = (
    80, 80, 75, 70, 70, 75, 80, 85, 75, 55, 40, 30,
    25, 30, 40, 55, 75, 95, 130, 140, 130, 110, 95, 85,
)
POWER_LIMITS_PV_KW = (
    0, 0, 0, 0, 0, 0, 15, 35, 60, 85, 100, 100,
    100, 95, 85, 65, 40, 15, 0, 0, 0, 0, 0, 0,
)
TOU_TARIFF_RM_PER_KWH = (
    0.20, 0.20, 0.20, 0.20, 0.20, 0.20, 0.25, 0.30, 0.35, 0.35, 0.30, 0.25,
    0.25, 0.25, 0.30, 0.35, 0.45, 0.75, 0.85, 0.85, 0.85, 0.75, 0.60, 0.35,
)


def round_half_up_nonnegative(value: float) -> int:
    """Round a non-negative number to nearest integer using floor(x + 0.5)."""
    if value < 0:
        raise ValueError(f"Rounding helper only supports non-negative values: {value}")
    return int(math.floor(value + 0.5))


def build_profiles() -> dict[str, tuple[tuple[float, ...], tuple[float, ...], tuple[float, ...]]]:
    """Return filename -> (load_kw, pv_available_kw, tariff_rm_per_kwh)."""
    flat_tariff = tuple([FLAT_TARIFF_RM_PER_KWH] * NUM_INTERVALS)

    low_load = tuple(round_half_up_nonnegative(0.65 * x) for x in BASELINE_LOAD_KW)
    high_load = tuple(round_half_up_nonnegative(1.15 * x) for x in BASELINE_LOAD_KW)
    low_solar = tuple(round_half_up_nonnegative(0.40 * x) for x in BASELINE_PV_KW)

    return {
        "daily_input.csv": (BASELINE_LOAD_KW, BASELINE_PV_KW, flat_tariff),
        "scenario_low_load.csv": (low_load, BASELINE_PV_KW, flat_tariff),
        "scenario_high_load.csv": (high_load, BASELINE_PV_KW, flat_tariff),
        "scenario_low_solar.csv": (BASELINE_LOAD_KW, low_solar, flat_tariff),
        "scenario_solar_surplus.csv": (
            SOLAR_SURPLUS_LOAD_KW,
            SOLAR_SURPLUS_PV_KW,
            flat_tariff,
        ),
        "scenario_solar_deficit.csv": (
            SOLAR_DEFICIT_LOAD_KW,
            SOLAR_DEFICIT_PV_KW,
            flat_tariff,
        ),
        "scenario_battery_soc_limits.csv": (
            SOC_LIMITS_LOAD_KW,
            SOC_LIMITS_PV_KW,
            flat_tariff,
        ),
        "scenario_battery_power_limits.csv": (
            POWER_LIMITS_LOAD_KW,
            POWER_LIMITS_PV_KW,
            flat_tariff,
        ),
        "scenario_tou_tariff.csv": (
            SOLAR_SURPLUS_LOAD_KW,
            SOLAR_SURPLUS_PV_KW,
            TOU_TARIFF_RM_PER_KWH,
        ),
        "scenario_battery_disabled.csv": (
            SOLAR_SURPLUS_LOAD_KW,
            SOLAR_SURPLUS_PV_KW,
            flat_tariff,
        ),
    }


def validate_profile(name: str, load: tuple[float, ...], pv: tuple[float, ...], tariff: tuple[float, ...]) -> None:
    """Validate profile shapes and non-negative finite values before writing."""
    if not (len(load) == len(pv) == len(tariff) == NUM_INTERVALS):
        raise ValueError(f"{name}: each series must have {NUM_INTERVALS} values")
    for series_name, series in (("load", load), ("pv", pv), ("tariff", tariff)):
        for idx, value in enumerate(series):
            if not math.isfinite(float(value)) or value < 0:
                raise ValueError(f"{name}: invalid {series_name} value at index {idx}: {value}")


def write_dataset(
    output_dir: Path,
    filename: str,
    load: tuple[float, ...],
    pv: tuple[float, ...],
    tariff: tuple[float, ...],
) -> Path:
    validate_profile(filename, load, pv, tariff)
    output_path = output_dir / filename
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(COLUMNS)
        for index in range(NUM_INTERVALS):
            timestamp = (TIMESTAMP_START + datetime.timedelta(hours=index)).isoformat()
            writer.writerow([timestamp, load[index], pv[index], f"{float(tariff[index]):.2f}"])
    return output_path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate deterministic synthetic V1 datasets for Phase 06."
    )
    default_dir = Path(__file__).resolve().parent.parent / "data" / "synthetic"
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=default_dir,
        help=f"Output directory (default: {default_dir})",
    )
    args = parser.parse_args()
    output_dir: Path = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    profiles = build_profiles()
    for filename in sorted(profiles):
        load, pv, tariff = profiles[filename]
        path = write_dataset(output_dir, filename, load, pv, tariff)
        print(f"Wrote {path}")
    print(f"Generated {len(profiles)} deterministic synthetic datasets in {output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
