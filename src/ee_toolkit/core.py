"""Core electrical-engineering calculations.

All public functions use SI units unless their names or docstrings say
otherwise.  The module intentionally depends only on Python's standard
library so it can be used in coursework, laboratories, and small scripts
without installing anything else.
"""

from __future__ import annotations

import bisect
import math
import re
from collections.abc import Iterable

_SI_PREFIXES = {
    "p": 1e-12,
    "n": 1e-9,
    "u": 1e-6,
    "µ": 1e-6,
    "μ": 1e-6,
    "m": 1e-3,
    "": 1.0,
    "k": 1e3,
    "K": 1e3,
    "M": 1e6,
    "G": 1e9,
    "T": 1e12,
}

_VALUE_PATTERN = re.compile(
    r"^\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)\s*([pnuµμmMkKGT]?)\s*(?:Ω|ohm|ohms|Ω)?\s*$",
    re.IGNORECASE,
)


def _positive(name: str, value: float) -> float:
    value = float(value)
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be a positive finite number")
    return value


def parse_si_value(text: str | int | float) -> float:
    """Parse a number with an optional SI prefix.

    Examples:
        >>> parse_si_value("10k")
        10000.0
        >>> round(parse_si_value("100n") * 1e9, 6)  # nanofarads
        100.0
        >>> parse_si_value("4.7u")
        4.7e-06

    A trailing ohm symbol or the word ``ohm`` is also accepted.  The
    lowercase ``m`` means milli; uppercase ``M`` means mega.
    """

    if isinstance(text, (int, float)):
        return float(text)

    match = _VALUE_PATTERN.match(text)
    if not match:
        raise ValueError(f"cannot parse SI value: {text!r}")

    number, prefix = match.groups()
    # The regular expression is case-insensitive, so restore the one
    # distinction that matters here: m = milli, M = mega.
    if prefix.lower() == "m" and "M" in text:
        prefix = "M"
    return float(number) * _SI_PREFIXES[prefix]


def format_si(value: float, unit: str = "", precision: int = 4) -> str:
    """Format a value with a suitable SI prefix.

    Examples:
        >>> format_si(159.1549, "Hz")
        '159.2 Hz'
        >>> format_si(0.0000001, "F")
        '100 nF'
    """

    value = float(value)
    if not math.isfinite(value):
        raise ValueError("value must be finite")
    if value == 0:
        return f"0 {unit}".strip()

    prefixes = [
        (1e12, "T"),
        (1e9, "G"),
        (1e6, "M"),
        (1e3, "k"),
        (1.0, ""),
        (1e-3, "m"),
        (1e-6, "µ"),
        (1e-9, "n"),
        (1e-12, "p"),
    ]
    magnitude = abs(value)
    for scale, prefix in prefixes:
        if magnitude >= scale:
            scaled = value / scale
            return f"{scaled:.{precision}g} {prefix}{unit}".strip()
    return f"{value:.{precision}g} {unit}".strip()


def series_resistance(resistances: Iterable[float]) -> float:
    """Return the equivalent resistance of resistors in series."""

    values = [_positive("resistance", value) for value in resistances]
    if not values:
        raise ValueError("at least one resistance is required")
    return sum(values)


def parallel_resistance(resistances: Iterable[float]) -> float:
    """Return the equivalent resistance of resistors in parallel."""

    values = [_positive("resistance", value) for value in resistances]
    if not values:
        raise ValueError("at least one resistance is required")
    return 1.0 / sum(1.0 / value for value in values)


def voltage_divider(input_voltage: float, r_top: float, r_bottom: float) -> float:
    """Return the output voltage of a two-resistor voltage divider."""

    r_top = _positive("r_top", r_top)
    r_bottom = _positive("r_bottom", r_bottom)
    return float(input_voltage) * r_bottom / (r_top + r_bottom)


def rc_cutoff_frequency(resistance: float, capacitance: float) -> float:
    """Return the -3 dB cutoff frequency of a first-order RC filter."""

    resistance = _positive("resistance", resistance)
    capacitance = _positive("capacitance", capacitance)
    return 1.0 / (2.0 * math.pi * resistance * capacitance)


