import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

from ee_toolkit.cli import main


class TestCLI(unittest.TestCase):
    def run_cli(self, args: list[str]) -> tuple[int, str, str]:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = main(args)
        return code, stdout.getvalue(), stderr.getvalue()

    def test_rc_command(self) -> None:
        code, stdout, _ = self.run_cli(["rc", "10k", "100n"])
        self.assertEqual(code, 0)
        self.assertIn("159.2 Hz", stdout)

    def test_resistor_command(self) -> None:
        code, stdout, _ = self.run_cli(
            ["resistor", "yellow", "violet", "red", "gold"]
        )
        self.assertEqual(code, 0)
        self.assertIn("4.7 kΩ", stdout)

    def test_invalid_value(self) -> None:
        code, _, stderr = self.run_cli(["rc", "banana", "100n"])
        self.assertEqual(code, 2)
        self.assertIn("error:", stderr)

    def test_standard_resistor_command(self) -> None:
        code, stdout, _ = self.run_cli(["standard", "9.6k"])
        self.assertEqual(code, 0)
        self.assertIn("Nearest E24 resistor value: 10 kΩ", stdout)
        self.assertIn("Error: +4.17%", stdout)

    def test_standard_capacitor_and_inductor_commands(self) -> None:
        code, stdout, _ = self.run_cli(
            ["standard", "105n", "--kind", "capacitor"]
        )
        self.assertEqual(code, 0)
        self.assertIn("Nearest E12 capacitor value: 100 nF", stdout)

        code, stdout, _ = self.run_cli(
            ["standard", "4.6m", "--kind", "inductor"]
        )
        self.assertEqual(code, 0)
        self.assertIn("Nearest E12 inductor value: 4.7 mH", stdout)

    def test_standard_series_option(self) -> None:
        code, stdout, _ = self.run_cli(
            ["standard", "4.8k", "--series", "E96"]
        )
        self.assertEqual(code, 0)
        self.assertIn("Nearest E96 resistor value: 4.75 kΩ", stdout)

    def test_standard_values_command(self) -> None:
        code, stdout, _ = self.run_cli(
            ["standard-values", "--series", "E12", "--decade", "3"]
        )
        self.assertEqual(code, 0)
        self.assertIn("E12 resistor values: 1 kΩ, 1.2 kΩ", stdout)
        self.assertIn("8.2 kΩ", stdout)

    def test_combine_command(self) -> None:
        code, stdout, _ = self.run_cli(["combine", "5k"])
        self.assertEqual(code, 0)
        self.assertIn("Best parallel combination: 10 kΩ || 10 kΩ", stdout)
        self.assertIn("Equivalent resistance: 5 kΩ", stdout)
        self.assertIn("Error: +0%", stdout)

    def test_combine_series_command(self) -> None:
        code, stdout, _ = self.run_cli(
            ["combine", "7.7k", "--series", "E12", "--topology", "series"]
        )
        self.assertEqual(code, 0)
        self.assertIn("Best series combination: 6.8 kΩ + 820 Ω", stdout)
        self.assertIn("Error: -1.04%", stdout)

    def test_invalid_series_command(self) -> None:
        code, _, stderr = self.run_cli(["standard", "10k", "--series", "E13"])
        self.assertEqual(code, 2)
        self.assertIn("error:", stderr)
        self.assertIn("unsupported standard series", stderr)

    def test_invalid_combine_arguments(self) -> None:
        code, _, stderr = self.run_cli(
            ["combine", "5k", "--max-components", "4"]
        )
        self.assertEqual(code, 2)
        self.assertIn("error:", stderr)


if __name__ == "__main__":
    unittest.main()
