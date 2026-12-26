"""Validation of V1 CSV datasets and YAML configuration.

The validator rejects invalid inputs before optimization and never replaces
missing values with zero or relaxes configuration constraints silently.
"""

from __future__ import annotations

import datetime
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError, available_timezones

REQUIRED_CSV_COLUMNS: tuple[str, ...] = (
    "timestamp",
    "building_load_kw",
    "pv_available_kw",
    "grid_tariff_rm_per_kwh",
)
SUPPORTED_SOLVERS: frozenset[str] = frozenset({"highs"})
TERMINAL_SOC_POLICIES: frozenset[str] = frozenset({"cyclic", "minimum", "target"})
REQUIRED_CONFIG_SECTIONS: tuple[str, ...] = (
    "project",
    "simulation",
    "solar",
    "battery",
    "grid",
    "optimization",
    "output",
)


class ValidationError(ValueError):
    """Raised when a dataset or configuration violates the V1 specification."""

    def __init__(self, errors: Sequence[str]) -> None:
        self.errors = tuple(errors)
        message = "Input validation failed:\n" + "\n".join(
            f"- {error}" for error in self.errors
        )
        super().__init__(message)


@dataclass(frozen=True)
class ValidatedInterval:
    """A validated hourly interval with parsed timestamp and numeric values."""

    timestamp: datetime.datetime
    building_load_kw: float
    pv_available_kw: float
    grid_tariff_rm_per_kwh: float


def _is_finite_number(value: Any) -> bool:
    return (
        not isinstance(value, bool)
        and isinstance(value, (int, float))
        and math.isfinite(float(value))
    )


def _timezone_database_available() -> bool:
    """Return whether IANA timezone data is discoverable by zoneinfo."""
    try:
        return bool(available_timezones())
    except (OSError, ValueError):
        return False


def _parse_finite_number(
    value: Any,
    label: str,
    errors: list[str],
    *,
    nonnegative: bool = False,
    positive: bool = False,
) -> float | None:
    if not _is_finite_number(value):
        errors.append(f"{label} must be a finite number; got {value!r}")
        return None
    number = float(value)
    if nonnegative and number < 0:
        errors.append(f"{label} must be non-negative; got {number}")
        return None
    if positive and number <= 0:
        errors.append(f"{label} must be greater than zero; got {number}")
        return None
    return number


def _field_number(
    section: Mapping[str, Any],
    key: str,
    label: str,
    errors: list[str],
    *,
    required: bool = True,
    allow_null: bool = False,
    nonnegative: bool = False,
    positive: bool = False,
) -> float | None:
    if key not in section or section[key] is None:
        if required and not allow_null:
            errors.append(f"{label} is required and must be a finite number")
        return None
    return _parse_finite_number(
        section[key],
        label,
        errors,
        nonnegative=nonnegative,
        positive=positive,
    )


def _field_bool(
    section: Mapping[str, Any],
    key: str,
    label: str,
    errors: list[str],
) -> bool | None:
    if key not in section:
        errors.append(f"{label} is required and must be true or false")
        return None
    value = section[key]
    if not isinstance(value, bool):
        errors.append(f"{label} must be true or false; got {value!r}")
        return None
    return value


def _required_mapping(
    config: Mapping[str, Any],
    key: str,
    errors: list[str],
) -> Mapping[str, Any] | None:
    value = config.get(key)
    if not isinstance(value, Mapping):
        errors.append(f"Configuration section '{key}' is missing or must be a mapping")
        return None
    return value


