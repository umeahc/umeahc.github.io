#!/usr/bin/env python3
"""푸터 로고 이스터에그(물상 그림) 검증.

확인하는 것
  1) 처음 페이지를 열 때 `assets/mulsang-art.webp` 요청 0건 (누를 때만 불러온다)
  2) 초기 로드 콘솔 에러 0건, 4xx/5xx 0건, 가로 넘침 0px (데스크톱 1440 / 모바일 390)
  3) 푸터 로고 클릭 → 그림이 뜨고 전환(2.4s, 배경 딤드 1.1s) 완료 뒤 스크린샷
  4) 오버레이 안에 글자(문구)가 없음, 이미지 크기 max-width 320px / 76vw 이하
  5) 2026-12-11 캡틴 지시대로 금빛 윤광 스윕·숨결 글로우가 없음
     (.egg-sheen·.egg-glow 요소 미존재, 그림 카드에 CSS 애니메이션 0건, 전환만 2.2/2.4s)
  5-1) 2026-12-12 캡틴 지시 `천천히 좀더 은은하게` — 전환 초·중반에 그림이 아직
     반투명·흐림 상태로 남아 있는지(빠르게 튀어오르지 않는지) 확인
  6) Esc 로 닫힘, 다시 열어 배경 클릭으로 닫힘, 이미지는 두 번째 열 때 재요청 없음(캐시)
  7) prefers-reduced-motion: reduce 에서도 추가 연출 없이 같은 정적 등장

실행:
  LD_LIBRARY_PATH=/workspace/.cache/browserlibs/sysroot/usr/lib/x86_64-linux-gnu \\
    python3 tools/verify_easter_egg.py
  BASE_URL=http://localhost:8765 python3 tools/verify_easter_egg.py   # 로컬 미리보기
"""
import os
import sys

from playwright.sync_api import sync_playwright

BASE = os.environ.get("BASE_URL", "https://ikbiz.co.kr").rstrip("/")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("VERIFY_OUT", os.path.join(os.path.dirname(os.path.dirname(ROOT)), "downloads"))
SHOT_PREFIX = os.environ.get("SHOT_PREFIX", "ikbiz-easter-egg")
os.makedirs(OUT, exist_ok=True)

VIEWS = [("desktop", 1440, 900), ("mobile", 390, 844)]
ART = "mulsang-art.webp"
EGG_VERSION = "v=20261211v3"

STATE_JS = """() => {
  const fig = document.querySelector('.egg-figure');
  const figCss = getComputedStyle(fig);
  const veilCss = getComputedStyle(document.querySelector('.egg-veil'));
  return {
    sheen: !!document.querySelector('.egg-sheen'),
    glow: !!document.querySelector('.egg-glow'),
    figAnims: fig.getAnimations({subtree: true}).map(a => a.animationName || 'transition'),
    transitionMs: figCss.transitionDuration,
    veilMs: veilCss.transitionDuration,
    opacity: parseFloat(figCss.opacity),
    filter: figCss.filter,
    src: (document.getElementById('egg-art').getAttribute('src') || '')
  };
}"""

fails = []


def check(ok, label, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + label + ("" if not detail else "  " + detail))
    if not ok:
        fails.append(label)


def open_page(pw, name, w, h, reduced=False):
    browser = pw.chromium.launch(args=["--force-device-scale-factor=1"])
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2,
                              is_mobile=(name == "mobile"), has_touch=(name == "mobile"),
                              reduced_motion="reduce" if reduced else "no-preference")
    return browser, ctx, ctx.new_page()


