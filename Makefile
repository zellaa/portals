export UV_CACHE_DIR := /tmp/portals-uv-cache
export UV_PYTHON_DOWNLOADS := never

.DEFAULT_GOAL := check
.PHONY: format lint test run check diagrams export import

WEBSITE ?= /Users/sulch/Documents/zellaa.github.io
OUTPUT ?= $(CURDIR)/build/site
WEBSITE_TEMPLATE ?= $(WEBSITE)/scripts/portals-template.html
PORT ?= 8000

format:
	ruff format src tests

lint:
	ruff format --check src tests
	ruff check src tests
	ty check src tests

test:
	PYTHONPATH=src uv run --frozen --offline --no-sync python -m unittest discover -s tests -v

run:
	uv run --frozen --offline --no-sync python -m http.server --bind 127.0.0.1 --directory "$(WEBSITE)" "$(PORT)"

export:
	uv run --frozen --offline --no-sync src/main.py --output-dir "$(OUTPUT)" --website-template "$(WEBSITE_TEMPLATE)"

import:
	uv run --frozen --offline --no-sync src/main.py --output-dir "$(OUTPUT)" --website-template "$(WEBSITE_TEMPLATE)" --import-to "$(WEBSITE)"

check: lint test

diagrams:
	mkdir -p /tmp/portals-tikz-build
	for diagram in setup frames; do \
		latex -no-shell-escape -interaction=nonstopmode -halt-on-error \
			-output-directory=/tmp/portals-tikz-build "src/portals/static/diagrams/$$diagram.tex" || exit; \
		dvisvgm --no-fonts --cache=/tmp/portals-tikz-build \
			"/tmp/portals-tikz-build/$$diagram.dvi" --output="/tmp/portals-tikz-build/$$diagram.svg" || exit; \
		sed '/^<!--.*-->$$/d' "/tmp/portals-tikz-build/$$diagram.svg" > "src/portals/static/diagrams/$$diagram.svg" || exit; \
	done
