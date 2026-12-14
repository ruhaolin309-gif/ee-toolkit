import math
import unittest

from ee_toolkit import (
    angular_velocity_rad_s,
    rotor_speed_rpm,
    shaft_power_w,
    slip_percent,
    synchronous_speed_rpm,
    torque_nm,
)


class MotorTests(unittest.TestCase):
    def test_synchronous_speed(self):
        self.assertEqual(synchronous_speed_rpm(50, 4), 1500.0)
        self.assertEqual(synchronous_speed_rpm(50, 2), 3000.0)
        self.assertAlmostEqual(synchronous_speed_rpm(60, 6), 1200.0)

    def test_synchronous_speed_validation(self):
        for poles in (0, 1, 3, -4):
            with self.assertRaises(ValueError):
                synchronous_speed_rpm(50, poles)
        with self.assertRaises(ValueError):
            synchronous_speed_rpm(0, 4)

    def test_slip_round_trip(self):
        self.assertAlmostEqual(slip_percent(1500, 1440), 4.0)
        self.assertAlmostEqual(rotor_speed_rpm(1500, 4.0), 1440.0)

    def test_angular_velocity(self):
        self.assertAlmostEqual(angular_velocity_rad_s(1500), 50 * math.pi)

    def test_torque_power_round_trip(self):
        # 7.5 kW at 1440 rpm is a common small induction-motor rating.
        torque = torque_nm(7500, 1440)
        self.assertAlmostEqual(torque, 49.74, places=2)
        self.assertAlmostEqual(shaft_power_w(torque, 1440), 7500.0)

    def test_torque_validation(self):
        with self.assertRaises(ValueError):
            torque_nm(7500, 0)


if __name__ == "__main__":
    unittest.main()
