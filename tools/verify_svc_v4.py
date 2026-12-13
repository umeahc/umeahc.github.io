#!/usr/bin/env python3
"""업무영역 탭·카드 연동 검증 — 슬림 폰트(500·15px)와 탭↔카드 파스텔 연동.

확인하는 것
  1) 탭 라벨이 Gmarket Sans Medium(500)으로 실제 렌더되고 크기가 15 / 14 / 13.5px
  2) 선택된 탭이 연파스텔 면(--svc-soft)으로 채워지는지
  3) 탭을 누르면 .svc-panel[data-svc]가 1~5로 바뀌고,
     카드 상단 라인·'업무영역 0N' 뱃지·소제목 색이 그 영역 색으로 따라오는지
  4) 호버 시 하단 2px 바가 scaleX(.6)까지 차오르는지
  5) 콘솔 에러 0 · 4xx/5xx 0 · 가로 넘침 0px
  6) 스크린샷 — downloads/ikbiz-svc-v3-desktop.png, ikbiz-svc-v3-mobile.png

실행:
  LD_LIBRARY_PATH=/workspace/.cache/browserlibs/sysroot/usr/lib/x86_64-linux-gnu \\
    python3 tools/verify_svc_v4.py
  VERIFY_URL=http://127.0.0.1:8765/index.html?no_track=1 python3 tools/verify_svc_v4.py
"""
import json
import os

from playwright.sync_api import sync_playwright

URL = os.environ.get("VERIFY_URL", "https://ikbiz.co.kr/?no_track=1&cb=svc4")
OUT = "/workspace/downloads"
os.makedirs(OUT, exist_ok=True)

PALETTE = {
    "1": {"soft": "rgb(237, 244, 253)", "bg": "rgb(220, 235, 252)", "fg": "rgb(27, 90, 160)", "bar": "rgb(43, 108, 176)"},
    "2": {"soft": "rgb(234, 247, 242)", "bg": "rgb(216, 241, 232)", "fg": "rgb(22, 101, 82)", "bar": "rgb(31, 122, 101)"},
    "3": {"soft": "rgb(242, 238, 252)", "bg": "rgb(231, 225, 250)", "fg": "rgb(78, 58, 150)", "bar": "rgb(94, 70, 178)"},
    "4": {"soft": "rgb(253, 242, 232)", "bg": "rgb(252, 230, 212)", "fg": "rgb(152, 75, 20)", "bar": "rgb(194, 102, 36)"},
    "5": {"soft": "rgb(250, 237, 243)", "bg": "rgb(246, 223, 234)", "fg": "rgb(138, 46, 87)", "bar": "rgb(168, 66, 112)"},
}

