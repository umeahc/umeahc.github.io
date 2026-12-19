#!/usr/bin/env python3
"""실무 칼럼·동향 이슈 좌우 슬라이드 검증 (2026-12-16).

확인하는 것
  1) 두 섹션의 카드가 자기 종류의 글을 모두 트랙에 싣는다 — 실무 칼럼 6, 동향 이슈 4
  2) 넓은 화면(1440·1024·820)은 한 화면 2장 → 실무 칼럼 3페이지·동향 이슈 2페이지,
     폰(390)은 1장 → 6페이지·4페이지. 카운터·점 개수가 같다.
  3) 다음 화살표를 끝까지 눌러 마지막 페이지에서 counter·점·disabled 상태가 맞물린다
     (마지막 페이지에서 next disabled, 첫 페이지에서 prev disabled).
  4) 이전 화살표·점 클릭으로 되돌아온다. 스와이프(가로 스크롤)도 페이지를 넘긴다.
  5) 수행 사례 트랙(12장)은 그대로 1/6 으로 동작한다.
  6) '칼럼 전체 보기'·'동향 전체 보기' → 아카이브 모달(전체/실무 칼럼/동향 이슈 필터)이 열린다.
  7) 카드 클릭 → 글 모달, Esc 닫힘.
  8) 카드 높이가 같고, 콘솔 에러·4xx/5xx·가로 넘침이 없다.
  9) 스크린샷 downloads/ikbiz-brief-slide-{desktop,laptop,tablet,mobile}.png

실행:
  (cd documents/ilkwang-website && python3 -m http.server 8765 &)
  LD_LIBRARY_PATH=/workspace/.cache/browserlibs/sysroot/usr/lib/x86_64-linux-gnu \\
    VERIFY_URL=http://127.0.0.1:8765/index.html?no_track=1 python3 tools/verify_brief_carousel.py
"""
import json
import os

from playwright.sync_api import sync_playwright

URL = os.environ.get("VERIFY_URL", "http://127.0.0.1:8765/index.html?no_track=1")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("VERIFY_OUT", os.path.join(os.path.dirname(os.path.dirname(ROOT)), "downloads"))
os.makedirs(OUT, exist_ok=True)