def rl_cutoff_frequency(resistance: float, inductance: float) -> float:
    """Return the -3 dB cutoff frequency of a first-order RL filter."""

    resistance = _positive("resistance", resistance)
    inductance = _positive("inductance", inductance)
    return resistance / (2.0 * math.pi * inductance)


def rlc_resonant_frequency(inductance: float, capacitance: float) -> float:
    """Return the resonant frequency of an ideal LC/RLC circuit."""

    inductance = _positive("inductance", inductance)
    capacitance = _positive("capacitance", capacitance)
    return 1.0 / (2.0 * math.pi * math.sqrt(inductance * capacitance))


def series_rlc_quality_factor(
    resistance: float, inductance: float, capacitance: float
) -> float:
    """Return Q for a series RLC circuit."""

    resistance = _positive("resistance", resistance)
    inductance = _positive("inductance", inductance)
    capacitance = _positive("capacitance", capacitance)
    return math.sqrt(inductance / capacitance) / resistance


def parallel_rlc_quality_factor(
    resistance: float, inductance: float, capacitance: float
) -> float:
    """Return Q for a parallel RLC circuit."""

    resistance = _positive("resistance", resistance)
    inductance = _positive("inductance", inductance)
    capacitance = _positive("capacitance", capacitance)
    return resistance * math.sqrt(capacitance / inductance)


def capacitive_reactance(frequency: float, capacitance: float) -> float:
    """Return capacitive reactance in ohms."""

    frequency = _positive("frequency", frequency)
    capacitance = _positive("capacitance", capacitance)
    return 1.0 / (2.0 * math.pi * frequency * capacitance)


def inductive_reactance(frequency: float, inductance: float) -> float:
    """Return inductive reactance in ohms."""

    frequency = _positive("frequency", frequency)
    inductance = _positive("inductance", inductance)
    return 2.0 * math.pi * frequency * inductance


def voltage_gain_db(output_voltage: float, input_voltage: float) -> float:
    """Return voltage gain in decibels."""

    output_voltage = _positive("output_voltage", output_voltage)
    input_voltage = _positive("input_voltage", input_voltage)
    return 20.0 * math.log10(output_voltage / input_voltage)


def power_gain_db(output_power: float, input_power: float) -> float:
    """Return power gain in decibels."""

    output_power = _positive("output_power", output_power)
    input_power = _positive("input_power", input_power)
    return 10.0 * math.log10(output_power / input_power)


def three_phase_power(
    line_voltage: float, line_current: float, power_factor: float
) -> dict[str, float]:
    """Return apparent, active, and reactive power for a balanced load.

    ``line_voltage`` is line-to-line voltage and ``line_current`` is line
    current.  Reactive power is positive for a lagging/inductive load when
    the supplied power factor is treated as cos(phi).
    """

    line_voltage = _positive("line_voltage", line_voltage)
    line_current = _positive("line_current", line_current)
    power_factor = float(power_factor)
    if not -1.0 <= power_factor <= 1.0:
        raise ValueError("power_factor must be between -1 and 1")

    apparent = math.sqrt(3.0) * line_voltage * line_current
    active = apparent * power_factor
    reactive = apparent * math.sqrt(max(0.0, 1.0 - power_factor**2))
    return {
        "apparent_power_va": apparent,
        "active_power_w": active,
        "reactive_power_var": reactive,
    }


_DIGIT_COLORS = {
    "black": 0,
    "brown": 1,
    "red": 2,
    "orange": 3,
    "yellow": 4,
    "green": 5,
    "blue": 6,
    "violet": 7,
    "purple": 7,
    "gray": 8,
    "grey": 8,
    "white": 9,
}

_MULTIPLIER_COLORS = {
    **_DIGIT_COLORS,
    "gold": -1,
    "silver": -2,
}

_TOLERANCE_COLORS = {
    "brown": 1.0,
    "red": 2.0,
    "green": 0.5,
    "blue": 0.25,
    "violet": 0.1,
    "purple": 0.1,
    "gray": 0.05,
    "grey": 0.05,
    "gold": 5.0,
    "silver": 10.0,
    "none": 20.0,
}


