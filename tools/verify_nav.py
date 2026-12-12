#!/usr/bin/env python3
"""상단 메뉴·섹션 레일 검증 — 데스크톱 1440·1024 / 모바일 390에서 메뉴 순서·앵커 이동·가로 넘침·콘솔 에러를 확인하고,
데스크톱에서는 우측 `.rail` 인디케이터가 `#research`·`#about` 구간에서 각각 활성화되는지 확인한다.

실행: LD_LIBRARY_PATH=/workspace/.cache/browserlibs/sysroot/usr/lib/x86_64-linux-gnu python3 tools/verify_nav.py
      VERIFY_URL=http://127.0.0.1:8765/index.html?no_track=1 python3 tools/verify_nav.py   (로컬 점검)
"""
import json
import os
import sys

from playwright.sync_api import sync_playwright

URL = os.environ.get("VERIFY_URL", "https://ikbiz.co.kr/?no_track=1&cb=nav1")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(os.path.dirname(os.path.dirname(ROOT)), "downloads")

MENU = [
    ("업무영역", "#services"),
    ("실무 칼럼", "#columns"),
    ("동향 이슈", "#issues"),
    ("수행 사례", "#research"),
    ("회사소개", "#about"),
    ("상담 문의", "#contact"),
]
RAIL = MENU  # 레일도 같은 6개 항목·같은 순서