VIEWS = [
    ("desktop", {"width": 1440, "height": 1000}, {}, {"column": 3, "issue": 2}),
    ("laptop", {"width": 1024, "height": 1000}, {}, {"column": 3, "issue": 2}),
    ("tablet", {"width": 820, "height": 1000}, {}, {"column": 3, "issue": 2}),
    ("mobile", {"width": 390, "height": 844},
     {"has_touch": True, "is_mobile": True,
      "user_agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) "
                    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1"},
     {"column": 6, "issue": 4}),
]

SECTIONS = {"column": "column-grid", "issue": "issue-grid"}
STEPS = {"column": 6, "issue": 4}          # 트랙에 실리는 카드 수

STATE = """(kind) => {
  const t = document.getElementById(kind + '-grid');
  return {
    cards: t.children.length,
    scroll: Math.round(t.scrollLeft),
    max: Math.round(t.scrollWidth - t.clientWidth),
    cardW: t.children.length ? Math.round(t.children[0].getBoundingClientRect().width) : 0,
    heights: [...t.children].map(c => Math.round(c.getBoundingClientRect().height)),
    count: document.getElementById(kind + '-count').textContent.trim(),
    prev: document.getElementById(kind + '-prev').disabled,
    next: document.getElementById(kind + '-next').disabled,
    dots: document.querySelectorAll('#' + kind + '-dots .brief-dot').length,
    cur: [...document.querySelectorAll('#' + kind + '-dots .brief-dot')]
           .findIndex(d => d.getAttribute('aria-current') === 'true'),
  };
}"""

failures = []
report = {}


def check(cond, msg):
    if not cond:
        failures.append(msg)


with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-sandbox", "--disable-gpu", "--force-color-profile=srgb"])
    for name, viewport, extra, pages_expect in VIEWS:
        ctx = browser.new_context(viewport=viewport, device_scale_factor=2, **extra)
        page = ctx.new_page()
        errors, bad = [], []
        page.on("console", lambda m: errors.append("console: " + m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
        page.on("response", lambda r: bad.append(f"{r.status} {r.url}") if r.status >= 400 else None)
        page.goto(URL, wait_until="load", timeout=60000)
        page.wait_for_timeout(900)
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(300)

        # 리빌 모션이 끝난 뒤의 상태를 잰다
        for sec in ("#columns", "#issues", "#research"):
            page.eval_on_selector(sec, "el => el.scrollIntoView({block: 'start'})")
            page.wait_for_timeout(1500)

        view = {"sections": {}, "archive": {}, "errors": errors, "bad": bad}

        for kind in ("column", "issue"):
            page.eval_on_selector("#" + ("columns" if kind == "column" else "issues"),
                                  "el => el.scrollIntoView({block: 'start'})")
            page.wait_for_timeout(500)
            s = {"start": page.evaluate(STATE, kind)}
            check(s["start"]["cards"] == STEPS[kind],
                  f"[{name}] {kind} 카드 {s['start']['cards']} != {STEPS[kind]}")
            check(len(set(s["start"]["heights"])) == 1,
                  f"[{name}] {kind} 카드 높이 불일치 {s['start']['heights']}")
            check(s["start"]["count"] == "1 / " + str(pages_expect[kind]),
                  f"[{name}] {kind} 첫 카운터 {s['start']['count']!r} (기대 1 / {pages_expect[kind]})")
            check(s["start"]["dots"] == pages_expect[kind],
                  f"[{name}] {kind} 점 {s['start']['dots']}개 (기대 {pages_expect[kind]})")
            check(s["start"]["prev"] is True, f"[{name}] {kind} 첫 페이지 prev 가 활성")
            check(s["start"]["next"] is False, f"[{name}] {kind} 첫 페이지 next 가 비활성")

            # 다음으로 끝까지
            for i in range(pages_expect[kind]):
                if page.is_disabled(f"#{kind}-next"):
                    break
                page.click(f"#{kind}-next")
                page.wait_for_timeout(750)
            last = page.evaluate(STATE, kind)
            s["last"] = last
            check(last["count"] == f"{pages_expect[kind]} / {pages_expect[kind]}",
                  f"[{name}] {kind} 마지막 카운터 {last['count']!r}")
            check(last["cur"] == pages_expect[kind] - 1, f"[{name}] {kind} 마지막 점 위치 {last['cur']}")
            check(last["next"] is True, f"[{name}] {kind} 마지막 페이지 next 가 활성")
            check(last["prev"] is False, f"[{name}] {kind} 마지막 페이지 prev 가 비활성")
            check(last["scroll"] > 0, f"[{name}] {kind} 마지막 페이지 scrollLeft 0")

            # 한 칸 뒤로
            page.click(f"#{kind}-prev")
            page.wait_for_timeout(750)
            back = page.evaluate(STATE, kind)
            s["back"] = back
            check(back["count"] == f"{pages_expect[kind] - 1} / {pages_expect[kind]}",
                  f"[{name}] {kind} prev 뒤 카운터 {back['count']!r}")

            # 점으로 첫 페이지
            page.eval_on_selector_all(f"#{kind}-dots .brief-dot", "els => els[0].click()")
            page.wait_for_timeout(750)
            first = page.evaluate(STATE, kind)
            s["dotFirst"] = first
            check(first["count"] == f"1 / {pages_expect[kind]}",
                  f"[{name}] {kind} 점 클릭 뒤 카운터 {first['count']!r}")

            # 가로 스와이프(스크롤)도 카운터를 움직인다
            page.eval_on_selector("#" + SECTIONS[kind],
                                  "el => el.scrollTo({left: el.scrollWidth, behavior: 'auto'})")
            page.wait_for_timeout(500)
            swiped = page.evaluate(STATE, kind)
            s["swipeEnd"] = swiped
            check(swiped["count"] == f"{pages_expect[kind]} / {pages_expect[kind]}",
                  f"[{name}] {kind} 스와이프 끝 카운터 {swiped['count']!r}")
            page.eval_on_selector("#" + SECTIONS[kind], "el => el.scrollTo({left: 0, behavior: 'auto'})")
            page.wait_for_timeout(400)

            view["sections"][kind] = s

        # 수행 사례는 그대로
        page.eval_on_selector("#research", "el => el.scrollIntoView({block: 'start'})")
        page.wait_for_timeout(600)
        cases = page.evaluate("""() => ({
          cards: document.getElementById('case-track').children.length,
          count: document.getElementById('case-count').textContent.trim(),
          dots: document.querySelectorAll('#case-dots .case-dot').length
        })""")
        view["cases"] = cases
        check(cases["cards"] == 12, f"[{name}] 수행 사례 카드 {cases['cards']}")
        check(cases["dots"] == int(cases["count"].split("/")[1]),
              f"[{name}] 수행 사례 점 {cases['dots']} vs 카운터 {cases['count']}")

        # 아카이브 모달 — 두 버튼 모두
        for kind, label in (("column", "칼럼 전체 보기"), ("issue", "동향 전체 보기")):
            sec = "#columns" if kind == "column" else "#issues"
            page.eval_on_selector(sec, "el => el.scrollIntoView({block: 'start'})")
            page.wait_for_timeout(300)
            page.click(f"{sec} .more-link")
            page.wait_for_timeout(800)
            arch = page.evaluate("""() => ({
              open: !document.getElementById('modal').hasAttribute('hidden'),
              title: document.getElementById('modal-title').textContent.trim(),
              sub: document.getElementById('modal-sub').textContent.trim(),
              filters: [...document.querySelectorAll('.arch-filter')].map(b => ({
                label: b.textContent.trim(), on: b.getAttribute('aria-pressed') === 'true'})),
              rows: document.querySelectorAll('.arch-row').length
            })""")
            view["archive"][kind] = arch
            check(arch["open"], f"[{name}] {label} 모달이 열리지 않음")
            check(arch["title"] == "칼럼 아카이브", f"[{name}] {label} 모달 제목 {arch['title']!r}")
            check(arch["rows"] == (6 if kind == "column" else 4),
                  f"[{name}] {label} 목록 {arch['rows']}행")
            check(len(arch["filters"]) == 3, f"[{name}] {label} 필터 {arch['filters']}")
            check(arch["filters"][0]["label"] == "전체 10", f"[{name}] {label} 전체 필터 {arch['filters'][0]['label']!r}")
            on = [f for f in arch["filters"] if f["on"]]
            check(len(on) == 1 and on[0]["label"].startswith("실무 칼럼" if kind == "column" else "동향 이슈"),
                  f"[{name}] {label} 선택된 필터 {on}")

            # 필터 전환 — 전체 10 · 실무 칼럼 6 · 동향 이슈 4
            for idx, rows in ((0, 10), (1, 6), (2, 4)):
                page.eval_on_selector_all(".arch-filter", f"els => els[{idx}].click()")
                page.wait_for_timeout(450)
                got = page.evaluate("() => document.querySelectorAll('.arch-row').length")
                check(got == rows, f"[{name}] {label} 필터 {idx} → {got}행 (기대 {rows})")
            page.keyboard.press("Escape")
            page.wait_for_timeout(450)
            check(page.evaluate("() => document.getElementById('modal').hasAttribute('hidden')"),
                  f"[{name}] {label} Esc 로 닫히지 않음")

        # 카드 → 글 모달
        first_card = page.evaluate("""() => {
          document.getElementById('columns').scrollIntoView({block: 'start'});
          const c = document.querySelector('#column-grid .brief-card');
          c.click();
          return c.getAttribute('data-src');
        }""")
        page.wait_for_timeout(800)
        art = page.evaluate("""() => ({
          open: !document.getElementById('modal').hasAttribute('hidden'),
          src: document.getElementById('modal-body').children.length ? 'body' : 'empty',
          len: document.getElementById('modal-body').textContent.trim().length
        })""")
        view["article"] = art
        check(art["open"] and art["len"] > 500, f"[{name}] 카드 {first_card} 글 모달 {art}")
        page.keyboard.press("Escape")
        page.wait_for_timeout(450)

        # 화면에 보이는 모습
        for sec in ("columns", "issues"):
            page.eval_on_selector("#" + sec, "el => el.scrollIntoView({block: 'start'})")
            page.wait_for_timeout(900)
            page.screenshot(path=os.path.join(OUT, f"ikbiz-brief-slide-{name}-{sec}.png"))
        page.eval_on_selector("#columns", "el => el.scrollIntoView({block: 'start'})")
        page.wait_for_timeout(700)
        page.screenshot(path=os.path.join(OUT, f"ikbiz-brief-slide-{name}.png"))

        view["overflowX"] = page.evaluate("() => document.documentElement.scrollWidth - innerWidth")
        check(view["overflowX"] <= 0, f"[{name}] 가로 넘침 {view['overflowX']}px")
        check(not errors, f"[{name}] 콘솔 에러 {errors}")
        check(not bad, f"[{name}] 4xx/5xx {bad}")
        report[name] = view
        ctx.close()
    browser.close()

with open(os.path.join(OUT, "ikbiz-brief-slide.json"), "w", encoding="utf-8") as f:
    json.dump({"failures": failures, "views": report}, f, ensure_ascii=False, indent=1)

print(json.dumps({"failures": failures,
                  "summary": {k: {"cases": v["cases"], "overflowX": v["overflowX"],
                                  "counts": {kk: vv["start"]["count"] for kk, vv in v["sections"].items()}}
                              for k, v in report.items()}}, ensure_ascii=False, indent=1))
print("실패 %d건" % len(failures))
raise SystemExit(1 if failures else 0)
