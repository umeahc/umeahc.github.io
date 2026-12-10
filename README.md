# 일광경영연구원 — 공식 홈페이지

전국 제조·중소기업의 기업인증 · 공공조달 · 법무·노무 · 정책자금 · 행정 및 기타 실무를 소개하는 단일 페이지 사이트입니다.

- 배포: https://ikbiz.co.kr/
- 구성: `index.html` (단일 페이지), `assets/style.css`, `assets/main.js`, `assets/og.jpg`
- 외부 라이브러리 없음. Google Fonts 및 Pretendard CDN을 사용하며, 차단 시 시스템 서체로 대체됩니다.
- 문의 폼: Static Forms 엔드포인트(`https://api.staticforms.dev/submit`, apiKey `sf_2b54f61283547a8165faa476`)로 페이지 안에서 바로 전송합니다. 문의는 `rcm79@naver.com` 으로 오고, 대시보드는 https://www.staticforms.dev/app 에서 같은 메일의 로그인 코드로 들어갑니다. 무료 한도는 30일마다 250건입니다.

## 글 올리기 (실무 칼럼 / 동향 이슈)

1. `index.html` 아래쪽 `<template id="col-N">` 에 본문을 추가합니다.
2. `assets/main.js` 의 `COLS` 배열 맨 앞에 한 줄을 추가합니다.
   - `kind`: `"column"`(실무 칼럼) 또는 `"issue"`(동향 이슈)
   - `date`: `YYYY-MM-DD` (정렬과 아카이브 월 구분에 사용)
3. 각 섹션은 자기 종류의 최신 2편을 그리고, `전체 보기` 아카이브는 전체 글을 보여 줍니다.

## 로고 (Illustrator 원본 벡터)

- 원본: 네이버 MYBOX `1. 물결` 폴더의 `IG_logo(out).ai`(PDF 1.5 호환 AI, Adobe Illustrator CC 23). 브랜드시트 1장에 컬러판(흰 바탕)·흰색판(딥네이비 바탕)·썸네일·그레이 4종이 들어 있습니다.
- 추출: 재드로잉·트레이싱 없이 PDF 내용 스트림의 베지어 패스를 그대로 읽어 SVG로 옮깁니다. `tools/logo_vector.py` 가 심볼(10개 날개)만 골라
  - `assets/logo-symbol-color.svg` — 원본 4색 블루
  - `assets/logo-symbol-white.svg` — 단색 흰색
  - `assets/logo-inline.html` — 헤더용 인라인 SVG(`fill="currentColor"`)
  를 만듭니다. 스크립트는 같은 상위 폴더의 `downloads/IG_logo_out.ai` 를 읽습니다(`IG_AI` 환경변수로 경로 변경 가능).
- 파생 래스터: `tools/make_assets.py` 가 위 SVG를 MuPDF로 래스터화해 `favicon.png`(64), `apple-touch-icon.png`(180), `logo-icon-512.png`(512), `og.jpg`(1200×630)를 만듭니다.
- 쓰는 곳
  - 헤더: 인라인 `svg.brand-sun`. `fill="currentColor"` 라서 딥블루 헤더에서는 흰색, 스크롤 후 흰 헤더에서는 네이비로 바뀝니다. **흰 사각 타일을 깔지 않습니다.**
  - 프로필 모뉴그램·푸터: `logo-symbol-white.svg`(어두운 바탕 위 흰 심볼).
  - 파비콘·터치 아이콘·공유 카드: 컬러 심볼.
- 헤더 로고 높이는 상호 2줄 높이(`--brand-size × 1.62 + 3px`)에 맞추고, 영문 `CERTIFIED MANAGEMENT CONSULTANT` 는 `inline-flex` + `justify-content: space-between` 으로 세 단어를 양끝에 붙여 한글 상호의 좌우 끝선과 정확히 일치시킵니다(폰트 추적값 추정에 의존하지 않음).

## 공유 카드 (og.jpg)

- `tools/make_assets.py` 의 `og_card()` 가 1200×630으로 생성합니다(딥네이비 그라데이션 + 흰 심볼 + 5대 실무 문구).
- 문구를 바꿀 때는 이 스크립트와 `index.html` 의 `og:title`·`og:description`·`twitter:*` 를 함께 수정하고, `og:image` URL의 `?v=` 값을 올려 카카오·문자 미리보기 캐시를 갱신합니다.

## 수행 사례 카드

- `#research` 의 `.case-grid` 카드 10장은 MYBOX `1. 물결` 의 업체 폴더에서 실제로 수행한 내용을 정리한 것입니다.
- 각 카드 상단(`.case-top`)에 업체명(가운데 글자 마스킹, `(주)목*` 형식) · 행정지역 · 수행 시기를 항상 표시합니다. 익명 버전이 확정되어 별도 토글 클래스는 쓰지 않습니다.
- 카드 본문은 서류명·요건·절차를 구체적으로 적어 신뢰도를 높이는 방향으로 관리합니다.

## 배경

- 히어로·문의 섹션: 사진 없이 딥블루 그라데이션 + 은은한 그리드.
- 동향 이슈(`#issues`): `assets/section-industry.jpg` 를 5.5% 블루톤 워시로 깔아 분위기만 냅니다(카드·글자 가독성 유지).

## 문의

- 전화 010-6315-4177
- 이메일 rcm79@naver.com
- 주소 전남광주통합특별시 북구 첨단연신로 45, 첨단리채비즈타워 B동 505호