def resistor_color_code(colors: Iterable[str]) -> dict[str, float]:
    """Decode a four- or five-band resistor color code.

    Colors are case-insensitive.  Four bands are digit, digit, multiplier,
    tolerance.  Five bands are digit, digit, digit, multiplier, tolerance.
    """

    bands = [str(color).strip().lower() for color in colors]
    if len(bands) not in (4, 5):
        raise ValueError("resistor color code must contain four or five bands")

    digit_count = 2 if len(bands) == 4 else 3
    digits = []
    for color in bands[:digit_count]:
        if color not in _DIGIT_COLORS:
            raise ValueError(f"invalid digit color: {color}")
        digits.append(str(_DIGIT_COLORS[color]))

    multiplier_color = bands[digit_count]
    tolerance_color = bands[-1]
    if multiplier_color not in _MULTIPLIER_COLORS:
        raise ValueError(f"invalid multiplier color: {multiplier_color}")
    if tolerance_color not in _TOLERANCE_COLORS:
        raise ValueError(f"invalid tolerance color: {tolerance_color}")

    resistance = int("".join(digits)) * (10 ** _MULTIPLIER_COLORS[multiplier_color])
    tolerance = _TOLERANCE_COLORS[tolerance_color]
    return {
        "resistance_ohm": float(resistance),
        "tolerance_percent": tolerance,
        "minimum_ohm": resistance * (1.0 - tolerance / 100.0),
        "maximum_ohm": resistance * (1.0 + tolerance / 100.0),
    }


# ---------------------------------------------------------------------------
# Standard component values (IEC 60063 E series) and combination search
# ---------------------------------------------------------------------------

# Mantissas for one decade, from 1.0 up to (but not including) 10.0.
# E12/E24 contain the historical rounded values (for example E24 uses 2.7
# and 4.7 rather than the purely geometric 2.6 and 4.6), and E96 uses 6.50
# where the geometric progression would round to 6.49, so the tables are
# written out explicitly instead of being generated.
_E_SERIES_MANTISSAS: dict[str, tuple[float, ...]] = {
    "E6": (1.0, 1.5, 2.2, 3.3, 4.7, 6.8),
    "E12": (
        1.0, 1.2, 1.5, 1.8, 2.2, 2.7,
        3.3, 3.9, 4.7, 5.6, 6.8, 8.2,
    ),
    "E24": (
        1.0, 1.1, 1.2, 1.3, 1.5, 1.6, 1.8, 2.0,
        2.2, 2.4, 2.7, 3.0, 3.3, 3.6, 3.9, 4.3,
        4.7, 5.1, 5.6, 6.2, 6.8, 7.5, 8.2, 9.1,
    ),
    "E96": (
        1.00, 1.02, 1.05, 1.07, 1.10, 1.13, 1.15, 1.18,
        1.21, 1.24, 1.27, 1.30, 1.33, 1.37, 1.40, 1.43,
        1.47, 1.50, 1.54, 1.58, 1.62, 1.65, 1.69, 1.74,
        1.78, 1.82, 1.87, 1.91, 1.96, 2.00, 2.05, 2.10,
        2.15, 2.21, 2.26, 2.32, 2.37, 2.43, 2.49, 2.55,
        2.61, 2.67, 2.74, 2.80, 2.87, 2.94, 3.01, 3.09,
        3.16, 3.24, 3.32, 3.40, 3.48, 3.57, 3.65, 3.74,
        3.83, 3.92, 4.02, 4.12, 4.22, 4.32, 4.42, 4.53,
        4.64, 4.75, 4.87, 4.99, 5.11, 5.23, 5.36, 5.49,
        5.62, 5.76, 5.90, 6.04, 6.19, 6.34, 6.50, 6.65,
        6.81, 6.98, 7.15, 7.32, 7.50, 7.68, 7.87, 8.06,
        8.25, 8.45, 8.66, 8.87, 9.09, 9.31, 9.53, 9.76,
    ),
}

#: Names of the supported IEC 60063 preferred-value series.
STANDARD_SERIES: tuple[str, ...] = tuple(_E_SERIES_MANTISSAS)


def _normalize_series(series: str | int) -> str:
    """Return the canonical ``"E24"``-style name or raise ``ValueError``."""
    if isinstance(series, bool):
        raise ValueError(f"invalid standard series: {series!r}")
    if isinstance(series, int):
        name = f"E{series}"
    elif isinstance(series, str):
        name = series.strip().upper()
        if name.isdigit():
            name = f"E{name}"
    else:
        raise ValueError(f"invalid standard series: {series!r}")
    if name not in _E_SERIES_MANTISSAS:
        supported = ", ".join(STANDARD_SERIES)
        raise ValueError(
            f"unsupported standard series: {series!r} (supported: {supported})"
        )
    return name


