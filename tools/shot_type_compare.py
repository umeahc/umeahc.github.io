#!/usr/bin/env python3
"""줄바꿈·여백 개선 전후 비교용 캡처 — 수행 사례 카드(데스크톱·모바일),
업무영역 본문, 회사소개 블록, 실무 칼럼 모달을 찍어 downloads/에 남긴다.
요소 전체 높이를 찍으므로 화면 밖으로 잘리지 않는다.

실행: VERIFY_TAG=before python3 tools/shot_type_compare.py
      VERIFY_URL=http://127.0.0.1:8765/index.html?no_track=1 VERIFY_TAG=after python3 tools/shot_type_compare.py
"""
import os

from playwright.sync_api import sync_playwright

URL = os.environ.get("VERIFY_URL", "https://ikbiz.co.kr/?no_track=1")
TAG = os.environ.get("VERIFY_TAG", "after")
OUT = "/workspace/downloads"

SHOTS = [
    ("case01", ".case-carousel", "#research"),
    ("services", ".svc-panel", "#services"),
    ("about", ".two-col.profile", "#about"),
]


def main() -> int:
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for name, viewport, extra in [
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
        ]:
            page = browser.new_page(viewport=viewport, **extra)
            page.goto(URL, wait_until="load")
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(900)
            # 관리자 기기 등록 토스트가 그림에 찍히지 않게 잠시 기다린다
            page.wait_for_timeout(3200)
            for shot, sel, anchor in SHOTS:
                page.evaluate(
                    "(a) => document.querySelector(a).scrollIntoView({block:'start'})", anchor
                )
                page.wait_for_timeout(1300)
                path = os.path.join(OUT, f"ikbiz-{shot}-{TAG}-{name}.png")
                page.locator(sel).first.screenshot(path=path)
                print("saved", path)

            # 실무 칼럼 전문(모달) — 본문 문단이 가장 긴 곳
            page.evaluate("() => document.querySelector('#columns').scrollIntoView({block:'start'})")
            page.wait_for_timeout(900)
            page.locator(".brief-card").first.click()
            page.wait_for_timeout(1200)
            path = os.path.join(OUT, f"ikbiz-column-modal-{TAG}-{name}.png")
            page.locator(".modal-panel").first.screenshot(path=path)
            print("saved", path)
            page.close()
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
