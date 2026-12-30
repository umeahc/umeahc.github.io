#!/usr/bin/env python3
"""실무 칼럼·동향 이슈 작성일자 표기 검증 (2026-12-30).

확인하는 것
  1) #columns·#issues 슬라이드 카드 12편 모두 작성일자(YYYY.MM.DD)를
     <time datetime="YYYY-MM-DD"> 로 갖고, 카드 밖으로 넘치거나 다른 요소와 겹치지 않는다.
  2) 전체 보기 아카이브의 12행 모두 같은 형식의 작성일자를 갖고 넘치지 않는다.
  3) 칼럼 1편·동향 이슈 1편의 본문 모달 상단 메타에 작성일자가 보이며,
     카테고리 칩과 겹치거나 가로로 넘치지 않는다.
  4) 1440·390에서 콘솔 에러·4xx/5xx·가로 넘침이 없다.
  5) 스크린샷 downloads/ikbiz-column-dates-{desktop,mobile}-{columns,issues,archive,modal-column,modal-issue}.png

실행:
  python3 -m http.server 8765 --bind 127.0.0.1 &   # documents/ilkwang-website 에서
  LD_LIBRARY_PATH=/workspace/.cache/browserlibs/sysroot/usr/lib/x86_64-linux-gnu \\
    VERIFY_URL=http://127.0.0.1:8765/index.html?no_track=1 python3 tools/verify_column_dates.py
"""
import json
import os

from playwright.sync_api import sync_playwright

URL = os.environ.get("VERIFY_URL", "http://127.0.0.1:8765/index.html?no_track=1")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("VERIFY_OUT", os.path.join(os.path.dirname(os.path.dirname(ROOT)), "downloads"))
os.makedirs(OUT, exist_ok=True)

EXPECTED = {
    # src: (kind, date, title)
    "col-11": ("issue", "2026-12-27", "2027년 달라지는 세법, 우리 회사에 뭐가 바뀌나"),
    "col-12": ("column", "2026-12-27", "2027년 조달청 비수도권 기업 우대 개편과 호남권 권역별 전략"),
    "col-9": ("issue", "2026-12-20", "가공할만한 중국 선전의 제조 경쟁력"),
    "col-10": ("column", "2026-12-20", "나라장터 종합쇼핑몰 원산지증명서 제도"),
    "col-7": ("issue", "2026-12-13", "광주 군공항 250만 평, 반도체 산단은 어디까지 왔나"),
    "col-8": ("issue", "2026-12-13", "2027년 중기부 예산 18조 2,869억 원, 어디에 실렸나"),
    "col-6": ("column", "2026-12-13", "2027년 연초 정책자금, 12월에 먼저 정리할 서류 순서"),
    "col-5": ("issue", "2026-12-13", "5극3특 성장엔진 사업화 지원, 컨소시엄 2년 최대 10억 원"),
    "col-3": ("column", "2026-12-09", "메인비즈 현장평가, 600점과 700점 사이에서 갈리는 것"),
    "col-4": ("column", "2026-12-09", "벤처나라·MAS 진입 전, 물품식별번호부터 정리하는 순서"),
    "col-1": ("column", "2026-12-09", "지방계약법 시행령 개정 이후, 소부장·뿌리기업이 확인할 두 개의 가점 표"),
    "col-2": ("column", "2026-12-09", "관급 납품 제조기업이 가족친화인증을 먼저 보는 이유"),
}
KIND_LABEL = {"column": "실무 칼럼", "issue": "동향 이슈"}

