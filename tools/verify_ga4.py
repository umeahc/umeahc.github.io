#!/usr/bin/env python3
"""GA4(G-PMNQKR0SCC) 설치·관리자 제외 검증.

확인하는 것
  1) `?no_track=1` 첫 접속 → localStorage.ik_ga_optout === '1', 안내 토스트 표시(3.5초 뒤 사라짐),
     googletagmanager.com / google-analytics.com 요청 0건
  2) 같은 컨텍스트에서 `?no_track=1` 재접속·쿼리 없는 `/` 재접속 → 여전히 GA 요청 0건, 토스트 없음(처음 한 번만)
  3) `?no_track=0` → 등록 해제 후 GA 정상 로드
  4) `navigator.webdriver = false` + 등록 없음(일반 방문자) → gtag.js 로드·dataLayer config 생성,
     토스트 없음. 실제 히트는 google-analytics.com/g/collect 요청을 abort 해 막는다.
  5) 위 모든 화면에서 콘솔 에러 0건, 가로 넘침 0px (데스크톱 1440 / 모바일 390)

실행:
  LD_LIBRARY_PATH=/workspace/.cache/browserlibs/sysroot/usr/lib/x86_64-linux-gnu \
    python3 tools/verify_ga4.py
  BASE_URL=http://localhost:8765 python3 tools/verify_ga4.py   # 로컬 미리보기
"""
import json
import os
import sys

from playwright.sync_api import sync_playwright

BASE = os.environ.get("BASE_URL", "https://ikbiz.co.kr").rstrip("/")
CB = os.environ.get("VERIFY_CB", "v21")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("VERIFY_OUT", os.path.join(os.path.dirname(os.path.dirname(ROOT)), "downloads"))
os.makedirs(OUT, exist_ok=True)

GA_HOSTS = ("googletagmanager.com", "google-analytics.com")
VIEWS = [
    ("desktop", {"width": 1440, "height": 900}),
    (
        "mobile",
        {
            "width": 390,
            "height": 844,
            "has_touch": True,
            "is_mobile": True,
            "user_agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) "
            "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1",
        },
    ),
]

OVERFLOW_JS = """() => ({
  vw: window.innerWidth,
  doc: document.documentElement.scrollWidth,
  body: document.body.scrollWidth,
  toast: !!document.querySelector('.ga-note'),
  toastText: (document.querySelector('.ga-note') || {}).textContent || null,
  toastOpacity: document.querySelector('.ga-note')
    ? getComputedStyle(document.querySelector('.ga-note')).opacity : null,
  optout: (() => { try { return localStorage.getItem('ik_ga_optout'); } catch (e) { return 'err'; } })(),
  gaDisable: window['ga-disable-G-PMNQKR0SCC'] === true,
  layer: Array.isArray(window.dataLayer) ? window.dataLayer.map(function (a) {
    return Array.prototype.slice.call(a).map(function (x) {
      if (x instanceof Date) return x.toISOString();
      if (x && typeof x === 'object') return JSON.stringify(x);
      return x;
    });
  }) : null,
  gtagScript: !!document.querySelector('script[src*="googletagmanager.com/gtag/js"]')
})"""

results = []


def record(name, checks):
    ok = all(c["ok"] for c in checks)
    results.append({"case": name, "ok": ok, "checks": checks})
    print(("PASS  " if ok else "FAIL  ") + name)
    for c in checks:
        print(("    ok   " if c["ok"] else "    FAIL ") + c["label"] + (" — " + str(c["got"]) if not c["ok"] else ""))