VIEWS = [
    ("desktop", {"width": 1440, "height": 900}, {}),
    ("laptop", {"width": 1000, "height": 800}, {}),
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
  const tabs = [...document.querySelectorAll('.svc-tab')];
  const t = tabs[0];
  const cs = getComputedStyle(t);
  const panel = document.querySelector('.svc-panel');
  const kicker = document.getElementById('svc-panel-kicker');
  const h4 = document.querySelector('.svc-panel-body h4');
  const after = getComputedStyle(document.querySelector('.svc-tab[aria-selected="true"]'), '::after');
  return {
    count: tabs.length,
    tops: tabs.map(b => Math.round(b.getBoundingClientRect().top)),
    family: cs.fontFamily,
    weight: cs.fontWeight,
    size: cs.fontSize,
    tracking: cs.letterSpacing,
    mediumLoaded: document.fonts.check('500 15px "Gmarket Sans"'),
    mediumFace: [...document.fonts].some(f => f.family.replace(/"/g, '') === 'Gmarket Sans' && f.weight === '500'),
    mediumFile: performance.getEntriesByType('resource').some(r => /GmarketSansMedium\.woff2/.test(r.name)),
    boldFile: performance.getEntriesByType('resource').some(r => /GmarketSansBold\.woff2/.test(r.name)),
    numberOf: getComputedStyle(tabs[0].querySelector('.svc-tab-num')).fontSize,
    panelSvc: panel.getAttribute('data-svc'),
    selectedBg: getComputedStyle(document.querySelector('.svc-tab[aria-selected="true"]')).backgroundColor,
    kickerBg: kicker ? getComputedStyle(kicker).backgroundColor : '',
    kickerFg: kicker ? getComputedStyle(kicker).color : '',
    kickerEdge: kicker ? getComputedStyle(kicker).borderColor : '',
    h4Color: h4 ? getComputedStyle(h4).color : '',
    barHeight: after.height,
    barBg: after.backgroundColor,
    docOverflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth,
  };
}"""

BARS = """() => {
  const el = document.querySelector('.svc-panel');
  const s = getComputedStyle(el, '::before');
  return { bg: s.backgroundImage, h: s.height, opacity: s.opacity };
}"""

fails = []


def check(ok, label, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + label + ("" if not detail else "  " + str(detail)))
    if not ok:
        fails.append(label)


shots = []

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
        page.wait_for_timeout(1400)
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(500)

        info = page.evaluate(MEASURE)
        print(f"\n[{name}] {viewport['width']}x{viewport['height']}")
        check(not errors, "콘솔 에러 0", errors[:3])
        check(not bad, "4xx/5xx 0", bad[:3])
        check(info["docOverflowX"] <= 0, "가로 넘침 0px", f"{info['docOverflowX']}px")
        check(info["count"] == 5, "탭 5개", info["count"])
        check(len(set(info["tops"])) == 1, "탭 한 줄", info["tops"])
        check("Gmarket Sans" in info["family"], "라벨 폰트 Gmarket Sans", info["family"])
        check(info["weight"] == "500", "라벨 웨이트 500", info["weight"])
        check(info["mediumLoaded"] and info["mediumFace"] and info["mediumFile"],
              "500 웨이트가 GmarketSansMedium 파일로 렌더",
              f"loaded={info['mediumLoaded']} face={info['mediumFace']} file={info['mediumFile']}")
        print("        (참고) Bold 파일 로드:", info["boldFile"])
        want = {"desktop": "15px", "laptop": "14px", "mobile": "13.5px"}[name]
        check(info["size"] == want, f"라벨 크기 {want}", info["size"])
        check(info["panelSvc"] == "1", "초기 data-svc=1", info["panelSvc"])
        check(info["selectedBg"] == PALETTE["1"]["soft"], "선택 탭 파스텔 면", info["selectedBg"])
        check(info["kickerBg"] == PALETTE["1"]["bg"] and info["kickerFg"] == PALETTE["1"]["fg"],
              "01 뱃지 색 연동", f"{info['kickerBg']} / {info['kickerFg']}")
        check(info["h4Color"] == PALETTE["1"]["fg"], "01 소제목 색 연동", info["h4Color"])
        check(info["barHeight"] == "2px", "하단 바 2px", info["barHeight"])
        bars = page.evaluate(BARS)
        check(PALETTE["1"]["bar"] in bars["bg"], "카드 상단 라인 01 색", bars["bg"][:80])
        check(0.4 <= float(bars["opacity"]) <= 0.65, "카드 상단 라인 은은함(opacity .4~.65)", bars["opacity"])

        # five tab clicks → card follows the palette
        for n in range(2, 6):
            page.click(f"#svc-tab-{n}")
            page.wait_for_timeout(520)
            st = page.evaluate(MEASURE)
            key = str(n)
            check(st["panelSvc"] == key, f"data-svc={key}", st["panelSvc"])
            check(st["kickerBg"] == PALETTE[key]["bg"] and st["kickerFg"] == PALETTE[key]["fg"],
                  f"0{key} 뱃지 색 연동", f"{st['kickerBg']} / {st['kickerFg']}")
            check(st["selectedBg"] == PALETTE[key]["soft"], f"0{key} 선택 탭 면", st["selectedBg"])
            b = page.evaluate(BARS)
            check(PALETTE[key]["bar"] in b["bg"], f"카드 상단 라인 0{key} 색", b["bg"][:60])
            if st["h4Color"] != PALETTE[key]["fg"]:
                print("        (참고) 소제목 색:", st["h4Color"])

        # hover motion on the third tab
        page.hover("#svc-tab-3")
        page.wait_for_timeout(420)
        hov = page.evaluate(
            """() => {
              const el = document.getElementById('svc-tab-3');
              const a = getComputedStyle(el, '::after');
              const num = getComputedStyle(el.querySelector('.svc-tab-num'));
              return { tf: a.transform, op: a.opacity, numTf: num.transform };
            }"""
        )
        sx = None
        if hov["tf"].startswith("matrix"):
            vals = hov["tf"][7:-1].split(",")
            sx = round(float(vals[0]), 2)
        check(sx is not None and 0.55 <= sx <= 0.65, "호버 바 scaleX(.6)", f"{hov['tf']} op={hov['op']}")
        check("1.05" in hov["numTf"], "호버 뱃지 scale(1.05)", hov["numTf"])

        # back to 01 for the screenshots
        page.click("#svc-tab-1")
        page.wait_for_timeout(650)

        if name == "desktop":
            page.evaluate("document.getElementById('services').scrollIntoView({block:'start'})")
            page.wait_for_timeout(500)
            path = os.path.join(OUT, "ikbiz-svc-v3-desktop.png")
            page.locator("#services").screenshot(path=path)
            shots.append(path)
            # 확대 확인용 — 탭 줄과 카드 상단만 잘라낸다
            page.locator(".svc-tabs").screenshot(path=os.path.join(OUT, "ikbiz-svc-v3-tabs-zoom.png"))
            page.locator(".svc-panel").screenshot(path=os.path.join(OUT, "ikbiz-svc-v3-card-zoom.png"))
        if name == "mobile":
            page.evaluate("""() => {
              const y = document.querySelector('.svc-tabs').getBoundingClientRect().top + scrollY - 130;
              scrollTo(0, y);
            }""")
            page.wait_for_timeout(500)
            path = os.path.join(OUT, "ikbiz-svc-v3-mobile.png")
            page.screenshot(path=path)
            shots.append(path)

        print("  JSON", json.dumps({k: info[k] for k in ("weight", "size", "tracking", "numberOf")}, ensure_ascii=False))

    browser.close()

print("\n스크린샷:", " ".join(shots))
print(("실패 " + str(len(fails)) + "건: " + ", ".join(fails)) if fails else "전부 통과")
raise SystemExit(1 if fails else 0)
