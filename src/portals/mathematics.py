"""Render static mathematics and equation references through Pandoc's AST."""

import json
import re
import subprocess
from pathlib import Path

_LABEL = re.compile(r"\\label\{([^{}]+)\}")
_TAG = re.compile(r"\\tag\{([^{}]+)\}")
_REFERENCE = re.compile(r"\\eqref\{([^{}]+)\}")


def _pandoc(arguments: list[str], source: str) -> str:
    """Run Pandoc and treat conversion warnings as export failures."""
    try:
        return subprocess.run(
            ["pandoc", "--fail-if-warnings", *arguments],
            input=source,
            text=True,
            capture_output=True,
            check=True,
        ).stdout
    except subprocess.CalledProcessError as error:
        raise ValueError(
            f"Mathematics conversion failed: {error.stderr.strip()}"
        ) from error


def check_pandoc(expected: str) -> None:
    """Require the Pandoc version recorded in the project configuration."""
    try:
        found = subprocess.run(
            ["pandoc", "--version"], capture_output=True, text=True, check=True
        ).stdout.splitlines()[0]
    except (OSError, subprocess.CalledProcessError) as error:
        raise ValueError(f"Pandoc {expected} is required: {error}") from error
    if found != f"pandoc {expected}":
        raise ValueError(f"Pandoc {expected} is required; found {found}.")


def _nodes(value):
    if isinstance(value, dict):
        yield value
        for item in value.values():
            yield from _nodes(item)
    elif isinstance(value, list):
        for item in value:
            yield from _nodes(item)


def _filter(document: dict) -> dict:
    labels = {}
    for node in _nodes(document):
        if node.get("t") != "Math":
            continue
        kind, text = node["c"]
        names, tags = _LABEL.findall(text), _TAG.findall(text)
        if names or tags:
            if kind["t"] != "DisplayMath" or len(names) != 1 or len(tags) != 1:
                raise ValueError("Numbered equations require one label and one tag.")
            if names[0] in labels:
                raise ValueError(f"Duplicate equation label: {names[0]}")
            labels[names[0]] = tags[0]

    def transform(value):
        if isinstance(value, list):
            return [transform(item) for item in value]
        if not isinstance(value, dict):
            return value
        if value.get("t") == "Math":
            kind, text = value["c"]
            reference = _REFERENCE.fullmatch(text.strip())
            if reference:
                name = reference[1]
                if name not in labels:
                    raise ValueError(f"Unresolved equation reference: {name}")
                return {
                    "t": "Link",
                    "c": [
                        ["", [], []],
                        [{"t": "Str", "c": f"({labels[name]})"}],
                        [f"#{name}", ""],
                    ],
                }
            if _REFERENCE.search(text):
                raise ValueError(
                    "Equation references must be separate math expressions."
                )
            if kind["t"] == "DisplayMath":
                names = _LABEL.findall(text)
                name = names[0] if names else ""
                equation = {
                    "t": "Math",
                    "c": [kind, _TAG.sub("", _LABEL.sub("", text)).strip()],
                }
                content = [equation]
                if name:
                    content.append(
                        {
                            "t": "Span",
                            "c": [
                                ["", ["equation-number"], []],
                                [{"t": "Str", "c": f"({labels[name]})"}],
                            ],
                        }
                    )
                return {"t": "Span", "c": [[name, ["equation"], []], content]}
            return {"t": "Span", "c": [["", ["inline-equation"], []], [value]]}
        if value.get("t") == "Image":
            target = value["c"][2]
            if target[0].startswith("/diagrams/"):
                target[0] = "/blogs/portals-assets" + target[0]
            elif target[0] == "../pics/portal-1.jpg":
                target[0] = "/blogs/portals-assets/portal-1.jpg"
        if value.get("t") in ("RawInline", "RawBlock"):
            format_name, text = value["c"]
            if format_name in ("tex", "latex"):
                raise ValueError(f"Unconverted TeX: {text}")
        return {key: transform(item) for key, item in value.items()}

    return transform(document)


def _read_markdown(source: str) -> dict:
    return json.loads(
        _pandoc(
            ["--from=markdown+tex_math_single_backslash-smart", "--to=json"], source
        )
    )


def _render_document(document: dict) -> str:
    document = _filter(document)
    return _pandoc(
        [
            "--from=json",
            "--to=html5",
            "--math-method=mathml",
            "--section-divs",
            "--wrap=none",
        ],
        json.dumps(document),
    )


def render_markdown(source: str) -> str:
    """Render Markdown with static MathML, numbered equations, and local diagrams."""
    return _render_document(_read_markdown(source))


def render_article(source: Path) -> str:
    """Render the article body with its title supplied by the website template."""
    document = _read_markdown(source.read_text())
    blocks = document["blocks"]
    if blocks and blocks[0]["t"] == "Header" and blocks[0]["c"][0] == 1:
        blocks.pop(0)
    return _render_document(document)


def render_applet_equations() -> dict[str, str]:
    """Prepare energy equations for fixed-frame changes and Box-frame states."""
    equations = {}
    for observer in ("orange", "box", "lab"):
        frame = rf"^{{[\mathrm{{{observer.title()}}}]}}"
        for body in ("box", "orange", "blue"):
            subscript = rf"_{{\mathrm{{{body.title()}}}}}"
            energy = rf"E{subscript}{frame}"
            kinetic = rf"K{subscript}{frame}"
            mass = ("m" if body == "box" else "M") + subscript
            delta = "" if observer == "box" else r"\Delta "
            equations[f"{observer}-{body}"] = (
                rf"{delta}{energy}={delta}{kinetic}+c^2{delta}{mass}."
            )
        orange = r"_{\mathrm{Orange}}"
        blue = r"_{\mathrm{Blue}}"
        box = r"_{\mathrm{Box}}"
        if observer != "box":
            equations[f"{observer}-portals"] = (
                rf"\Delta E{orange}{frame}+\Delta E{blue}{frame}"
                rf"=-\Delta E{box}{frame}."
            )
        else:
            equations["box-portals"] = (
                rf"E{orange}{frame}+E{blue}{frame}"
                rf"=K{orange}{frame}+K{blue}{frame}"
                rf"+(M{orange}+M{blue})c^2."
            )
    return {
        name: render_markdown(f"$$\n{equation}\n$$")
        for name, equation in equations.items()
    }