def attach(page, ga_requests, errors, bad):
    page.on("request", lambda r: ga_requests.append(r.url) if any(h in r.url for h in GA_HOSTS) else None)
    page.on("console", lambda m: errors.append("console: " + m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
    page.on("response", lambda r: bad.append(f"{r.status} {r.url}") if r.status >= 400 else None)


def settle(page):
    page.wait_for_timeout(1200)
    page.evaluate("document.fonts.ready")


with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-sandbox", "--disable-gpu", "--force-color-profile=srgb"])

    # ── 1·2) 관리자 기기 등록 → 재접속까지 GA 0건 ────────────────────────────
    for name, vp in VIEWS:
        ctx = browser.new_context(viewport={"width": vp["width"], "height": vp["height"]},
                                  device_scale_factor=2,
                                  **{k: v for k, v in vp.items() if k not in ("width", "height")})
        page = ctx.new_page()
        ga, errors, bad = [], [], []
        attach(page, ga, errors, bad)

        page.goto(f"{BASE}/?no_track=1&cb={CB}", wait_until="load", timeout=60000)
        settle(page)
        first = page.evaluate(OVERFLOW_JS)
        page.screenshot(path=os.path.join(OUT, f"ga4-{name}-no-track.png"))

        page.wait_for_timeout(3600)  # 3.5초 + 페이드아웃
        after = page.evaluate(OVERFLOW_JS)

        page.goto(f"{BASE}/?no_track=1&cb={CB}", wait_until="load", timeout=60000)
        settle(page)
        again = page.evaluate(OVERFLOW_JS)

        page.goto(f"{BASE}/?cb={CB}", wait_until="load", timeout=60000)
        settle(page)
        plain = page.evaluate(OVERFLOW_JS)
        page.screenshot(path=os.path.join(OUT, f"ga4-{name}-plain.png"))

        record(f"[{name}] 관리자 기기 등록(?no_track=1)", [
            {"label": "localStorage.ik_ga_optout === '1'", "ok": first["optout"] == "1", "got": first["optout"]},
            {"label": "ga-disable 플래그 설정", "ok": first["gaDisable"] is True, "got": first["gaDisable"]},
            {"label": "gtag.js 미로드", "ok": first["gtagScript"] is False, "got": first["gtagScript"]},
            {"label": "토스트 표시", "ok": bool(first["toastText"]) and first["toastOpacity"] not in (None, "0"),
             "got": (first["toastText"], first["toastOpacity"])},
            {"label": "GA 요청 0건", "ok": len(ga) == 0, "got": ga[:5]},
        ])
        record(f"[{name}] 토스트 3.5초 뒤 사라짐", [
            {"label": "토스트 DOM 제거", "ok": after["toast"] is False, "got": after["toast"]},
        ])
        record(f"[{name}] 등록 후 재접속(?no_track=1 다시)", [
            {"label": "GA 요청 0건", "ok": len(ga) == 0, "got": ga[:5]},
            {"label": "토스트 재표시 없음(처음 한 번만)", "ok": again["toast"] is False, "got": again["toast"]},
        ])
        record(f"[{name}] 등록 유지된 채 일반 주소 재접속", [
            {"label": "소진된 GA 요청 총 0건", "ok": len(ga) == 0, "got": ga[:5]},
            {"label": "localStorage 유지", "ok": plain["optout"] == "1", "got": plain["optout"]},
            {"label": "토스트 없음", "ok": plain["toast"] is False, "got": plain["toast"]},
            {"label": "콘솔 에러 0건", "ok": not errors, "got": errors},
            {"label": "HTTP 4xx/5xx 0건", "ok": not bad, "got": bad[:5]},
            {"label": "가로 넘침 0px", "ok": plain["doc"] <= plain["vw"] and plain["body"] <= plain["vw"],
             "got": (plain["vw"], plain["doc"], plain["body"])},
        ])
        ctx.close()

    # ── 3·4) 등록 해제 후 일반 방문자(webdriver=false) → gtag.js 로드 ────────
    for name, vp in VIEWS:
        ctx = browser.new_context(viewport={"width": vp["width"], "height": vp["height"]},
                                  device_scale_factor=2,
                                  **{k: v for k, v in vp.items() if k not in ("width", "height")})
        ctx.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', { get: () => false });"
        )
        # 실제 히트는 빈 204로 받아 막고(콘솔 노이즈 없이) 요청 시도만 센다
        ctx.route("**://*.google-analytics.com/**", lambda route: route.fulfill(status=204, body=""))
        page = ctx.new_page()
        ga, errors, bad = [], [], []
        attach(page, ga, errors, bad)

        page.goto(f"{BASE}/?no_track=0&cb={CB}", wait_until="load", timeout=60000)
        settle(page)
        page.wait_for_timeout(1500)
        after_unset = page.evaluate(OVERFLOW_JS)

        page.goto(f"{BASE}/?cb={CB}", wait_until="load", timeout=60000)
        settle(page)
        page.wait_for_timeout(2000)
        visitor = page.evaluate(OVERFLOW_JS)
        page.screenshot(path=os.path.join(OUT, f"ga4-{name}-visitor.png"))

        gtag_req = [u for u in ga if "googletagmanager.com/gtag/js" in u and "G-PMNQKR0SCC" in u]
        record(f"[{name}] ?no_track=0 등록 해제", [
            {"label": "localStorage 비움", "ok": after_unset["optout"] is None, "got": after_unset["optout"]},
            {"label": "토스트 없음", "ok": after_unset["toast"] is False, "got": after_unset["toast"]},
        ])
        record(f"[{name}] 일반 방문자(자동화 아님·등록 없음) GA4 로드", [
            {"label": "gtag/js?id=G-PMNQKR0SCC 요청", "ok": len(gtag_req) >= 1, "got": ga[:6]},
            {"label": "gtag.js <script> 태그", "ok": visitor["gtagScript"] is True, "got": visitor["gtagScript"]},
            {"label": "dataLayer config G-PMNQKR0SCC",
             "ok": bool(visitor["layer"]) and any(
                 len(a) >= 2 and a[0] == "config" and a[1] == "G-PMNQKR0SCC" for a in visitor["layer"]),
             "got": visitor["layer"]},
            {"label": "ga-disable 해제", "ok": visitor["gaDisable"] is False, "got": visitor["gaDisable"]},
            {"label": "토스트 없음(일반 방문자)", "ok": visitor["toast"] is False, "got": visitor["toast"]},
            {"label": "콘솔 에러 0건", "ok": not errors, "got": errors},
            {"label": "가로 넘침 0px", "ok": visitor["doc"] <= visitor["vw"] and visitor["body"] <= visitor["vw"],
             "got": (visitor["vw"], visitor["doc"], visitor["body"])},
        ])
        ctx.close()

    browser.close()

summary = {"base": BASE, "passed": sum(1 for r in results if r["ok"]), "total": len(results), "cases": results}
path = os.path.join(OUT, "ga4-verify.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)
print(f"\n{summary['passed']}/{summary['total']} cases passed — {path}")
sys.exit(0 if summary["passed"] == summary["total"] else 1)
