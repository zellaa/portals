"""Serve the portal laboratory and its Python physics calculations."""

import argparse
import json
import subprocess
import tomllib
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from portals.physics import calculate

PROJECT = Path(
    subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip()
)
STATIC = PROJECT / "src" / "portals" / "static"
MATHEMATICS_SOURCE = PROJECT / "docs" / "mathematics.md"
PANDOC_VERSION = tomllib.loads((PROJECT / "pyproject.toml").read_text())["tool"][
    "portals"
]["pandoc-version"]
ROUTES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/maths.css": ("maths.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/favicon.svg": ("favicon.svg", "image/svg+xml"),
    "/diagrams/setup.svg": ("diagrams/setup.svg", "image/svg+xml"),
    "/diagrams/frames.svg": ("diagrams/frames.svg", "image/svg+xml"),
    "/diagrams/setup.tex": ("diagrams/setup.tex", "text/plain; charset=utf-8"),
    "/diagrams/frames.tex": ("diagrams/frames.tex", "text/plain; charset=utf-8"),
}


def render_mathematics():
    """Render the saved Markdown with the page template."""
    return subprocess.run(
        [
            "pandoc",
            "--from=markdown+tex_math_single_backslash-smart",
            "--to=html5",
            "--mathjax=https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-svg.js",
            f"--template={STATIC / 'mathematics.html'}",
            "--section-divs",
            "--wrap=none",
            str(MATHEMATICS_SOURCE),
        ],
        capture_output=True,
        check=True,
    ).stdout


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        request = urlsplit(self.path)
        if request.path == "/api/physics":
            self.physics(request.query)
            return
        if request.path in ("/mathematics", "/mathematics/"):
            try:
                content = render_mathematics()
            except (OSError, subprocess.CalledProcessError) as error:
                detail = (
                    error.stderr.decode(errors="replace")
                    if isinstance(error, subprocess.CalledProcessError)
                    else str(error)
                )
                self.respond(
                    HTTPStatus.INTERNAL_SERVER_ERROR,
                    f"Unable to render mathematics:\n{detail}".encode(),
                    "text/plain; charset=utf-8",
                )
                return
            self.respond(HTTPStatus.OK, content, "text/html; charset=utf-8")
            return
        route = ROUTES.get(request.path)
        if route is None:
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        filename, content_type = route
        try:
            content = (STATIC / filename).read_bytes()
        except FileNotFoundError:
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        self.respond(HTTPStatus.OK, content, content_type)

    def physics(self, query):
        try:
            parameters = parse_qs(query, keep_blank_values=True, strict_parsing=True)
            allowed = {"speed", "mass", "mass_ratio"}
            if parameters.keys() - allowed:
                raise ValueError("Supported parameters: speed, mass, mass_ratio.")
            if any(len(values) != 1 for values in parameters.values()):
                raise ValueError("Specify each parameter once.")
            arguments = {key: float(values[0]) for key, values in parameters.items()}
            result = calculate(**arguments)
        except (ValueError, OverflowError) as error:
            self.respond_json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
            return
        self.respond_json(HTTPStatus.OK, result)

    def respond_json(self, status, data):
        content = json.dumps(data, allow_nan=False, separators=(",", ":")).encode()
        self.respond(status, content, "application/json; charset=utf-8")

    def respond(self, status, content, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(content)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    arguments = parser.parse_args()
    try:
        version = subprocess.run(
            ["pandoc", "--version"], capture_output=True, text=True, check=True
        ).stdout.splitlines()[0]
    except (OSError, subprocess.CalledProcessError) as error:
        parser.error(f"Pandoc {PANDOC_VERSION} is required: {error}")
    if version != f"pandoc {PANDOC_VERSION}":
        parser.error(f"Pandoc {PANDOC_VERSION} is required; found {version}.")
    with ThreadingHTTPServer((arguments.host, arguments.port), Handler) as server:
        print(
            f"Portal laboratory: http://{arguments.host}:{arguments.port}", flush=True
        )
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