VIEWS = [
    ("desktop", {"width": 1440, "height": 900}, {}),
    ("laptop", {"width": 1024, "height": 768}, {}),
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

failures = []
report = {}


def check(cond, msg, view):
    if not cond:
        failures.append(f"[{view}] {msg}")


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
        page.wait_for_timeout(400)

        info = page.evaluate(
            """() => {
            const nav = document.querySelector('nav.nav');
            const wrap = nav.closest('.wrap');
            const wr = wrap.getBoundingClientRect();
            const cs = getComputedStyle(wrap);
            const contentRight = wr.right - parseFloat(cs.paddingRight);
            const items = [...nav.querySelectorAll('a')].map(a => {
                const r = a.getBoundingClientRect();
                return {label: a.textContent.trim(), href: a.getAttribute('href'),
                        x: +r.x.toFixed(1), right: +r.right.toFixed(1), y: +r.y.toFixed(1),
                        w: +r.width.toFixed(1), h: +r.height.toFixed(1)};
            });
            let overlap = false;
            for (let i = 1; i < items.length; i++) if (items[i - 1].right > items[i].x + 0.3) overlap = true;
            const rail = document.querySelector('nav.rail');
            const railItems = rail ? [...rail.querySelectorAll('a')].map(a => ({
                label: a.querySelector('.rail-label').textContent.trim(),
                href: a.getAttribute('href'), rail: a.getAttribute('data-rail')
            })) : [];
            const head = document.querySelector('.site-head').getBoundingClientRect();
            const about = document.getElementById('about');
            return {
                overflowX: document.documentElement.scrollWidth - innerWidth,
                navItems: items,
                navRows: new Set(items.map(i => Math.round(i.y))).size,
                navOverlap: overlap,
                navRight: +items[items.length - 1].right.toFixed(1),
                contentRight: +contentRight.toFixed(1),
                headHeight: +head.height.toFixed(1),
                railDisplay: rail ? getComputedStyle(rail).display : 'none',
                railItems,
                aboutExists: !!about,
                aboutScrollMarginTop: about ? getComputedStyle(about).scrollMarginTop : null,
                aboutTag: about ? about.tagName.toLowerCase() + '.' + about.className : null,
            };
        }"""
        )

        # 메뉴 구성·순서
        got = [(i["label"], i["href"]) for i in info["navItems"]]
        check(got == MENU, f"상단 메뉴가 {MENU} 와 다름 → {got}", name)
        check(not info["navOverlap"], "상단 메뉴 항목이 겹침", name)
        check(info["overflowX"] == 0, f"가로 넘침 {info['overflowX']}px", name)
        check(info["navRight"] <= info["contentRight"] + 0.5, f"메뉴가 헤더 오른쪽 여백을 넘음({info['navRight']} > {info['contentRight']})", name)
        check(info["aboutExists"], "#about 이 없음", name)
        check(info["aboutScrollMarginTop"] not in (None, "0px"), "#about 에 scroll-margin-top 이 없음", name)

        # 앵커 이동: 제목이 고정 헤더에 가리지 않아야 한다
        for label, href in [("수행 사례", "#research"), ("회사소개", "#about")]:
            page.evaluate("window.scrollTo(0,0)")
            page.wait_for_timeout(350)
            page.click(f'nav.nav a[href="{href}"]')
            page.wait_for_timeout(1200)
            jump = page.evaluate(
                """(h) => {
                const t = document.querySelector(h);
                const r = t.getBoundingClientRect();
                const head = document.querySelector('.site-head').getBoundingClientRect();
                const lbl = t.querySelector('.sec-label');
                const lr = lbl ? lbl.getBoundingClientRect() : null;
                return {hash: location.hash, top: +r.top.toFixed(1), headBottom: +head.bottom.toFixed(1),
                        labelTop: lr ? +lr.top.toFixed(1) : null,
                        clear: lr ? lr.top >= head.bottom - 1 : r.top >= head.bottom - 1};
            }""",
                href,
            )
            check(jump["hash"] == href, f"{label} 클릭 후 해시가 {jump['hash']} (기대 {href})", name)
            check(jump["clear"], f"{label} 클릭 시 제목이 고정 헤더에 가림(top={jump['labelTop']}, headBottom={jump['headBottom']})", name)
            info[f"jump_{href.strip('#')}"] = jump

        # 레일: 1440에서 보이고 6개 항목, #research·#about 구간 활성 표시
        if info["railDisplay"] == "flex":
            rail_got = [(i["label"], i["href"]) for i in info["railItems"]]
            check(rail_got == RAIL, f"레일 항목이 {RAIL} 와 다름 → {rail_got}", name)
            for target, expect in [("#research", "수행 사례"), ("#about", "회사소개")]:
                page.evaluate("window.scrollTo(0,0)")
                page.wait_for_timeout(300)
                page.evaluate(f"""() => {{
                    const el = document.getElementById('{target[1:]}');
                    window.scrollTo(0, el.getBoundingClientRect().top + window.scrollY - 96);
                }}""")
                page.wait_for_timeout(900)
                active = page.evaluate(
                    """() => [...document.querySelectorAll('nav.rail a.is-active')].map(a => ({
                        label: a.querySelector('.rail-label').textContent.trim(),
                        current: a.getAttribute('aria-current')
                    }))"""
                )
                info[f"railActive_{target.strip('#')}"] = active
                check(len(active) == 1 and active[0]["label"] == expect, f"레일 {target} 구간 활성 = {active}", name)
                check(bool(active) and active[0].get("current") == "true", f"레일 {target} 구간 aria-current 없음", name)
                if name == "desktop" and target == "#research":
                    shot = os.path.join(OUT, "ikbiz-rail-1440-research.png")
                    os.makedirs(OUT, exist_ok=True)
                    page.screenshot(path=shot)
                    info["railShot1440"] = shot
        else:
            info["railNote"] = f"레일 숨김(display:{info['railDisplay']}) — 1340px 이상에서만 표시"

        info["consoleErrors"] = errors
        info["badResponses"] = bad
        check(not errors, f"콘솔/페이지 에러 {len(errors)}건: {errors[:3]}", name)
        check(not bad, f"4xx/5xx 응답 {len(bad)}건: {bad[:3]}", name)

        # 헤더 스크린샷
        os.makedirs(OUT, exist_ok=True)
        if name in ("desktop", "mobile"):
            shot = os.path.join(OUT, f"ikbiz-nav-{name}.png")
            page.mouse.move(4, 4)
            page.evaluate("window.scrollTo(0,0)")
            page.wait_for_timeout(900)
            page.screenshot(path=shot)
            info["headerShot"] = shot
            crop = os.path.join(OUT, f"ikbiz-nav-{name}-crop.png")
            page.locator(".site-head").screenshot(path=crop)
            info["headerCrop"] = crop

        report[name] = info
        ctx.close()

    # 레일 컷은 라벨이 함께 보이는 1520px(≥1500px)에서 남긴다 — 활성 항목 이름이 그림에 남도록
    ctx = browser.new_context(viewport={"width": 1520, "height": 900}, device_scale_factor=2)
    page = ctx.new_page()
    page.goto(URL, wait_until="load", timeout=60000)
    page.wait_for_timeout(1800)
    rail = {}
    for target, expect in [("#research", "수행 사례"), ("#about", "회사소개")]:
        page.evaluate("window.scrollTo(0,0)")
        page.wait_for_timeout(400)
        page.evaluate(
            """(id) => { const el = document.getElementById(id);
                 window.scrollTo(0, el.getBoundingClientRect().top + window.scrollY - 96); }""",
            target.strip("#"),
        )
        page.wait_for_timeout(2000)
        active = page.evaluate(
            """() => [...document.querySelectorAll('nav.rail a.is-active')].map(a => ({
                label: a.querySelector('.rail-label').textContent.trim(),
                current: a.getAttribute('aria-current'),
                labelOpacity: getComputedStyle(a.querySelector('.rail-label')).opacity
            }))"""
        )
        rail[target] = active
        check(len(active) == 1 and active[0]["label"] == expect, f"1520 레일 {target} 활성 = {active}", "1520")
        check(bool(active) and active[0].get("current") == "true", f"1520 레일 {target} aria-current 없음", "1520")
        check(bool(active) and float(active[0]["labelOpacity"]) > 0.9, f"1520 레일 {target} 라벨이 드러나지 않음", "1520")
        shot = os.path.join(OUT, "ikbiz-rail-desktop.png" if target == "#research" else "ikbiz-rail-desktop-about.png")
        page.screenshot(path=shot)
        rail[target + "_shot"] = shot
        dots = os.path.join(OUT, "ikbiz-rail-desktop-dots.png" if target == "#research" else "ikbiz-rail-desktop-about-dots.png")
        page.locator("nav.rail").screenshot(path=dots)
        rail[target + "_dots"] = dots
    rail["overflowX"] = page.evaluate("document.documentElement.scrollWidth - innerWidth")
    check(rail["overflowX"] == 0, f"1520 가로 넘침 {rail['overflowX']}px", "1520")
    report["rail1520"] = rail
    ctx.close()
    browser.close()

report["failures"] = failures
print(json.dumps(report, ensure_ascii=False, indent=1))
sys.exit(1 if failures else 0)
