import math
import unittest

from ee_toolkit import (
    e_series_values,
    format_si,
    nearest_capacitor_value,
    nearest_inductor_value,
    nearest_resistor_value,
    nearest_standard_value,
    parallel_resistance,
    parse_si_value,
    rc_cutoff_frequency,
    resistor_color_code,
    resistor_combination,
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


class TestStandardValues(unittest.TestCase):
    def test_e12_table_is_exact(self) -> None:
        self.assertEqual(
            e_series_values("E12"),
            (1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2),
        )

    def test_e24_table_is_exact(self) -> None:
        self.assertEqual(
            e_series_values("E24"),
            (
                1.0, 1.1, 1.2, 1.3, 1.5, 1.6, 1.8, 2.0,
                2.2, 2.4, 2.7, 3.0, 3.3, 3.6, 3.9, 4.3,
                4.7, 5.1, 5.6, 6.2, 6.8, 7.5, 8.2, 9.1,
            ),
        )

    def test_e96_table(self) -> None:
        values = e_series_values("E96")
        self.assertEqual(len(values), 96)
        self.assertEqual(values[0], 1.00)
        self.assertEqual(values[-1], 9.76)
        # Historical rounded values, including the 6.50 exception.
        for expected in (1.02, 4.75, 4.99, 6.50, 9.53):
            self.assertIn(expected, values)
        self.assertEqual(list(values), sorted(values))

    def test_e6_table(self) -> None:
        self.assertEqual(
            e_series_values("E6"), (1.0, 1.5, 2.2, 3.3, 4.7, 6.8)
        )

    def test_decade_scaling(self) -> None:
        self.assertEqual(e_series_values("E24", 3)[0], 1_000)
        self.assertIn(4_700, e_series_values("E24", 3))
        self.assertIn(9_100, e_series_values("E24", 3))
        self.assertNotIn(10_000, e_series_values("E24", 3))
        capacitor_values = e_series_values("E12", -9)
        self.assertAlmostEqual(capacitor_values[0], 1e-9)
        self.assertAlmostEqual(capacitor_values[-1], 8.2e-9)

    def test_series_name_forms(self) -> None:
        self.assertEqual(e_series_values("e24"), e_series_values("E24"))
        self.assertEqual(e_series_values(24), e_series_values("E24"))
        self.assertEqual(e_series_values(" 12 "), e_series_values("E12"))

    def test_nearest_exact_and_within_decade(self) -> None:
        self.assertEqual(nearest_standard_value(4_700, "E24"), 4_700)
        self.assertEqual(nearest_standard_value(4_600, "E24"), 4_700)
        self.assertEqual(nearest_standard_value(4_400, "E24"), 4_300)

    def test_nearest_across_decades(self) -> None:
        # 9.6k is relatively closer to 10k than to 9.1k.
        self.assertEqual(nearest_standard_value(9_600, "E24"), 10_000)
        self.assertEqual(nearest_standard_value(96, "E24"), 100)
        self.assertEqual(nearest_standard_value(0.96, "E24"), 1.0)
        self.assertEqual(nearest_standard_value(9_400, "E24"), 9_100)

    def test_nearest_uses_relative_error(self) -> None:
        # Geometric midpoint of 9.1k and 10k is about 9539 ohm; just above
        # it the relative error to 10k is smaller.
        self.assertEqual(nearest_standard_value(9_550, "E24"), 10_000)
        self.assertEqual(nearest_standard_value(9_530, "E24"), 9_100)

    def test_component_wrappers(self) -> None:
        self.assertEqual(nearest_resistor_value(9_600), 10_000)
        self.assertAlmostEqual(nearest_capacitor_value(105e-9), 100e-9)
        self.assertAlmostEqual(nearest_capacitor_value(115e-9), 120e-9)
        self.assertAlmostEqual(nearest_inductor_value(4.6e-3), 4.7e-3)
        self.assertAlmostEqual(
            nearest_capacitor_value(105e-9, "E6"), 100e-9
        )

    def test_invalid_series(self) -> None:
        for bad in ("E13", "banana", "", "E", 13, None, 2.4, True):
            with self.assertRaises(ValueError, msg=repr(bad)):
                e_series_values(bad)  # type: ignore[arg-type]
            with self.assertRaises(ValueError, msg=repr(bad)):
                nearest_standard_value(1_000, bad)  # type: ignore[arg-type]

    def test_invalid_value_and_decade(self) -> None:
        for bad in (0, -100, math.inf, math.nan, True):
            with self.assertRaises(ValueError, msg=repr(bad)):
                nearest_standard_value(bad)
        for bad_decade in (1.5, "3", True, -13, 13):
            with self.assertRaises(ValueError, msg=repr(bad_decade)):
                e_series_values("E24", bad_decade)  # type: ignore[arg-type]


class TestResistorCombination(unittest.TestCase):
    def test_exact_single_value_wins(self) -> None:
        result = resistor_combination(4_700)
        self.assertEqual(result["topology"], "single")
        self.assertEqual(result["values_ohm"], (4_700.0,))
        self.assertEqual(result["error_percent"], 0.0)

    def test_parallel_pair_exact(self) -> None:
        result = resistor_combination(5_000)
        self.assertEqual(result["topology"], "parallel")
        self.assertEqual(result["values_ohm"], (10_000.0, 10_000.0))
        self.assertAlmostEqual(result["equivalent_ohm"], 5_000)
        self.assertAlmostEqual(result["error_percent"], 0.0)

    def test_series_pair_with_trim_resistor(self) -> None:
        result = resistor_combination(7_700, "E12", topology="series")
        self.assertEqual(result["topology"], "series")
        self.assertEqual(result["values_ohm"], (6_800.0, 820.0))
        self.assertAlmostEqual(result["equivalent_ohm"], 7_620)
        self.assertAlmostEqual(result["error_percent"], -80 / 7_700 * 100)

    def test_parallel_pair_equivalent_and_error(self) -> None:
        result = resistor_combination(3_500, topology="parallel")
        self.assertEqual(result["topology"], "parallel")
        values = result["values_ohm"]
        self.assertEqual(len(values), 2)
        expected = 1 / sum(1 / value for value in values)
        self.assertAlmostEqual(result["equivalent_ohm"], expected)
        self.assertLess(result["absolute_error_percent"], 0.5)
        # Every component must itself be an E24 standard value.
        for value in values:
            self.assertEqual(nearest_standard_value(value, "E24"), value)

    def test_three_components_improve_accuracy(self) -> None:
        pair = resistor_combination(7_700, "E12", topology="series")
        triple = resistor_combination(
            7_700, "E12", topology="series", max_components=3
        )
        self.assertEqual(len(triple["values_ohm"]), 3)
        self.assertLess(
            triple["absolute_error_percent"], pair["absolute_error_percent"]
        )
        self.assertAlmostEqual(
            triple["equivalent_ohm"], sum(triple["values_ohm"])
        )

    def test_parallel_search_minimises_resistance_error(self) -> None:
        # Regression test: scoring parallel search by conductance error
        # instead of resistance error picks 1.5M || 270k (+1.49%) here,
        # while 680k || 330k (-1.46%) is closer in resistance terms.
        result = resistor_combination(
            225_464.10309995263, "E12", topology="parallel"
        )
        self.assertEqual(result["values_ohm"], (680_000.0, 330_000.0))
        self.assertLess(result["error_percent"], 0)

    def test_max_components_one_is_nearest_single(self) -> None:
        result = resistor_combination(9_600, max_components=1)
        self.assertEqual(result["topology"], "single")
        self.assertEqual(result["values_ohm"], (10_000.0,))

    def test_error_sign_and_magnitude(self) -> None:
        result = resistor_combination(9_600, max_components=1)
        self.assertAlmostEqual(result["error_percent"], 400 / 9_600 * 100)
        self.assertAlmostEqual(
            result["absolute_error_percent"], abs(result["error_percent"])
        )

    def test_invalid_arguments(self) -> None:
        for bad_target in (0, -5, math.inf, math.nan, True):
            with self.assertRaises(ValueError, msg=repr(bad_target)):
                resistor_combination(bad_target)
        with self.assertRaises(ValueError):
            resistor_combination(1_000, "E13")
        for bad_count in (0, 4, 2.0, "2", True):
            with self.assertRaises(ValueError, msg=repr(bad_count)):
                resistor_combination(
                    1_000, max_components=bad_count  # type: ignore[arg-type]
                )
        for bad_topology in ("delta", "", None, 3):
            with self.assertRaises(ValueError, msg=repr(bad_topology)):
                resistor_combination(
                    1_000, topology=bad_topology  # type: ignore[arg-type]
                )


if __name__ == "__main__":
    unittest.main()
