# -*- coding: utf-8 -*-
"""Extract the original Ilkwang sun symbol from the Illustrator master.

Source: downloads/IG_logo_out.ai (Adobe Illustrator CC 23, PDF-compatible).
The file holds the official logo sheet: colour version on white, white version
on the deep navy band, a small colour thumbnail and a grey version.

Nothing is redrawn or traced. The exact bezier paths are read out of the PDF
content stream with PyMuPDF and written back as SVG:

  * colour symbol  -> assets/logo-symbol-color.svg   (four original blues)
  * white symbol   -> assets/logo-symbol-white.svg   (single colour, #fff)
  * header inline  -> assets/logo-inline.html        (fill=currentColor)

Run from the repository root:  python3 tools/logo_vector.py
"""
import os
import pymupdf

# the Illustrator master lives in the user's workflow downloads folder
SRC = os.environ.get("IG_AI", "../../downloads/IG_logo_out.ai")
OUT = "assets"

# shape indices in page.get_drawings() that make up each symbol
WHITE = range(311, 321)          # 10 blades drawn white on the navy band
COLOUR = range(140, 150)         # 10 blades in four blues on the white sheet


def fmt(v):
    s = ("%.3f" % v).rstrip("0").rstrip(".")
    return s if s not in ("-0", "") else "0"


def path_of(drawings):
    """Turn PyMuPDF drawing items into one SVG path string + a bounding box."""
    out = []
    xs, ys = [], []
    start = None
    for g in drawings:
        for it in g["items"]:
            op = it[0]
            if op == "l":
                pts = [it[1], it[2]]
            elif op == "c":
                pts = list(it[1:])
            elif op == "re":
                pts = []
            elif op == "qu":
                pts = []
            else:                                   # pragma: no cover
                raise ValueError("unsupported item %r" % (op,))

            first = pts[0] if pts else None
            if op in ("l", "c"):
                # MuPDF items carry no explicit moveto: start a subpath when
                # this item does not continue from the previous end point.
                if start is None or abs(first.x - start[0]) > 1e-3 or abs(first.y - start[1]) > 1e-3:
                    out.append("M%s %s" % (fmt(first.x), fmt(first.y)))

            if op == "l":
                out.append("L%s %s" % (fmt(it[2].x), fmt(it[2].y)))
                start = (it[2].x, it[2].y)
            elif op == "c":
                out.append("C%s %s %s %s %s %s" % (
                    fmt(it[2].x), fmt(it[2].y), fmt(it[3].x), fmt(it[3].y),
                    fmt(it[4].x), fmt(it[4].y)))
                start = (it[4].x, it[4].y)
            elif op == "re":
                r = it[1]
                x, y, w, h = r.x0, r.y0, r.width, r.height
                out.append("M%s %sL%s %sL%s %sL%s %sZ" % (
                    fmt(x), fmt(y), fmt(x + w), fmt(y), fmt(x + w), fmt(y + h),
                    fmt(x), fmt(y + h)))
                start = (x, y)
            elif op == "qu":
                q = it[1]
                out.append("M%s %sL%s %sL%s %sL%s %sZ" % tuple(
                    [fmt(v) for p in (q.ul, q.ur, q.lr, q.ll) for v in (p.x, p.y)]))
                start = (q.ll.x, q.ll.y)

            for p in pts:
                xs.append(p.x)
                ys.append(p.y)
        out.append("Z")
    return "".join(out), (min(xs), min(ys), max(xs), max(ys))


def blade_paths(drawings):
    """One path element per blade, keeping each blade's own fill colour."""
    parts = []
    for g in drawings:
        d, _ = path_of([g])
        c = g["fill"]
        hexc = "#%02X%02X%02X" % tuple(round(v * 255) for v in c)
        parts.append((d, hexc))
    return parts


def write_svg(name, draws, mono=None):
    segs = blade_paths(draws)
    _, bbox = path_of(draws)
    x0, y0, x1, y1 = bbox
    w, h = x1 - x0, y1 - y0
    body = []
    for d, c in segs:
        fill = mono or c
        body.append('  <path fill="%s" fill-rule="nonzero" d="%s"/>' % (fill, d))
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="%s %s %s %s" '
        'role="img" aria-label="일광경영연구원">\n%s\n</svg>\n'
        % (fmt(x0), fmt(y0), fmt(w), fmt(h), "\n".join(body))
    )
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print(name, "%.2f x %.2f" % (w, h), len(svg), "bytes")
    return bbox


def main():
    doc = pymupdf.open(SRC)
    print("source", SRC)
    page = doc[0]
    drs = page.get_drawings()

    colour = [drs[i] for i in COLOUR]
    white = [drs[i] for i in WHITE]

    # geometry check: both symbols must be the same artwork, scaled
    cb = path_of(colour)[1]
    wb = path_of(white)[1]
    cw = cb[2] - cb[0]
    ww = wb[2] - wb[0]
    print("colour symbol %.3f x %.3f   white symbol %.3f x %.3f   ratio %.4f"
          % (cw, cb[3] - cb[1], ww, wb[3] - wb[1], ww / cw))

    write_svg("logo-symbol-color.svg", colour)
    write_svg("logo-symbol-white.svg", white, mono="#FFFFFF")

    # inline copy for the header: inherit the text colour (currentColor)
    segs = blade_paths(white)
    x0, y0, x1, y1 = wb
    inner = "".join('<path d="%s"/>' % d for d, _ in segs)
    snippet = ('<svg class="brand-sun" viewBox="%s %s %s %s" fill="currentColor" '
               'aria-hidden="true" focusable="false">%s</svg>'
               % (fmt(x0), fmt(y0), fmt(x1 - x0), fmt(y1 - y0), inner))
    with open(os.path.join(OUT, "logo-inline.html"), "w", encoding="utf-8") as f:
        f.write(snippet)
    print("logo-inline.html", len(snippet), "bytes")


if __name__ == "__main__":
    main()
