#!/usr/bin/env python3
"""푸터 로고 이스터에그(물상 그림) 검증.

확인하는 것
  1) 처음 페이지를 열 때 `assets/mulsang-art.webp` 요청 0건 (누를 때만 불러온다)
  2) 초기 로드 콘솔 에러 0건, 4xx/5xx 0건, 가로 넘침 0px (데스크톱 1440 / 모바일 390)
  3) 푸터 로고 클릭 → 그림이 뜨고 전환(1.15s) 완료 뒤 스크린샷
  4) 오버레이 안에 글자(문구)가 없음, 이미지 크기 max-width 320px / 76vw 이하
  5) 금빛 윤광 스윕(egg-sweep, screen 블렌드)과 숨결 글로우(egg-breathe)가 붙고,
     다시 열 때 스윕이 처음부터 새로 시작
  6) Esc 로 닫힘, 다시 열어 배경 클릭으로 닫힘, 이미지는 두 번째 열 때 재요청 없음(캐시)
  7) prefers-reduced-motion: reduce 에서는 스윕 없이 정적인 후광만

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
os.makedirs(OUT, exist_ok=True)

VIEWS = [("desktop", 1440, 900), ("mobile", 390, 844)]
ART = "mulsang-art.webp"

MOTION_JS = """() => {
  const sheen = document.querySelector('.egg-sheen');
  const glow = document.querySelector('.egg-glow');
  const core = getComputedStyle(sheen, '::before');
  const halo = getComputedStyle(sheen, '::after');
  const gs = getComputedStyle(glow);
  const anims = sheen.getAnimations({subtree: true}).map(a => ({
    name: a.animationName, time: Math.round(a.currentTime || 0), state: a.playState
  }));
  return {
    sheenOpacity: parseFloat(getComputedStyle(sheen).opacity),
    coreAnim: core.animationName,
    coreColor: core.backgroundImage.slice(-40),
    haloAnim: halo.animationName,
    haloBlend: halo.mixBlendMode,
    coreTransform: core.transform,
    glowAnim: gs.animationName,
    glowOpacity: parseFloat(gs.opacity),
    anims: anims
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

    # 3-1) 스윕 한가운데(0.7s 지연 + 1.2s 중반)를 고정해 프레임을 남긴다
    page.wait_for_timeout(120)
    page.evaluate("""() => {
      document.querySelector('.egg-sheen').getAnimations({subtree: true}).forEach(a => {
        if (a.animationName === 'egg-sweep') { a.pause(); a.currentTime = 1300; }
      });
    }""")
    page.wait_for_timeout(120)
    sweep_shot = os.path.join(OUT, f"ikbiz-easter-egg-{name}-sweep.png")
    page.screenshot(path=sweep_shot)
    mid = page.evaluate(MOTION_JS)
    check(mid["coreAnim"] == "egg-sweep" and mid["haloAnim"] == "egg-sweep",
          "금빛 스윕 두 겹 부착", f'core {mid["coreAnim"]} / halo {mid["haloAnim"]}')
    check(abs(mid["sheenOpacity"] - 1) < 0.02, "스윕 레이어 표시", f'opacity {mid["sheenOpacity"]}')
    check(mid["haloBlend"] == "screen", "윤광 레이어 블렌드 screen", mid["haloBlend"])
    paused = [a for a in mid["anims"] if a["name"] == "egg-sweep"]
    check(bool(paused) and 1200 <= min(a["time"] for a in paused) <= 1400,
          "스윕 중간 프레임 고정", str(paused))
    print(f"  shot  {sweep_shot}  (스윕 중간 프레임)")

    # 멈춘 애니메이션을 풀고 전환·스윕이 끝날 때까지
    page.evaluate("() => { document.querySelector('.egg-sheen').getAnimations({subtree: true}).forEach(a => a.play()); }")
    page.wait_for_timeout(900)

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
    check(shown["text"] == "", "오버레이 안 문구 0자", repr(shown["text"]))
    check(abs(shown["opacity"] - 1) < 0.02 and shown["filter"] == "none",
          "전환 완료(불투명·블러 0)", f'opacity {shown["opacity"]} / filter {shown["filter"]}')
    max_w = min(320, shown["viewport"][0] * 0.76)
    check(shown["box"][0] <= max_w + 1, "그림 폭 상한 준수",
          f'{shown["box"][0]}px ≤ {max_w:.0f}px')
    check(abs(shown["centered"][0] - shown["viewport"][0] / 2) <= 2
          and abs(shown["centered"][1] - shown["viewport"][1] / 2) <= 2,
          "화면 중앙 정렬", f'{shown["centered"]} / viewport {shown["viewport"]}')

    # 숨결 글로우
    glow = page.evaluate(MOTION_JS)
    check(glow["glowAnim"] == "egg-breathe", "숨결 글로우 애니메이션 부착", glow["glowAnim"])
    check(0.2 < glow["glowOpacity"] < 0.8, "후광 불투명도 범위", f'{glow["glowOpacity"]}')

    shot = os.path.join(OUT, f"ikbiz-easter-egg-{name}.png")
    page.screenshot(path=shot)
    print(f"  shot  {shot}  ({shown['box'][0]}x{shown['box'][1]}px 그림)")

    # 4) Esc 닫힘
    page.keyboard.press("Escape")
    page.wait_for_selector("#egg", state="hidden", timeout=3000)
    check(True, "Esc 로 닫힘")

    # 5) 다시 열어 스윕 새로 시작 + 배경 클릭 닫힘 + 재요청 없음
    before = len(art_reqs)
    page.click("#foot-egg")
    page.wait_for_selector(".egg-figure.is-shown", state="visible", timeout=4000)
    page.wait_for_timeout(300)
    again = page.evaluate(MOTION_JS)
    again_anim = [a for a in again["anims"] if a["name"] == "egg-sweep"]
    restarted = bool(again_anim) and again_anim[0]["state"] == "running" and again_anim[0]["time"] < 700
    check(restarted, "다시 열면 스윕이 처음부터 재시작", str(again_anim))
    page.wait_for_timeout(1000)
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
    st = page.evaluate("""() => {
      const sheen = document.querySelector('.egg-sheen');
      const glow = document.querySelector('.egg-glow');
      return {
        sheenDisplay: getComputedStyle(sheen).display,
        glowAnim: getComputedStyle(glow).animationName,
        glowOpacity: parseFloat(getComputedStyle(glow).opacity)
      };
    }""")
    check(st["sheenDisplay"] == "none", "모션 감소: 스윕 없음", st["sheenDisplay"])
    check(st["glowAnim"] == "none", "모션 감소: 호흡 정지", st["glowAnim"])
    check(0.2 < st["glowOpacity"] < 0.5, "모션 감소: 정적 후광", f'{st["glowOpacity"]}')
    ctx.close()
    browser.close()


with sync_playwright() as pw:
    shots = [run(pw, n, w, h) for n, w, h in VIEWS]
    run_reduced(pw)

print("\n결과:", "전부 통과" if not fails else f"{len(fails)}건 실패 — {fails}")
print("캡처:", ", ".join(shots))
sys.exit(0 if not fails else 1)
