"""High-precision four-momentum accounting for prescribed, lossless passage.

Values use SI units, with upward velocity and momentum positive. Mouth masses
include their assigned fields; this effective model does not solve a throat metric.
"""

from decimal import Decimal, InvalidOperation, localcontext
from typing import TypedDict

C = 299_792_458
PRECISION = 60
FIXED_EXAMPLE = {
    "speed": Decimal("0.6") * C,
    "mass": Decimal(2),
    "mass_ratio": Decimal(20),
}


class _LabBody(TypedDict):
    before: tuple[Decimal, Decimal, Decimal]
    after: tuple[Decimal, Decimal, Decimal]
    mass_change: Decimal
    energy_change: Decimal
    momentum_change: Decimal


def _number(value: float | int | Decimal, name: str) -> Decimal:
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{name} must be a finite number") from exc
    if not result.is_finite():
        raise ValueError(f"{name} must be a finite number")
    return result


def _state(mass, energy_over_c2, momentum, c2):
    """Construct a state without subtracting rest energy to find kinetic energy."""
    return {
        "mass": mass,
        "velocity": momentum / energy_over_c2,
        "momentum": momentum,
        "energy": energy_over_c2 * c2,
        "kinetic_energy": momentum * momentum / (energy_over_c2 + mass),
        "rest_energy": mass * c2,
    }


def _floats(value):
    if isinstance(value, dict):
        return {key: _floats(item) for key, item in value.items()}
    return float(value)


def _portals(objects):
    return {
        phase: {
            key: objects["orange"][phase][key] + objects["blue"][phase][key]
            for key in ("mass", "energy", "momentum", "kinetic_energy", "rest_energy")
        }
        for phase in ("before", "after", "change")
    }


def calculate_decimal(
    speed: float | int | Decimal = 8,
    mass: float | int | Decimal = 2,
    mass_ratio: float | int | Decimal = 1000,
) -> dict:
    """Return Decimal inertial states and a view following the box across passage.

    Passage matches box states in the mouths' initial rest frames. Local event
    balances add the incoming box to Orange and subtract the outgoing box from
    Blue. All differences and observer transformations use 60-digit precision.
    """
    with localcontext() as context:
        context.prec = PRECISION
        v = _number(speed, "speed")
        m = _number(mass, "mass")
        ratio = _number(mass_ratio, "mass_ratio")
        c = Decimal(C)
        c2 = c * c
        if not 0 < v <= Decimal("0.8") * c:
            raise ValueError("speed must be greater than 0 and at most 0.8c")
        if not Decimal("0.01") <= m <= 1000:
            raise ValueError("mass must be between 0.01 and 1000 kg")
        if not 0 < ratio <= Decimal("1e9"):
            raise ValueError("mass_ratio must be greater than 0 and at most 1e9")

        mouth_mass = m * ratio
        gamma = 1 / (1 - (v / c) ** 2).sqrt()
        if ratio <= gamma * (1 + v / c):
            raise ValueError(
                "mass_ratio must leave Blue with positive energy and positive rest mass"
            )
        box_momentum = gamma * m * v
        box_kinetic = m * gamma * gamma * v * v / (gamma + 1)
        orange_mass = (mouth_mass**2 + m**2 + 2 * gamma * mouth_mass * m).sqrt()
        blue_mass = (mouth_mass**2 + m**2 - 2 * gamma * mouth_mass * m).sqrt()
        orange_mass_change = (
            m * (m + 2 * gamma * mouth_mass) / (orange_mass + mouth_mass)
        )
        blue_mass_change = m * (m - 2 * gamma * mouth_mass) / (blue_mass + mouth_mass)
        zero = Decimal(0)
        lab: dict[str, _LabBody] = {
            "box": {
                "before": (m, m, zero),
                "after": (m, gamma * m, box_momentum),
                "mass_change": zero,
                "energy_change": box_kinetic,
                "momentum_change": box_momentum,
            },
            "orange": {
                "before": (mouth_mass, gamma * mouth_mass, -gamma * mouth_mass * v),
                "after": (orange_mass, gamma * mouth_mass + m, -gamma * mouth_mass * v),
                "mass_change": orange_mass_change,
                "energy_change": m * c2,
                "momentum_change": zero,
            },
            "blue": {
                "before": (mouth_mass, mouth_mass, zero),
                "after": (blue_mass, mouth_mass - gamma * m, -box_momentum),
                "mass_change": blue_mass_change,
                "energy_change": -gamma * m * c2,
                "momentum_change": -box_momentum,
            },
        }
        frames = {}
        observer_velocities = {
            "lab": zero,
            "orange": -v,
            "outgoing": v,
        }
        for frame_name, u in observer_velocities.items():
            boost = 1 / (1 - (u / c) ** 2).sqrt()
            objects = {}
            for name, source in lab.items():
                states = {}
                for phase in ("before", "after"):
                    rest_mass, q, p = source[phase]
                    states[phase] = _state(
                        rest_mass, boost * (q - u * p / c2), boost * (p - u * q), c2
                    )
                de = source["energy_change"]
                dp = source["momentum_change"]
                states["change"] = {
                    "mass": source["mass_change"],
                    "rest_energy": source["mass_change"] * c2,
                    "energy": boost * (de - u * dp),
                    "momentum": boost * (dp - u * (de / c2)),
                    "velocity": states["after"]["velocity"]
                    - states["before"]["velocity"],
                    "kinetic_energy": states["after"]["kinetic_energy"]
                    - states["before"]["kinetic_energy"],
                }
                objects[name] = states
            frames[frame_name] = {
                "observer_velocity": u,
                "gamma": boost,
                "objects": objects,
                "portals": _portals(objects),
            }
        box_objects = {}
        for name in lab:
            before = frames["lab"]["objects"][name]["before"]
            after = frames["outgoing"]["objects"][name]["after"]
            change = {key: after[key] - before[key] for key in before}
            change["mass"] = lab[name]["mass_change"]
            change["rest_energy"] = change["mass"] * c2
            change["energy"] = change["kinetic_energy"] + change["rest_energy"]
            box_objects[name] = {"before": before, "after": after, "change": change}
        return {
            "inputs": {
                "speed": v,
                "mass": m,
                "mass_ratio": ratio,
                "mouth_mass": mouth_mass,
                "c": c,
            },
            "frames": frames,
            "box_view": {"objects": box_objects, "portals": _portals(box_objects)},
        }


def calculate(speed: float = 8, mass: float = 2, mass_ratio: float = 1000) -> dict:
    """Return the calculated Decimal states converted to floats."""
    return _floats(calculate_decimal(speed, mass, mass_ratio))
