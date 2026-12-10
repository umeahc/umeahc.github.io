#!/usr/bin/env python3
"""Gmarket Sans 서브셋 생성기 — assets/fonts/의 자체 호스팅 woff2를 다시 만든다.

원본: https://cdn.jsdelivr.net/gh/fonts-archive/GmarketSans/GmarketSans{Medium,Bold}.woff2
      (Gmarket Sans, © eBay Korea — SIL Open Font License 1.1)

포함 문자(합집합):
  · KS X 1001 상용 한글 2,350자 (CP949 코드 위치 0xB0A1–0xC8FE 그대로)
  · KS X 1001 문장부호·괄호·단위·수학 기호 (행 0xA1–0xA4, 353자)
  · ASCII 0x20–0x7E (95자)
  · index.html·assets/main.js·assets/style.css 등 사이트 파일에 실제로 쓰인 모든 문자

사용법:
  python3 tools/subset_fonts.py            # 내려받기 + 서브셋 + 검증
  python3 tools/subset_fonts.py --check    # 사이트 문자 중 서브셋에 없는 글자만 확인
"""
import argparse
import os
import subprocess
import sys
import tempfile
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.path.join(ROOT, "assets", "fonts")
CDN = "https://cdn.jsdelivr.net/gh/fonts-archive/GmarketSans/{name}.woff2"
WEIGHTS = {"Medium": "GmarketSansMedium", "Bold": "GmarketSansBold"}
TEXT_FILES = [
    "index.html",
    "assets/main.js",
    "assets/style.css",
    "robots.txt",
    "sitemap.xml",
]


def ks_hangul():
    """KS X 1001 상용 한글 2,350자 — CP949에서 KS 원 위치(0xB0A1–0xC8FE)를 읽는다."""
    out = []
    for lead in range(0xB0, 0xC9):
        for trail in range(0xA1, 0xFF):
            try:
                out.append(bytes([lead, trail]).decode("cp949"))
            except UnicodeDecodeError:
                pass
    assert len(out) == 2350, len(out)
    return out


def ks_rows(first, last):
    """KS X 1001 기호 행(0xA1–0xAC)을 CP949로 읽는다."""
    out = []
    for lead in range(first, last + 1):
        for trail in range(0xA1, 0xFF):
            try:
                out.append(bytes([lead, trail]).decode("cp949"))
            except UnicodeDecodeError:
                pass
    return out


def site_chars():
    chars = set()
    for rel in TEXT_FILES:
        path = os.path.join(ROOT, rel)
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                chars |= set(fh.read())
    return chars - {"\n", "\r", "\t"}


def build():
    charset = set(ks_hangul()) | set(ks_rows(0xA1, 0xA4)) | set(chr(c) for c in range(0x20, 0x7F)) | site_chars()
    charset.discard("\n")
    charset.discard("\r")
    charset.discard("\t")
    os.makedirs(FONT_DIR, exist_ok=True)
    os.makedirs(os.path.join(ROOT, "tools"), exist_ok=True)
    text = "".join(sorted(charset))
    text_path = os.path.join(ROOT, "tools", "font-subset-chars.txt")
    with open(text_path, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"charset: {len(text)}자 -> {os.path.relpath(text_path, ROOT)}")

    totals = {}
    with tempfile.TemporaryDirectory() as tmp:
        for label, base in WEIGHTS.items():
            src = os.path.join(tmp, base + ".woff2")
            urllib.request.urlretrieve(CDN.format(name=base), src)
            dst = os.path.join(FONT_DIR, base + ".woff2")
            cmd = [
                sys.executable, "-m", "fontTools.subset", src,
                f"--text-file={text_path}",
                "--flavor=woff2",
                "--layout-features=*",
                "--name-IDs=*",
                "--name-languages=*",
                "--drop-tables+=FFTM",
                f"--output-file={dst}",
            ]
            subprocess.run(cmd, check=True)
            embed_license(dst)
            totals[label] = (os.path.getsize(src), os.path.getsize(dst))
    for label, (before, after) in totals.items():
        print(f"{label}: {before/1024:.0f} KB -> {after/1024:.0f} KB ({100*(1-after/before):.0f}% 절감)")
    verify()


def embed_license(path):
    """OFL 1.1은 저작권 표시와 라이선스를 폰트와 함께 전달하도록 요구한다 —
    원본 배포본 name 테이블에는 저작권/라이선스 레코드가 없어 여기서 넣는다."""
    from fontTools.ttLib import TTFont

    records = {
        0: "Copyright \u00a9 2019 eBay Korea Co., Ltd. All rights reserved. "
           "Gmarket Sans, distributed under the SIL Open Font License, Version 1.1.",
        13: "This Font Software is licensed under the SIL Open Font License, Version 1.1. "
            "This file is a character subset (Modified Version) of Gmarket Sans prepared for "
            "https://ikbiz.co.kr/ . The full license text ships alongside it as assets/fonts/OFL.txt.",
        14: "https://openfontlicense.org",
    }
    font = TTFont(path)
    name = font["name"]
    name.names = [r for r in name.names if r.nameID not in records]
    for name_id, value in records.items():
        name.setName(value, name_id, 3, 1, 0x409)
        name.setName(value, name_id, 1, 0, 0)
    font.save(path)


def verify():
    from fontTools.ttLib import TTFont

    used = site_chars()
    for label, base in WEIGHTS.items():
        path = os.path.join(FONT_DIR, base + ".woff2")
        cmap = set(TTFont(path).getBestCmap())
        missing = sorted(c for c in used - {" "} if ord(c) not in cmap)
        status = "OK" if not missing else "누락: " + "".join(missing)
        print(f"{base}.woff2 glyph coverage: {status}")


def check():
    from fontTools.ttLib import TTFont

    used = site_chars()
    bad = False
    for label, base in WEIGHTS.items():
        cmap = set(TTFont(os.path.join(FONT_DIR, base + ".woff2")).getBestCmap())
        missing = sorted(c for c in used - {" "} if ord(c) not in cmap)
        if missing:
            bad = True
            print(f"{base}.woff2 에 없는 사이트 문자 {len(missing)}자: {''.join(missing)}")
            print("  → tools/subset_fonts.py 를 다시 실행해 서브셋을 갱신하세요.")
    if not bad:
        print("모든 사이트 문자가 서브셋 폰트에 있습니다.")
    return 0 if not bad else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="서브셋에 없는 사이트 문자만 확인")
    args = ap.parse_args()
    if args.check:
        sys.exit(check())
    build()