def _clean(value: float) -> float:
    """Trim binary floating-point noise, e.g. 4700.000000000001 -> 4700.0."""
    return float(f"{value:.12g}")


def e_series_values(series: str | int = "E24", decade: int = 0) -> tuple[float, ...]:
    """Return the standard values of one decade of an E series.

    ``decade`` is the power of ten the values start at, so
    ``e_series_values("E24", 3)`` returns 1000, 1100, ..., 9100 and
    ``e_series_values("E12", -9)`` returns capacitor values from 1 nF to
    8.2 nF.  The next decade's 1.0 value (10000 above) is not included.

    Examples:
        >>> e_series_values("E12", 3)[:3]
        (1000.0, 1200.0, 1500.0)
        >>> len(e_series_values("E96"))
        96
    """
    name = _normalize_series(series)
    if isinstance(decade, bool) or not isinstance(decade, int):
        raise ValueError("decade must be an integer")
    if not -12 <= decade <= 12:
        raise ValueError("decade must be between -12 and 12")
    scale = 10.0**decade
    return tuple(_clean(mantissa * scale) for mantissa in _E_SERIES_MANTISSAS[name])


def nearest_standard_value(value: float, series: str | int = "E24") -> float:
    """Return the standard value closest to ``value`` in relative terms.

    E series are spaced geometrically, so "closest" is measured by ratio
    (equivalently, by distance on a logarithmic scale) rather than by
    absolute difference.  This matches how component tolerance works: being
    5% high is the same relative error at 100 Ω and at 100 kΩ.  An exact
    geometric tie resolves to the larger standard value.

    Examples:
        >>> nearest_standard_value(9600, "E24")
        10000.0
        >>> nearest_standard_value(4600, "E24")
        4700.0
        >>> nearest_standard_value(105e-9, "E12")
        1e-07
    """
    name = _normalize_series(series)
    if isinstance(value, bool):
        raise ValueError("value must be a positive finite number")
    target = _positive("value", value)
    decade = math.floor(math.log10(target))
    candidates: list[float] = []
    for offset in (-1, 0, 1):
        candidates.extend(e_series_values(name, decade + offset))
    return min(
        candidates,
        key=lambda candidate: (abs(math.log(candidate / target)), -candidate),
    )


def nearest_resistor_value(resistance: float, series: str | int = "E24") -> float:
    """Return the nearest standard resistor value in ohms (default E24)."""
    return nearest_standard_value(resistance, series)


def nearest_capacitor_value(capacitance: float, series: str | int = "E12") -> float:
    """Return the nearest standard capacitor value in farads (default E12).

    E12 corresponds to the common ±10% capacitor tolerance; use ``"E6"``
    for ±20% parts or ``"E24"`` for ±5% parts.
    """
    return nearest_standard_value(capacitance, series)


def nearest_inductor_value(inductance: float, series: str | int = "E12") -> float:
    """Return the nearest standard inductor value in henries (default E12)."""
    return nearest_standard_value(inductance, series)


def _best_sum_pair(
    target: float,
    candidates: list[float],
    score=None,
) -> tuple[tuple[float, float], float]:
    """Best two candidates (repetition allowed) whose sum approaches target.

    ``candidates`` must be sorted ascending.  For each first value the ideal
    partner is ``target - first``, so only the standard values immediately
    below and above that ideal need to be checked.  ``score`` maps a total
    to an error fraction to minimise; it defaults to the relative error
    against ``target``.  Parallel-resistor search passes a score based on
    resistance error, because minimising conductance error is not quite
    the same objective.
    """
    if score is None:
        def score(total: float) -> float:
            return abs(total - target) / abs(target) if target else abs(total)
    best: tuple[float, float] | None = None
    best_error = math.inf
    best_key: tuple[float, float] | None = None
    for first in candidates:
        ideal = target - first
        index = bisect.bisect_left(candidates, ideal)
        for neighbour in (index - 1, index):
            if 0 <= neighbour < len(candidates):
                partner = candidates[neighbour]
                total = first + partner
                error = abs(total - target)
                # Ties prefer evenly sized components (better power sharing).
                key = (
                    round(score(total), 12),
                    max(first, partner) / min(first, partner),
                )
                if best_key is None or key < best_key:
                    best_key = key
                    best_error = error
                    best = (first, partner)
        if first >= target:
            # Larger first values can only overshoot further, even paired
            # with the smallest available partner.
            break
    assert best is not None  # candidates is never empty
    return best, best_error


