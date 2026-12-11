#!/usr/bin/env python3
"""최종 후보 픽셀 측정 (상호/영문 폭·높이·브랜드 블록 정렬)."""
import json
import os

from playwright.sync_api import sync_playwright

URL = os.environ.get("MEASURE_URL", "http://127.0.0.1:8765/index.html")

CANDS = [
    ("current", 13, -0.018, 7, 0.20, 0.20, 2),
    ("A", 16, -0.02, 4.8, 0.06, 0.18, 2),
    ("B", 16, -0.02, 5.0, 0.04, 0.14, 2),
    ("C", 16.5, -0.02, 5.0, 0.05, 0.16, 2),
    ("D", 17, -0.02, 5.2, 0.04, 0.12, 3),
]

JS = """
(cands) => {
  const b = document.querySelector('.foot-txt b');
  const s = document.querySelector('.foot-txt small');
  const brand = document.querySelector('.foot-brand');
  const mark = document.querySelector('.foot-mark');
  const rangeW = (el) => {
    const r = document.createRange();
    r.selectNodeContents(el);
    return [...r.getClientRects()].reduce((m, x) => Math.max(m, x.width), 0);
  };
  const out = [];
  for (const [label, bs, bls, ss, sls, sws, mt] of cands) {
    b.style.fontSize = bs + 'px';
    b.style.letterSpacing = bls + 'em';
    s.style.fontSize = ss + 'px';
    s.style.letterSpacing = sls + 'em';
    s.style.wordSpacing = sws + 'em';
    s.style.marginTop = mt + 'px';
    const bw = rangeW(b), sw = rangeW(s);
    const txtH = document.querySelector('.foot-txt').getBoundingClientRect();
    const brH = brand.getBoundingClientRect();
    const mkH = mark.getBoundingClientRect();
    out.push({label, nameW: +bw.toFixed(1), engW: +sw.toFixed(1),
              ratio: +(sw / bw).toFixed(3), diff: +(sw - bw).toFixed(1),
              txtH: +txtH.height.toFixed(1), brandH: +brH.height.toFixed(1),
              brandW: +brH.width.toFixed(1), markH: +mkH.height.toFixed(1),
              markTop: +mkH.top.toFixed(1), txtTop: +txtH.top.toFixed(1)});
  }
  return out;
}
"""

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-sandbox", "--disable-gpu"])
    for name, vp in [("desktop", {"width": 1440, "height": 900}),
                     ("mobile", {"width": 390, "height": 844})]:
        ctx = browser.new_context(viewport=vp, device_scale_factor=2)
        page = ctx.new_page()
        page.goto(URL, wait_until="load", timeout=60000)
        page.wait_for_timeout(1200)
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(300)
        print(f"=== {name} ===")
        for r in page.evaluate(JS, CANDS):
            print(json.dumps(r, ensure_ascii=False))
        ctx.close()
    browser.close()
