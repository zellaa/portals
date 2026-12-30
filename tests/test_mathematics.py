"""Static conversion of the article's notation, diagrams, and references."""

import unittest
from html.parser import HTMLParser
from pathlib import Path

from portals.mathematics import (
    render_applet_equations,
    render_article,
    render_markdown,
)

PROJECT = Path(__file__).resolve().parents[1]


class MathDocument(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.identifiers = []
        self.links = []
        self.images = []
        self.annotation = False
        self.visible_text = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if "id" in attributes:
            self.identifiers.append(attributes["id"])
        if tag == "a":
            self.links.append(attributes["href"])
        if tag == "img":
            self.images.append(attributes["src"])
        if tag == "annotation":
            self.annotation = True

    def handle_endtag(self, tag):
        if tag == "annotation":
            self.annotation = False

    def handle_data(self, data):
        if not self.annotation:
            self.visible_text.append(data)


class MathematicsTests(unittest.TestCase):
    def test_complete_article_preserves_notation_references_and_fragments(self):
        source = render_article(PROJECT / "docs" / "mathematics.md")
        document = MathDocument(source)
        for identifier in (
            "setup",
            "model",
            "boosts",
            "ledger",
            "masses",
            "energy",
            "eq:lorentz-boost",
        ):
            self.assertEqual(document.identifiers.count(identifier), 1)
        self.assertEqual(document.links.count("#eq:lorentz-boost"), 2)
        self.assertEqual(
            document.images,
            [
                "/blogs/portals-assets/portal-1.jpg",
                "/blogs/portals-assets/diagrams/setup.svg",
                "/blogs/portals-assets/diagrams/frames.svg",
            ],
        )
        self.assertIn("<mtable", source)
        self.assertIn('class="equation-number">(1)</span>', source)
        self.assertNotIn("\\", "".join(document.visible_text))
        self.assertNotIn("<h1", source)

    def test_unknown_reference_fails_before_publication(self):
        with self.assertRaisesRegex(ValueError, "Unresolved equation reference"):
            render_markdown(r"See $\eqref{missing}$.")

    def test_applet_equations_use_state_balances_across_observer_changes(self):
        equations = render_applet_equations()
        for name, source in equations.items():
            with self.subTest(equation=name):
                document = MathDocument(source)
                visible = "".join(document.visible_text)
                self.assertNotIn("\\", visible)
                if name.startswith("box-"):
                    self.assertNotIn("Δ", visible)
                    self.assertIn("=", visible)
                else:
                    self.assertIn("Δ", visible)

    def test_unsupported_math_fails_instead_of_publishing_tex(self):
        with self.assertRaisesRegex(ValueError, "Mathematics conversion failed"):
            render_markdown(r"$\notaportalcommand{x}$")

    def test_duplicate_equation_anchor_fails(self):
        source = "\n\n".join([r"$$x\tag{1}\label{same}$$"] * 2)
        with self.assertRaisesRegex(ValueError, "Duplicate equation label"):
            render_markdown(source)


if __name__ == "__main__":
    unittest.main()
