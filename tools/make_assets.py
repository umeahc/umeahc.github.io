# -*- coding: utf-8 -*-
"""Build every raster asset from the vector symbols in assets/*.svg.

The SVGs come from the Illustrator master (tools/logo_vector.py); rasterising
them with MuPDF keeps the original curves at any size, so nothing here redraws
the mark.

  favicon.png          64px  white plate + colour mark
  apple-touch-icon.png 180px white plate + colour mark
  logo-icon-512.png    512px white plate + colour mark
  og.jpg               1200x630 share card, header lockup on deep navy

Run from the repository root:  python3 tools/make_assets.py
"""
import io
import pymupdf
from PIL import Image, ImageDraw, ImageFont

OUT = "assets"
NAVY = (7, 26, 51)
NAVY2 = (13, 42, 80)
KO = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"


def raster(svg, px):
    """Rasterise an SVG to an RGBA image `px` pixels wide."""
    doc = pymupdf.open(svg)
    page = doc[0]
    zoom = px / page.rect.width
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=True)
    return Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGBA")


def plate(w, mark_px, radius_ratio=0.22, bg=(255, 255, 255)):
    """White rounded square with the colour mark centred."""
    img = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w - 1, w - 1), radius=round(w * radius_ratio), fill=bg + (255,))
    m = raster("assets/logo-symbol-color.svg", mark_px)
    img.alpha_composite(m, ((w - m.width) // 2, (w - m.height) // 2))
    return img


def vertical_gradient(w, h, top, bottom):
    img = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        img.putpixel((0, y), tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return img.resize((w, h))


_PROBE = Image.new("RGBA", (2400, 500), (0, 0, 0, 0))


def text_ink(text, font, tracking=0.0, stroke=0):
    """Exact ink box of `text` as drawn: (x0, y0, x1, y1) from a probe layer."""
    probe = Image.new("RGBA", (2400, 500), (0, 0, 0, 0))
    pd = ImageDraw.Draw(probe)
    if tracking:
        draw_tracked(pd, 20, 20, text, font, (255, 255, 255, 255), tracking)
    else:
        pd.text((20, 20), text, font=font, fill=(255, 255, 255, 255),
                stroke_width=stroke, stroke_fill=(255, 255, 255, 255))
    box = probe.getbbox()
    if box is None:
        return (0, 0, 0, 0)
    return (box[0] - 20, box[1] - 20, box[2] - 20, box[3] - 20)


def draw_tracked(d, x, y, text, font, fill, tracking=0.0):
    """Draw `text` letter by letter with extra `tracking` px between letters."""
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill)
        x += font.getlength(ch) + tracking
    return x


def draw_ink(d, ink_left, ink_top, text, font, fill, tracking=0.0, stroke=0, box=None):
    """Draw `text` so its ink starts exactly at (ink_left, ink_top)."""
    box = box or text_ink(text, font, tracking, stroke)
    x = ink_left - box[0]
    y = ink_top - box[1]
    if tracking:
        draw_tracked(d, x, y, text, font, fill, tracking)
    else:
        d.text((x, y), text, font=font, fill=fill, stroke_width=stroke, stroke_fill=fill)
    return (ink_left, ink_top, ink_left + (box[2] - box[0]), ink_top + (box[3] - box[1]))


def ink_extent(layer, y0, y1, x0=0, x1=None, thresh=80):
    """Left/right pixel of drawn ink inside a row band (alpha of the layer)."""
    p = layer.load()
    x1 = layer.width if x1 is None else x1
    left = right = None
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            if p[x, y][3] > thresh:
                if left is None or x < left:
                    left = x
                if right is None or x > right:
                    right = x
    return left, right


def og_card():
    W, H = 1200, 630
    base = vertical_gradient(W, H, (7, 26, 51), (16, 46, 88)).convert("RGBA")
    # faint glow, echoing the hero
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-260, -420, 760, 300), fill=(90, 160, 224, 46))
    gd.ellipse((620, 380, 1500, 1050), fill=(56, 108, 176, 40))
    base.alpha_composite(glow)

    # text and tile go on their own layer: the ink is measured before it is
    # laid on the gradient, so every edge below is a measured value
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, "RGBA")

    LEFT, RIGHT = 96, W - 96
    TILE, GAP, STROKE = 184, 56, 2

    title = ImageFont.truetype(KO, 92)
    en = ImageFont.truetype(KO, 25)
    areas = ImageFont.truetype(KO, 36)
    sub = ImageFont.truetype(KO, 26)
    foot = ImageFont.truetype(KO, 24)

    # ── header lockup: white tile + wordmark, centred on each other ──────
    name = "일광경영연구원"
    nb = text_ink(name, title, 0, STROKE)
    name_w, name_h = nb[2] - nb[0], nb[3] - nb[1]

    words = ["CERTIFIED", "MANAGEMENT", "CONSULTANT"]
    TRACK = 3.0
    wb = [text_ink(w, en, TRACK) for w in words]
    en_h = max(b[3] for b in wb) - min(b[1] for b in wb)

    name_left = LEFT + TILE + GAP
    name_top = 104
    en_top = name_top + name_h + 30
    block_top, block_bottom = name_top, en_top + en_h
    tile_y = round((block_top + block_bottom) / 2 - TILE / 2)

    layer.alpha_composite(plate(TILE, 132, 0.22), (LEFT, tile_y))
    draw_ink(d, name_left, name_top, name, title, (255, 255, 255, 255), stroke=STROKE, box=nb)

    # English words justified across the wordmark's ink width (equal gaps).
    # The gaps are corrected once against the measured ink, so the last word
    # ends exactly on the wordmark's right edge however the hinting falls.
    en_ink_top = en_top - min(b[1] for b in wb)

    def draw_en(gap):
        d.rectangle((LEFT, en_top - 6, RIGHT, en_top + en_h + 6), fill=(0, 0, 0, 0))
        x = name_left
        for w, b in zip(words, wb):
            draw_ink(d, x, en_ink_top, w, en, (158, 194, 230, 255), tracking=TRACK, box=b)
            x += (b[2] - b[0]) + gap

    total_w = sum(b[2] - b[0] for b in wb)
    gap = (name_w - total_w) / (len(words) - 1)
    draw_en(gap)
    _, en_right = ink_extent(layer, en_top, en_top + en_h + 1, x0=300, x1=W)
    name_right = ink_extent(layer, name_top, name_top + name_h + 1, x0=300, x1=W)[1]
    gap += (name_right - en_right) / (len(words) - 1)
    draw_en(gap)

    # ── every line below sits on the same left grid ─────────────────────
    rule_y = block_bottom + 68
    d.line((LEFT, rule_y, RIGHT, rule_y), fill=(255, 255, 255, 60), width=1)

    areas_text = "기업인증 · 공공조달 · 법무·노무 · 정책자금 · 행정"
    ab = text_ink(areas_text, areas)
    areas_top = rule_y + 44
    draw_ink(d, LEFT, areas_top, areas_text, areas, (232, 240, 250, 255), box=ab)

    sub_text = "현황 진단부터 실행·사후관리까지 · 경영지도사 제2017-077호"
    sb = text_ink(sub_text, sub)
    sub_top = areas_top + (ab[3] - ab[1]) + 34
    draw_ink(d, LEFT, sub_top, sub_text, sub, (158, 186, 216, 255), box=sb)

    foot_text = "ikbiz.co.kr"
    fb = text_ink(foot_text, foot)
    foot_top = H - 70 - (fb[3] - fb[1])
    draw_ink(d, LEFT, foot_top, foot_text, foot, (150, 178, 210, 255), box=fb)

    # ── proof: measured ink edges ───────────────────────────────────────
    bands = [
        ("tile",  tile_y + 12, tile_y + TILE - 12, 0, 300),
        ("name",  name_top, name_top + name_h, 300, W),
        ("en",    en_top, en_top + en_h, 300, W),
        ("areas", areas_top, areas_top + (ab[3] - ab[1]), 0, W),
        ("sub",   sub_top, sub_top + (sb[3] - sb[1]), 0, W),
        ("foot",  foot_top, foot_top + (fb[3] - fb[1]), 0, W),
    ]
    for label, y0, y1, x0, x1 in bands:
        l, r = ink_extent(layer, y0, y1 + 1, x0=x0, x1=x1)
        print(f"  {label:5s} y {y0:>5.0f}..{y1:>5.0f}  ink x {l}..{r}")
    print(f"  gaps {gap:.2f}px · tile {tile_y}..{tile_y + TILE} · rule y {rule_y}")

    base.alpha_composite(layer)
    return base.convert("RGB")


def main():
    plate(64, 44, 0.24).save(OUT + "/favicon.png", optimize=True)
    plate(180, 128, 0.22).save(OUT + "/apple-touch-icon.png", optimize=True)
    plate(512, 366, 0.22).save(OUT + "/logo-icon-512.png", optimize=True)
    print("favicon / apple-touch / 512 written")

    og_card().save(OUT + "/og.jpg", quality=88, optimize=True, progressive=True)
    print("og.jpg 1200x630")


if __name__ == "__main__":
    main()
