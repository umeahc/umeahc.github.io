#!/usr/bin/env python3
"""푸터 브랜드 블록 시각 비교용 크롭(3배 확대) 생성."""
import os

from playwright.sync_api import sync_playwright

URL = os.environ.get("MEASURE_URL", "http://127.0.0.1:8765/index.html")
OUT = "/workspace/downloads"

CANDS = [
    ("current", 13, -0.018, 7, 0.20, 0.20, 2),
    ("A", 16, -0.02, 4.8, 0.06, 0.18, 2),
    ("B", 16, -0.02, 5.0, 0.03, 0.14, 2),
    ("C", 16.5, -0.02, 5.0, 0.05, 0.16, 2),
    ("E", 16, -0.02, 5.4, 0.0, 0.1, 2),
]

JS = """
(v) => {
  const b = document.querySelector('.foot-txt b');
  const s = document.querySelector('.foot-txt small');
  b.style.fontSize = v[0] + 'px';
  b.style.letterSpacing = v[1] + 'em';
  s.style.fontSize = v[2] + 'px';
  s.style.letterSpacing = v[3] + 'em';
  s.style.wordSpacing = v[4] + 'em';
  s.style.marginTop = v[5] + 'px';
}
"""

os.makedirs(OUT, exist_ok=True)
with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-sandbox", "--disable-gpu"])
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=3)
    page = ctx.new_page()
    page.goto(URL, wait_until="load", timeout=60000)
    page.wait_for_timeout(1200)
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(300)
    for label, *vals in CANDS:
        page.evaluate(JS, vals)
        page.wait_for_timeout(150)
        page.locator("footer.site-foot .foot-brand").screenshot(
            path=os.path.join(OUT, f"foot-compare-{label}.png"))
        print(os.path.join(OUT, f"foot-compare-{label}.png"))
    ctx.close()
    browser.close()
