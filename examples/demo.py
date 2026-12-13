"""Small examples for EE Toolkit."""

from ee_toolkit import (
    format_si,
    parse_si_value,
    rc_cutoff_frequency,
    resistor_color_code,
    three_phase_power,
)


def main() -> None:
    cutoff = rc_cutoff_frequency(parse_si_value("10k"), parse_si_value("100n"))
    print("RC cutoff:", format_si(cutoff, "Hz"))

    resistor = resistor_color_code(["yellow", "violet", "red", "gold"])
    print("Resistor:", format_si(resistor["resistance_ohm"], "Ω"))

    power = three_phase_power(400, 10, 0.8)
    print("Three-phase active power:", format_si(power["active_power_w"], "W"))


if __name__ == "__main__":
    main()