def _validate_config_errors(config: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(config, Mapping):
        return ["Configuration must be a mapping/object"]

    sections: dict[str, Mapping[str, Any] | None] = {}
    for name in REQUIRED_CONFIG_SECTIONS:
        sections[name] = _required_mapping(config, name, errors)

    project = sections["project"]
    if project is not None:
        for key in ("name", "version", "timezone"):
            value = project.get(key)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"project.{key} must be a non-empty string")
        timezone_value = project.get("timezone")
        if isinstance(timezone_value, str) and timezone_value.strip():
            if not _timezone_database_available():
                errors.append(
                    "Timezone database is unavailable; cannot validate project.timezone "
                    "(install system timezone data or tzdata)"
                )
            else:
                try:
                    ZoneInfo(timezone_value)
                except (ZoneInfoNotFoundError, ValueError):
                    errors.append(
                        f"project.timezone is not a valid timezone: {timezone_value!r}"
                    )

    simulation = sections["simulation"]
    terminal_policy: str | None = None
    terminal_minimum_value: Any = None
    terminal_target_value: Any = None
    if simulation is not None:
        horizon = simulation.get("horizon_hours")
        if isinstance(horizon, bool) or not isinstance(horizon, int) or horizon <= 0:
            errors.append("simulation.horizon_hours must be a positive integer")
        elif horizon != 24:
            errors.append("simulation.horizon_hours must be 24 for V1 daily optimization")

        interval = simulation.get("interval_minutes")
        if isinstance(interval, bool) or not isinstance(interval, int) or interval <= 0:
            errors.append("simulation.interval_minutes must be a positive integer")
        elif interval != 60:
            errors.append("simulation.interval_minutes must be 60 for V1 hourly optimization")

        raw_policy = simulation.get("terminal_soc_policy")
        if not isinstance(raw_policy, str) or raw_policy not in TERMINAL_SOC_POLICIES:
            errors.append(
                "simulation.terminal_soc_policy must be one of: cyclic, minimum, target"
            )
        else:
            terminal_policy = raw_policy
        terminal_minimum_value = simulation.get("terminal_soc_minimum_kwh")
        terminal_target_value = simulation.get("terminal_soc_target_kwh")

    solar = sections["solar"]
    solar_max_ac_output_kw: float | None = None
    if solar is not None:
        _field_number(
            solar,
            "installed_capacity_kwp",
            "solar.installed_capacity_kwp",
            errors,
            required=True,
            nonnegative=True,
        )
        boundary = solar.get("input_power_boundary")
        if not isinstance(boundary, str) or boundary != "ac":
            errors.append(
                "solar.input_power_boundary must be 'ac' for the V1 AC modeling boundary"
            )
        solar_max_ac_output_kw = _field_number(
            solar,
            "max_ac_output_kw",
            "solar.max_ac_output_kw",
            errors,
            required=False,
            allow_null=True,
            nonnegative=True,
        )

    battery = sections["battery"]
    battery_enabled: bool | None = None
    battery_min_soc: float | None = None
    battery_max_soc: float | None = None
    if battery is not None:
        battery_enabled = _field_bool(battery, "enabled", "battery.enabled", errors)
        if battery_enabled is True:
            nominal = _field_number(
                battery,
                "nominal_capacity_kwh",
                "battery.nominal_capacity_kwh",
                errors,
                positive=True,
            )
            battery_min_soc = _field_number(
                battery,
                "minimum_soc_kwh",
                "battery.minimum_soc_kwh",
                errors,
                nonnegative=True,
            )
            battery_max_soc = _field_number(
                battery,
                "maximum_soc_kwh",
                "battery.maximum_soc_kwh",
                errors,
                nonnegative=True,
            )
            initial = _field_number(
                battery,
                "initial_soc_kwh",
                "battery.initial_soc_kwh",
                errors,
                nonnegative=True,
            )
            _field_number(
                battery,
                "maximum_charge_power_kw",
                "battery.maximum_charge_power_kw",
                errors,
                nonnegative=True,
            )
            _field_number(
                battery,
                "maximum_discharge_power_kw",
                "battery.maximum_discharge_power_kw",
                errors,
                nonnegative=True,
            )
            eta_c = _field_number(
                battery,
                "charging_efficiency",
                "battery.charging_efficiency",
                errors,
                positive=True,
            )
            eta_d = _field_number(
                battery,
                "discharging_efficiency",
                "battery.discharging_efficiency",
                errors,
                positive=True,
            )
            if eta_c is not None and eta_c > 1:
                errors.append("battery.charging_efficiency must be at most 1")
            if eta_d is not None and eta_d > 1:
                errors.append("battery.discharging_efficiency must be at most 1")
            _field_number(
                battery,
                "degradation_cost_rm_per_kwh",
                "battery.degradation_cost_rm_per_kwh",
                errors,
                nonnegative=True,
            )
            if nominal is not None and battery_max_soc is not None:
                if battery_max_soc > nominal:
                    errors.append(
                        "battery.maximum_soc_kwh must not exceed battery.nominal_capacity_kwh"
                    )
            if battery_min_soc is not None and battery_max_soc is not None:
                if battery_min_soc > battery_max_soc:
                    errors.append(
                        "battery.minimum_soc_kwh must not exceed battery.maximum_soc_kwh"
                    )
            if initial is not None and battery_min_soc is not None:
                if initial < battery_min_soc:
                    errors.append(
                        "battery.initial_soc_kwh must not be below battery.minimum_soc_kwh"
                    )
            if initial is not None and battery_max_soc is not None:
                if initial > battery_max_soc:
                    errors.append(
                        "battery.initial_soc_kwh must not exceed battery.maximum_soc_kwh"
                    )

    grid = sections["grid"]
    if grid is not None:
        import_enabled = _field_bool(grid, "import_enabled", "grid.import_enabled", errors)
        if import_enabled is False:
            errors.append("grid.import_enabled must be true for normal V1 operation")
        _field_number(
            grid,
            "maximum_import_power_kw",
            "grid.maximum_import_power_kw",
            errors,
            nonnegative=True,
        )
        export_enabled = _field_bool(grid, "export_enabled", "grid.export_enabled", errors)
        if export_enabled is True:
            errors.append("grid.export_enabled must be false in V1")

    optimization = sections["optimization"]
    if optimization is not None:
        solver = optimization.get("solver")
        if not isinstance(solver, str) or solver not in SUPPORTED_SOLVERS:
            errors.append(
                f"optimization.solver must be a recognized solver ({', '.join(sorted(SUPPORTED_SOLVERS))})"
            )
        if optimization.get("objective") != "minimize_operating_cost":
            errors.append("optimization.objective must be 'minimize_operating_cost'")
        if optimization.get("secondary_objective") != "minimize_pv_curtailment":
            errors.append("optimization.secondary_objective must be 'minimize_pv_curtailment'")
        for key in (
            "stage2_objective_tolerance_rm",
            "validation_residual_tolerance_kw",
            "validation_residual_tolerance_kwh",
            "validation_residual_tolerance_kwh_aggregate",
            "validation_residual_tolerance_rm",
            "solver_feasibility_tolerance",
        ):
            value = optimization.get(key)
            if value is not None:
                _parse_finite_number(
                    value,
                    f"optimization.{key}",
                    errors,
                    nonnegative=True,
                )

    output = sections["output"]
    if output is not None:
        for key in ("save_interval_results", "save_daily_summary", "export_csv"):
            _field_bool(output, key, f"output.{key}", errors)

    if simulation is not None and terminal_policy is not None:
        if battery_enabled is False:
            if terminal_policy != "cyclic":
                errors.append(
                    "battery.enabled is false requires simulation.terminal_soc_policy to be 'cyclic'; "
                    f"policy {terminal_policy!r} is contradictory with a disabled battery"
                )
            if terminal_minimum_value is not None:
                errors.append(
                    "simulation.terminal_soc_minimum_kwh must be null or omitted when battery.enabled is false"
                )
            if terminal_target_value is not None:
                errors.append(
                    "simulation.terminal_soc_target_kwh must be null or omitted when battery.enabled is false"
                )
        elif terminal_policy == "cyclic":
            if terminal_minimum_value is not None:
                errors.append(
                    "simulation.terminal_soc_minimum_kwh must be null or omitted when terminal_soc_policy is cyclic"
                )
            if terminal_target_value is not None:
                errors.append(
                    "simulation.terminal_soc_target_kwh must be null or omitted when terminal_soc_policy is cyclic"
                )
        elif terminal_policy == "minimum":
            if terminal_minimum_value is None:
                errors.append(
                    "simulation.terminal_soc_minimum_kwh is required when terminal_soc_policy is minimum"
                )
            else:
                parsed_minimum = _parse_finite_number(
                    terminal_minimum_value,
                    "simulation.terminal_soc_minimum_kwh",
                    errors,
                    nonnegative=True,
                )
                if parsed_minimum is not None and battery_min_soc is not None and battery_max_soc is not None:
                    if not (battery_min_soc <= parsed_minimum <= battery_max_soc):
                        errors.append(
                            "simulation.terminal_soc_minimum_kwh must be within battery minimum and maximum SOC bounds"
                        )
            if terminal_target_value is not None:
                errors.append(
                    "simulation.terminal_soc_target_kwh must be null or omitted when terminal_soc_policy is minimum"
                )
        elif terminal_policy == "target":
            if terminal_target_value is None:
                errors.append(
                    "simulation.terminal_soc_target_kwh is required when terminal_soc_policy is target"
                )
            else:
                parsed_target = _parse_finite_number(
                    terminal_target_value,
                    "simulation.terminal_soc_target_kwh",
                    errors,
                    nonnegative=True,
                )
                if parsed_target is not None and battery_min_soc is not None and battery_max_soc is not None:
                    if not (battery_min_soc <= parsed_target <= battery_max_soc):
                        errors.append(
                            "simulation.terminal_soc_target_kwh must be within battery minimum and maximum SOC bounds"
                        )
            if terminal_minimum_value is not None:
                errors.append(
                    "simulation.terminal_soc_minimum_kwh must be null or omitted when terminal_soc_policy is target"
                )

    return errors


