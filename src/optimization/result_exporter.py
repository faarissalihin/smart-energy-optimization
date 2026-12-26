"""CSV and JSON serialization/export for Phase 10 processed results."""

from __future__ import annotations

import csv
import json
import math
import os
import tempfile
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from optimization.data_validator import validate_config
from optimization.result_processor import (
    DatasetMetadata,
    IntervalResult,
    ProcessedOptimizationResults,
    validate_run_id,
)


CSV_COLUMNS: tuple[str, ...] = (
    "timestamp",
    "building_load_kw",
    "pv_available_kw",
    "pv_to_load_kw",
    "pv_to_battery_kw",
    "pv_curtailed_kw",
    "grid_import_kw",
    "battery_charge_kw",
    "battery_discharge_kw",
    "battery_soc_kwh",
    "battery_soc_percent",
    "grid_cost_rm",
    "battery_degradation_cost_rm",
)
SERIALIZATION_QUANTUM = Decimal("0.000001")
SERIALIZATION_ROUNDING = ROUND_HALF_UP


class ResultExportError(RuntimeError):
    """Raised when processed results cannot be exported safely."""


class OutputFileExistsError(ResultExportError, FileExistsError):
    """Raised when a target output file already exists."""


@dataclass(frozen=True)
class ExportResult:
    """Paths and skip reasons for one export attempt."""

    run_id: str
    csv_path: Path | None
    json_path: Path | None
    csv_skipped_reason: str | None = None
    json_skipped_reason: str | None = None


def round_for_serialization(value: float | int) -> Decimal:
    """Round a finite numeric value to maximum 6 decimal places.

    Internal calculations are never rewritten; this helper is called only when
    serializing CSV/JSON. Decimal(str(value)) is used so the deterministic
    decimal rounding is applied to the value's shortest decimal representation,
    with ROUND_HALF_UP ties and negative zero normalized to zero.
    """
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ResultExportError(
            f"Numeric serialization requires int or float; got {type(value).__name__}"
        )
    number = float(value)
    if not math.isfinite(number):
        raise ResultExportError(f"Cannot serialize non-finite numeric value: {value!r}")
    try:
        decimal_value = Decimal(str(number))
        rounded = decimal_value.quantize(
            SERIALIZATION_QUANTUM, rounding=SERIALIZATION_ROUNDING
        )
    except (InvalidOperation, ValueError) as exc:
        raise ResultExportError(f"Unable to round numeric value {value!r}: {exc}") from exc
    if rounded == 0:
        rounded = Decimal("0.000000")
    return rounded


def serialize_csv_number(value: float | int | None) -> str:
    """Serialize a CSV cell: null literal for None, otherwise at most 6 decimals."""
    if value is None:
        return "null"
    rounded = round_for_serialization(value)
    text = format(rounded, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text or "0"


def _serialize_json_number(value: float | int | None) -> float | int | None:
    if value is None:
        return None
    rounded = round_for_serialization(value)
    if rounded == rounded.to_integral_value():
        return int(rounded)
    return float(rounded)


def _json_safe(value: Any) -> Any:
    if value is None or isinstance(value, (str, bool)):
        return value
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return _serialize_json_number(value)
    if isinstance(value, Mapping):
        result: dict[str, Any] = {}
        for key, item in value.items():
            if not isinstance(key, str):
                raise ResultExportError(
                    f"JSON summary keys must be strings; got {type(key).__name__}"
                )
            result[key] = _json_safe(item)
        return result
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    raise ResultExportError(
        f"Unsupported value type for JSON export: {type(value).__name__}"
    )


def _interval_to_csv_row(interval: IntervalResult) -> dict[str, str]:
    return {
        "timestamp": interval.timestamp.isoformat(),
        "building_load_kw": serialize_csv_number(interval.building_load_kw),
        "pv_available_kw": serialize_csv_number(interval.pv_available_kw),
        "pv_to_load_kw": serialize_csv_number(interval.pv_to_load_kw),
        "pv_to_battery_kw": serialize_csv_number(interval.pv_to_battery_kw),
        "pv_curtailed_kw": serialize_csv_number(interval.pv_curtailed_kw),
        "grid_import_kw": serialize_csv_number(interval.grid_import_kw),
        "battery_charge_kw": serialize_csv_number(interval.battery_charge_kw),
        "battery_discharge_kw": serialize_csv_number(interval.battery_discharge_kw),
        "battery_soc_kwh": serialize_csv_number(interval.battery_soc_kwh),
        "battery_soc_percent": serialize_csv_number(interval.battery_soc_percent),
        "grid_cost_rm": serialize_csv_number(interval.grid_cost_rm),
        "battery_degradation_cost_rm": serialize_csv_number(
            interval.battery_degradation_cost_rm
        ),
    }


def _write_csv_temp(
    processed: ProcessedOptimizationResults, path: Path
) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=list(CSV_COLUMNS),
            lineterminator="\n",
        )
        writer.writeheader()
        for interval in processed.intervals:
            writer.writerow(_interval_to_csv_row(interval))


