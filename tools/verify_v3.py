#!/usr/bin/env python3
"""v3 개선(히어로 하단 바·문의 폼 안심 문구·실무 차별점 문구) 라이브 검증.

확인하는 것
  1) 데스크톱 1440×900 / 모바일 390×844 — 히어로 전체·문의 섹션 스크린샷
     (downloads/ikbiz-hero-v3.png, ikbiz-contact-v3.png, ikbiz-hero-mobile-v3.png, ikbiz-contact-mobile-v3.png)
  2) 콘솔 에러 0, 4xx/5xx 0, 가로 넘침 0px
  3) 히어로 하단 바 3칸 — '전문·평가위원' 중복이 사라지고 '첫 상담' 혜택 문구가 들어갔는지,
     1440·390에서 각 칸이 한 줄로 정리되는지
     (히어로 보조문구 .hero-copy .sub는 2026-12-11 캡틴 지시로 이전 버전
      "기업 현장에 필요한 다섯 영역을 아우르는 …체계적으로 정리해 드립니다."로 복원했다)
  4) 문의 폼 안심 문구(.form-promise) 4항목 노출, 모바일에서 항목 중간 줄바꿈 없음
  5) 문의 폼 기능 — 빈 제출 시 안내 문구, 정상 제출 시(전송은 가로채 가짜 성공) 접수 화면 전환

실행:
  LD_LIBRARY_PATH=/workspace/.cache/browserlibs/sysroot/usr/lib/x86_64-linux-gnu \\
    python3 tools/verify_v3.py
  BASE_URL=http://127.0.0.1:8765 python3 tools/verify_v3.py
"""
import json
import os

from playwright.sync_api import sync_playwright

BASE = os.environ.get("BASE_URL", "https://ikbiz.co.kr").rstrip("/")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("VERIFY_OUT", os.path.join(os.path.dirname(os.path.dirname(ROOT)), "downloads"))
os.makedirs(OUT, exist_ok=True)

VIEWS = [
    ("desktop", {"width": 1440, "height": 900}, {}, "ikbiz-hero-v3.png", "ikbiz-contact-v3.png"),
    (
        "mobile",
        {"width": 390, "height": 844},
        {
            "has_touch": True,
            "is_mobile": True,
            "user_agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1",
        },
        "ikbiz-hero-mobile-v3.png",
        "ikbiz-contact-mobile-v3.png",
    ),
]

MEASURE = """() => {
  const range = (el) => {
    const r = document.createRange(); r.selectNodeContents(el);
    const lines = [];
    [...r.getClientRects()].filter(x => x.width > 1).forEach(x => {
      const k = Math.round(x.top);
      const last = lines.find(l => Math.abs(l.top - k) <= 4);
      if (last) last.w += Math.round(x.width);
      else lines.push({top: k, w: Math.round(x.width)});
    });
    return lines;
  };
  const facts = [...document.querySelectorAll('.hero-facts > div')].map(d => {
    const node = [...d.childNodes].find(n => n.nodeType === 3 && n.textContent.trim());
    const span = d.querySelector('span');
    return {
      label: span ? span.textContent.trim() : '',
      text: node ? node.textContent.trim() : '',
      textLines: node ? range(node).length : 0,
      box: Math.round(d.getBoundingClientRect().width),
      scrollW: d.scrollWidth,
    };
  });
  const prom = document.querySelector('.form-promise');
  const items = prom ? [...prom.children].map(li => ({
    text: li.textContent.trim(),
    h: Math.round(li.getBoundingClientRect().height),
  })) : [];
  const hero = document.querySelector('.hero');
  return {
    facts,
    factBarH: Math.round(document.querySelector('.hero-facts').getBoundingClientRect().height),
    heroH: Math.round(hero.getBoundingClientRect().height),
    vh: innerHeight,
    eyebrow: document.querySelector('.hero .sub').innerText.replace(/\\s+/g, ' ').trim(),
    servicesDesc: document.querySelector('#services .desc').innerText.replace(/\\s+/g, ' ').trim(),
    asideNote: document.querySelector('.aside-note').innerText.replace(/\\s+/g, ' ').trim(),
    subLines: range(document.querySelector('.hero .sub')).length,
    promiseItems: items,
    promiseRows: prom ? new Set([...prom.children].map(li => Math.round(li.getBoundingClientRect().top))).size : 0,
    docOverflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth,
  };
}"""

fails = []


def check(ok, label, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + label + ("" if not detail else "  " + detail))
    if not ok:
        fails.append(label)


