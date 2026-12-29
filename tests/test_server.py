"""HTTP boundary checks for the local laboratory."""

import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import urlopen

from portals.server import Handler


class QuietHandler(Handler):
    def log_message(self, *args):
        pass


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def test_physics_response(self):
        with urlopen(
            self.base + "/api/physics?speed=10&mass=3&mass_ratio=1000"
        ) as response:
            self.assertEqual(response.headers.get_content_type(), "application/json")
            state = json.load(response)
        self.assertAlmostEqual(
            state["frames"]["lab"]["objects"]["box"]["after"]["kinetic_energy"], 150
        )
        self.assertEqual(state["inputs"]["mouth_mass"], 3000)

    def test_invalid_query_returns_json_error(self):
        for query in ("speed=nan", "speed=8&speed=9", "unknown=1", "mass=", "speed"):
            with self.subTest(query=query), self.assertRaises(HTTPError) as caught:
                urlopen(self.base + "/api/physics?" + query)
            with caught.exception as response:
                self.assertEqual(response.code, 400)
                self.assertIn("error", json.load(response))

    def test_files_outside_static_routes_are_not_served(self):
        for path in ("/pyproject.toml", "/../pyproject.toml", "/%2e%2e/pyproject.toml"):
            with self.subTest(path=path), self.assertRaises(HTTPError) as caught:
                urlopen(self.base + path)
            with caught.exception as response:
                self.assertEqual(response.code, 404)

    def test_mathematics_uses_saved_markdown_on_each_request(self):
        with tempfile.TemporaryDirectory(prefix="portals-math-") as directory:
            source = Path(directory) / "mathematics.md"
            source.write_text(
                "# Mathematics\n\n## Energy {#energy}\n\nFirst **draft**.\n\n$$\nE=mc^2\n$$\n"
            )
            with patch("portals.server.MATHEMATICS_SOURCE", source):
                with urlopen(self.base + "/mathematics") as response:
                    first = response.read().decode()
                self.assertIn("First <strong>draft</strong>", first)
                self.assertIn('id="energy"', first)
                self.assertIn('class="math display"', first)
                self.assertIn("E=mc^2", first)
                source.write_text(source.read_text().replace("First", "Revised"))
                with urlopen(self.base + "/mathematics/") as response:
                    revised = response.read().decode()
                self.assertIn("Revised <strong>draft</strong>", revised)
                self.assertNotIn("First <strong>draft</strong>", revised)


if __name__ == "__main__":
    unittest.main()
