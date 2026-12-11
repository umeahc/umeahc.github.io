#!/usr/bin/env python3
"""푸터 상호/영문 밸런스 검증 — 데스크톱 1440 / 모바일 390에서 폭 비율·가로 넘침·콘솔 에러를 확인하고 스크린샷을 남긴다.

실행: LD_LIBRARY_PATH=/workspace/.cache/browserlibs/sysroot/usr/lib/x86_64-linux-gnu \
      VERIFY_URL=http://127.0.0.1:8765/index.html TAG=local python3 tools/verify_foot_balance.py
"""
import json
import os

from playwright.sync_api import sync_playwright

URL = os.environ.get("VERIFY_URL", "https://ikbiz.co.kr/?no_track=1")
TAG = os.environ.get("TAG", "live")
OUT = "/workspace/downloads"

VIEWS = [
    ("desktop", {"width": 1440, "height": 900}, {}),
    ("mobile", {"width": 390, "height": 844},
     {"has_touch": True, "is_mobile": True,
      "user_agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1"}),
]

JS = """
() => {
  const f = document.querySelector('footer.site-foot');
  const b = document.querySelector('.foot-txt b');
  const s = document.querySelector('.foot-txt small');
  const brand = document.querySelector('.foot-brand');
  const mark = document.querySelector('.foot-mark');
  const csb = getComputedStyle(b), css = getComputedStyle(s);
  const rangeW = (el) => {
    const r = document.createRange();
    r.selectNodeContents(el);
    const rects = [...r.getClientRects()];
    return {w: +rects.reduce((m, x) => Math.max(m, x.width), 0).toFixed(1), lines: rects.length};
  };
  const rn = rangeW(b), re = rangeW(s);
  const nameW = rn.w, engW = re.w;
  const bb = b.getBoundingClientRect(), sb = s.getBoundingClientRect();
  return {
    nameText: b.textContent.trim(),
    engText: s.textContent.trim(),
    nameFont: csb.fontFamily.split(',')[0].replace(/"/g, ''),
    nameSize: csb.fontSize, nameColor: csb.color, nameLs: csb.letterSpacing,
    engFont: css.fontFamily.split(',')[0].replace(/"/g, ''),
    engSize: css.fontSize, engColor: css.color,
    engLs: css.letterSpacing, engWs: css.wordSpacing,
    nameW, engW, ratio: +(engW / nameW).toFixed(3), diff: +(engW - nameW).toFixed(1),
    nameLines: rn.lines,
    engLines: re.lines,
    brandW: +brand.getBoundingClientRect().width.toFixed(1),
    txtLeftInBrand: +(b.getBoundingClientRect().left - brand.getBoundingClientRect().left).toFixed(1),
    markH: +mark.getBoundingClientRect().height.toFixed(1),
    txtH: +document.querySelector('.foot-txt').getBoundingClientRect().height.toFixed(1),
    footH: +f.getBoundingClientRect().height.toFixed(1),
    overflowX: document.documentElement.scrollWidth - innerWidth,
    alignV: +(document.querySelector('.foot-txt').getBoundingClientRect().top - mark.getBoundingClientRect().top).toFixed(1),
  };
}
"""

report = {}
os.makedirs(OUT, exist_ok=True)


def ink_extents(path, x0_css, scale=2, thresh=60):
    """스크린쇼에서 글자 잉크의 좌우 끝을 CSS px로 잰다. 줄(行)별로 나눠 상호와 영문 폭을 비교한다."""
    from PIL import Image
    import numpy as np

    im = np.array(Image.open(path).convert("L")).astype(int)
    mask = im[:, int(round(x0_css * scale)):] > thresh
    bands, cur = [], None
    rows = mask.any(axis=1)
    for y in range(im.shape[0]):
        if rows[y] and cur is None:
            cur = y
        elif not rows[y] and cur is not None:
            bands.append((cur, y - 1))
            cur = None
    if cur is not None:
        bands.append((cur, im.shape[0] - 1))
    out = []
    for y0, y1 in bands:
        cols = np.where(mask[y0:y1 + 1].any(axis=0))[0]
        left = (cols[0] + int(round(x0_css * scale))) / scale
        right = (cols[-1] + int(round(x0_css * scale))) / scale
        out.append({"left": round(left, 2), "right": round(right, 2), "w": round(right - left, 2)})
    if len(out) >= 2:
        return {"name": out[0], "eng": out[1],
                "engMinusNameW": round(out[1]["w"] - out[0]["w"], 2),
                "engRightOverhang": round(out[1]["right"] - out[0]["right"], 2)}
    return {"bands": out}

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-sandbox", "--disable-gpu", "--force-color-profile=srgb"])
    for name, vp, extra in VIEWS:
        ctx = browser.new_context(viewport=vp, device_scale_factor=2, **extra)
        page = ctx.new_page()
        errors, bad = [], []
        page.on("console", lambda m: errors.append("console: " + m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
        page.on("response", lambda r: bad.append(f"{r.status} {r.url}") if r.status >= 400 else None)
        page.goto(URL, wait_until="load", timeout=60000)
        page.wait_for_timeout(1800)
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(500)
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(1200)
        info = page.evaluate(JS)
        info["consoleErrors"] = errors
        info["badResponses"] = bad
        shot = os.path.join(OUT, f"ikbiz-footer-{TAG}-{name}.png")
        crop = os.path.join(OUT, f"ikbiz-footer-{TAG}-{name}-crop.png")
        page.screenshot(path=shot)
        page.locator("footer.site-foot").screenshot(path=crop)
        brandshot = os.path.join(OUT, f"ikbiz-footer-{TAG}-{name}-brand.png")
        page.locator("footer.site-foot .foot-brand").screenshot(path=brandshot)
        # 잉크(실제 글자 픽셀) 폭 — 로고 타일 폭에 가려지지 않게 좌우로 여유를 둔 캡쳐로 잰다
        padshot = os.path.join(OUT, f"ikbiz-footer-{TAG}-{name}-brandpad.png")
        box = page.locator("footer.site-foot .foot-brand").bounding_box()
        PAD = 8
        page.screenshot(path=padshot, clip={"x": max(0, box["x"] - PAD), "y": max(0, box["y"] - PAD),
                                            "width": box["width"] + PAD * 2, "height": box["height"] + PAD * 2})
        info["ink"] = ink_extents(padshot, PAD + info["txtLeftInBrand"])
        info["shots"] = [shot, crop, brandshot, padshot]
        report[name] = info
        ctx.close()
    browser.close()

print(json.dumps(report, ensure_ascii=False, indent=1))