def _best_sum(
    target: float, candidates: list[float], count: int, score=None
) -> tuple[tuple[float, ...], float]:
    """Best ``count`` candidates whose sum approaches ``target``."""
    if count == 1:
        single = min(candidates, key=lambda c: (abs(c - target), -c))
        return (single,), abs(single - target)
    if count == 2:
        return _best_sum_pair(target, candidates, score)
    # count == 3: fix the first value, then solve the remaining pair.
    best: tuple[float, ...] | None = None
    best_error = math.inf
    best_key: tuple[float, float] | None = None
    if score is None:
        def score(total: float) -> float:
            return abs(total - target) / target
    for first in candidates:
        pair, _ = _best_sum_pair(
            target - first,
            candidates,
            lambda pair_total, first=first: score(first + pair_total),
        )
        values = (first, pair[0], pair[1])
        total = sum(values)
        error = abs(total - target)
        key = (round(score(total), 12), max(values) / min(values))
        if best_key is None or key < best_key:
            best_key = key
            best_error = error
            best = values
        if first >= target:
            break
    assert best is not None
    return best, best_error


def resistor_combination(
    target: float,
    series: str | int = "E24",
    *,
    max_components: int = 2,
    topology: str = "best",
) -> dict[str, object]:
    """Approximate a target resistance with standard resistors.

    Searches single standard values and series/parallel combinations of up
    to ``max_components`` (1-3) standard values from ``series``.  Component
    values are drawn from the decades within three orders of magnitude of
    the target, which allows small series trim resistors and large parallel
    trim resistors.  ``topology`` is ``"series"``, ``"parallel"`` or
    ``"best"`` (the default, which tries both).  When several options are
    equally accurate, the one using fewer components wins.

    Returns a dict with ``topology`` (``"single"``, ``"series"`` or
    ``"parallel"``), ``values_ohm`` (component values, largest first),
    ``equivalent_ohm``, ``target_ohm``, ``error_percent`` (signed) and
    ``absolute_error_percent``.  Ties prefer fewer, then more evenly sized,
    components.

    Examples:
        >>> result = resistor_combination(5_000)
        >>> result["topology"], result["values_ohm"]
        ('parallel', (10000.0, 10000.0))
        >>> resistor_combination(4_700)["topology"]
        'single'
    """
    name = _normalize_series(series)
    if isinstance(target, bool):
        raise ValueError("target must be a positive finite number")
    target = _positive("target", target)
    if isinstance(max_components, bool) or not isinstance(max_components, int):
        raise ValueError("max_components must be an integer between 1 and 3")
    if not 1 <= max_components <= 3:
        raise ValueError("max_components must be an integer between 1 and 3")
    if not isinstance(topology, str) or topology.strip().lower() not in (
        "best",
        "series",
        "parallel",
    ):
        raise ValueError("topology must be 'best', 'series' or 'parallel'")
    topology = topology.strip().lower()

    decade = math.floor(math.log10(target))
    candidates: list[float] = []
    for offset in range(-3, 4):
        candidates.extend(e_series_values(name, decade + offset))
    candidates.sort()

    # Each option: (absolute error fraction, component count, value spread,
    # topology rank, topology name, component values, equivalent resistance).
    # Value spread (largest/smallest) breaks ties in favour of balanced
    # combinations, which also share power more evenly.
    options: list[
        tuple[float, int, float, int, str, tuple[float, ...], float]
    ] = []

    def spread(values: tuple[float, ...]) -> float:
        return max(values) / min(values)

    single = nearest_standard_value(target, name)
    options.append(
        (abs(single - target) / target, 1, 1.0, 0, "single", (single,), single)
    )

    if max_components >= 2 and topology in ("best", "series"):
        for count in range(2, max_components + 1):
            values, _ = _best_sum(target, candidates, count)
            equivalent = sum(values)
            ordered = tuple(sorted(values, reverse=True))
            options.append(
                (
                    abs(equivalent - target) / target,
                    count,
                    spread(ordered),
                    1,
                    "series",
                    ordered,
                    equivalent,
                )
            )

    if max_components >= 2 and topology in ("best", "parallel"):
        # Parallel resistors add in conductance, so the same sum search
        # applies to 1/R values.
        conductances = sorted(1.0 / value for value in candidates)

        def resistance_error(total_conductance: float) -> float:
            return abs(1.0 / total_conductance - target) / target

        for count in range(2, max_components + 1):
            chosen, _ = _best_sum(
                1.0 / target, conductances, count, resistance_error
            )
            values = tuple(sorted((1.0 / g for g in chosen), reverse=True))
            values = tuple(_clean(value) for value in values)
            equivalent = 1.0 / sum(1.0 / value for value in values)
            options.append(
                (
                    abs(equivalent - target) / target,
                    count,
                    spread(values),
                    2,
                    "parallel",
                    values,
                    equivalent,
                )
            )

    # Round the error for comparison so that floating-point noise does not
    # defeat the "fewer components wins" tie-break.
    _, _, _, _, best_topology, best_values, equivalent = min(
        options,
        key=lambda option: (
            round(option[0], 12),
            option[1],
            round(option[2], 9),
            option[3],
        ),
    )
    error_percent = (equivalent - target) / target * 100.0
    return {
        "topology": best_topology,
        "values_ohm": tuple(_clean(value) for value in best_values),
        "equivalent_ohm": _clean(equivalent),
        "target_ohm": target,
        "error_percent": error_percent,
        "absolute_error_percent": abs(error_percent),
    }