def validate_config(config: Any) -> None:
    """Validate a V1 YAML configuration mapping.

    Raises:
        ValidationError: If any schema/value rule is violated, with one or more
            descriptive error messages.
    """
    errors = _validate_config_errors(config)
    if errors:
        raise ValidationError(errors)


def _parse_csv_number(
    value: Any,
    label: str,
    errors: list[str],
) -> float | None:
    if value is None:
        errors.append(f"{label} is missing")
        return None
    if isinstance(value, str):
        stripped = value.strip()
        if not stripped:
            errors.append(f"{label} is empty/missing")
            return None
        try:
            number = float(stripped)
        except ValueError:
            errors.append(f"{label} is not numeric: {value!r}")
            return None
    elif _is_finite_number(value):
        number = float(value)
    else:
        errors.append(f"{label} must be numeric; got {value!r}")
        return None
    if not math.isfinite(number):
        errors.append(f"{label} must be finite; got {value!r}")
        return None
    if number < 0:
        errors.append(f"{label} must be non-negative; got {number}")
        return None
    return number


def validate_dataset(
    rows: Sequence[Mapping[str, Any]],
    config: Mapping[str, Any] | None = None,
) -> list[ValidatedInterval]:
    """Validate raw CSV rows and return parsed interval records.

    Args:
        rows: Raw row mappings in file order (as returned by ``load_csv_dataset``).
        config: Optional validated configuration mapping. If supplied, dataset
            records must match the configured horizon, interval and optional PV
            AC output limit.

    Returns:
        List of validated ``ValidatedInterval`` objects.

    Raises:
        ValidationError: If any schema, timestamp, value or configuration rule
            is violated.
    """
    errors: list[str] = []
    expected_hours = 24
    expected_interval_minutes = 60
    max_ac_output_kw: float | None = None
    expected_timezone: ZoneInfo | None = None

    if config is not None:
        config_errors = _validate_config_errors(config)
        errors.extend(config_errors)
        if isinstance(config, Mapping):
            simulation = config.get("simulation")
            if isinstance(simulation, Mapping):
                horizon = simulation.get("horizon_hours")
                if isinstance(horizon, int) and not isinstance(horizon, bool) and horizon > 0:
                    expected_hours = horizon
                interval = simulation.get("interval_minutes")
                if isinstance(interval, int) and not isinstance(interval, bool) and interval > 0:
                    expected_interval_minutes = interval
            solar = config.get("solar")
            if isinstance(solar, Mapping) and solar.get("max_ac_output_kw") is not None:
                raw_limit = solar.get("max_ac_output_kw")
                if _is_finite_number(raw_limit) and float(raw_limit) >= 0:
                    max_ac_output_kw = float(raw_limit)
            project = config.get("project")
            if isinstance(project, Mapping):
                timezone_value = project.get("timezone")
                if isinstance(timezone_value, str) and timezone_value.strip():
                    try:
                        expected_timezone = ZoneInfo(timezone_value)
                    except (ZoneInfoNotFoundError, ValueError):
                        expected_timezone = None

    if not rows:
        errors.append("CSV dataset contains no records")
        raise ValidationError(errors)

    first_row = rows[0]
    if not isinstance(first_row, Mapping):
        errors.append("CSV row 1 must be a mapping of columns")
        raise ValidationError(errors)
    actual_columns = list(first_row.keys())
    required_columns = list(REQUIRED_CSV_COLUMNS)
    blank_columns = [
        column for column in actual_columns
        if not isinstance(column, str) or not column.strip()
    ]
    missing_columns = [column for column in required_columns if column not in actual_columns]
    unexpected_columns = [column for column in actual_columns if column not in required_columns]
    if blank_columns:
        errors.append(
            "CSV header contains empty/blank column name(s): "
            + ", ".join(repr(column) for column in blank_columns)
        )
    if missing_columns:
        errors.append(f"Missing required column(s): {', '.join(missing_columns)}")
    if unexpected_columns:
        errors.append(f"Unexpected column(s): {', '.join(str(c) for c in unexpected_columns)}")
    if not missing_columns and not unexpected_columns and actual_columns != required_columns:
        errors.append(
            "CSV column order must be: " + ", ".join(required_columns)
        )
    first_row_structure_valid = (
        not blank_columns
        and not missing_columns
        and not unexpected_columns
        and actual_columns == required_columns
    )

    parsed_timestamps: list[datetime.datetime] = []
    seen_timestamps: set[datetime.datetime] = set()
    first_offset: datetime.timedelta | None = None
    records: list[ValidatedInterval] = []

    for index, row in enumerate(rows, start=1):
        if not isinstance(row, Mapping):
            errors.append(f"Row {index}: expected a mapping of columns")
            continue
        row_columns = list(row.keys())
        row_blank = [
            column for column in row_columns
            if not isinstance(column, str) or not column.strip()
        ]
        row_missing = [column for column in required_columns if column not in row_columns]
        row_unexpected = [column for column in row_columns if column not in required_columns]
        row_order_issue = (
            not row_missing
            and not row_unexpected
            and row_columns != required_columns
        )
        row_structure_valid = (
            not row_blank
            and not row_missing
            and not row_unexpected
            and row_columns == required_columns
        )
        if not row_structure_valid:
            if not first_row_structure_valid and row_columns == actual_columns:
                continue
            details: list[str] = []
            if row_blank:
                details.append(
                    "empty/blank column name(s): "
                    + ", ".join(repr(column) for column in row_blank)
                )
            if row_missing:
                details.append("missing required column(s): " + ", ".join(row_missing))
            if row_unexpected:
                details.append(
                    "unexpected column(s): "
                    + ", ".join(str(column) for column in row_unexpected)
                )
            if row_order_issue:
                details.append(
                    "column order must be: " + ", ".join(required_columns)
                )
            errors.append(
                f"Row {index}: inconsistent CSV column structure "
                f"(expected {required_columns}, found {row_columns}; "
                + "; ".join(details)
                + ")"
            )
            continue
        row_prefix = f"Row {index}"
        raw_timestamp = row.get("timestamp")
        parsed_timestamp: datetime.datetime | None = None
        if raw_timestamp is None or (isinstance(raw_timestamp, str) and not raw_timestamp.strip()):
            errors.append(f"{row_prefix}: timestamp is missing/empty")
        elif not isinstance(raw_timestamp, str):
            errors.append(f"{row_prefix}: timestamp must be an ISO 8601 string")
        else:
            try:
                parsed_timestamp = datetime.datetime.fromisoformat(raw_timestamp.strip())
            except ValueError:
                errors.append(f"{row_prefix}: invalid ISO 8601 timestamp: {raw_timestamp!r}")
            else:
                if parsed_timestamp.tzinfo is None or parsed_timestamp.utcoffset() is None:
                    errors.append(
                        f"{row_prefix}: timestamp must include a timezone offset: {raw_timestamp!r}"
                    )
                    parsed_timestamp = None
                else:
                    row_prefix = f"Row {index} ({raw_timestamp})"
                    offset = parsed_timestamp.utcoffset()
                    if first_offset is None:
                        first_offset = offset
                    elif offset != first_offset:
                        errors.append(
                            f"{row_prefix}: inconsistent timezone offset {offset}; expected {first_offset}"
                        )
                    if expected_timezone is not None:
                        try:
                            expected_offset = parsed_timestamp.astimezone(expected_timezone).utcoffset()
                        except (OverflowError, ValueError):
                            expected_offset = None
                        if expected_offset is not None and offset != expected_offset:
                            errors.append(
                                f"{row_prefix}: timestamp offset {offset} does not match project timezone offset {expected_offset}"
                            )
                    if parsed_timestamp in seen_timestamps:
                        errors.append(f"{row_prefix}: duplicate timestamp")
                    else:
                        seen_timestamps.add(parsed_timestamp)
                        parsed_timestamps.append(parsed_timestamp)

        load = _parse_csv_number(row.get("building_load_kw"), f"{row_prefix} building_load_kw", errors)
        pv = _parse_csv_number(row.get("pv_available_kw"), f"{row_prefix} pv_available_kw", errors)
        tariff = _parse_csv_number(
            row.get("grid_tariff_rm_per_kwh"),
            f"{row_prefix} grid_tariff_rm_per_kwh",
            errors,
        )
        if max_ac_output_kw is not None and pv is not None and pv > max_ac_output_kw:
            errors.append(
                f"{row_prefix}: pv_available_kw {pv} exceeds configured solar.max_ac_output_kw {max_ac_output_kw}"
            )
        if parsed_timestamp is not None and load is not None and pv is not None and tariff is not None:
            records.append(
                ValidatedInterval(
                    timestamp=parsed_timestamp,
                    building_load_kw=load,
                    pv_available_kw=pv,
                    grid_tariff_rm_per_kwh=tariff,
                )
            )

    if len(rows) != expected_hours:
        errors.append(
            f"Expected exactly {expected_hours} hourly records for V1 daily dataset, found {len(rows)}"
        )

    expected_step = datetime.timedelta(minutes=expected_interval_minutes)
    for previous, current in zip(parsed_timestamps, parsed_timestamps[1:]):
        if current <= previous:
            errors.append(
                f"Timestamps must be strictly chronological: {previous.isoformat()} -> {current.isoformat()}"
            )
        elif current - previous != expected_step:
            errors.append(
                f"Expected {expected_interval_minutes}-minute interval between timestamps: "
                f"{previous.isoformat()} -> {current.isoformat()} (got {current - previous})"
            )

    # V1 daily simulation must cover one full local calendar day in project timezone.
    if parsed_timestamps:
        local_timezone = (
            expected_timezone if expected_timezone is not None else parsed_timestamps[0].tzinfo
        )
        local_timestamps = [timestamp.astimezone(local_timezone) for timestamp in parsed_timestamps]
        first_local = local_timestamps[0]
        last_local = local_timestamps[-1]
        timezone_label = str(local_timezone)
        if first_local.time() != datetime.time(0, 0):
            errors.append(
                "First timestamp must start at 00:00 local time in project timezone "
                f"({timezone_label}); got {first_local.isoformat()}"
            )
        if last_local.time() != datetime.time(23, 0):
            errors.append(
                "Last timestamp must start at 23:00 local time in project timezone "
                f"({timezone_label}); got {last_local.isoformat()}"
            )
        first_local_date = first_local.date()
        for local_timestamp in local_timestamps:
            if local_timestamp.date() != first_local_date:
                errors.append(
                    "All timestamps must fall on the same local calendar date in project timezone "
                    f"({first_local_date} in {timezone_label}); found local date "
                    f"{local_timestamp.date()} at {local_timestamp.isoformat()}"
                )
                break

    if errors:
        raise ValidationError(errors)
    return records
