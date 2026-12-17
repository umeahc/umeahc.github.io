#!/usr/bin/env python3
"""수행 사례 카드 검증 — 1440·1024·390에서 카드 12장의 제목/본문 높이·줄 수·넘침을 재고,
01번(벤처)·02번(이노비즈)·09번(뿌리기업)·12번(공공조달 상생협력) 문구와 분야 칩 숫자가
기대값과 같은지 확인한다. 카드 문구를 고칠 때 돌린다.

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
CASE02_P_TAIL = "기보 현장실사에 증빙 누락 없이 대응해 이노비즈 인증 심사를 최종 통과했습니다."
CASE02_CLIENT_TAIL = "(주)낭***** · 광주 남구 · 2026.12"
CASE09_H3 = "뿌리기업 확인으로 외국인근로자 추가고용 연계"
CASE09_CHIP = "기업인증 · 뿌리기업"
CASE09_CAT = "기업인증"
CASE09_P_TAIL = (
    "취득한 확인서로 외국인근로자(E-9) 20% 추가고용 한도와 "
    "숙련기능인력(E-7-4) 전환 기준까지 바로 연계했습니다."
)
CASE09_CLIENT = "(주)미**** · 광주 광산구 · 2026.11"
CASE12_H3 = "직접생산 미보유 기업의 조달 진입·상생협력 설계"
CASE12_CHIP = "공공조달 · 상생협력·MAS"
CASE12_CAT = "공공조달"
CASE12_CLIENT = "기***(주) · 전남 나주 · 2022.01"
CASE12_P_HEAD = "보차도용 콘크리트블록 특허를 보유했으나 자체 생산설비가 없는 기업을 대상으로"
CASE12_P_TAIL = "협력기업 연계 MAS 등록 절차까지 일괄 설계했습니다."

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

MEASURE = """() => {
  const cards = [...document.querySelectorAll('.case-item')];
  return cards.map((c, i) => {
    const h3 = c.querySelector('h3');
    const p = c.querySelector('p');
    const cl = c.querySelector('.case-client');
    const chip = c.querySelector('.chip');
    const lh = parseFloat(getComputedStyle(p).lineHeight);
    return {
      n: i + 1,
      h3: h3.textContent.trim(),
      p: p.textContent.trim(),
      client: cl ? cl.textContent.trim() : '',
      chip: chip ? chip.textContent.trim() : '',
      cat: c.getAttribute('data-cat') || '',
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


FILTER_EVAL = """
() => {
  const out = {};
  document.querySelectorAll('.case-filter').forEach(b => {
    const c = b.querySelector('[data-cat-count]');
    out[b.getAttribute('data-cat')] = {
      label: b.textContent.replace(/\\s+/g, ' ').trim(),
      count: c ? c.textContent.trim() : '',
      hidden: b.hidden,
    };
  });
  const vis = [...document.querySelectorAll('.case-item')].filter(
    el => !el.hasAttribute('hidden'));
  out.visible = vis.length;
  out.visibleNums = vis.map(el => el.querySelector('.case-num').textContent.trim());
  return out;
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
            c9 = cards[8]
            if c9["h3"] != CASE09_H3:
                failures.append(f"{name}: 09번 제목 불일치 — {c9['h3']!r}")
            if c9["chip"] != CASE09_CHIP:
                failures.append(f"{name}: 09번 분류칩 불일치 — {c9['chip']!r}")
            if c9["cat"] != CASE09_CAT:
                failures.append(f"{name}: 09번 data-cat 불일치 — {c9['cat']!r}")
            if not c9["p"].endswith(CASE09_P_TAIL):
                failures.append(f"{name}: 09번 본문 불일치 — {c9['p']!r}")
            if c9["client"] != CASE09_CLIENT:
                failures.append(f"{name}: 09번 업체표기 불일치 — {c9['client']!r}")
            if len(cards) != 12:
                failures.append(f"{name}: 카드 수 {len(cards)}장(12장 기대)")
            c12 = cards[11]
            if c12["h3"] != CASE12_H3:
                failures.append(f"{name}: 12번 제목 불일치 — {c12['h3']!r}")
            if c12["chip"] != CASE12_CHIP:
                failures.append(f"{name}: 12번 분류칩 불일치 — {c12['chip']!r}")
            if c12["cat"] != CASE12_CAT:
                failures.append(f"{name}: 12번 data-cat 불일치 — {c12['cat']!r}")
            if c12["client"] != CASE12_CLIENT:
                failures.append(f"{name}: 12번 업체표기 불일치 — {c12['client']!r}")
            if not (CASE12_P_HEAD in c12["p"] and c12["p"].endswith(CASE12_P_TAIL)):
                failures.append(f"{name}: 12번 본문 불일치 — {c12['p']!r}")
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
            filters = page.evaluate(FILTER_EVAL)
            if (
                filters["all"]["count"] != "12"
                or filters["기업인증"]["count"] != "4"
                or filters["공공조달"]["count"] != "2"
            ):
                failures.append(f"{name}: 분야 칩 숫자 불일치 — {filters}")
            page.click('button.case-filter[data-cat="기업인증"]')
            page.wait_for_timeout(400)
            cert = page.evaluate(FILTER_EVAL)
            if cert["visible"] != 4 or "09" not in cert["visibleNums"]:
                failures.append(f"{name}: 기업인증 필터에 09번 미포함 — {cert}")
            page.click('button.case-filter[data-cat="공공조달"]')
            page.wait_for_timeout(400)
            proc = page.evaluate(FILTER_EVAL)
            if proc["visible"] != 2 or "12" not in proc["visibleNums"]:
                failures.append(f"{name}: 공공조달 필터 2장(03·12) 아님 — {proc}")
            if "09" in proc["visibleNums"]:
                failures.append(f"{name}: 공공조달 필터에 09번이 남음 — {proc}")
            page.click('button.case-filter:has-text("전체")')
            page.wait_for_timeout(400)
            page.evaluate(
                "document.querySelector('#research').scrollIntoView({block:'center'})"
            )
            page.wait_for_timeout(700)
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
