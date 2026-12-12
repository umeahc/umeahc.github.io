#!/usr/bin/env python3
"""본문 줄바꿈·줄 끝 여백 측정 — 본문 텍스트 블록마다 줄별 오른쪽 끝 여백(잔여
공백)을 재서 어절 단위 keep-all 로 생기던 큰 여백이 사라졌는지 확인한다.

- 각 블록의 텍스트 줄 조각(Range.getClientRects)을 모아 줄별 오른쪽 끝을 구하고,
  마지막 줄(문단이 자연히 짧게 끝나는 줄)은 통계에서 뺀다.
- gap = 내용 상자 오른쪽 끝 − 그 줄의 오른쪽 끝(px). 작을수록 줄이 고르게 찼다.
- 한 블록 안에서 display:block 자식(tip 의 strong, h4 등)은 줄 계산에서 뺀다.

실행: python3 tools/verify_typography.py                 (라이브 점검)
      VERIFY_URL=http://127.0.0.1:8765/index.html?no_track=1 python3 tools/verify_typography.py
"""
import json
import os

from playwright.sync_api import sync_playwright

URL = os.environ.get("VERIFY_URL", "https://ikbiz.co.kr/?no_track=1")
TAG = os.environ.get("VERIFY_TAG", "live")
OUT = "/workspace/downloads"

TARGETS = [
    (".case-item p", "수행 사례 본문"),
    (".svc-panel-body p", "업무영역 본문 p"),
    (".svc-panel-body li", "업무영역 목록 li"),
    (".svc-panel-body .tip", "업무영역 tip"),
    (".profile-copy p", "회사소개 본문"),
    (".cred li span", "회사소개 자격 목록"),
    (".sec-head .desc", "섹션 소개문"),
    (".aside-note", "업무영역 각주"),
]
MODAL_TARGETS = [
    ("div#modal-body p", "칼럼 모달 p"),
    ("div#modal-body li", "칼럼 모달 li"),
    ("div#modal-body .lead", "칼럼 모달 lead"),
    ("div#modal-body .tip", "칼럼 모달 tip"),
]

MEASURE = """
(targets) => {
  const out = [];
  const isBlockLevel = (node, root) => {
    let el = node.parentElement;
    while (el && el !== root) {
      const d = getComputedStyle(el).display;
      if (!/^(inline|ruby|contents)/.test(d)) return true;
      el = el.parentElement;
    }
    return false;
  };
  for (const [sel, label] of targets) {
    const els = [...document.querySelectorAll(sel)].filter(e => e.getClientRects().length);
    const rows = [];
    for (const el of els) {
      const cs = getComputedStyle(el);
      const box = el.getBoundingClientRect();
      const right = box.right - parseFloat(cs.paddingRight) - parseFloat(cs.borderRightWidth || 0);
      const frags = [];
      const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
      let n;
      while ((n = w.nextNode())) {
        if (!n.nodeValue.trim()) continue;
        if (isBlockLevel(n, el)) continue;
        const r = document.createRange();
        r.selectNodeContents(n);
        for (const rect of r.getClientRects()) if (rect.width > 0) frags.push({top: rect.top, right: rect.right});
      }
      if (!frags.length) continue;
      const lines = new Map();
      for (const f of frags) {
        const k = Math.round(f.top * 2) / 2;
        const cur = lines.get(k);
        if (cur === undefined || f.right > cur) lines.set(k, f.right);
      }
      const tops = [...lines.keys()].sort((a, b) => a - b);
      const gaps = tops.slice(0, -1).map(k => +(right - lines.get(k)).toFixed(1));
      if (!gaps.length) continue;
      rows.push({
        text: el.textContent.trim().replace(/\\s+/g, ' ').slice(0, 26),
        width: Math.round(right - box.left),
        lines: tops.length,
        gaps,
        maxGap: Math.max(...gaps),
        avgGap: +(gaps.reduce((a, b) => a + b, 0) / gaps.length).toFixed(1),
      });
    }
    if (rows.length) out.push({label, sel, rows});
  }
  return out;
}
"""

VIEWS = [
    ("desktop", {"width": 1440, "height": 900}),
    ("mobile", {"width": 390, "height": 844}),
]


def report(name, viewport, data, overflow, errors):
    print(f"=== {name} {viewport['width']}px  가로넘침={overflow}px 콘솔에러={len(errors)}")
    for block in data:
        worst = max(block["rows"], key=lambda r: r["maxGap"])
        avg = sum(r["avgGap"] for r in block["rows"]) / len(block["rows"])
        print(
            f"  {block['label']:<14} n={len(block['rows']):>2} "
            f"평균여백={avg:6.1f}px  최악={worst['maxGap']:6.1f}px "
            f"({worst['text']}…)  gaps={worst['gaps']}"
        )
    if errors:
        print("  콘솔:", errors[:3])


def main() -> int:
    all_out = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for name, viewport in VIEWS:
            page = browser.new_page(viewport=viewport)
            errors = []
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(URL, wait_until="load")
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(800)
            page.evaluate("() => document.querySelector('.svc-tab')?.click()")
            page.wait_for_timeout(500)
            data = page.evaluate(MEASURE, TARGETS)
            overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")

            # 실무 칼럼 최신 글을 열어 모달 본문도 같은 잣대로 잰다
            page.click(".brief-card")
            page.wait_for_timeout(700)
            modal = page.evaluate(MEASURE, MODAL_TARGETS)
            modal_overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
            page.keyboard.press("Escape")
            page.wait_for_timeout(300)

            all_out[name] = {"page": data, "modal": modal, "overflow": overflow}
            report(name, viewport, data, overflow, [])
            print(f"  --- 모달 (가로넘침={modal_overflow}px)")
            for block in modal:
                worst = max(block["rows"], key=lambda r: r["maxGap"])
                avg = sum(r["avgGap"] for r in block["rows"]) / len(block["rows"])
                print(
                    f"  {block['label']:<14} n={len(block['rows']):>2} "
                    f"평균여백={avg:6.1f}px  최악={worst['maxGap']:6.1f}px gaps={worst['gaps']}"
                )
            if errors:
                print("  콘솔:", errors[:3])
            page.close()
        browser.close()
    path = os.path.join(OUT, f"ikbiz-typography-{TAG}.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(all_out, fh, ensure_ascii=False, indent=1)
    print("saved", path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
