# 일광경영연구원 — 공식 홈페이지

전국 제조·중소기업의 기업인증 · 공공조달 · 정책자금 · 노무 · 법무 실무를 소개하는 단일 페이지 사이트입니다.

- 배포: https://ikbiz.co.kr/
- 구성: `index.html` (단일 페이지), `assets/style.css`, `assets/main.js`, `assets/og.jpg`
- 외부 라이브러리 없음. Google Fonts 및 Pretendard CDN을 사용하며, 차단 시 시스템 서체로 대체됩니다.
- 문의 폼: FormSubmit AJAX 엔드포인트(`https://formsubmit.co/ajax/rcm79@naver.com`)로 페이지 안에서 바로 전송합니다. 첫 제출 후 수신 주소로 오는 인증 메일의 `Activate Form` 링크를 한 번 눌러야 실제 메일이 전달됩니다. 인증 전 제출분은 30일간 보관 후 전달됩니다.

## 글 올리기 (실무 칼럼 / 동향 이슈)

1. `index.html` 아래쪽 `<template id="col-N">` 에 본문을 추가합니다.
2. `assets/main.js` 의 `COLS` 배열 맨 앞에 한 줄을 추가합니다.
   - `kind`: `"column"`(실무 칼럼) 또는 `"issue"`(동향 이슈)
   - `date`: `YYYY-MM-DD` (정렬과 아카이브 월 구분에 사용)
3. 각 섹션은 자기 종류의 최신 2편을 그리고, `전체 보기` 아카이브는 전체 글을 보여 줍니다.

## 문의

- 전화 010-6315-4177
- 이메일 rcm79@naver.com
- 주소 전남광주통합특별시 북구 첨단연신로 45, 첨단리채비즈타워 B동 505호
