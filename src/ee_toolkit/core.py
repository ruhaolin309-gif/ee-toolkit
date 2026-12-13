"""Core electrical-engineering calculations.

All public functions use SI units unless their names or docstrings say
otherwise.  The module intentionally depends only on Python's standard
library so it can be used in coursework, laboratories, and small scripts
without installing anything else.
"""

from __future__ import annotations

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
        >>> parse_si_value("100n")
        1e-07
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
