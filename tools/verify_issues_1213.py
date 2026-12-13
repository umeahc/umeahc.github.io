#!/usr/bin/env python3
"""2026-12-13 동향 이슈 02편 확장 검증 — 광주 반도체(col-7)·중기부 예산(col-8) 카드/아카이브/모달.

확인하는 것
  1) 동향 이슈 2열: 01번 col-7(광주 반도체), 02번 col-8(중기부 예산)
  2) 실무 칼럼 2열: 01번 col-6(정책자금), 02번 col-3(메인비즈)
  3) 전체 편수 — 실무 칼럼 5, 동향 이슈 3
  4) 아카이브 필터 라벨과 동향 이슈 3편 순서(col-7, col-8, col-5)
  5) 새 글 모달 — 제목 줄 수·본문 렌더·스크롤
  6) 콘솔 에러 0, 4xx/5xx 0, 가로 넘침 0
  7) 스크린샷 downloads/ikbiz-20261213-issues-semicon.png, ikbiz-20261213-modal-semicon.png

실행:
  LD_LIBRARY_PATH=/workspace/.cache/browserlibs/sysroot/usr/lib/x86_64-linux-gnu \\
    VERIFY_URL=http://127.0.0.1:8765/index.html?no_track=1 python3 tools/verify_issues_1213.py
"""
import json
import os

from playwright.sync_api import sync_playwright

URL = os.environ.get("VERIFY_URL", "http://127.0.0.1:8765/index.html?no_track=1")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("VERIFY_OUT", os.path.join(os.path.dirname(os.path.dirname(ROOT)), "downloads"))
os.makedirs(OUT, exist_ok=True)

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

EXPECT = {
    "issue": [
        ("동향 이슈 01 · 지역·산업", "광주 군공항 250만 평, 반도체 산단은 어디까지 왔나"),
        ("동향 이슈 02 · 정책·예산", "2027년 중기부 예산 18조 2,869억 원, 어디에 실렸나"),
    ],
    "column": [
        ("실무 칼럼 01 · 정책자금", "2027년 연초 정책자금, 12월에 먼저 정리할 서류 순서"),
        ("실무 칼럼 02 · 기업인증", "메인비즈 현장평가, 600점과 700점 사이에서 갈리는 것"),
    ],
}

failures = []
result = {}


