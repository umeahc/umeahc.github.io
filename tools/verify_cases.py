#!/usr/bin/env python3
"""수행 사례 카드 검증 — 1440·1024·390에서 카드 10장의 제목/본문 높이·줄 수·넘침을 재고,
01번(벤처)·02번(이노비즈) 문구가 기대 문장과 같은지 확인한다. 카드 문구를 고칠 때 돌린다.

실행: LD_LIBRARY_PATH=/workspace/.cache/browserlibs/sysroot/usr/lib/x86_64-linux-gnu python3 tools/verify_cases.py
      VERIFY_URL=http://127.0.0.1:8765/index.html?no_track=1 python3 tools/verify_cases.py   (로컬 점검)
"""
import json
import os

from playwright.sync_api import sync_playwright

URL = os.environ.get("VERIFY_URL", "https://ikbiz.co.kr/?no_track=1&cb=cases1")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(os.path.dirname(os.path.dirname(ROOT)), "downloads")

CASE01_H3 = "자체 신청 탈락 후 재심사로 통과한 벤처 확인"
CASE01_P_HEAD = "회사 자체적으로 1차 신청을 진행했다가"
CASE01_P_TAIL = "재심사를 거쳐 2024년 12월 벤처기업 확인을 최종 통과했습니다."
CASE02_H3 = "자가진단 62항목·9주차 기록으로 이노비즈 통과"
CASE02_P_TAIL = "기보 현장실사에 증빙 누락 없이 대응해 2026년 12월 이노비즈 인증을 최종 통과했습니다."
CASE02_CLIENT_TAIL = "(주)낭***** · 광주 남구 · 2026.12"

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

MEASURE = """
() => {
  const cards = [...document.querySelectorAll('.case-item')];
  return cards.map((c, i) => {
    const h3 = c.querySelector('h3');
    const p = c.querySelector('p');
    const cl = c.querySelector('.case-client');
    const lh = parseFloat(getComputedStyle(p).lineHeight);
    return {
      n: i + 1,
      h3: h3.textContent.trim(),
      p: p.textContent.trim(),
      client: cl ? cl.textContent.trim() : '',
      h3H: Math.round(h3.offsetHeight),
      pH: Math.round(p.offsetHeight),
      pLines: Math.round(p.offsetHeight / lh),
      cardH: Math.round(c.offsetHeight),
      cardW: Math.round(c.offsetWidth),
      overflow: c.scrollHeight > c.clientHeight + 1,
    };
  });
}
"""


def main() -> int:
    failures = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for name, viewport, extra in VIEWS:
            page = browser.new_page(viewport=viewport, **extra)
            errors = []
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(URL, wait_until="load")
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(600)
            page.click('button.case-filter:has-text("전체")')
            page.wait_for_timeout(400)
            page.evaluate(
                "document.querySelector('#research').scrollIntoView({block:'center'})"
            )
            page.wait_for_timeout(900)

            cards = page.evaluate(MEASURE)
            c1 = cards[0]
            if c1["h3"] != CASE01_H3:
                failures.append(f"{name}: 01번 제목 불일치 — {c1['h3']!r}")
            if not (CASE01_P_HEAD in c1["p"] and c1["p"].endswith(CASE01_P_TAIL)):
                failures.append(f"{name}: 01번 본문 불일치 — {c1['p']!r}")
            c2 = cards[1]
            if c2["h3"] != CASE02_H3:
                failures.append(f"{name}: 02번 제목 불일치 — {c2['h3']!r}")
            if not c2["p"].endswith(CASE02_P_TAIL):
                failures.append(f"{name}: 02번 본문 불일치 — {c2['p']!r}")
            if c2["client"] != CASE02_CLIENT_TAIL:
                failures.append(f"{name}: 02번 업체표기 불일치 — {c2['client']!r}")
            for c in cards:
                if c["overflow"]:
                    failures.append(f"{name}: {c['n']}번 카드 내용 넘침")

            overflow_x = page.evaluate(
                "() => { const t = document.querySelector('.case-track');"
                " return t.scrollWidth - t.clientWidth - 0; }"
            )
            heights = sorted({c["cardH"] for c in cards})
            print(
                f"[{name}] {viewport['width']}x{viewport['height']} "
                f"cardW={c1['cardW']} cardH={c1['cardH']} pLines="
                f"{[c['pLines'] for c in cards]} h3H={[c['h3H'] for c in cards]} "
                f"heights={heights} console_errors={len(errors)}"
            )
            page.screenshot(
                path=os.path.join(OUT, f"ikbiz-case01-{name}.png"),
                clip=page.evaluate(
                    """() => { const r = document.querySelector('.case-carousel').getBoundingClientRect();
                        return {x: Math.max(0, r.x), y: Math.max(0, r.y),
                                width: Math.min(r.width, innerWidth),
                                height: Math.min(r.height, innerHeight - Math.max(0, r.y))}; }"""
                ),
            )
            if errors:
                failures.append(f"{name}: 콘솔 에러 {errors[:3]}")
            page.close()
        browser.close()

    print(json.dumps({"failures": failures}, ensure_ascii=False))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