def synchronous_speed_rpm(frequency_hz: float, poles: int) -> float:
    """Return the synchronous speed of an AC machine in rpm.

    ``poles`` is the total number of magnetic poles (2, 4, 6, ...).
    Example: a 4-pole machine on 50 Hz runs synchronously at 1500 rpm.
    """
    frequency_hz = _positive("frequency_hz", frequency_hz)
    if not isinstance(poles, int) or poles < 2 or poles % 2:
        raise ValueError("poles must be an even integer of at least 2")
    return 120.0 * frequency_hz / poles


def slip_percent(synchronous_rpm: float, rotor_rpm: float) -> float:
    """Return induction-motor slip as a percentage of synchronous speed."""
    synchronous_rpm = _positive("synchronous_rpm", synchronous_rpm)
    if not math.isfinite(rotor_rpm) or rotor_rpm < 0:
        raise ValueError("rotor_rpm must be a non-negative finite number")
    return (synchronous_rpm - rotor_rpm) / synchronous_rpm * 100.0


def rotor_speed_rpm(synchronous_rpm: float, slip_percent_value: float) -> float:
    """Return rotor speed in rpm for a given slip percentage."""
    synchronous_rpm = _positive("synchronous_rpm", synchronous_rpm)
    if not math.isfinite(slip_percent_value):
        raise ValueError("slip_percent_value must be finite")
    return synchronous_rpm * (1.0 - slip_percent_value / 100.0)


def angular_velocity_rad_s(speed_rpm: float) -> float:
    """Convert rotational speed from rpm to radians per second."""
    if not math.isfinite(speed_rpm):
        raise ValueError("speed_rpm must be finite")
    return speed_rpm * 2.0 * math.pi / 60.0


def torque_nm(power_w: float, speed_rpm: float) -> float:
    """Return shaft torque in N·m from shaft power (W) and speed (rpm)."""
    if not math.isfinite(power_w):
        raise ValueError("power_w must be finite")
    speed_rpm = _positive("speed_rpm", speed_rpm)
    return power_w / angular_velocity_rad_s(speed_rpm)


def shaft_power_w(torque_nm_value: float, speed_rpm: float) -> float:
    """Return shaft power in watts from torque (N·m) and speed (rpm)."""
    if not math.isfinite(torque_nm_value):
        raise ValueError("torque_nm_value must be finite")
    if not math.isfinite(speed_rpm):
        raise ValueError("speed_rpm must be finite")
    return torque_nm_value * angular_velocity_rad_s(speed_rpm)
