#!/usr/bin/env python3
"""푸터 검증 — 데스크톱 1440px / 모바일 390px 뷰포트에서 푸터 렌더링·가로 넘침·콘솔 에러를 확인하고 스크린샷을 남긴다.

실행: LD_LIBRARY_PATH=/workspace/.cache/browserlibs/sysroot/usr/lib/x86_64-linux-gnu python3 tools/verify_footer.py
"""
import json
import os

from playwright.sync_api import sync_playwright

URL = os.environ.get("VERIFY_URL", "https://ikbiz.co.kr/?no_track=1&cb=v21")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(os.path.dirname(os.path.dirname(ROOT)), "downloads")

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
        page.wait_for_timeout(2000)
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(500)

        # 푸터를 화면에 올리고 reveal 애니메이션을 마친 뒤 측정
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(1200)

        info = page.evaluate(
            """() => {
            const f = document.querySelector('footer.site-foot');
            const wr = f.getBoundingClientRect();
            const wrap = f.querySelector('.wrap');
            const spans = [...wrap.querySelectorAll(':scope > span')].map(s => {
                const b = s.getBoundingClientRect();
                const cs = getComputedStyle(s);
                return {text: s.textContent.trim(), x: Math.round(b.x), y: Math.round(b.y),
                        w: Math.round(b.width), right: Math.round(b.right),
                        lineHeight: Math.round(b.height), visible: b.width > 0 && b.height > 0,
                        color: cs.color, font: cs.fontFamily.split(',')[0], fontSize: cs.fontSize};
            });
            return {
                viewport: {w: innerWidth, h: innerHeight},
                overflowX: document.documentElement.scrollWidth - innerWidth,
                docScrollWidth: document.documentElement.scrollWidth,
                bodyScrollWidth: document.body.scrollWidth,
                footer: {x: Math.round(x_ = wr.x), y: Math.round(wr.y), w: Math.round(wr.width), h: Math.round(wr.height),
                         scrollW: f.scrollWidth, clientW: f.clientWidth},
                footerBg: getComputedStyle(f).backgroundColor,
                footerColor: getComputedStyle(f).color,
                footerText: f.innerText.replace(/\\n+/g, ' · '),
                wrapFlexWrap: getComputedStyle(wrap).flexWrap,
                wrapRows: new Set(spans.map(s => s.y)).size,
                spans,
                licenseInFooter: f.innerText.includes('경영지도사'),
            };
        }"""
        )
        info["consoleErrors"] = errors
        info["badResponses"] = bad
        report[name] = info

        os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, f"ilkwang-v19-footer-{name}.png")
        page.screenshot(path=path)
        crop = os.path.join(OUT, f"ilkwang-v19-footer-{name}-crop.png")
        page.locator("footer.site-foot").screenshot(path=crop)
        info["shots"] = [path, crop]
        ctx.close()
    browser.close()

print(json.dumps(report, ensure_ascii=False, indent=1))
