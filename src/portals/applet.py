"""Generate the portal laboratory's native controls, measurements, and motion."""

from decimal import Decimal, localcontext
from html import escape

from portals.physics import PRECISION, C
from portals.trajectories import endpoint

BODIES = {
    "box": "Box",
    "orange": "Orange",
    "blue": "Blue",
    "portals": "Both portals",
}
OBSERVERS = {
    "orange": "Orange’s initial rest frame",
    "box": "Box frame",
    "lab": "Lab comparison",
}
STAGES = {
    "initial": "Initial scene",
    "approach": "Play approach",
    "before": "Before passage",
    "after": "Pass through",
    "departure": "Play departure",
    "departed": "After departure",
}


def _control(group: str, value: str, label: str, checked: bool = False) -> str:
    selected = " checked" if checked else ""
    return (
        f'<label><input type="radio" id="{group}-{value}" name="{group}"'
        f' value="{value}"{selected}>{escape(label)}</label>'
    )


def _value(value: Decimal, quantity: str) -> str:
    if quantity == "velocity":
        value /= C
        unit = "c"
    else:
        unit = {"mass": "kg", "momentum": "kg m/s"}.get(quantity, "J")
    number = "0" if value == 0 else format(value, ".4g")
    return f"{number} {unit}"


def _scene() -> str:
    objects = []
    for body in ("box", "orange", "blue"):
        shape = (
            '<rect class="body-shape" x="-9" y="-9" width="18" height="18"/>'
            if body == "box"
            else '<ellipse class="body-shape" rx="28" ry="7"/>'
        )
        label_x, label_y, anchor = {
            "box": (45, 6, "start"),
            "orange": (0, -28, "middle"),
            "blue": (-45, 6, "end"),
        }[body]
        objects.append(
            f'<g class="position {body}">'
            '<ellipse class="selection-halo" rx="39" ry="23"/>'
            f'{shape}<text class="body-label" x="{label_x}" y="{label_y}"'
            f' text-anchor="{anchor}">'
            f"{BODIES[body]}</text></g>"
        )
    return (
        '<svg class="scene" viewBox="0 0 560 300" role="img"'
        ' aria-label="Orange and Blue portal mouths and the box; upward is positive y.">'
        '<path class="scene-grid" d="M20 60H540 M20 105H540 M20 150H540'
        ' M20 195H540 M20 240H540"/>'
        + "".join(objects)
        + '<text class="axis-label" x="16" y="280">↑ +y</text></svg>'
    )


def _measurements(state: dict, observer: str, body: str, equation: str) -> str:
    frame = state["box_view"] if observer == "box" else state["frames"][observer]
    values = frame["portals"] if body == "portals" else frame["objects"][body]
    quantities = {
        "mass": "Sum of rest masses" if body == "portals" else "Rest mass",
        "velocity": "Vertical velocity",
        "kinetic_energy": "Kinetic energy",
        "rest_energy": "Sum of rest energies" if body == "portals" else "Rest energy",
        "energy": "Total energy",
        "momentum": "Vertical momentum",
    }
    if body == "portals":
        del quantities["velocity"]
    summaries = []
    for phase in ("before", "after"):
        items = "".join(
            f"<div><dt>{label}</dt><dd>{_value(values[phase][quantity], quantity)}</dd></div>"
            for quantity, label in quantities.items()
            if quantity in ("mass", "velocity", "kinetic_energy", "energy")
        )
        summaries.append(f'<dl class="measurement-summary phase-{phase}">{items}</dl>')
    rows = []
    for quantity, label in quantities.items():
        cells = "".join(
            f"<td>{_value(values[phase][quantity], quantity)}</td>"
            for phase in ("before", "after", "change")
        )
        rows.append(f'<tr><th scope="row">{label}</th>{cells}</tr>')
    change_label = (
        "Difference across observer change" if observer == "box" else "Change"
    )
    before_label = "Before · Lab" if observer == "box" else "Before"
    after_label = "After · outgoing box rest frame" if observer == "box" else "After"
    note = (
        "The before and after columns use different inertial frames. Their difference "
        "includes the observer change and is not a fixed-frame conservation balance."
        if observer == "box"
        else "Changes compare the incoming and outgoing states in one fixed inertial frame."
    )
    if body == "portals":
        note += " The sum of the mouths’ rest masses is not the pair’s invariant mass."
    fragment = (
        "boosts" if body == "box" else "energy" if body == "portals" else "masses"
    )
    return (
        f'<div class="measurement-panel" data-observer="{observer}" data-body="{body}">'
        f"<h3>{BODIES[body]}</h3>{''.join(summaries)}"
        "<details><summary>Measurements and equation</summary>"
        f'<p>{note}</p><div class="table-scroll" tabindex="0"'
        f' role="region" aria-label="{BODIES[body]} measurements">'
        '<table><thead><tr><th scope="col">Quantity</th>'
        f'<th scope="col">{before_label}</th><th scope="col">{after_label}</th>'
        f'<th scope="col">{change_label}</th></tr></thead>'
        f"<tbody>{''.join(rows)}</tbody></table></div>"
        f'<div class="prepared-equation">{equation}</div>'
        f'<p><a href="/blogs/portals.html#{fragment}">Read the derivation</a></p>'
        "</details></div>"
    )


