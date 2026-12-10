# -*- coding: utf-8 -*-
"""Build every raster asset from the vector symbols in assets/*.svg.

The SVGs come from the Illustrator master (tools/logo_vector.py); rasterising
them with MuPDF keeps the original curves at any size, so nothing here redraws
the mark.

  favicon.png          64px  white plate + colour mark
  apple-touch-icon.png 180px white plate + colour mark
  logo-icon-512.png    512px white plate + colour mark
  og.jpg               1200x630 share card, white mark on deep navy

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


def og_card():
    W, H = 1200, 630
    base = vertical_gradient(W, H, (7, 26, 51), (16, 46, 88)).convert("RGBA")
    d = ImageDraw.Draw(base, "RGBA")
    # faint glow, echoing the hero
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-260, -420, 760, 300), fill=(90, 160, 224, 46))
    gd.ellipse((620, 380, 1500, 1050), fill=(56, 108, 176, 40))
    base.alpha_composite(glow)

    mark = raster("assets/logo-symbol-white.svg", 150)
    base.alpha_composite(mark, (96, (H - mark.height) // 2 - 18))

    d.text((292, 236), "일광경영연구원", font=ImageFont.truetype(KO, 72),
           fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(255, 255, 255, 255))
    d.text((296, 330), "C E R T I F I E D   M A N A G E M E N T   C O N S U L T A N T",
           font=ImageFont.truetype(KO, 21), fill=(150, 186, 222, 255))
    d.line((296, 380, 1104, 380), fill=(255, 255, 255, 46), width=1)
    d.text((296, 406), "기업인증 · 공공조달 · 법무·노무 · 정책자금 · 행정",
           font=ImageFont.truetype(KO, 30), fill=(224, 234, 245, 255))
    d.text((296, 458), "현장 진단부터 인증·조달 서류, 사후관리까지",
           font=ImageFont.truetype(KO, 24), fill=(150, 178, 210, 255))
    d.text((96, H - 64), "ikbiz.co.kr", font=ImageFont.truetype(KO, 22),
           fill=(150, 178, 210, 255))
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
