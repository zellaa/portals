# Portal laboratory

A moving-portal experiment viewed from Orange’s initial rest frame or from the box, with a Lab comparison. The [mathematics page](docs/mathematics.md) is the article’s prose source. Python generates static HTML, CSS, SVG, and MathML; visitors need no JavaScript or server calculations.

![Original portal thought experiment, showing two possible outcomes.](pics/portal-1.jpg)

```
make check
make export
make import
make run
```

Export requires Python 3.14.4, the locked development tools, and Pandoc 3.15. Rebuilding the diagrams also requires LaTeX and dvisvgm.

I made this to export to use in my personal website, https://sulch.dev/. `make export` writes `build/site`. `make import` exports and copies only the generated publication files into the website checkout. Set `WEBSITE`, `WEBSITE_TEMPLATE`, or `OUTPUT` to use other explicit paths.

`make run` serves that website checkout with Python’s static HTTP server.
