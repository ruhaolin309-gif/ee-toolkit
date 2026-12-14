"""Command-line interface for EE Toolkit."""

from __future__ import annotations

import argparse
import sys

from .core import (
    e_series_values,
    format_si,
    nearest_standard_value,
    parallel_resistance,
    parse_si_value,
    rc_cutoff_frequency,
    resistor_color_code,
    resistor_combination,
    rl_cutoff_frequency,
    rlc_resonant_frequency,
    series_resistance,
    slip_percent,
    synchronous_speed_rpm,
    torque_nm,
    three_phase_power,
    voltage_divider,
    voltage_gain_db,
)

# Component kind -> (unit symbol, default E series).
_COMPONENT_KINDS = {
    "resistor": ("Ω", "E24"),
    "capacitor": ("F", "E12"),
    "inductor": ("H", "E12"),
}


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

    standard = subparsers.add_parser(
        "standard", help="nearest standard component value (E6/E12/E24/E96)"
    )
    standard.add_argument("value", help="for example: 9.6k, 105n, 4.6m")
    standard.add_argument(
        "--kind",
        choices=sorted(_COMPONENT_KINDS),
        default="resistor",
        help="component kind (default: resistor)",
    )
    standard.add_argument(
        "--series",
        default=None,
        help="E series, for example E96 (default depends on --kind)",
    )

    standard_values = subparsers.add_parser(
        "standard-values", help="list one decade of standard values"
    )
    standard_values.add_argument(
        "--kind",
        choices=sorted(_COMPONENT_KINDS),
        default="resistor",
        help="component kind (default: resistor)",
    )
    standard_values.add_argument(
        "--series",
        default=None,
        help="E series, for example E96 (default depends on --kind)",
    )
    standard_values.add_argument(
        "--decade",
        type=int,
        default=3,
        help="power of ten the decade starts at (default: 3, i.e. 1k-9.1k)",
    )

    combine = subparsers.add_parser(
        "combine", help="approximate a resistance with standard resistors"
    )
    combine.add_argument("target", help="target resistance, for example: 15k")
    combine.add_argument(
        "--series", default="E24", help="E series (default: E24)"
    )
    combine.add_argument(
        "--topology",
        choices=("best", "series", "parallel"),
        default="best",
        help="combination topology (default: best)",
    )
    combine.add_argument(
        "--max-components",
        type=int,
        default=2,
        help="maximum number of resistors, 1-3 (default: 2)",
    )

    motor = subparsers.add_parser(
        "motor", help="induction-motor synchronous speed, slip and torque"
    )
    motor.add_argument("frequency_hz", type=float, help="supply frequency, e.g. 50")
    motor.add_argument("poles", type=int, help="total magnetic poles, e.g. 4")
    motor.add_argument(
        "--rotor-rpm", type=float, default=None, help="rotor speed for slip"
    )
    motor.add_argument(
        "--power", default=None, help="shaft power for torque, e.g. 7.5k"
    )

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
        elif args.command == "standard":
            unit, default_series = _COMPONENT_KINDS[args.kind]
            series = args.series or default_series
            target = parse_si_value(args.value)
            result = nearest_standard_value(target, series)
            error = (result - target) / target * 100.0
            print(
                f"Nearest {series.upper()} {args.kind} value: "
                f"{format_si(result, unit)}"
            )
            print(f"Error: {error:+.3g}%")
        elif args.command == "standard-values":
            unit, default_series = _COMPONENT_KINDS[args.kind]
            series = args.series or default_series
            values = e_series_values(series, args.decade)
            print(
                f"{series.upper()} {args.kind} values: "
                + ", ".join(format_si(value, unit) for value in values)
            )
        elif args.command == "combine":
            result = resistor_combination(
                parse_si_value(args.target),
                args.series,
                max_components=args.max_components,
                topology=args.topology,
            )
            values = result["values_ohm"]
            assert isinstance(values, tuple)
            joiner = " + " if result["topology"] == "series" else " || "
            print(
                f"Best {result['topology']} combination: "
                + joiner.join(format_si(value, "Ω") for value in values)
            )
            print(
                "Equivalent resistance: "
                f"{format_si(result['equivalent_ohm'], 'Ω')}"
            )
            print(f"Error: {result['error_percent']:+.3g}%")
        elif args.command == "motor":
            sync = synchronous_speed_rpm(args.frequency_hz, args.poles)
            print(f"Synchronous speed: {sync:.6g} rpm")
            if args.rotor_rpm is not None:
                print(f"Slip: {slip_percent(sync, args.rotor_rpm):.4g}%")
            if args.power is not None:
                speed = args.rotor_rpm if args.rotor_rpm is not None else sync
                torque = torque_nm(parse_si_value(args.power), speed)
                print(f"Torque at {speed:.6g} rpm: {torque:.6g} N·m")
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
