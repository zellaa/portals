"""Static worldline geometry, event transformations, and Decimal preservation."""

import unittest
from decimal import Decimal, localcontext

from portals.physics import FIXED_EXAMPLE, PRECISION, C, calculate_decimal
from portals.trajectories import endpoint


class TrajectoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.state = calculate_decimal(**FIXED_EXAMPLE)

    def test_box_view_remains_stationary_across_origin_and_frame_change(self):
        for phase, time in (("before", -3), ("before", 0), ("after", 0), ("after", 3)):
            with self.subTest(phase=phase, time=time):
                self.assertEqual(
                    endpoint("box", phase, "box", time, state=self.state), (0, 0)
                )

    def test_orange_initial_frame_is_fixed_after_recoil(self):
        self.assertEqual(
            endpoint("orange", "before", "orange", -3, state=self.state), (-1, 0)
        )
        self.assertGreater(
            endpoint("orange", "after", "orange", 3, state=self.state)[1], 0
        )

    def test_passage_positions_and_separation_in_inertial_views(self):
        for observer in ("lab", "orange"):
            for phase, mouth in (("before", "orange"), ("after", "blue")):
                with self.subTest(observer=observer, phase=phase):
                    self.assertEqual(
                        endpoint(observer, phase, "box", 0, state=self.state),
                        endpoint(observer, phase, mouth, 0, state=self.state),
                    )
                    orange = endpoint(observer, phase, "orange", 0, state=self.state)
                    blue = endpoint(observer, phase, "blue", 0, state=self.state)
                    self.assertEqual((blue[0] - orange[0], blue[1] - orange[1]), (2, 0))

    def test_endpoints_correspond_to_lorentz_transformed_events(self):
        with localcontext() as context:
            context.prec = PRECISION
            c2 = Decimal(C) ** 2
            for observer in ("lab", "orange", "box"):
                for phase, lab_time_ns in (
                    ("before", Decimal(-3)),
                    ("after", Decimal(3)),
                ):
                    frame_name = (
                        {"before": "lab", "after": "outgoing"}[phase]
                        if observer == "box"
                        else observer
                    )
                    frame = self.state["frames"][frame_name]
                    u, gamma = frame["observer_velocity"], frame["gamma"]
                    for name, body in self.state["frames"]["lab"]["objects"].items():
                        with self.subTest(observer=observer, phase=phase, body=name):
                            time = lab_time_ns * Decimal("1e-9")
                            y = body[phase]["velocity"] * time
                            transformed_time_ns = (
                                gamma * (time - u * y / c2) * Decimal("1e9")
                            )
                            transformed_y = gamma * (y - u * time)
                            position = endpoint(
                                observer,
                                phase,
                                name,
                                transformed_time_ns,
                                state=self.state,
                            )
                            self.assertLess(
                                abs(position[1] - transformed_y), Decimal("1e-55")
                            )


if __name__ == "__main__":
    unittest.main()
