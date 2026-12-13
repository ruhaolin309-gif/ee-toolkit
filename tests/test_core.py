import math
import unittest

from ee_toolkit import (
    format_si,
    parallel_resistance,
    parse_si_value,
    rc_cutoff_frequency,
    resistor_color_code,
    rlc_resonant_frequency,
    series_resistance,
    three_phase_power,
    voltage_divider,
    voltage_gain_db,
)


class TestSIValues(unittest.TestCase):
    def test_parse_prefixes(self) -> None:
        self.assertEqual(parse_si_value("10k"), 10_000)
        self.assertAlmostEqual(parse_si_value("100n"), 100e-9)
        self.assertAlmostEqual(parse_si_value("4.7u"), 4.7e-6)
        self.assertAlmostEqual(parse_si_value("10m"), 0.01)
        self.assertEqual(parse_si_value("2M"), 2_000_000)

    def test_format_si(self) -> None:
        self.assertEqual(format_si(0.0000001, "F"), "100 nF")
        self.assertEqual(format_si(10_000, "Ω"), "10 kΩ")


class TestCircuits(unittest.TestCase):
    def test_resistance_networks(self) -> None:
        self.assertEqual(series_resistance([1_000, 2_000, 3_000]), 6_000)
        self.assertEqual(parallel_resistance([1_000, 1_000]), 500)

    def test_voltage_divider(self) -> None:
        self.assertEqual(voltage_divider(5, 10_000, 10_000), 2.5)

    def test_rc_cutoff(self) -> None:
        self.assertAlmostEqual(
            rc_cutoff_frequency(10_000, 100e-9), 159.154943, places=6
        )

    def test_rlc_resonance(self) -> None:
        expected = 1 / (2 * math.pi * math.sqrt(10e-3 * 100e-9))
        self.assertAlmostEqual(rlc_resonant_frequency(10e-3, 100e-9), expected)

    def test_voltage_gain_db(self) -> None:
        self.assertAlmostEqual(voltage_gain_db(10, 1), 20)

    def test_three_phase_power(self) -> None:
        result = three_phase_power(400, 10, 0.8)
        self.assertAlmostEqual(result["apparent_power_va"], math.sqrt(3) * 4000)
        self.assertAlmostEqual(result["active_power_w"], math.sqrt(3) * 3200)
        self.assertAlmostEqual(result["reactive_power_var"], math.sqrt(3) * 2400)


class TestResistorColorCode(unittest.TestCase):
    def test_four_band(self) -> None:
        result = resistor_color_code(["yellow", "violet", "red", "gold"])
        self.assertEqual(result["resistance_ohm"], 4_700)
        self.assertEqual(result["tolerance_percent"], 5)

    def test_five_band(self) -> None:
        result = resistor_color_code(["brown", "black", "black", "red", "brown"])
        self.assertEqual(result["resistance_ohm"], 10_000)
        self.assertEqual(result["tolerance_percent"], 1)

    def test_invalid_color(self) -> None:
        with self.assertRaises(ValueError):
            resistor_color_code(["pink", "black", "red", "gold"])


if __name__ == "__main__":
    unittest.main()
