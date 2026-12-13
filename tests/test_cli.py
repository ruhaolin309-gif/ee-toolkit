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


if __name__ == "__main__":
    unittest.main()
