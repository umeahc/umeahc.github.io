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

    # One clean canvas. Every element is laid on once: nothing is drawn on this
    # layer twice and nothing is erased, so no shape can cut through another.
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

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

    # ── English line: built once on its own scratch layer, then laid on ──
    # The three words are justified across the wordmark's ink width. The
    # scratch is thrown away and rebuilt if the measured ink needs a nudge,
    # so the card canvas itself is only ever touched once per element.
    EN_FILL = (158, 194, 230, 255)
    PAD = 40

    def build_en(gap):
        total = sum(b[2] - b[0] for b in wb) + gap * (len(words) - 1)
        scratch = Image.new("RGBA", (int(total) + PAD * 2 + 40, int(en_h) + PAD * 2), (0, 0, 0, 0))
        sd = ImageDraw.Draw(scratch)
        x = float(PAD)
        for w, b in zip(words, wb):
            draw_ink(sd, x, PAD, w, en, EN_FILL, tracking=TRACK, box=b)
            x += (b[2] - b[0]) + gap
        return scratch

    total_w = sum(b[2] - b[0] for b in wb)
    gap = (name_w - total_w) / (len(words) - 1)
    scratch = build_en(gap)
    l, r = ink_extent(scratch, 0, scratch.height, thresh=60)
    gap += (name_w - (r - l)) / (len(words) - 1)   # one measured correction
    scratch = build_en(gap)
    l, r = ink_extent(scratch, 0, scratch.height, thresh=60)
    layer.alpha_composite(scratch, (int(round(name_left - l)), int(round(en_top - PAD))))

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

    # ── proof: measured ink edges + tile integrity ──────────────────────
    bands = [
        ("tile",  tile_y + 12, tile_y + TILE - 12, 0, 300),
        ("name",  name_top, name_top + name_h, 300, W),
        ("en",    en_top, en_top + en_h, 300, W),
        ("areas", areas_top, areas_top + (ab[3] - ab[1]), 0, W),
        ("sub",   sub_top, sub_top + (sb[3] - sb[1]), 0, W),
        ("foot",  foot_top, foot_top + (fb[3] - fb[1]), 0, W),
    ]
    for label, y0, y1, x0, x1 in bands:
        l2, r2 = ink_extent(layer, y0, y1 + 1, x0=x0, x1=x1)
        print(f"  {label:5s} y {y0:>5.0f}..{y1:>5.0f}  ink x {l2}..{r2}")

    # the tile must be a solid white square: every pixel inside its straight
    # edges has to be opaque white, otherwise something has cut into it
    px = layer.load()
    holes = []
    strips = [
        (LEFT + 44, tile_y + 6, LEFT + TILE - 44, tile_y + 26),          # top
        (LEFT + 44, tile_y + TILE - 26, LEFT + TILE - 44, tile_y + TILE - 6),  # bottom
        (LEFT + 6, tile_y + 44, LEFT + 26, tile_y + TILE - 44),          # left
        (LEFT + TILE - 26, tile_y + 44, LEFT + TILE - 6, tile_y + TILE - 44),  # right
    ]
    for x0, y0, x1, y1 in strips:
        for y in range(int(y0), int(y1)):
            for x in range(int(x0), int(x1)):
                if px[x, y] != (255, 255, 255, 255):
                    holes.append((x, y))
    print(f"  tile white check: {len(holes)} unexpected pixels · "
          f"gaps {gap:.2f}px · tile {tile_y}..{tile_y + TILE} · rule y {rule_y}")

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