def render_applet(state: dict, equations: dict[str, str]) -> str:
    """Return the laboratory fragment with embedded, precomputed measurements."""
    with localcontext() as context:
        context.prec = PRECISION
        observers = "".join(
            _control("observer", key, OBSERVERS[key], key == "orange")
            for key in ("orange", "box")
        )
        bodies = "".join(
            _control("body", key, label, key == "box") for key, label in BODIES.items()
        )
        stages = "".join(
            _control("stage", key, label, key == "initial")
            for key, label in STAGES.items()
        )
        panels = {
            observer: "".join(
                _measurements(state, observer, body, equations[f"{observer}-{body}"])
                for body in BODIES
            )
            for observer in OBSERVERS
        }
    clocks = "".join(
        f'<span class="clock clock-{stage}"><span class="motion-clock">{label}</span>'
        f'<span class="still-clock">'
        f"{dict(approach='0⁻', departure='+3 ns').get(stage, label)}</span></span>"
        for stage, label in (
            ("initial", "−3 ns"),
            ("approach", "−3 ns → 0⁻"),
            ("before", "0⁻"),
            ("after", "0⁺"),
            ("departure", "0⁺ → +3 ns"),
            ("departed", "+3 ns"),
        )
    )
    return (
        '<div class="portals-applet">'
        '<p class="initial-data">Orange’s initial Lab speed: 0.6c. Box: 2 kg. '
        "Each mouth initially: 40 kg.</p>"
        f"<fieldset><legend>Observer</legend>{observers}</fieldset>"
        '<p class="observer-note observer-orange">Orange’s initial rest frame stays '
        "inertial after the mouth recoils.</p>"
        '<p class="observer-note observer-box">Box frame follows the incoming box '
        "before passage and the outgoing box afterward. The observer and horizontal "
        "origin change at passage so the box stays in the same screen position.</p>"
        f"<fieldset><legend>Inspect body</legend>{bodies}</fieldset>"
        '<form class="playback-form"><fieldset><legend>Playback</legend>'
        f'{stages}<label><input type="checkbox" id="pause">Pause</label>'
        '<button type="reset">Restart</button></fieldset>'
        '<div class="animation-layout"><section class="observer-pane"'
        ' aria-labelledby="observer-title"><div class="view-heading">'
        '<h2 id="observer-title"><span class="observer-orange">Orange’s initial '
        'rest frame</span><span class="observer-box">Box frame</span></h2>'
        f'<p class="clock-reading">Coordinate time: {clocks}</p></div>{_scene()}'
        f"{panels['orange']}{panels['box']}</section>"
        '<section class="lab-pane" aria-labelledby="lab-title">'
        '<div class="view-heading"><h2 id="lab-title">Lab comparison</h2>'
        f'<p class="clock-reading">Lab time: {clocks}</p></div>{_scene()}'
        f"{panels['lab']}</section></div></form></div>"
    )


def animation_css(state: dict) -> str:
    """Return observer-specific positions from Decimal worldline endpoints."""
    rules = []
    with localcontext() as context:
        context.prec = PRECISION
        for observer in ("orange", "box"):
            for pane in ("observer", "lab"):
                frame = observer if pane == "observer" else "lab"
                for body in ("box", "orange", "blue"):
                    before_x, before_y = endpoint(
                        frame, "before", body, -3, state=state
                    )
                    after_x, after_y = endpoint(frame, "after", body, 3, state=state)
                    properties = {
                        "before-x": Decimal(280) + before_x * 120,
                        "after-x": Decimal(280) + after_x * 120,
                        "start-y": Decimal(150) - before_y * 90,
                        "end-y": Decimal(150) - after_y * 90,
                    }
                    declarations = " ".join(
                        f"--{key}: {value:.12f}px;" for key, value in properties.items()
                    )
                    rules.append(
                        f".portals-applet:has(#observer-{observer}:checked) "
                        f".{pane}-pane .{body} {{ {declarations} }}"
                    )
    return "\n".join(rules) + "\n"