def run(pw, name, w, h):
    print(f"\n[{name}] {w}x{h}  {BASE}/?no_track=1")
    browser, ctx, page = open_page(pw, name, w, h)

    errors, bad, art_reqs = [], [], []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("response", lambda r: bad.append(f"{r.status} {r.url}") if r.status >= 400 else None)
    page.on("request", lambda r: art_reqs.append(r.url) if ART in r.url else None)

    page.goto(f"{BASE}/?no_track=1", wait_until="load")
    page.wait_for_timeout(1200)

    # 1) 초기 로드에서 그림 요청 없음
    check(len(art_reqs) == 0, "초기 로드에 물상 그림 요청 0건", f"({len(art_reqs)}건)")
    # 2) 콘솔 에러·4xx/5xx·가로 넘침
    check(not errors, "콘솔 에러 0건", str(errors[:3]))
    check(not bad, "4xx/5xx 0건", str(bad[:3]))
    overflow = page.evaluate("() => Math.max(0, document.documentElement.scrollWidth - window.innerWidth)")
    check(overflow == 0, "가로 넘침 0px", f"({overflow}px)")

    # 3) 로고 클릭 → 그림
    page.eval_on_selector("#foot-egg", "el => el.scrollIntoView({block: 'center'})")
    page.wait_for_timeout(400)
    page.click("#foot-egg")
    page.wait_for_selector(".egg-figure.is-shown", state="visible", timeout=6000)

    # 3-1) 전환 시작 직후 상태 — 스윕·글로우가 없어야 한다
    page.wait_for_timeout(150)
    early = page.evaluate(STATE_JS)
    check(not early["sheen"] and not early["glow"], "스윕·글로우 레이어 없음",
          f"sheen {early['sheen']} / glow {early['glow']}")
    check(EGG_VERSION in (early["src"] or ""), "새 그림 캐시버스터 적용", early["src"])
    check("2.2s" in early["transitionMs"] and "2.4s" in early["transitionMs"],
          "등장 전환 2.2s/2.4s", early["transitionMs"])
    check("1.1s" in early["veilMs"], "배경 딤드 전환 1.1s", early["veilMs"])

    # 전환 중반(약 0.4s) — 아직 반투명·흐림이면 빠르게 튀어오르지 않는다는 뜻
    page.wait_for_timeout(250)
    mid = page.evaluate(STATE_JS)
    check(mid["opacity"] < 0.92 and "blur" in mid["filter"],
          "중반에도 반투명·흐림(은은한 등장)",
          f'opacity {mid["opacity"]:.2f} / filter {mid["filter"]}')

    # 스윕이 없으므로 전환 도중 프레임을 한 장 남긴다
    fade_shot = os.path.join(OUT, f"{SHOT_PREFIX}-{name}-fade.png")
    page.screenshot(path=fade_shot)
    print(f"  shot  {fade_shot}  (안개 걷힘 도중)")

    # 필터 전환이 2.4s 이므로 완료까지 넉넉히 기다린다(중반 0.4s + 2.2s)
    page.wait_for_timeout(2200)

    shown = page.evaluate("""() => {
      const fig = document.querySelector('.egg-figure');
      const img = document.getElementById('egg-art');
      const r = fig.getBoundingClientRect();
      return {
        text: document.querySelector('.egg').innerText.trim(),
        nat: [img.naturalWidth, img.naturalHeight],
        box: [Math.round(r.width), Math.round(r.height)],
        opacity: parseFloat(getComputedStyle(fig).opacity),
        filter: getComputedStyle(fig).filter,
        loaded: img.complete && img.naturalWidth > 0,
        centered: [Math.round(r.left + r.width / 2), Math.round(r.top + r.height / 2)],
        viewport: [window.innerWidth, window.innerHeight]
      };
    }""")
    check(shown["loaded"], "그림 로드 완료", f'{shown["nat"][0]}x{shown["nat"][1]}px 원본')
    check(shown["nat"] == [760, 760], "그림 원본 760x760", str(shown["nat"]))
    check(shown["text"] == "", "오버레이 안 문구 0자", repr(shown["text"]))
    check(abs(shown["opacity"] - 1) < 0.02 and shown["filter"] == "none",
          "전환 완료(불투명·블러 0)", f'opacity {shown["opacity"]} / filter {shown["filter"]}')
    max_w = min(320, shown["viewport"][0] * 0.76)
    check(shown["box"][0] <= max_w + 1, "그림 폭 상한 준수",
          f'{shown["box"][0]}px ≤ {max_w:.0f}px')
    check(abs(shown["centered"][0] - shown["viewport"][0] / 2) <= 2
          and abs(shown["centered"][1] - shown["viewport"][1] / 2) <= 2,
          "화면 중앙 정렬", f'{shown["centered"]} / viewport {shown["viewport"]}')

    still = page.evaluate(STATE_JS)
    check(not still["figAnims"], "그림 카드에 남은 연출 애니메이션 0건", str(still["figAnims"]))

    shot = os.path.join(OUT, f"{SHOT_PREFIX}-{name}.png")
    page.screenshot(path=shot)
    print(f"  shot  {shot}  ({shown['box'][0]}x{shown['box'][1]}px 그림)")

    # 4) Esc 닫힘
    page.keyboard.press("Escape")
    page.wait_for_selector("#egg", state="hidden", timeout=3000)
    check(True, "Esc 로 닫힘")

    # 5) 다시 열기 — 재요청 없음 + 배경 클릭 닫힘
    before = len(art_reqs)
    page.click("#foot-egg")
    page.wait_for_selector(".egg-figure.is-shown", state="visible", timeout=4000)
    page.wait_for_timeout(400)
    check(len(art_reqs) == before, "두 번째 열기에서 재요청 없음(캐시)", f"({len(art_reqs) - before}건)")
    page.mouse.click(8, 8)  # 배경(모서리)
    page.wait_for_selector("#egg", state="hidden", timeout=3000)
    check(True, "배경 클릭으로 닫힘")

    check(not errors, "조작 후에도 콘솔 에러 0건", str(errors[:3]))
    ctx.close()
    browser.close()
    return shot


def run_reduced(pw):
    print("\n[reduced-motion] 1440x900")
    browser, ctx, page = open_page(pw, "desktop", 1440, 900, reduced=True)
    page.goto(f"{BASE}/?no_track=1", wait_until="load")
    page.wait_for_timeout(800)
    page.eval_on_selector("#foot-egg", "el => el.scrollIntoView({block: 'center'})")
    page.wait_for_timeout(300)
    page.click("#foot-egg")
    page.wait_for_selector(".egg-figure.is-shown", state="visible", timeout=6000)
    page.wait_for_timeout(900)
    st = page.evaluate(STATE_JS)
    check(not st["sheen"] and not st["glow"], "모션 감소: 추가 연출 없음",
          f"sheen {st['sheen']} / glow {st['glow']}")
    check(not st["figAnims"], "모션 감소: 애니메이션 0건", str(st["figAnims"]))
    loaded = page.evaluate("() => { const i = document.getElementById('egg-art'); return i.complete && i.naturalWidth === 760; }")
    check(loaded, "모션 감소: 그림 로드 완료")
    ctx.close()
    browser.close()


with sync_playwright() as pw:
    shots = [run(pw, n, w, h) for n, w, h in VIEWS]
    run_reduced(pw)

print("\n결과:", "전부 통과" if not fails else f"{len(fails)}건 실패 — {fails}")
print("캡처:", ", ".join(shots))
sys.exit(0 if not fails else 1)