report = {}
shots = []

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-sandbox", "--disable-gpu", "--force-color-profile=srgb"])
    for name, viewport, extra, hero_shot, contact_shot in VIEWS:
        ctx = browser.new_context(viewport=viewport, device_scale_factor=2, **extra)
        page = ctx.new_page()
        errors, bad = [], []
        page.on("console", lambda m: errors.append("console: " + m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
        page.on("response", lambda r: bad.append(f"{r.status} {r.url}") if r.status >= 400 else None)

        page.goto(BASE + "/?no_track=1&cb=v3", wait_until="load", timeout=60000)
        page.wait_for_timeout(1600)
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(600)

        info = page.evaluate(MEASURE)
        info["consoleErrors"] = errors
        info["badResponses"] = bad
        report[name] = info

        print(f"\n[{name}] {viewport['width']}x{viewport['height']}  {BASE}/?no_track=1")
        check(not errors, "콘솔 에러 0", str(errors[:3]))
        check(not bad, "4xx/5xx 0", str(bad[:3]))
        check(info["docOverflowX"] <= 0, "가로 넘침 0px", f"{info['docOverflowX']}px")

        facts = info["facts"]
        check(len(facts) == 3, "히어로 하단 바 3칸", json.dumps([f["label"] for f in facts], ensure_ascii=False))
        check(all("전문·평가위원" not in f["text"] for f in facts), "중복 칸(전문·평가위원) 제거")
        check(facts[1]["label"] == "첫 상담" and "당일~익일 회신" in facts[1]["text"],
              "2번째 칸이 첫 상담 혜택 문구", f"{facts[1]['label']}: {facts[1]['text']}")
        if name == "desktop":
            check(all(f["textLines"] == 1 for f in facts), "1440 — 세 칸 모두 본문 1줄",
                  str([f["textLines"] for f in facts]))
            check(max(len(f["text"]) for f in facts) - min(len(f["text"]) for f in facts) <= 8,
                  "1440 — 세 칸 글자수 균형(편차 8자 이내)",
                  str([len(f["text"]) for f in facts]))
        else:
            check(all(f["scrollW"] <= f["box"] + 1 for f in facts), "390 — 칸 안에서 잘리지 않음",
                  str([(f["scrollW"], f["box"]) for f in facts]))
            check(all(f["textLines"] == 1 for f in facts), "390 — 세 칸 모두 본문 1줄",
                  str([f["textLines"] for f in facts]))

        check(info["promiseItems"] and len(info["promiseItems"]) == 4, "문의 폼 안심 문구 4항목",
              json.dumps([i["text"] for i in info["promiseItems"]], ensure_ascii=False))
        check(all(i["h"] <= 20 for i in info["promiseItems"]), "안심 문구 항목 중간 줄바꿈 없음",
              str([i["h"] for i in info["promiseItems"]]))
        check("다섯 영역을 아우르는" in info["eyebrow"] and "체계적으로 정리해 드립니다" in info["eyebrow"],
              "히어로 보조문구가 이전 버전으로 복원됨", info["eyebrow"][:60] + "…")
        check("원문에서 확인" in info["servicesDesc"], "업무영역 소개에 실무 흐름", info["servicesDesc"][:50] + "…")

        # ── 히어로 전체 ────────────────────────────────────────────────
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(1400)  # 첫 등장 애니메이션 종료
        hero_path = os.path.join(OUT, hero_shot)
        page.locator(".hero").screenshot(path=hero_path)
        shots.append(hero_path)

        # ── 문의 폼 기능 ──────────────────────────────────────────────
        page.evaluate("""() => {
            const sec = document.querySelector('#contact');
            const hd = document.querySelector('header');
            window.scrollTo(0, sec.getBoundingClientRect().top + window.scrollY - (hd ? hd.getBoundingClientRect().height : 0) - 12);
        }""")
        page.wait_for_timeout(1500)

        # 빈 제출 → 안내 문구
        page.locator("#send-btn").click()
        page.wait_for_timeout(400)
        status = page.locator("#form-status").inner_text().strip()
        check("적어 주십시오" in status, "빈 제출 시 안내 문구", status)
        check(page.locator("#form-fields").is_visible(), "빈 제출 시 폼 유지")

        # 정상 제출 — 실제 전송은 가로채 성공 응답으로 바꾼다(메일 발송 없음)
        sent = {}

        def handle(route):
            sent["body"] = route.request.post_data
            route.fulfill(status=200, content_type="application/json",
                          body=json.dumps({"success": True}))

        page.route("**/api.staticforms.dev/submit", handle)
        page.fill("#f-company", "검증용")
        page.fill("#f-name", "물결")
        page.fill("#f-phone", "010-0000-0000")
        page.select_option("#f-area", index=1)
        page.fill("#f-message", "v3 배포 검증 — 실제 발송 없음")
        page.locator("#send-btn").click()
        page.wait_for_timeout(1200)
        check(bool(sent.get("body")), "제출 요청에 문의 데이터가 실림",
              (sent.get("body") or "")[:80])
        check("검증용" in (sent.get("body") or ""), "전송 본문에 업체명 포함")
        done_visible = page.locator("#form-done").is_visible()
        check(done_visible, "정상 제출 시 접수 화면 전환")
        check(not page.locator("#form-fields").is_visible(), "접수 뒤 폼 숨김")

        # 「새 문의 작성」으로 되돌아오면 안심 문구도 함께 돌아와야 한다
        if done_visible:
            page.locator("#form-again").click()
            page.wait_for_timeout(500)
            check(page.locator(".form-promise").is_visible(), "새 문의 작성 시 안심 문구 복귀")

        # ── 문의 섹션 ────────────────────────────────────────────────
        page.wait_for_timeout(400)
        page.evaluate("document.activeElement && document.activeElement.blur()")
        hide_header = None
        if name == "mobile":
            # 섹션이 뷰포트보다 길어 픽스처 캡처 시 고정 헤더가 중간에 겹친다 — 캡처하는 동안만 숨긴다
            hide_header = page.add_style_tag(content="header { display: none !important; }")
            page.wait_for_timeout(300)
        contact_path = os.path.join(OUT, contact_shot)
        page.locator("#contact").screenshot(path=contact_path)
        if hide_header:
            hide_header.evaluate("el => el.remove()")
        shots.append(contact_path)
        ctx.close()
    browser.close()

print("\n결과:", "전부 통과" if not fails else f"{len(fails)}건 실패 — {fails}")
print("캡처:", ", ".join(shots))
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk in
                      ("facts", "factBarH", "heroH", "vh", "subLines", "promiseRows", "docOverflowX")}
                  for k, v in report.items()}, ensure_ascii=False, indent=1))
