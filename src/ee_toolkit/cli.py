"""Command-line interface for EE Toolkit."""

from __future__ import annotations

import argparse
import sys

from .core import (
    format_si,
    parallel_resistance,
    parse_si_value,
    rc_cutoff_frequency,
    resistor_color_code,
    rl_cutoff_frequency,
    rlc_resonant_frequency,
    series_resistance,
    three_phase_power,
    voltage_divider,
    voltage_gain_db,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ee-toolkit",
        description="Electrical engineering calculators for coursework and labs.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    rc = subparsers.add_parser("rc", help="RC filter cutoff frequency")
    rc.add_argument("resistance", help="for example: 10k")
    rc.add_argument("capacitance", help="for example: 100n")

    rl = subparsers.add_parser("rl", help="RL filter cutoff frequency")
    rl.add_argument("resistance", help="for example: 100")
    rl.add_argument("inductance", help="for example: 10m")

    rlc = subparsers.add_parser("rlc", help="LC/RLC resonant frequency")
    rlc.add_argument("inductance", help="for example: 10m")
    rlc.add_argument("capacitance", help="for example: 100n")

    divider = subparsers.add_parser("divider", help="two-resistor voltage divider")
    divider.add_argument("input_voltage", type=float)
    divider.add_argument("r_top", help="for example: 10k")
    divider.add_argument("r_bottom", help="for example: 10k")

    series = subparsers.add_parser("series", help="series resistance")
    series.add_argument("resistances", nargs="+", help="for example: 1k 2k 3k")

    parallel = subparsers.add_parser("parallel", help="parallel resistance")
    parallel.add_argument("resistances", nargs="+", help="for example: 1k 1k")

    three_phase = subparsers.add_parser(
        "three-phase", help="balanced three-phase power"
    )
    three_phase.add_argument("line_voltage", type=float, help="line-to-line volts")
    three_phase.add_argument("line_current", type=float, help="line current in amps")
    three_phase.add_argument("power_factor", type=float)

    gain = subparsers.add_parser("gain-db", help="voltage gain in decibels")
    gain.add_argument("output_voltage", type=float)
    gain.add_argument("input_voltage", type=float)

    resistor = subparsers.add_parser(
        "resistor", help="decode a four- or five-band resistor color code"
    )
    resistor.add_argument("colors", nargs="+", help="for example: yellow violet red gold")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "rc":
            result = rc_cutoff_frequency(
                parse_si_value(args.resistance), parse_si_value(args.capacitance)
            )
            print(f"Cutoff frequency: {format_si(result, 'Hz')}")
        elif args.command == "rl":
            result = rl_cutoff_frequency(
                parse_si_value(args.resistance), parse_si_value(args.inductance)
            )
            print(f"Cutoff frequency: {format_si(result, 'Hz')}")
        elif args.command == "rlc":
            result = rlc_resonant_frequency(
                parse_si_value(args.inductance), parse_si_value(args.capacitance)
            )
            print(f"Resonant frequency: {format_si(result, 'Hz')}")
        elif args.command == "divider":
            result = voltage_divider(
                args.input_voltage,
                parse_si_value(args.r_top),
                parse_si_value(args.r_bottom),
            )
            print(f"Output voltage: {result:.6g} V")
        elif args.command == "series":
            result = series_resistance(parse_si_value(v) for v in args.resistances)
            print(f"Equivalent resistance: {format_si(result, 'Ω')}")
        elif args.command == "parallel":
            result = parallel_resistance(parse_si_value(v) for v in args.resistances)
            print(f"Equivalent resistance: {format_si(result, 'Ω')}")
        elif args.command == "three-phase":
            result = three_phase_power(
                args.line_voltage, args.line_current, args.power_factor
            )
            print(f"Apparent power: {format_si(result['apparent_power_va'], 'VA')}")
            print(f"Active power: {format_si(result['active_power_w'], 'W')}")
            print(f"Reactive power: {format_si(result['reactive_power_var'], 'var')}")
        elif args.command == "gain-db":
            result = voltage_gain_db(args.output_voltage, args.input_voltage)
            print(f"Voltage gain: {result:.4g} dB")
        elif args.command == "resistor":
            result = resistor_color_code(args.colors)
            print(
                "Resistance: "
                f"{format_si(result['resistance_ohm'], 'Ω')} "
                f"±{result['tolerance_percent']:g}%"
            )
            print(
                "Range: "
                f"{format_si(result['minimum_ohm'], 'Ω')} to "
                f"{format_si(result['maximum_ohm'], 'Ω')}"
            )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
