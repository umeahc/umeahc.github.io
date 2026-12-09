# 일광경영연구원 — 공식 홈페이지

전국 제조·중소기업의 기업인증 · 공공조달 · 정책자금 · 노무 · 법무 실무를 소개하는 단일 페이지 사이트입니다.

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

## 공유 카드 (og.jpg)

- 원본: `documents/ilkwang-og-source/og-card.html` (1200×630). 브라우저로 열어 그대로 캡처한 뒤 JPEG(품질 90)로 저장해 `assets/og.jpg` 를 만듭니다.
- 문구를 바꿀 때는 이 HTML과 `index.html` 의 `og:title`·`og:description`·`twitter:*` 를 함께 수정하고, `og:image` URL의 `?v=` 값을 올려 카카오·문자 미리보기 캐시를 갱신합니다.

## 로고 (일광 = 태양 빛살)

- 원본 벡터: `assets/logo.svg` (뷰박스 100×100, 16갈래 회전 빛살 + 정중앙 원형 코어, 딥네이비→로열→스카이블루 원뿔형 그라데이션). 헤더·푸터·소개 영역이 이 파일을 그대로 씁니다.
- 파비콘: `assets/favicon.svg` (흰 원판 위 마크). 구형 브라우저·iOS용 PNG(`logo-icon-512.png`, `apple-touch-icon.png`)와 공유 카드용 `logo-symbol.png` 는 SVG를 브라우저로 렌더해 만든 파생본이며, 로고를 고칠 때는 SVG만 수정하고 파생 PNG를 다시 뽑습니다.
- 마크는 16겹 회전 대칭이라 정중앙 정렬이 자동으로 유지됩니다(뷰박스 중심 50,50 / 마크 외곽 지름 94).

## 배경

- 히어로·문의 섹션: 사진 없이 딥블루 그라데이션 + 은은한 그리드.
- 동향 이슈(`#issues`): `assets/section-industry.jpg` 를 5.5% 블루톤 워시로 깔아 분위기만 냅니다(카드·글자 가독성 유지).

## 문의

- 전화 010-6315-4177
- 이메일 rcm79@naver.com
- 주소 전남광주통합특별시 북구 첨단연신로 45, 첨단리채비즈타워 B동 505호
