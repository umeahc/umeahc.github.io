#!/usr/bin/env python3
"""문의 섹션 검증 — 데스크톱 1440px / 모바일 390px에서 #contact 제목 줄바꿈·가로 넘침·콘솔 에러를 확인하고 스크린샷을 남긴다.

실행: LD_LIBRARY_PATH=/workspace/.cache/browserlibs/sysroot/usr/lib/x86_64-linux-gnu python3 tools/verify_contact.py
"""
import json
import os

from playwright.sync_api import sync_playwright

URL = os.environ.get("VERIFY_URL", "https://ikbiz.co.kr/?no_track=1&cb=v21")
TAG = os.environ.get("VERIFY_TAG", "v20")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("VERIFY_OUT", os.path.join(os.path.dirname(os.path.dirname(ROOT)), "downloads"))

VIEWS = [
    ("desktop", {"width": 1440, "height": 900}, {}),
    (
        "mobile",
        {"width": 390, "height": 844},
        {
            "has_touch": True,
            "is_mobile": True,
            "user_agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1",
        },
    ),
]

MEASURE = """() => {
  const sec = document.querySelector('#contact');
  const h2 = sec.querySelector('h2');
  const b = h2.getBoundingClientRect();
  const cs = getComputedStyle(h2);
  // 줄 단위 rect 로 실제 줄바꿈 위치를 읽는다
  const range = document.createRange();
  range.selectNodeContents(h2);
  const rects = [...range.getClientRects()].filter(r => r.width > 1 && r.height > 1);
  const lines = [];
  rects.forEach(r => {
    const last = lines[lines.length - 1];
    if (last && Math.abs(last.top - r.top) < 4) {
      last.right = Math.max(last.right, r.right);
      last.left = Math.min(last.left, r.left);
      last.width = last.right - last.left;
    } else {
      lines.push({top: r.top, left: r.left, right: r.right, width: r.right - r.left});
    }
  });
  const secBox = sec.getBoundingClientRect();
  const overflows = [...sec.querySelectorAll('*')].filter(el => {
    const r = el.getBoundingClientRect();
    return r.width > 0 && (r.right > innerWidth + 1 || r.left < -1);
  }).map(el => el.tagName.toLowerCase() + '.' + (el.className || '')).slice(0, 10);
  return {
    viewport: {w: innerWidth, h: innerHeight},
    heading: h2.innerText,
    html: h2.innerHTML,
    fontSize: cs.fontSize,
    fontFamily: cs.fontFamily.split(',')[0],
    box: {x: Math.round(b.x), w: Math.round(b.width), h: Math.round(b.height)},
    lineCount: lines.length,
    lines: lines.map(l => ({left: Math.round(l.left), right: Math.round(l.right), width: Math.round(l.width)})),
    maxLineRight: Math.round(Math.max(...lines.map(l => l.right))),
    sectionOverflowRight: Math.round(secBox.right - innerWidth),
    docOverflowX: document.documentElement.scrollWidth - innerWidth,
    bodyOverflowX: document.body.scrollWidth - innerWidth,
    overflowingEls: overflows,
    sectionBg: getComputedStyle(sec).backgroundColor,
    contactText: sec.innerText.replace(/\\n+/g, ' · ').slice(0, 400),
    fontLoaded: document.fonts.check(cs.fontSize + ' ' + cs.fontFamily.split(',')[0].replace(/["']/g, '')),
  };
}"""

report = {}
with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-sandbox", "--disable-gpu", "--force-color-profile=srgb"])
    for name, viewport, extra in VIEWS:
        ctx = browser.new_context(viewport=viewport, device_scale_factor=2, **extra)
        page = ctx.new_page()
        errors, bad = [], []
        page.on("console", lambda m: errors.append("console: " + m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
        page.on("response", lambda r: bad.append(f"{r.status} {r.url}") if r.status >= 400 else None)
        page.goto(URL, wait_until="load", timeout=60000)
        page.wait_for_timeout(1500)
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(500)

        # 문의 섹션을 화면에 올리고 reveal 애니메이션을 마친 뒤 측정
        page.evaluate(
            """() => {
            const sec = document.querySelector('#contact');
            const hd = document.querySelector('header') || document.querySelector('.site-head');
            const off = hd ? hd.getBoundingClientRect().height : 0;
            window.scrollTo(0, sec.getBoundingClientRect().top + window.scrollY - off - 12);
        }"""
        )
        page.wait_for_timeout(1400)

        info = page.evaluate(MEASURE)
        info["consoleErrors"] = errors
        info["badResponses"] = bad
        report[name] = info

        os.makedirs(OUT, exist_ok=True)
        shot = os.path.join(OUT, f"ilkwang-{TAG}-contact-{name}.png")
        if name == "desktop":
            page.locator("#contact").screenshot(path=shot)
        else:
            page.screenshot(path=shot)
            page.locator("#contact").screenshot(path=shot.replace(".png", "-full.png"))
        info["shot"] = shot
        ctx.close()
    browser.close()

print(json.dumps(report, ensure_ascii=False, indent=1))
