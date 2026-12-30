"""Export the portal article and laboratory as a static website fragment."""

import argparse
import shutil
import subprocess
import tomllib
from datetime import date
from html import escape
from pathlib import Path
from string import Template

from portals.applet import animation_css, render_applet
from portals.mathematics import (
    check_pandoc,
    render_applet_equations,
    render_article,
)
from portals.physics import FIXED_EXAMPLE, calculate_decimal


def project_root() -> Path:
    """Resolve inputs from this checkout, independently of the caller's directory."""
    return Path(
        subprocess.check_output(
            [
                "git",
                "-C",
                str(Path(__file__).resolve().parent),
                "rev-parse",
                "--show-toplevel",
            ],
            text=True,
        ).strip()
    )


def page(
    template: Template,
    *,
    title: str,
    kind: str,
    content: str,
    summary: str = "",
    published: date | None = None,
) -> str:
    """Apply the website-owned page shell to generated content."""
    article = kind == "article"
    return template.substitute(
        title=escape(title),
        description=escape(
            summary
            or "A moving-portal experiment and its relativistic energy and momentum accounting."
        ),
        summary=f'<p class="article-summary">{escape(summary)}</p>' if summary else "",
        publication_date=(
            f'<p class="eyebrow"><time datetime="{published.isoformat()}">'
            f"{published.day} {published:%B %Y}</time></p>"
            if published
            else ""
        ),
        page_class="portals-article" if article else "portals-applet-page",
        stylesheet="/blogs/portals-assets/mathematics.css"
        if article
        else "/applets/portals/applet.css",
        heading=escape(title),
        counterpart="/applets/portals/" if article else "/blogs/portals.html",
        counterpart_label="Open the laboratory" if article else "Read the mathematics",
        content_class="blog-post portals-mathematics"
        if article
        else "portals-experiment",
        content_id="mathematics" if article else "laboratory",
        content=content,
    )


def export(output: Path, website_template: Path) -> tuple[Path, ...]:
    """Generate only the files owned by this publication, returning relative paths."""
    project = project_root()
    configuration = tomllib.loads((project / "pyproject.toml").read_text())["tool"][
        "portals"
    ]
    check_pandoc(configuration["pandoc-version"])
    template = Template(website_template.read_text())
    publication = configuration["publication"]
    state = calculate_decimal(**FIXED_EXAMPLE)
    static = project / "src" / "portals" / "static"
    files = {
        Path("blogs/portals.html"): page(
            template,
            title=publication["title"],
            summary=publication["summary"],
            published=publication["date"],
            kind="article",
            content=render_article(project / "docs" / "mathematics.md"),
        ).encode(),
        Path("applets/portals/index.html"): page(
            template,
            title="Portal laboratory",
            kind="applet",
            content=render_applet(state, render_applet_equations()),
        ).encode(),
        Path("blogs/portals-assets/mathematics.css"): (
            static / "mathematics.css"
        ).read_bytes(),
        Path("blogs/portals-assets/portal-1.jpg"): (
            project / "pics" / "portal-1.jpg"
        ).read_bytes(),
        Path("applets/portals/applet.css"): (
            (static / "applet.css").read_text() + "\n" + animation_css(state)
        ).encode(),
    }
    for name in ("setup", "frames"):
        for suffix in ("svg", "tex"):
            relative = Path(f"blogs/portals-assets/diagrams/{name}.{suffix}")
            files[relative] = (static / "diagrams" / f"{name}.{suffix}").read_bytes()
    for relative, content in files.items():
        target = output / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    return tuple(files)


def import_files(output: Path, destination: Path, files: tuple[Path, ...]) -> None:
    """Copy an explicit generated file list without replacing other website files."""
    for relative in files:
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(output / relative, target)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--website-template", required=True, type=Path)
    parser.add_argument("--import-to", type=Path)
    arguments = parser.parse_args()
    try:
        output = arguments.output_dir.resolve()
        files = export(output, arguments.website_template.resolve())
        if arguments.import_to:
            import_files(output, arguments.import_to.resolve(), files)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Export failed: {error}\n")
    print(f"Exported {len(files)} files to {output}.")
    if arguments.import_to:
        print(f"Copied generated files to {arguments.import_to.resolve()}.")


if __name__ == "__main__":
    main()
