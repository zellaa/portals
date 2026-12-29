"""Observer transformations, conservation, and numerical limiting behavior."""

import math
import unittest

from portals.physics import C, calculate


class PhysicsTests(unittest.TestCase):
    def test_classical_limit(self):
        box = calculate()["frames"]["lab"]["objects"]["box"]
        self.assertAlmostEqual(box["after"]["kinetic_energy"], 64, places=10)
        self.assertAlmostEqual(box["after"]["momentum"], 16, places=10)
        self.assertEqual(box["before"]["velocity"], 0)
        self.assertEqual(box["change"]["mass"], 0)

    def test_initial_and_outgoing_velocities_in_orange_frame(self):
        for speed in (8, C * 0.8):
            with self.subTest(speed=speed):
                bodies = calculate(speed=speed)["frames"]["orange"]["objects"]
                self.assertEqual(bodies["orange"]["before"]["velocity"], 0)
                for name in ("blue", "box"):
                    self.assertAlmostEqual(bodies[name]["before"]["velocity"], speed)
                self.assertAlmostEqual(
                    bodies["box"]["after"]["velocity"],
                    2 * speed / (1 + (speed / C) ** 2),
                    delta=speed * 1e-14,
                )

    def test_conservation_and_energy_decomposition_in_each_frame(self):
        for speed in (1, 30, C / 2, C * 0.8):
            for ratio in (100, 1e9):
                with self.subTest(speed=speed, ratio=ratio):
                    for frame in calculate(speed=speed, mass_ratio=ratio)[
                        "frames"
                    ].values():
                        box = frame["objects"]["box"]["change"]
                        portals = frame["portals"]["change"]
                        for quantity in ("energy", "momentum"):
                            self.assertAlmostEqual(
                                portals[quantity],
                                -box[quantity],
                                delta=max(1e-20, abs(box[quantity]) * 1e-13),
                            )
                        self.assertAlmostEqual(
                            portals["kinetic_energy"] + portals["rest_energy"],
                            portals["energy"],
                            delta=max(1e-10, abs(portals["energy"]) * 1e-12),
                        )
                        momenta = math.fsum(
                            body["change"]["momentum"]
                            for body in frame["objects"].values()
                        )
                        self.assertAlmostEqual(
                            momenta, 0, delta=abs(box["momentum"]) * 1e-13
                        )

    def test_lorentz_transformation_and_invariant_masses(self):
        result = calculate(speed=C * 0.8, mass=3, mass_ratio=100)
        for frame_name, frame in result["frames"].items():
            u = frame["observer_velocity"]
            gamma = frame["gamma"]
            for name, body in result["frames"]["lab"]["objects"].items():
                with self.subTest(frame=frame_name, body=name):
                    other = frame["objects"][name]
                    for phase in ("before", "after"):
                        lab = body[phase]
                        observed = other[phase]
                        self.assertEqual(lab["mass"], observed["mass"])
                        self.assertAlmostEqual(
                            observed["energy"],
                            gamma * (lab["energy"] - u * lab["momentum"]),
                            delta=observed["energy"] * 1e-14,
                        )
                        self.assertAlmostEqual(
                            observed["momentum"],
                            gamma * (lab["momentum"] - u * lab["energy"] / C**2),
                            delta=lab["energy"] / C * 1e-14,
                        )
                        invariant = math.sqrt(
                            (observed["energy"] / C**2) ** 2
                            - (observed["momentum"] / C) ** 2
                        )
                        self.assertAlmostEqual(
                            invariant, observed["mass"], delta=observed["mass"] * 1e-14
                        )
                    self.assertEqual(body["change"]["mass"], other["change"]["mass"])

    def test_mouth_mass_recoil_and_frame_dependent_kinetic_change(self):
        frames = calculate()["frames"]
        orange = frames["lab"]["objects"]["orange"]
        blue = frames["lab"]["objects"]["blue"]
        self.assertGreater(orange["change"]["mass"], 0)
        self.assertLess(blue["change"]["mass"], 0)
        self.assertGreater(orange["after"]["velocity"], orange["before"]["velocity"])
        self.assertEqual(orange["change"]["momentum"], 0)
        self.assertLess(blue["after"]["velocity"], 0)
        self.assertLess(orange["change"]["kinetic_energy"], 0)
        self.assertGreater(
            frames["orange"]["objects"]["orange"]["change"]["kinetic_energy"], 0
        )
        self.assertGreater(blue["change"]["kinetic_energy"], 0)
        self.assertLess(
            frames["orange"]["objects"]["blue"]["change"]["kinetic_energy"], 0
        )

    def test_small_recoil_energy_and_rest_energy_survive_float_conversion(self):
        frames = calculate(mass_ratio=1e9)["frames"]
        self.assertGreater(
            frames["orange"]["objects"]["orange"]["after"]["kinetic_energy"], 0
        )
        self.assertLess(frames["lab"]["portals"]["change"]["rest_energy"], 0)
        self.assertAlmostEqual(
            frames["lab"]["portals"]["change"]["energy"], -64, places=10
        )
        self.assertAlmostEqual(
            frames["orange"]["portals"]["change"]["energy"], -192, places=10
        )

    def test_recoil_decreases_with_mouth_mass(self):
        light = calculate(mass_ratio=100)["frames"]["lab"]["objects"]["blue"]
        heavy = calculate(mass_ratio=1e9)["frames"]["lab"]["objects"]["blue"]
        self.assertLess(
            abs(heavy["after"]["velocity"]), abs(light["after"]["velocity"])
        )
        self.assertAlmostEqual(heavy["change"]["energy"], light["change"]["energy"])
        self.assertAlmostEqual(heavy["change"]["momentum"], light["change"]["momentum"])

    def test_invalid_parameters(self):
        cases = (
            {"speed": 0},
            {"speed": -1},
            {"speed": C},
            {"speed": math.nan},
            {"mass": math.inf},
            {"mass": 0},
            {"mass": 1001},
            {"mass_ratio": 0},
            {"mass_ratio": 1e10},
            {"speed": C * 0.8, "mass_ratio": 3},
        )
        for values in cases:
            with self.subTest(values=values), self.assertRaises(ValueError):
                calculate(**values)

    def test_fixed_example_and_box_view(self):
        result = calculate(speed=C * 0.6, mass_ratio=20)
        frames = result["frames"]
        self.assertAlmostEqual(
            frames["lab"]["objects"]["blue"]["after"]["velocity"], -0.04 * C
        )
        box = result["box_view"]["objects"]["box"]
        for phase in ("before", "after"):
            self.assertEqual(box[phase]["velocity"], 0)
            self.assertEqual(box[phase]["kinetic_energy"], 0)
        self.assertEqual(box["change"]["energy"], 0)
        for name, body in result["box_view"]["objects"].items():
            self.assertEqual(
                body["change"]["mass"], frames["lab"]["objects"][name]["change"]["mass"]
            )
            self.assertEqual(body["before"], frames["lab"]["objects"][name]["before"])
            self.assertEqual(
                body["after"], frames["outgoing"]["objects"][name]["after"]
            )
        for frame in frames.values():
            delta = (
                frame["portals"]["change"]["energy"]
                + frame["objects"]["box"]["change"]["energy"]
            )
            self.assertAlmostEqual(delta, 0, delta=100)

    def test_worldlines_under_all_observer_boosts(self):
        frames = calculate(speed=C * 0.6, mass_ratio=20)["frames"]
        for frame in frames.values():
            u, gamma = frame["observer_velocity"], frame["gamma"]
            for name, body in frames["lab"]["objects"].items():
                for phase, time in (("before", -3e-9), ("after", 3e-9)):
                    y = body[phase]["velocity"] * time
                    transformed_time = gamma * (time - u * y / C**2)
                    transformed_y = gamma * (y - u * time)
                    self.assertAlmostEqual(
                        transformed_y,
                        frame["objects"][name][phase]["velocity"] * transformed_time,
                        places=14,
                    )


if __name__ == "__main__":
    unittest.main()