def _write_json_temp(
    processed: ProcessedOptimizationResults, path: Path
) -> None:
    safe_summary = _json_safe(processed.summary)
    text = json.dumps(
        safe_summary,
        ensure_ascii=False,
        allow_nan=False,
        indent=2,
    )
    path.write_text(text + "\n", encoding="utf-8")


def _validate_processed_results(
    processed: ProcessedOptimizationResults, config: Mapping[str, Any]
) -> tuple[str | None, str | None]:
    if not isinstance(processed, ProcessedOptimizationResults):
        raise ResultExportError(
            "processed must be a ProcessedOptimizationResults instance"
        )

    summary = processed.summary
    if not isinstance(summary, Mapping):
        raise ResultExportError("processed.summary must be a mapping")
    if summary.get("validation_status") != "not_validated":
        raise ResultExportError(
            "Phase 10 output validation_status must remain 'not_validated'"
        )
    if summary.get("run_id") != processed.run_id:
        raise ResultExportError(
            "processed.run_id does not match summary.run_id"
        )
    # Validate explicit dataset metadata again at the export boundary.
    DatasetMetadata(
        summary.get("dataset_id"),  # type: ignore[arg-type]
        summary.get("dataset_type"),  # type: ignore[arg-type]
    )
    validate_run_id(processed.run_id)

    if not isinstance(processed.run_timestamp, datetime):
        raise ResultExportError("processed.run_timestamp must be a datetime")
    if (
        processed.run_timestamp.tzinfo is None
        or processed.run_timestamp.utcoffset() is None
    ):
        raise ResultExportError("processed.run_timestamp must be timezone-aware")

    output = config["output"]
    save_intervals = bool(output["save_interval_results"])
    save_summary = bool(output["save_daily_summary"])
    export_csv = bool(output["export_csv"])

    csv_enabled = save_intervals and export_csv
    json_enabled = save_summary
    csv_reason: str | None = None
    json_reason: str | None = None
    if not csv_enabled:
        if not save_intervals:
            csv_reason = "interval results disabled by output.save_interval_results"
        else:
            csv_reason = "CSV format disabled by output.export_csv"
    if not json_enabled:
        json_reason = "daily summary disabled by output.save_daily_summary"
    return csv_reason, json_reason


def export_results(
    processed: ProcessedOptimizationResults,
    config: Mapping[str, Any],
    *,
    output_dir: str | Path = "data/output",
) -> ExportResult:
    """Write enabled CSV and/or JSON outputs using deterministic serialization.

    Output flags follow the approved truth table:
    CSV = save_interval_results AND export_csv;
    JSON = save_daily_summary;
    if neither is enabled, no files or output directory are created.
    """
    validate_config(config)
    csv_reason, json_reason = _validate_processed_results(processed, config)
    output = config["output"]
    csv_enabled = bool(output["save_interval_results"]) and bool(output["export_csv"])
    json_enabled = bool(output["save_daily_summary"])

    if not csv_enabled and not json_enabled:
        return ExportResult(
            run_id=processed.run_id,
            csv_path=None,
            json_path=None,
            csv_skipped_reason=csv_reason,
            json_skipped_reason=json_reason,
        )

    project_timezone = ZoneInfo(str(config["project"]["timezone"]))
    local_timestamp = processed.run_timestamp.astimezone(project_timezone)
    stamp = local_timestamp.strftime("%Y%m%d_%H%M%S")
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)

    csv_path = (
        destination / f"optimization_results_{stamp}_{processed.run_id}.csv"
        if csv_enabled
        else None
    )
    json_path = (
        destination / f"optimization_summary_{stamp}_{processed.run_id}.json"
        if json_enabled
        else None
    )
    targets = [path for path in (csv_path, json_path) if path is not None]
    existing = [path for path in targets if path.exists()]
    if existing:
        names = ", ".join(path.name for path in existing)
        raise OutputFileExistsError(f"Output file already exists: {names}")

    temp_paths: dict[Path, Path] = {}
    created_targets: list[Path] = []
    try:
        for target in targets:
            fd, tmp_name = tempfile.mkstemp(
                prefix=f".{target.name}.",
                suffix=".tmp",
                dir=destination,
            )
            os.close(fd)
            temp_path = Path(tmp_name)
            temp_paths[target] = temp_path
            if target == csv_path:
                _write_csv_temp(processed, temp_path)
            else:
                _write_json_temp(processed, temp_path)

        for target in targets:
            if target.exists():
                raise OutputFileExistsError(
                    f"Output file already exists: {target.name}"
                )
            os.replace(temp_paths[target], target)
            created_targets.append(target)
    except Exception:
        for temp_path in temp_paths.values():
            temp_path.unlink(missing_ok=True)
        for created in created_targets:
            created.unlink(missing_ok=True)
        raise
    finally:
        for temp_path in temp_paths.values():
            temp_path.unlink(missing_ok=True)

    return ExportResult(
        run_id=processed.run_id,
        csv_path=csv_path,
        json_path=json_path,
        csv_skipped_reason=csv_reason,
        json_skipped_reason=json_reason,
    )
