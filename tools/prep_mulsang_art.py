#!/usr/bin/env python3
"""사주 물상 그림(노란 선·태양)에 살짝 입체감을 입혀 푸터 이스터에그용 WebP를 만든다.

원칙
- 딥블루 바탕은 원본 그대로 평면 유지.
- 노란 픽셀(선·태양) 마스크만 부드러운 안티앨리어싱 경계로 분리.
- 선 아래/오른쪽 아래로 딥블루 위에 떨어지는 부드러운 그림자(살짝 떠 보이게).
- 선 상단·좌상단에는 미세한 밝은 금빛, 하단·우하단에는 깊은 골드 음영(inner bevel).
- 과하지 않게: 전체 강도는 --strength 로 조절.

사용: python3 tools/prep_mulsang_art.py [--strength 1.0] [--out ../downloads/mulsang-art-3d-preview.png]
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                      # documents/ilkwang-website
SRC = ROOT.parent.parent / "downloads" / "saju-profile-13-rays-alternating.png"

BG = np.array([1.0, 41.0, 86.0], dtype=np.float32)      # 딥블루 바탕
YELLOW = np.array([249.0, 179.0, 18.0], dtype=np.float32)  # 노란 선·태양
SHADOW_RGB = np.array([0.0, 10.0, 28.0], dtype=np.float32)
HILITE_RGB = np.array([255.0, 223.0, 120.0], dtype=np.float32)
SPECULAR_RGB = np.array([255.0, 243.0, 198.0], dtype=np.float32)
GOLD_DEEP = np.array([158.0, 100.0, 2.0], dtype=np.float32)


def blur(arr: np.ndarray, radius: float) -> np.ndarray:
    """단일 채널 float 배열(0..1) 가우시안 블러."""
    img = Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), mode="L")
    return np.asarray(img.filter(ImageFilter.GaussianBlur(radius)), dtype=np.float32) / 255.0


def shift(arr: np.ndarray, dx: int, dy: int) -> np.ndarray:
    """배열 내용을 (dx, dy)만큼 이동. 빈 자리는 투명(0)."""
    h, w = arr.shape
    out = np.zeros_like(arr)
    xs_src = slice(max(0, -dx), w - max(0, dx))
    ys_src = slice(max(0, -dy), h - max(0, dy))
    xs_dst = slice(max(0, dx), w - max(0, -dx))
    ys_dst = slice(max(0, dy), h - max(0, -dy))
    out[ys_dst, xs_dst] = arr[ys_src, xs_src]
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--strength", type=float, default=1.0, help="전체 입체 강도 배율")
    ap.add_argument("--shadow-offset", type=float, default=4.0, help="그림자 이동(원본 1254px 기준 px)")
    ap.add_argument("--shadow-blur", type=float, default=3.4, help="그림자 블러 반경(원본 기준)")
    ap.add_argument("--shadow-alpha", type=float, default=0.55, help="그림자 최대 알파")
    ap.add_argument("--bevel", type=float, default=4.0, help="베벨 폭(원본 기준 px)")
    ap.add_argument("--spec", type=float, default=0.0, help="가장자리 좁은 광택 띠 폭(원본 px, 0=없음)")
    ap.add_argument("--hilite", type=float, default=0.26, help="상단 금빛 하이라이트 세기")
    ap.add_argument("--shade", type=float, default=0.22, help="하단 깊은 골드 음영 세기")
    ap.add_argument("--spec-strength", type=float, default=0.0, help="광택 띠 세기")
    ap.add_argument("--base-dim", type=float, default=0.0, help="노란 바탕을 살짝 가라앉히는 정도(0~0.2)")
    ap.add_argument("--size", type=int, default=760, help="출력 한 변 px")
    ap.add_argument("--quality", type=int, default=82, help="WebP 품질")
    ap.add_argument("--out", type=Path, default=ROOT / "assets" / "mulsang-art.webp")
    ap.add_argument("--preview", type=Path, default=None, help="PNG 미리보기 경로(선택)")
    args = ap.parse_args()

    src = Image.open(SRC).convert("RGB")
    px = np.asarray(src, dtype=np.float32)
    h, w, _ = px.shape

    # ── 1. 노란 픽셀 마스크 (bg→yellow 방향 투영 + 노이즈 바닥 제거) ──────────
    d = YELLOW - BG
    alpha = ((px - BG) @ d) / float(d @ d)
    alpha = np.clip((alpha - 0.05) / 0.95, 0.0, 1.0)
    alpha[alpha < 0.004] = 0.0
    A = alpha

    # ── 2. 바탕: 원본 딥블루 그대로 ────────────────────────────────────────────
    bg = px.copy()
    A_clear = 1.0 - A

    # ── 3. 떠 보이는 그림자: 아래·오른쪽으로 살짝 이동 + 블러 (선 뒤에 깔림) ──
    off = args.shadow_offset
    dx, dy = int(round(off)), int(round(off * 1.15))
    sh = blur(shift(A, dx, dy), args.shadow_blur * args.strength)
    sh = sh * (args.shadow_alpha * args.strength) * A_clear
    under = bg * (1.0 - sh[..., None]) + SHADOW_RGB * sh[..., None]

    # ── 4. inner bevel: 노란 층(layer) 색 안에서만 밝게/어둡게 ───────────────
    #    반투명 가장자리에서 직접 합성하면 밝은 테두리(halo)가 생기므로 layer 색만 바꿔
    #    마지막에 알파로 한 번만 합성한다.
    H = (A > 0.5).astype(np.float32)          # 띠 계산용 단단한 마스크
    k = max(1, int(round(args.bevel)))
    hi_band = blur(np.clip(H - shift(H, k, k), 0.0, 1.0), 0.7)     # 좌상단 안쪽 띠
    lo_band = blur(np.clip(H - shift(H, -k, -k), 0.0, 1.0), 0.8)   # 우하단 안쪽 띠

    layer = np.broadcast_to(YELLOW * (1.0 - args.base_dim), px.shape).copy()

    hi_amt = np.clip(hi_band * (args.hilite * args.strength), 0.0, 1.0)[..., None]
    layer = layer + (HILITE_RGB - layer) * hi_amt

    lo_amt = np.clip(lo_band * (args.shade * args.strength), 0.0, 1.0)[..., None]
    layer = layer + (GOLD_DEEP - layer) * lo_amt

    if args.spec > 0 and args.spec_strength > 0:
        ks = max(1, int(round(args.spec)))
        spec = blur(np.clip(H - shift(H, ks, ks), 0.0, 1.0), 0.5)
        sp_amt = np.clip(spec * (args.spec_strength * args.strength), 0.0, 1.0)[..., None]
        layer = layer + (SPECULAR_RGB - layer) * sp_amt

    # ── 5. 합성: 바탕+그림자 위에 노란 층을 알파로 덮는다 ────────────────────
    out = under * (1.0 - A[..., None]) + layer * A[..., None]

    # ── 6. 저장 ───────────────────────────────────────────────────────────────
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGB")
    img = img.resize((args.size, args.size), Image.LANCZOS)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    img.save(args.out, "WEBP", quality=args.quality, method=6)
    print(f"saved {args.out} ({args.out.stat().st_size/1024:.1f} KB, {args.size}x{args.size})")
    if args.preview:
        args.preview.parent.mkdir(parents=True, exist_ok=True)
        img.save(args.preview, "PNG")
        print(f"saved {args.preview}")


if __name__ == "__main__":
    main()
