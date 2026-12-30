"""Each pane uses its own coordinate time, with passage at zero.
The box view changes inertial frame and horizontal origin at passage.
"""

from decimal import Decimal, localcontext

from portals.physics import PRECISION


def endpoint(
    observer: str,
    phase: str,
    body: str,
    time_ns: Decimal | int,
    *,
    state: dict,
) -> tuple[Decimal, Decimal]:
    """Return a position in metres using the already boosted inertial velocity."""
    frame_name = (
        {"before": "lab", "after": "outgoing"}[phase] if observer == "box" else observer
    )
    with localcontext() as context:
        context.prec = PRECISION
        velocity = state["frames"][frame_name]["objects"][body][phase]["velocity"]
        time = Decimal(time_ns) * Decimal("1e-9")
        y = velocity * time
        x = Decimal(
            -1 if body == "orange" or body == "box" and phase == "before" else 1
        )
        if observer == "box":
            x -= Decimal(-1 if phase == "before" else 1)
        return x, y