VIEWS = [
    ("desktop", {"width": 1440, "height": 1000}, {}),
    ("mobile", {"width": 390, "height": 844},
     {"has_touch": True, "is_mobile": True,
      "user_agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) "
                    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1"}),
]

CARD_STATE = """(gridId) => {
  const grid = document.getElementById(gridId);
  return [...grid.querySelectorAll('.brief-card')].map(card => {
    const d = card.querySelector('.brief-date');
    const t = d && d.querySelector('time');
    const r = el => { const b = el.getBoundingClientRect(); return {left:b.left, right:b.right, top:b.top, bottom:b.bottom, width:b.width, height:b.height}; };
    const top = card.querySelector('.brief-top');
    const title = card.querySelector('h3');
    const cs = getComputedStyle(d);
    return {
      src: card.getAttribute('data-src'),
      dateAttr: card.getAttribute('data-date'),
      title: title.textContent.trim(),
      dateText: d ? d.textContent.replace(/\\s+/g, ' ').trim() : '',
      dateTime: t ? t.getAttribute('datetime') : null,
      dateVisible: d ? cs.display !== 'none' && cs.visibility !== 'hidden' && r(d).width > 0 : false,
      card: r(card), date: d ? r(d) : null,
      top: top ? r(top) : null, titleBox: title ? r(title) : null,
      overflow: d ? d.scrollWidth - d.clientWidth : 0,
    };
  });
}"""

ARCHIVE_STATE = """() => {
  const panel = document.querySelector('.modal-panel');
  const r = el => { const b = el.getBoundingClientRect(); return {left:b.left, right:b.right, top:b.top, bottom:b.bottom, width:b.width, height:b.height}; };
  return {
    title: document.getElementById('modal-title').textContent.trim(),
    dateHidden: document.getElementById('modal-date').hidden,
    panelOverflow: panel.scrollWidth - panel.clientWidth,
    rows: [...document.querySelectorAll('.arch-row')].map(row => {
      const t = row.querySelector('.arch-date time');
      const d = row.querySelector('.arch-date');
      return {
        kind: row.querySelector('.arch-kind').textContent.trim(),
        cat: row.querySelector('.arch-cat').textContent.trim(),
        title: row.querySelector('.arch-title').textContent.trim(),
        dateText: d ? d.textContent.replace(/\\s+/g, ' ').trim() : '',
        dateTime: t ? t.getAttribute('datetime') : null,
        row: r(row), date: d ? r(d) : null,
        overflow: d ? d.scrollWidth - d.clientWidth : 0,
      };
    }),
  };
}"""

MODAL_STATE = """() => {
  const panel = document.querySelector('.modal-panel');
  const meta = document.querySelector('.modal-meta');
  const kicker = document.getElementById('modal-kicker');
  const d = document.getElementById('modal-date');
  const t = document.getElementById('modal-date-time');
  const r = el => { const b = el.getBoundingClientRect(); return {left:b.left, right:b.right, top:b.top, bottom:b.bottom, width:b.width, height:b.height}; };
  const dr = r(d), kr = r(kicker);
  return {
    title: document.getElementById('modal-title').textContent.trim(),
    open: !document.getElementById('modal').hasAttribute('hidden'),
    dateText: d.textContent.replace(/\\s+/g, ' ').trim(),
    dateTime: t.getAttribute('datetime'),
    dateHidden: d.hidden,
    meta: r(meta), kicker: kr, date: dr,
    sameLine: Math.abs((dr.top + dr.bottom) / 2 - (kr.top + kr.bottom) / 2) < 3,
    overlapsKicker: !(dr.right <= kr.left || dr.left >= kr.right || dr.bottom <= kr.top || dr.top >= kr.bottom),
    overflow: d.scrollWidth - d.clientWidth,
    panelOverflow: panel.scrollWidth - panel.clientWidth,
  };
}"""

failures = []
report = {}


def check(cond, msg):
    if not cond:
        failures.append(msg)


def want_date(iso):
    return "작성 " + iso.replace("-", ".")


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
        page.wait_for_timeout(900)
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(300)

        view = {"cards": {}, "archive": {}, "modal": {}}

        for sec in ("#columns", "#issues", "#research"):
            page.eval_on_selector(sec, "el => el.scrollIntoView({block: 'start'})")
            page.wait_for_timeout(1200)

        # 1) 슬라이드 카드 12편
        all_cards = []
        for kind, sec, grid in (("column", "#columns", "column-grid"), ("issue", "#issues", "issue-grid")):
            page.eval_on_selector(sec, "el => el.scrollIntoView({block: 'start'})")
            page.wait_for_timeout(450)
            cards = page.evaluate(CARD_STATE, grid)
            all_cards.extend(cards)
            view["cards"][kind] = cards
            for c in cards:
                exp = EXPECTED.get(c["src"])
                label = f"[{name}] {kind} {c['src']}"
                check(exp is not None, f"{label} 알 수 없는 src")
                if not exp:
                    continue
                iso = exp[1]
                check(c["title"] == exp[2], f"{label} 제목 불일치 {c['title']!r}")
                check(c["dateAttr"] == iso, f"{label} data-date {c['dateAttr']!r} (기대 {iso})")
                check(c["dateVisible"], f"{label} 작성일자 숨김")
                check(c["dateText"] == want_date(iso),
                      f"{label} 작성일자 문구 {c['dateText']!r} (기대 {want_date(iso)!r})")
                check(c["dateTime"] == iso, f"{label} time datetime {c['dateTime']!r} (기대 {iso})")
                if c["date"] and c["card"]:
                    check(c["date"]["left"] >= c["card"]["left"] - 0.5
                          and c["date"]["right"] <= c["card"]["right"] + 0.5,
                          f"[{name}] {c['src']} 작성일자 카드 밖으로 넘침 {c['date']} {c['card']}")
                    check(c["date"]["right"] - c["date"]["left"] <= c["date"]["width"] + 0.5,
                          f"[{name}] {c['src']} 작성일자 가로 넘침")
                    check(c["overflow"] <= 1, f"[{name}] {c['src']} 작성일자 내부 넘침 {c['overflow']}px")
                if c["date"] and c["top"]:
                    check(c["date"]["top"] >= c["top"]["bottom"] - 1,
                          f"[{name}] {c['src']} 작성일자가 상단 행과 겹침")
                if c["date"] and c["titleBox"]:
                    check(c["date"]["bottom"] <= c["titleBox"]["top"] + 1,
                          f"[{name}] {c['src']} 작성일자가 제목과 겹침")
            page.screenshot(path=os.path.join(OUT, f"ikbiz-column-dates-{name}-{kind}s.png"))

        check(len(all_cards) == 12, f"[{name}] 카드 {len(all_cards)}장 (기대 12)")
        check(sorted(c["src"] for c in all_cards) == sorted(EXPECTED), f"[{name}] 카드 src 12편 불일치")
        check(sorted(c["dateTime"] for c in all_cards) == sorted(v[1] for v in EXPECTED.values()),
              f"[{name}] 카드 작성일자 12편 불일치")

        # 2) 전체 보기 아카이브
        page.eval_on_selector("#columns", "el => el.scrollIntoView({block: 'start'})")
        page.wait_for_timeout(250)
        page.click("#columns .more-link")
        page.wait_for_timeout(900)
        page.eval_on_selector_all(".arch-filter", "els => els[0].click()")
        page.wait_for_timeout(450)
        arch = page.evaluate(ARCHIVE_STATE)
        view["archive"] = arch
        check(arch["title"] == "칼럼 아카이브", f"[{name}] 아카이브 제목 {arch['title']!r}")
        check(arch["dateHidden"] is True, f"[{name}] 아카이브에서 모달 작성일자가 보임")
        check(len(arch["rows"]) == 12, f"[{name}] 아카이브 {len(arch['rows'])}행 (기대 12)")
        check(arch["panelOverflow"] <= 0, f"[{name}] 아카이브 가로 넘침 {arch['panelOverflow']}px")
        seen = set()
        for row in arch["rows"]:
            match = next((src for src, exp in EXPECTED.items()
                          if exp[2] == row["title"]), None)
            check(match is not None, f"[{name}] 아카이브 알 수 없는 글 {row['title']!r}")
            if not match:
                continue
            seen.add(match)
            kind, iso, title = EXPECTED[match]
            check(row["kind"] == KIND_LABEL[kind], f"[{name}] 아카이브 {match} 분류 {row['kind']!r}")
            check(row["dateText"] == want_date(iso),
                  f"[{name}] 아카이브 {match} 작성일자 {row['dateText']!r} (기대 {want_date(iso)!r})")
            check(row["dateTime"] == iso, f"[{name}] 아카이브 {match} datetime {row['dateTime']!r}")
            check(row["overflow"] <= 1, f"[{name}] 아카이브 {match} 작성일자 내부 넘침")
            if row["date"] and row["row"]:
                check(row["date"]["left"] >= row["row"]["left"] - 0.5
                      and row["date"]["right"] <= row["row"]["right"] + 0.5,
                      f"[{name}] 아카이브 {match} 작성일자 행 밖으로 넘침")
        check(seen == set(EXPECTED), f"[{name}] 아카이브에 빠진 글 {sorted(set(EXPECTED) - seen)}")
        page.screenshot(path=os.path.join(OUT, f"ikbiz-column-dates-{name}-archive.png"))

        # 실무 칼럼 필터에서도 작성일자 확인
        page.eval_on_selector_all(".arch-filter", "els => els[1].click()")
        page.wait_for_timeout(450)
        arch_col = page.evaluate(ARCHIVE_STATE)
        check(len(arch_col["rows"]) == 7, f"[{name}] 실무 칼럼 필터 {len(arch_col['rows'])}행")
        check(all(r["dateTime"] and r["dateText"].startswith("작성 2026.") for r in arch_col["rows"]),
              f"[{name}] 실무 칼럼 필터 작성일자 누락")
        page.screenshot(path=os.path.join(OUT, f"ikbiz-column-dates-{name}-archive-column.png"))
        page.keyboard.press("Escape")
        page.wait_for_timeout(450)

        # 3) 본문 모달 — 실무 칼럼 1편(첫 카드) · 동향 이슈 1편(첫 카드)
        for kind, sec, src, iso in (("column", "#columns", "col-12", "2026-12-27"),
                                    ("issue", "#issues", "col-11", "2026-12-27")):
            page.eval_on_selector(sec, "el => el.scrollIntoView({block: 'start'})")
            page.wait_for_timeout(300)
            page.eval_on_selector(f'{sec} .brief-card[data-src="{src}"]', "el => el.click()")
            page.wait_for_timeout(900)
            m = page.evaluate(MODAL_STATE)
            view["modal"][kind] = m
            check(m["open"], f"[{name}] {kind} 모달 열리지 않음")
            check(m["title"] == EXPECTED[src][2], f"[{name}] {kind} 모달 제목 {m['title']!r}")
            check(m["dateHidden"] is False, f"[{name}] {kind} 모달 작성일자 숨김")
            check(m["dateText"] == want_date(iso),
                  f"[{name}] {kind} 모달 작성일자 {m['dateText']!r} (기대 {want_date(iso)!r})")
            check(m["dateTime"] == iso, f"[{name}] {kind} 모달 datetime {m['dateTime']!r}")
            check(not m["overlapsKicker"], f"[{name}] {kind} 모달 카테고리와 작성일자 겹침")
            check(m["sameLine"], f"[{name}] {kind} 모달 카테고리·작성일자 줄바꿈")
            check(m["overflow"] <= 1, f"[{name}] {kind} 모달 작성일자 내부 넘침")
            check(m["panelOverflow"] <= 0, f"[{name}] {kind} 모달 가로 넘침 {m['panelOverflow']}px")
            if m["date"] and m["meta"]:
                check(m["date"]["right"] <= m["meta"]["right"] + 0.5,
                      f"[{name}] {kind} 모달 작성일자 메타 영역 밖으로 넘침")
            page.screenshot(path=os.path.join(OUT, f"ikbiz-column-dates-{name}-modal-{kind}.png"))
            page.keyboard.press("Escape")
            page.wait_for_timeout(450)

        view["overflowX"] = page.evaluate("() => document.documentElement.scrollWidth - innerWidth")
        view["errors"] = errors
        view["bad"] = bad
        check(view["overflowX"] <= 0, f"[{name}] 가로 넘침 {view['overflowX']}px")
        check(not errors, f"[{name}] 콘솔 에러 {errors}")
        check(not bad, f"[{name}] 4xx/5xx {bad}")
        report[name] = view
        ctx.close()
    browser.close()

with open(os.path.join(OUT, "ikbiz-column-dates.json"), "w", encoding="utf-8") as f:
    json.dump({"failures": failures, "views": report}, f, ensure_ascii=False, indent=1)

summary = {}
for name, view in report.items():
    summary[name] = {
        "cards": {k: len(v) for k, v in view["cards"].items()},
        "cardDates": {k: [c["dateText"] for c in v] for k, v in view["cards"].items()},
        "archiveRows": len(view["archive"]["rows"]),
        "archiveDates": [r["dateText"] for r in view["archive"]["rows"]],
        "modal": {k: {"date": v["dateText"], "sameLine": v["sameLine"],
                      "overlaps": v["overlapsKicker"]} for k, v in view["modal"].items()},
        "overflowX": view["overflowX"],
    }
print(json.dumps({"failures": failures, "summary": summary}, ensure_ascii=False, indent=1))
print("실패 %d건" % len(failures))
raise SystemExit(1 if failures else 0)
