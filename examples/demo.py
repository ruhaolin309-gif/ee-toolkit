"""Small examples for EE Toolkit."""

from ee_toolkit import (
    format_si,
    nearest_capacitor_value,
    nearest_resistor_value,
    parse_si_value,
    rc_cutoff_frequency,
    resistor_color_code,
    resistor_combination,
    three_phase_power,
)


def main() -> None:
    cutoff = rc_cutoff_frequency(parse_si_value("10k"), parse_si_value("100n"))
    print("RC cutoff:", format_si(cutoff, "Hz"))

    resistor = resistor_color_code(["yellow", "violet", "red", "gold"])
    print("Resistor:", format_si(resistor["resistance_ohm"], "Ω"))

    print(
        "Nearest E24 resistor to 9.6k:",
        format_si(nearest_resistor_value(9_600), "Ω"),
    )
    print(
        "Nearest E12 capacitor to 105n:",
        format_si(nearest_capacitor_value(105e-9), "F"),
    )

    combination = resistor_combination(5_000)
    values = " || ".join(
        format_si(value, "Ω") for value in combination["values_ohm"]
    )
    print(f"5k combination ({combination['topology']}):", values)

    power = three_phase_power(400, 10, 0.8)
    print("Three-phase active power:", format_si(power["active_power_w"], "W"))


if __name__ == "__main__":
    main()
