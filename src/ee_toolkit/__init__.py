"""EE Toolkit: small, dependency-free electrical engineering calculators."""

from .core import (
    capacitive_reactance,
    format_si,
    inductive_reactance,
    parallel_resistance,
    parallel_rlc_quality_factor,
    parse_si_value,
    power_gain_db,
    rc_cutoff_frequency,
    resistor_color_code,
    rl_cutoff_frequency,
    rlc_resonant_frequency,
    series_resistance,
    series_rlc_quality_factor,
    three_phase_power,
    voltage_divider,
    voltage_gain_db,
)

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "capacitive_reactance",
    "format_si",
    "inductive_reactance",
    "parallel_resistance",
    "parallel_rlc_quality_factor",
    "parse_si_value",
    "power_gain_db",
    "rc_cutoff_frequency",
    "resistor_color_code",
    "rl_cutoff_frequency",
    "rlc_resonant_frequency",
    "series_resistance",
    "series_rlc_quality_factor",
    "three_phase_power",
    "voltage_divider",
    "voltage_gain_db",
]