def check(cond, msg):
    if not cond:
        failures.append(msg)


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
        page.wait_for_timeout(1200)
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(300)

        info = page.evaluate(
            """() => {
            const grid = (id) => [...document.querySelectorAll('#' + id + ' .brief-card')].map(c => {
              const h3 = c.querySelector('h3');
              const cs = getComputedStyle(h3);
              const lh = parseFloat(cs.lineHeight) || 0;
              return {
                kicker: c.getAttribute('data-kicker'),
                title: h3.textContent.trim(),
                src: c.getAttribute('data-src'),
                h3lines: lh ? Math.round(h3.getBoundingClientRect().height / lh) : null,
                oneLines: (() => {
                  const o = c.querySelector('.one-line');
                  const s = getComputedStyle(o);
                  const l = parseFloat(s.lineHeight) || 0;
                  return l ? Math.round(o.getBoundingClientRect().height / l) : null;
                })(),
                cardH: Math.round(c.getBoundingClientRect().height),
                gridH: Math.round(c.closest('.brief-grid').getBoundingClientRect().height)
              };
            });
            const counts = {};
            document.querySelectorAll('[data-count]').forEach(el => counts[el.getAttribute('data-count')] = el.textContent.trim());
            return {
              issue: grid('issue-grid'),
              column: grid('column-grid'),
              counts,
              total: window.__cols ? window.__cols.length : null,
              overflowX: document.documentElement.scrollWidth - innerWidth
            };
            }"""
        )
        # grid row alignment separately (avoid the typo hack above)
        row = page.evaluate(
            """() => ['column-grid','issue-grid'].map(id => {
              const g = document.getElementById(id);
              const kids = [...g.children].map(c => c.getBoundingClientRect());
              return {id, sameRow: kids.length > 1 ? Math.abs(kids[0].y - kids[1].y) < 2 : null,
                      h0: kids[0] ? Math.round(kids[0].height) : null, h1: kids[1] ? Math.round(kids[1].height) : null};
            })"""
        )
        result[name] = {"sections": info, "rows": row, "errors": errors, "bad": bad}

        for kind in ("issue", "column"):
            cards = info[kind]
            check(len(cards) == 2, f"[{name}] {kind} 카드 수 {len(cards)} != 2")
            for got, (kicker, title) in zip(cards, EXPECT[kind]):
                check(got["kicker"] == kicker, f"[{name}] {kind} kicker {got['kicker']!r} != {kicker!r}")
                check(got["title"] == title, f"[{name}] {kind} title {got['title']!r} != {title!r}")
                check(got["h3lines"] and got["h3lines"] <= 2, f"[{name}] {title[:16]} 카드 제목 {got['h3lines']}줄")

        check(info["counts"].get("column") == "5", f"[{name}] 실무 칼럼 편수 {info['counts'].get('column')}")
        check(info["counts"].get("issue") == "3", f"[{name}] 동향 이슈 편수 {info['counts'].get('issue')}")
        check(info["overflowX"] <= 0, f"[{name}] 가로 넘침 {info['overflowX']}px")
        check(not errors, f"[{name}] 콘솔 에러 {errors}")
        check(not bad, f"[{name}] 4xx/5xx {bad}")

        for r in row:
            check(r["sameRow"] is not False, f"[{name}] {r['id']} 두 카드가 같은 줄에 있지 않음")

        # 동향 이슈 섹션 스크린샷
        page.eval_on_selector("#issues", "el => el.scrollIntoView({block:'start'})")
        page.wait_for_timeout(4200)
        shot = os.path.join(OUT, "ikbiz-20261213-issues-semicon.png" if name == "desktop"
                            else "ikbiz-20261213-issues-semicon-mobile.png")
        page.locator("#issues").screenshot(path=shot)

        # 아카이브 — 동향 이슈 필터
        page.click("[data-archive='issue']")
        page.wait_for_timeout(500)
        arch = page.evaluate(
            """() => {
            const filters = [...document.querySelectorAll('.arch-filter')].map(b => b.textContent.trim());
            const rows = [...document.querySelectorAll('.arch-row')].map(r => ({
              title: r.querySelector('.arch-title').textContent.trim(),
              meta: r.querySelector('.arch-meta') ? r.querySelector('.arch-meta').textContent.trim() : ''
            }));
            const mTitle = document.querySelector('#modal .modal-title, dialog#modal .modal-title');
            return {filters, rows};
            }"""
        )
        result[name]["archive"] = arch
        check(arch["filters"] == ["전체 8", "실무 칼럼 5", "동향 이슈 3"], f"[{name}] 아카이브 필터 {arch['filters']}")
        check(
            [r["title"] for r in arch["rows"]]
            == [
                "광주 군공항 250만 평, 반도체 산단은 어디까지 왔나",
                "2027년 중기부 예산 18조 2,869억 원, 어디에 실렸나",
                "5극3특 성장엔진 사업화 지원, 컨소시엄 2년 최대 10억 원",
            ],
            f"[{name}] 아카이브 동향 이슈 순서 {[r['title'] for r in arch['rows']]}",
        )

        # 모달 — 01번 광주 반도체
        page.keyboard.press("Escape")
        page.wait_for_timeout(400)
        page.eval_on_selector("#issues", "el => el.scrollIntoView({block:'start'})")
        page.wait_for_timeout(300)
        page.click("#issue-grid .brief-card:nth-child(1)")
        page.wait_for_timeout(700)
        modal = page.evaluate(
            """() => {
            const d = document.getElementById('modal');
            const title = document.getElementById('modal-title');
            const ts = getComputedStyle(title);
            const lh = parseFloat(ts.lineHeight) || 0;
            return {
              open: !d.hasAttribute('hidden'),
              kicker: d.querySelector('.modal-kicker').textContent.trim(),
              title: document.getElementById('modal-title').textContent.trim(),
              titleLines: lh ? Math.round(title.getBoundingClientRect().height / lh) : null,
              sub: d.querySelector('.modal-sub').textContent.trim(),
              h4: [...d.querySelectorAll('.modal-body h4')].map(h => h.textContent.trim()),
              paras: d.querySelectorAll('.modal-body p').length,
              chars: d.querySelector('.modal-body').textContent.replace(/\s+/g, ' ').trim().length,
              bodyH: Math.round(d.querySelector('.modal-body').getBoundingClientRect().height),
              aligns: [...new Set([...d.querySelectorAll('.modal-body p')].map(p => getComputedStyle(p).textAlign))]
            };
            }"""
        )
        result[name]["modal"] = modal
        check(modal["open"], f"[{name}] 모달이 열리지 않음")
        check(modal["kicker"].startswith("동향 이슈 01"), f"[{name}] 모달 kicker {modal['kicker']}")
        check(modal["titleLines"] and modal["titleLines"] <= 2, f"[{name}] 모달 제목 {modal['titleLines']}줄")
        check(2350 <= modal["chars"] <= 2500, f"[{name}] 본문 글자수 {modal['chars']}")
        check(len(modal["h4"]) == 5, f"[{name}] 소제목 {len(modal['h4'])}개")
        check(modal["aligns"] == ["justify"], f"[{name}] 본문 정렬 {modal['aligns']}")
        page.screenshot(path=os.path.join(OUT, "ikbiz-20261213-modal-semicon.png" if name == "desktop"
                            else "ikbiz-20261213-modal-semicon-mobile.png"))

        # 모달 — 02번 중기부 예산도 확인
        page.keyboard.press("Escape")
        page.wait_for_timeout(400)
        page.click("#issue-grid .brief-card:nth-child(2)")
        page.wait_for_timeout(600)
        modal2 = page.evaluate(
            """() => {
            const d = document.getElementById('modal');
            const title = document.getElementById('modal-title');
            const lh = parseFloat(getComputedStyle(title).lineHeight) || 0;
            return {kicker: d.querySelector('.modal-kicker').textContent.trim(),
                    title: document.getElementById('modal-title').textContent.trim(),
                    titleLines: lh ? Math.round(title.getBoundingClientRect().height / lh) : null,
                    chars: d.querySelector('.modal-body').textContent.replace(/\s+/g, ' ').trim().length,
                    h4: d.querySelectorAll('.modal-body h4').length};
            }"""
        )
        result[name]["modal2"] = modal2
        check(modal2["kicker"].startswith("동향 이슈 02"), f"[{name}] 02번 모달 kicker {modal2['kicker']}")
        check(modal2["titleLines"] and modal2["titleLines"] <= 2, f"[{name}] 02번 모달 제목 {modal2['titleLines']}줄")
        check(2300 <= modal2["chars"] <= 2450, f"[{name}] 02번 본문 글자수 {modal2['chars']}")

        ctx.close()
    browser.close()

print(json.dumps(result, ensure_ascii=False, indent=1)[:6000])
print("\n=== 실패", len(failures))
for f in failures:
    print(" -", f)
