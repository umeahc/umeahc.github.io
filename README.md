# 일광경영연구원 — 공식 홈페이지

전국 제조·중소기업의 기업인증 · 공공조달 · 법무·노무 · 정책자금 · 행정 및 기타 실무를 소개하는 단일 페이지 사이트입니다.

- 배포: https://ikbiz.co.kr/
- 구성: `index.html` (단일 페이지), `assets/style.css`, `assets/main.js`, `assets/og.jpg`
- 외부 라이브러리 없음. Outfit(Google Fonts)·Pretendard·SUIT는 CDN을 쓰고, 차단 시 시스템 서체로 대체됩니다. **Gmarket Sans는 `assets/fonts/`에 서브셋으로 자체 호스팅**합니다(아래 참조).
- 문의 폼: Static Forms 엔드포인트(`https://api.staticforms.dev/submit`, apiKey `sf_2b54f61283547a8165faa476`)로 페이지 안에서 바로 전송합니다. 문의는 `rcm79@naver.com` 으로 오고, 대시보드는 https://www.staticforms.dev/app 에서 같은 메일의 로그인 코드로 들어갑니다. 무료 한도는 30일마다 250건입니다.

## 방문자 통계 (Google Analytics 4)

- 측정 ID **`G-PMNQKR0SCC`** (스트림 `일광경영연구원 홈페이지`, https://ikbiz.co.kr). `index.html` `<head>` 맨 앞의 인라인 스크립트가 `googletagmanager.com/gtag/js` 를 비동기로 넣고 `config` 를 보냅니다.
- **관리자 기기는 통계에서 뺀다.** 등록하면 그 브라우저는 `localStorage.ik_ga_optout = '1'` 을 들고, gtag.js 를 아예 내려받지 않는다(만에 하나 로드돼도 `window['ga-disable-G-PMNQKR0SCC'] = true`).
  - 등록: `https://ikbiz.co.kr/?no_track=1` — 처음 등록할 때만 화면 아래에 3.5초 안내 토스트가 뜬다.
  - 해제: `https://ikbiz.co.kr/?no_track=0`
  - `navigator.webdriver === true`(자동화·점검 브라우저)는 등록 없이도 측정하지 않는다.
- 검증: `python3 tools/verify_ga4.py` — 등록/재접속 GA 요청 0건, 일반 방문자 gtag.js 로드, 콘솔 에러·가로 넘침을 데스크톱 1440·모바일 390에서 확인한다. 실제 히트는 `google-analytics.com` 요청을 204로 받아 막는다.

## 서체 — Gmarket Sans 자체 호스팅

- `assets/fonts/GmarketSansMedium.woff2`(≈119 KB), `GmarketSansBold.woff2`(≈111 KB). 원본 배포본은 각각 361/365 KB로, 필요한 글자만 남긴 서브셋입니다.
- 서브셋 범위(합집합 2,804자): KS X 1001 상용 한글 2,350자 + KS X 1001 문장부호·괄호·단위·수학 기호(A1–A4 행, 353자) + ASCII 95자 + `index.html`·`assets/main.js`·`assets/style.css`에 실제로 쓰인 모든 문자.
- 글자를 새로 넣어 서브셋에 없는 문자(예: 희귀 한자, 새 기호)가 생기면 그 글자만 Pretendard로 대체됩니다. 확인은 `python3 tools/subset_fonts.py --check`, 갱신은 `python3 tools/subset_fonts.py`(CDN 원본을 받아 `assets/fonts/`를 다시 만들고, 문자 목록은 `tools/font-subset-chars.txt`에 남습니다).
- 굵기는 Medium(500)·Bold(700·800)만 씁니다. Light(300)는 어떤 규칙에서도 쓰지 않아 싣지 않았습니다.
- 라이선스: SIL Open Font License 1.1, © 2019 eBay Korea Co., Ltd. 저작권·라이선스 문구는 폰트 name 테이블(0·13·14)과 `assets/fonts/OFL.txt`에 함께 들어 있습니다. 원본: https://corp.gmarket.com/fonts/

## 글 올리기 (실무 칼럼 / 동향 이슈)

1. `index.html` 아래쪽 `<template id="col-N">` 에 본문을 추가합니다.
2. `assets/main.js` 의 `COLS` 배열 맨 앞에 한 줄을 추가합니다.
   - `kind`: `"column"`(실무 칼럼) 또는 `"issue"`(동향 이슈)
   - `date`: `YYYY-MM-DD` (정렬, 아카이브 월 구분, 카드·아카이브·상세 모달의 작성일자 표시에 사용)
3. 각 섹션은 자기 종류의 글을 **모두** 좌우 슬라이드로 그리고(넓은 화면 2장·폰 1장), `전체 보기` 아카이브는 전체 글을 보여 줍니다.
   - 글이 늘면 트랙에 카드가 더 붙고 페이지 수가 따라 늘어납니다. 따로 손볼 것은 없습니다(아래 「실무 칼럼 · 동향 이슈 좌우 슬라이드」).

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
- 푸터 브랜드(`.site-foot .foot-brand`) 조판: 상호는 16px·자간 `.14em`·밝기 `.92`로 주연, 영문은 6px·자간 `.015em`·단어간격 `.06em`·`text-rendering: geometricPrecision` 으로 두어 **영문 잉크 폭이 상호 잉크 폭과 좌우 끝선에서 0.5px 안쪽으로 맞물리게** 합니다(실측 117.0 vs 117.0px). 영문이 6px대라 `geometricPrecision` 이 없으면 글자 간격이 정수 픽셀로 뭉개져 들쭉날쭉해지고, 같은 조건에서 데스크톱·모바일 폭이 9%까지 벌어집니다(6.0px 적용 뒤 두 뷰포트 117.8px 동일). 상호·영문 문구나 폰트를 바꾸면 `python3 tools/verify_foot_balance.py` 로 잉크 폭·`nameW`/`engW`(0.97~1.00)·로고 타일(31px, 글자 블록 높이 31px와 일치) 세로 정렬을 다시 확인합니다.
- 푸터 대표 표기: `<span>대표 <span class="ceo-name">임채무</span></span>` 구조에서 `.ceo-name` 은 자간 `.25em`(마지막 글자 뒤 자간은 `margin-right: -.25em` 로 상쇄)에 **`margin-left: .45em`** 을 더해 라벨과 성함을 띄웁니다. 기본 공백만 있을 때 라벨-성함 간격이 2.9px로 성함 글자 사이(자간)와 거의 같아 `대표임채무`처럼 붙어 보였고, 지금은 8.1px(1440·390 동일)입니다. 자간·글자 크기를 바꾸면 `margin-left` 도 `em` 단위라 함께 따라갑니다.

## 푸터 로고 이스터에그 (사주 물상)

- 푸터의 작은 로고 타일(`#foot-egg`)을 누르면 캡틴의 사주 물상 그림이 문구 없이 그림 한 장으로만 중앙에 떠오릅니다. 겉으로는 밑줄·배지·안내 문구를 두지 않고 `cursor: pointer` 만 줍니다.
- 원본은 2026-12-11 캡틴이 최종 픽스한 북유럽 블루·노랑 선 그림 `downloads/saju-profile-13-rays-alternating.png`(1254×1254). 서명(`umeahc`)이 들어간 `saju-profile-13-sig-center.png`는 같은 그림의 서명본이므로 쓰지 않습니다.
- 760×760 정사각형·`webp` 품질 82로 줄여 `assets/mulsang-art.webp`(23KB)로 둡니다. 그림 주소는 `main.js` 의 `EGG_SRC`(`assets/mulsang-art.webp?v=20261211v3`)에서 캐시버스터까지 관리합니다.
- **노란 선·태양에만 살짝 입체감**(2026-12-11): 원본 1254px에서 노란 픽셀 마스크만 안티앨리어싱 경계까지 분리해, 선 아래·오른쪽으로 약 3px 이동한 부드러운 딥블루 그림자(`rgba(0,10,28,.70)`)와 상단·좌상단의 미세한 금빛 하이라이트, 하단·우하단의 깊은 골드 음영(inner bevel)을 노란 층 안에서만 입힙니다. 딥블루 바탕은 원본 그대로 평면이고, 반투명 가장자리에서 직접 합성하면 밝은 테두리(halo)가 끼므로 **layer 색을 바꾼 뒤 알파로 한 번만 합성**합니다. 재생성은 `python3 tools/prep_mulsang_art.py`(기본값이 현재 배포본과 같은 값: `--base-dim .02 --bevel 2 --hilite .75 --shade .55 --spec 1.2 --spec-strength .15 --shadow-offset 5.5 --shadow-blur 2.0 --shadow-alpha .70`).
- **초기 로딩에 실리지 않습니다.** `<img id="egg-art">` 는 `src` 없이 두고, 로고를 누른 순간 `main.js` 가 `src` 를 넣어 그때 처음 요청합니다(두 번째부터는 캐시).
- 연출(2026-12-12 캡틴 지시 `"등장하는 시간을 천천히 들어나게 해주겠니 좀더 은은하게"`): 배경은 딥네이비 딤드(`rgba(4,12,26,.74)`) + `backdrop-filter: blur(6px)` 가 `opacity 1.1s cubic-bezier(.25,.1,.25,1)` 로 내려앉고, 그림은 `opacity 0 · blur(16px) · brightness(.72) · scale(.97)` 에서 `cubic-bezier(.22,.61,.36,1)` 로 opacity 2.2s·filter/transform 2.4s 에 걸쳐 천천히 피어오릅니다(직전 1.15s/`blur(12px)`/`brightness(.85)`/`scale(.96)` 는 열자마자 튀어올라 `"좀더 은은하게"`에 못 미쳤습니다). 그림이 도착한 뒤(`img load`) 전환을 시작하므로 빈 상자가 먼저 번지는 일이 없습니다.
- 크기 `min(320px, 76vw)` · 정사각(1/1) · 모서리 14px · 옅은 비네팅으로 사이트 톤에 잠기게 합니다. 비네팅은 그림 자체의 딥블루(≈`#002754`)에 맞춘 `rgba(0,30,66,.34)` 라 어두운 사각 테두리로 도드라지지 않습니다. 그림·배경 어디를 눌러도, `Esc` 로도 닫힙니다(닫힘은 .38s 로 더 짧게).
- 2026-12-11 캡틴 지시 `"전으로 하는데~~노란색 부분만 입체감을 보자ㅜ살짝"` 로, 같은 날 아침에 넣었던 **금빛 윤광 스윕·숨결 글로우는 걷어내고** 79b1860 시점의 깔끔한 안개 걷힘 등장·닫힘만 남겼습니다. 입체감은 CSS 연출이 아니라 그림 자체(위 항목)에만 넣습니다. CSS 캐시버스터는 `v20261212v25`, `main.js` 는 `v15` 에서 `v16` 으로 올렸습니다.

## 상단 메뉴 · 섹션 레일

- 상단 내비게이션(`nav.nav`)과 우측 레일(`nav.rail`)은 페이지 섹션 순서와 같은 6개 항목입니다: 업무영역 `#services` · 실무 칼럼 `#columns` · 동향 이슈 `#issues` · **수행 사례 `#research`** · **회사소개 `#about`** · 상담 문의 `#contact`.
- `회사소개`는 수행 사례 섹션 안의 프로필 블록(`div.two-col.profile#about`)입니다. `#research` 섹션의 제목은 `수행 사례`인데 링크 라벨만 `회사소개`로 달려 있던 것을 2026-12-12에 분리했습니다.
- `#about`은 `section`이 아니라 `div`이라 섹션 머리 여백(padding)이 없습니다. 그래서 `#about` 에만 `scroll-margin-top: 128px`(≤820px 132px)을 따로 주고, `main.js` 앵커 스크롤도 `head.offsetHeight + 14` 보다 CSS `scroll-margin-top` 이 크면 그 값을 쓰도록 했습니다(`main.js` v16). 그러지 않으면 `회사소개`로 착지했을 때 제목이 고정 헤더 아래 22~32px에 붙었습니다. 지금은 1440에서 블록 상단이 헤더 아래 59px(제목 68px), 390에서 46px(제목 54px)에 설며 다른 섹션과 같은 착지감입니다.
- 주소에 `#about`·`#research` 를 달고 바로 들어온 경우(공유 링크·새로고침)에도 같은 위치로 맞춥니다. 폰트·이미지가 놓이기 전에 브라우저가 먼저 스크롤해 제목이 헤더에 붙던 것을 `load` 와 `document.fonts.ready` 뒤에 한 번 더 보정합니다(`snapToHash`, `main.js` v16). 보정 전 1440에서 84.8px 로 어긋나던 것이 지금은 클릭과 같은 127.8px·132.3px(1440·390) 입니다.
- 모바일 6개 항목 한 줄 유지: ≤430px `gap 8px`·`11.5px`, ≤360px `gap 6px`·`11px`. 360~1440px 전 구간에서 메뉴 겹침·가로 넘침 0, 오른쪽 여백 침범 0입니다.
- 레일은 1340px 이상에서만 보입니다. `main.js` `syncRail()`이 스크롤 위치로 `.is-active`·`aria-current="true"`를 켜므로 항목을 추가할 때는 `data-rail`에 대상 id만 적으면 되고 JS는 고칠 필요가 없습니다. 1500px 이상에서는 현재 구간의 라벨이 함께 보입니다.
- 검증: `python3 tools/verify_nav.py` — 1440·1024·390에서 메뉴 6개 순서, `수행 사례`/`회사소개` 클릭 후 해시·제목 가림 없음, 가로 넘침 0, 콘솔 에러 0을 확인하고, 레일 6개와 `#research`·`#about` 구간의 활성 표시(`.is-active`·`aria-current`)를 1440과 1520에서 확인합니다. 저장 파일: `downloads/ikbiz-nav-desktop.png`·`ikbiz-nav-mobile.png`(헤더 전체), `ikbiz-rail-desktop.png`(1520·`#research` 활성, 라벨 보임)·`ikbiz-rail-desktop-about.png`(1520·`#about`), `ikbiz-rail-desktop-dots.png`, `ikbiz-rail-1440-research.png`(1440). 로컬 점검은 `VERIFY_URL=http://127.0.0.1:8765/index.html?no_track=1`.
- 검증: `python3 tools/verify_easter_egg.py` — 초기 로드 그림 요청 0건, 콘솔 에러·4xx/5xx·가로 넘침 0, 클릭 후 그림 크기·중앙 정렬·전환 완료(2.4s, 배경 딤드 1.1s), 전환 중반(약 0.4s)에도 반투명·블러가 남아 있는지(은은한 등장), 오버레이 문구 0자, 스윕·글로우 레이어가 없음(`.egg-sheen`·`.egg-glow` 미존재, CSS 애니메이션 0건), 다시 열어도 그림 재요청 0건, `prefers-reduced-motion` 에서도 정적, `Esc`·배경 클릭 닫힘을 데스크톱 1440·모바일 390에서 확인하고 `downloads/ikbiz-easter-egg-{desktop,mobile}.png` 를 남깁니다.

## 공유 카드 (og.jpg)

- `tools/make_assets.py` 의 `og_card()` 가 1200×630으로 생성합니다(딥네이비 그라데이션 + 흰 심볼 + 5대 실무 문구).
- 문구를 바꿀 때는 이 스크립트와 `index.html` 의 `og:title`·`og:description`·`twitter:*` 를 함께 수정하고, `og:image` URL의 `?v=` 값을 올려 카카오·문자 미리보기 캐시를 갱신합니다.

## 수행 사례 카드

- `#research` 의 `.case-grid` 카드 12장은 MYBOX `1. 물결` 의 업체 폴더에서 실제로 수행한 내용을 정리한 것입니다.
- 각 카드 상단(`.case-top`)에 업체명(가운데 글자 마스킹, `(주)목*` 형식) · 행정지역 · 수행 시기를 항상 표시합니다. 익명 버전이 확정되어 별도 토글 클래스는 쓰지 않습니다.
- 카드 본문은 서류명·요건·절차를 구체적으로 적어 신뢰도를 높이는 방향으로 관리합니다. 카드 높이는 1440 294px·1024 311px·390 354px 로 전 카드가 같아야 하므로, **본문은 1440에서 4줄(≈160자 이내)·모바일 6줄**을 넘기지 않게 씁니다. 넘기면 그 카드 하나 때문에 전 카드가 길어져 빈 공간이 생깁니다(`verify_cases.py` 의 `pLines`·`heights` 로 확인).
- **01번 벤처 카드(2026-12-12 캡틴 지시)**: `"회사 자체적으로 진행하다가 탈락해서 나한테 의뢰가 온 것이었어… 재심사 진행해 확인 받은 케이스니까 그렇게 반영"`. 제목은 `자체 신청 탈락 후 재심사로 통과한 벤처 확인`, 본문은 **기업이 스스로 1차 신청 → 탈락 → 의뢰 접수 → 특허 4건·성능인증 근거로 재구조화 → 재심사 통과** 순서로 적습니다. 주체를 밝히지 않으면 당사가 진행해 1차 탈락시킨 것처럼 읽히므로 `회사 자체적으로`를 빼지 않습니다.
- **02번 이노비즈 카드(2026-12-16 캡틴 지시)**: `(주)낭***** · 광주 남구 · 2026.12` — 2026년 12월 이노비즈 인증 최종 통과. 제목 `자가진단 62항목·9주차 기록으로 이노비즈 통과`, 본문 마무리 `기보 현장실사에 증빙 누락 없이 대응해 이노비즈 인증 심사를 최종 통과했습니다.` 본문에는 통과 시기 년월을 쓰지 않습니다(카드 상단 `2026.12` 로만 밝힘) — 2026-12-16 캡틴 `"이노비즈 통과시기 년월을 빼고 중간에 몇 글자로 대체하자 어울릴만한 ㅎ"` 지시로 `2026년 12월` 자리에 `심사`를 넣어 `인증 심사를 최종 통과`로 마무리했습니다. 제목은 1440·1024에서 한 줄(26자), 본문은 158자로 1440 4줄·1024 5줄·390 6줄을 지켜 카드 높이(294·311·354)를 유지합니다.
- **09번 미르특수강 카드(2026-12-16 캡틴 지시)**: 종전 `공공조달 · 평동산단` / `뿌리기업 확인과 조달 적격심사 근거 확보` 는 사실과 어긋난다는 캡틴 지적(`"미르특수강 뿌리기업 확인과 조달 적격심사하고는 관계가 없어~실수를 했구나~차라리 외국인근로자 추가고용 연계로 해서 재작성하자"`)으로 다시 썼습니다. 분야는 `기업인증`(칩 `기업인증 · 뿌리기업`), 제목 `뿌리기업 확인으로 외국인근로자 추가고용 연계`, 업체표기는 `(주)미**** · 광주 광산구 · 2026.11` 유지. 본문은 뿌리기업 확인서의 실제 활용처인 **E-9 고용허용인원 20% 추가**와 **E-7-4(숙련기능인력) 전환 연계**로 마무리합니다(국가뿌리산업진흥센터·고용24 안내 기준, 「뿌리산업 외국인 활용 지원제도 운영지침」의 산업부 고용추천서 경로). 분야를 옮기면서 필터 칩 숫자는 `기업인증 4 · 공공조달 1`이 되었고(총 11장 유지), `index.html` 정적 값과 JS 계산값을 함께 맞췄습니다. 본문은 1440 4줄·1024 5줄·390 5줄로 카드 높이(294·311·354)를 그대로 지킵니다.
- **11번 서우인 카드(2026-12-15 캡틴 지시)**: 분야 `자금·행정`(칩 문구 `행정 및 기타 · 규제 신속확인`), `(주)서** · 전남 광양 · 2023.10`. 근거는 MYBOX `1. 물결/(주)서우인규제샌드박스신청` 의 「붙임1 규제신속확인결과통지서」(한국산업기술진흥원, 2023-10-12, 통지서-739)와 「붙임2 규제신속확인답변서」(환경부 대기관리과)입니다. 결론은 ‘허가·승인·인증 불필요’이고, 환경부 참고사항에 **별표 14에 열거되지 않은 방식으로 적용할 때는 관할 지자체 승인**이라는 단서가 붙어 있어 본문에 함께 적습니다. 신청서에 적힌 대표자명·연락처·사업자번호는 사이트에 싣지 않습니다.
- **12번 기찬토건 카드(2026-12-17 캡틴 지시)**: 근거는 MYBOX `1. 물결/132. 기찬토건(주)`(콘크리트블록 MAS 등록 관련·공공조달 상생협력 지원제도·협업기업 신청 자료)입니다. **마무리되지 못한 건**이라 캡틴이 `"마무리 되지 못한 건이긴 한데 다방면으로 검토한 건이니까 너가 잘 버무려서"`라 했고, 미완결 사실을 숨기지 않으면서 검토 범위(벤처나라·직접생산확인·중기부 공공조달 상생협력 지원제도(혁신성장과제)·협력기업 연계 MAS)를 드러내는 방향으로 썼습니다. 분야 `공공조달`(칩 `공공조달 · 상생협력·MAS`), 업체표기 `기***(주) · 전남 나주 · 2022.01`(법인 표기가 업체명 뒤에 오는 실제 상호 형태). 본문 158자로 1440 4줄·1024 4줄·390 6줄. 제목은 확정 시안 `직접생산 미보유 기업의 조달 진입 경로와 상생협력 설계`(27자)가 1440(455px)·1024(379px)에서 두 줄로 넘겨 전 카드 높이를 294→325px로 키웠으므로, 뜻을 그대로 두고 `경로와`→`·` 한 곳만 바꿔 `직접생산 미보유 기업의 조달 진입·상생협력 설계`(24자, 1440 406px·1024 364px)로 한 줄에 맞췄습니다. 필터 칩은 `전체 12 · 기업인증 4 · 공공조달 2 · 법무·노무 3 · 자금·행정 3`(정적 값과 JS 계산값 일치). 이 건의 전체·상생협력 카피는 캡틴이 카드로 확인하고 `"좋아~~고고"`로 승인한 시안입니다.
- 검증: `python3 tools/verify_cases.py` — 1440·1024·390에서 카드 12장의 제목/본문 높이·줄 수·넘침과 01번·02번·09번·12번 문구(제목·칩·`data-cat`·업체표기·본문) 일치, 분야 칩 숫자(`전체 12`·`기업인증 4`·`공공조달 2`)와 필터 동작(기업인증 4장에 09번 포함, 공공조달 2장에 03·12번 포함·09번 없음), 콘솔 에러 0을 확인하고 `downloads/ikbiz-case01-{desktop,laptop,mobile}.png` 를 남깁니다. 카드 문구를 고친 뒤 돌립니다.

## 작성일자 표기 (2026-12-30)

계기: 2026-12-30 캡틴 `"실무칼럼과 동향이슈에 작성일자 표기가 없네 각각 기입해다오"`.

- `COLS[].date`를 단일 원본으로 써서 세 곳에 같은 날짜를 표시한다. 형식은 `YYYY.MM.DD`이고 모두 `<time datetime="YYYY-MM-DD">`로 남긴다.
  - **슬라이드 카드**(`#columns`·`#issues` 12편): 분류 칩 아래 작은 메타 줄 `작성 2026.12.27`.
  - **전체 보기 아카이브**: 각 행 오른쪽 메타에 `작성 2026.12.27`(종전 월 구분 안의 `MM.DD`에서 전체 날짜로 변경).
  - **본문 모달**: 분류 칩 옆(`.modal-meta`)에 `작성 2026.12.27`을 같은 줄에 둔다. 카드 클릭(`data-date`)과 아카이브 행 클릭(`c.date`) 모두 같은 값을 넘긴다. 아카이브 모달에서는 날짜를 숨긴다.
- 카드 제목·요약·본문, 수행 사례, 업무영역 탭, 문의 폼, GA4 스크립트는 건드리지 않았다.
- 검증: `python3 tools/verify_column_dates.py` — 1440·390에서 카드 12편·아카이브 12행·칼럼/이슈 상세 모달의 작성일자 문구·`datetime`·겹침·넘침·줄바꿈을 확인하고, `downloads/ikbiz-column-dates-{desktop,mobile}-*.png` 스크린샷을 남긴다. `verify_brief_carousel.py`·`subset_fonts.py --check` 통과. style.css `?v=20261230v32`, main.js `?v=20261230v29`.

## 실무 칼럼 · 동향 이슈 좌우 슬라이드 (2026-12-16)

계기: 2026-12-15 23:44 캡틴 `"실무칼럼이나 동향이슈도 양 옆으로 슬라이드 되게 만들어다오 전체 보기도 그대로 두고~"` — 수행 사례(`#research`)와 같은 조작감으로 두 섹션도 좌우로 넘긴다.

- **왜 카드가 2장에서 늘었나**: 이전에는 각 섹션이 자기 종류의 **최신 2편만** 2열 grid로 그렸다. 한 화면이 곧 전부라 넘길 페이지가 없어서, 트랙에 자기 종류의 글을 **모두** 싣는다(현재 실무 칼럼 5편·동향 이슈 3편). `전체 N편` 표기와 `전체 보기` 버튼·아카이브 모달은 그대로다.
- **트랙**: `.brief-grid` 는 수행 사례 `.case-track` 과 같은 flex + `scroll-snap-type: x mandatory`. 넓은 화면은 두 장(`flex: 0 0 calc((100% - 18px) / 2)`, gap 18px), 768px 이하는 한 장에 다음 카드가 52px 보이는 폭(기존 모바일 배치 유지). 카드 폭은 1440 531px·1024 453px·820 358px·390 294px 로 수행 사례 카드와 같은 폭이다.
- **조작부**: 카드 아래 `.brief-nav` — 왼쪽에 페이지 점(`.brief-dots`), 오른쪽에 이전/다음 원형 화살표와 `1 / 3` 카운터. CSS는 `.case-nav`·`.case-dot`·`.case-arrow`·`.case-count` 셀렉터에 `.brief-*` 를 병기해 한 벌로 관리한다(모양·호버·disabled·모바일 배치가 수행 사례와 완전히 같다).
- **페이지 수**: 한 화면 2장 → 실무 칼럼 3페이지·동향 이슈 2페이지, 폰 1장 → 5페이지·3페이지. 마지막 페이지는 스크롤 끝에 맞춰지므로 카드가 겹치지 않고, 카운터·점·disabled 상태가 그 위치를 따라간다.
- **JS**(`assets/main.js` `buildSlides()`): 화살표(페이지 단위 이동, 끝에서 disabled), 점(페이지 점프), 가로 스와이프·스크롤, 트랙에 포커스한 뒤 방향키까지 모두 같은 `sync()` 로 맞춘다. 화면 폭 변경·서체 로드(`document.fonts.ready`) 뒤 `rebuild()` 로 카드 폭과 페이지 수를 다시 잰다. 기존의 모바일 전용 `buildSwipe()`·`.swipe-dots` 는 이 두 섹션이 쓰던 유일한 곳이라 함께 걷어냈다.
- **유지된 것**: `칼럼 전체 보기 →`·`동향 전체 보기 →` 버튼과 아카이브 모달(`전체 8 / 실무 칼럼 5 / 동향 이슈 3` 필터, 5행 목록), 카드 클릭 → 글 모달, 카드 호버 틸트·스태거 등장, `전체 N편` 줄.
- **검증**: `python3 tools/verify_brief_carousel.py` — 1440·1024·820·390에서 카드 수(5·3)·카드 높이 동일·페이지 수·첫/끝 페이지의 카운터·점·disabled, 화살표·점·스와이프 이동, 수행 사례 1/6 유지, 두 전체 보기 버튼의 아카이브 모달과 필터 3종 전환, 카드→글 모달, 콘솔 에러·4xx/5xx·가로 넘침 0을 확인하고 `downloads/ikbiz-brief-slide-{desktop,laptop,tablet,mobile}.png` 를 남긴다. `verify_nav`·`verify_cases`·`verify_typography`·`verify_svc_v4`·`verify_contact`·`verify_v3`·`verify_footer`·`subset_fonts.py --check` 통과. CSS `?v=20261216v31`, main.js `?v=20261216v23`.
- `tools/verify_issues_1213.py` 는 2026-12-13의 「섹션마다 2장」 배치를 재는 기록용 스크립트라 지금 실행하면 카드 수에서 실패한다(대체: `verify_brief_carousel.py`).

## 본문 줄바꿈 — 줄 끝 여백 (2026-12-13)

- 계기: 2026-12-13 00:06 캡틴 `"이와 하는 김에 사례 포함 모든 글들에 줄 길이를 보기 좋게 정리하자 어떤 줄은 여백이 너무 많아 보기가 그러네"`.
- 원인: `body` 의 `word-break: keep-all` 은 제목·라벨에서 단어가 쪼개지지 않게 하는 값이지만, 여러 줄로 흐르는 한국어 본문에서는 긴 어절(`기술사업계획서를`, `재구조화해`, `중소벤처기업유통원·창업진흥원·KISA·TIPA`)이 통째로 다음 줄로 넘어가 줄 끝에 큰 빈 여백을 남겼다.
- 처방: `body` 의 `keep-all` 은 그대로 두고 **긴 본문 문단·목록에만** `word-break: normal; overflow-wrap: break-word` 를 준다(`assets/style.css` 의 「본문 줄바꿈」 블록). 대상은 `.modal-body p·li·.tip·.quote`(업무영역 `.svc-panel-body` 포함), `.case-item p`, `.profile-copy p`, `.cred li span`, `.sec-head .desc`, `.aside-note`, `.brief-note`, `.brief-card .one-line`, `.contact .lead`. 제목·라벨·버튼·칩·네비·`.hero .sub` 는 `keep-all` 유지 — 단어가 쪼개지면 더 어색하다. (정렬은 이날 `left` 였고, 같은 날 밤 캡틴 지시로 `justify` 로 바뀐다 — 아래 「본문 양끝 정렬」.)
- 효과(줄 끝 여백 = 내용 상자 오른쪽 끝 − 그 줄 오른쪽 끝, 마지막 줄 제외 / 1440): 수행 사례 평균 21.9 → 6.2px(최악 82.8 → 13.8px), 회사소개 본문 36.8 → 7.1px(63.2 → 11.2px), 섹션 소개문 28.3 → 10.5px(74.0 → 15.6px), 칼럼 모달 본문 24.7 → 6.9px. 모바일 390에서도 수행 사례 29.6 → 6.5px. 카드 높이는 1440 294px·1024 311px·390 354px 로 10장 모두 동일(줄 수 변화 없음).
- 남은 여백: 모바일 회사소개 첫 문단의 `·KISA·TIPA` 처럼 `·` 로 이은 영문 목록은 한 덩어리로 다음 줄로 넘어가 한 줄만 42.7px 남는다(영문 단어를 쪼개지 않으려는 의도 — 같은 날 밤 justify 적용 때 `<wbr>` 로 8.3px까지 줄였다). 히어로 소개문 `.hero .sub` 는 `keep-all` 이라 한 줄에 42.8px(1440) 남는다.
- 검증: `python3 tools/verify_typography.py` — 본문 블록별 줄 수·줄 끝 여백(평균·최악)을 1440·390에서 재고 `downloads/ikbiz-typography-{태그}.json` 에 남긴다. 전후 그림은 `python3 tools/shot_type_compare.py`(`VERIFY_TAG=before|after`) — `downloads/ikbiz-{case01,services,about,column-modal}-{태그}-{desktop,mobile}.png`.

## 본문 양끝 정렬 — justify (2026-12-13)

- 계기: 2026-12-13 00:29 캡틴 `"이왕이면 모든 줄의 길이를 위아래 모두 맞춰줬음 좋겠네"` — 줄 끝 여백을 줄인 것으로는 부족하고, 마지막 줄을 뺀 모든 줄의 오른쪽 끝이 내용 상자 끝에 딱 맞아야 한다.
- 처방: 「본문 줄바꿈」 블록 바로 아래에 `text-align: justify` 블록을 따로 둔다(`assets/style.css`). 대상은 여러 줄로 흐르는 본문만 — `.modal-body p·li·.tip·.quote`(업무영역 `.svc-panel-body` 포함), `.case-item p`, `.profile-copy p`, `.sec-head .desc`, `.aside-note`, `.contact .lead`. 1줄짜리 라벨·인라인(`.cred li span`, `.brief-card .one-line`)은 제외. 마지막 줄은 `text-align-last` 기본값(`auto`=start)이라 왼쪽 정렬로 남는다.
- 효과: 1440·390 모두 본문 블록의 마지막 줄을 뺀 모든 줄의 줄 끝 여백이 **0.0px**(전수 측정). 줄바꿈 위치·줄 수는 그대로라 카드 높이(1440 294px·1024 311px·390 354px)도 변하지 않았다. 한글 `word-break: normal` 조판이라 늘어난 폭은 글자 사이에 고르게 분배되고, 한 줄에서 가장 크게 늘어난 경우도 0.02~0.05em 수준이다.
- 모바일 첫 문단의 `한국중소벤처기업유통원·창업진흥원·KISA·TIPA` 는 `·` 로 이은 영문 목록이 한 덩어리로 넘어가 한 줄이 42.7px 비었다. `·` 뒤에 `<wbr>` 을 넣어 목록 안에서 끊기게 했고, 그 줄의 여백은 8.3px(0.02em)로 줄었다(줄 수 6줄 그대로). `<wbr>` 은 글자를 더하지 않아 본문 텍스트·폰트 서브셋에는 영향이 없다.
- 검증: `python3 tools/verify_typography.py`(줄 끝 여백 0 확인) + `verify_cases`·`verify_nav`·`verify_v3`·`verify_contact`·`verify_footer`. CSS 캐시버스터 `v20261213v27`.

## 모달 스크롤 위치 (2026-12-13)

- 증상: 글을 아래까지 읽고 모달을 닫은 뒤 다른 글을 열면, 새 글이 첫 줄이 아니라 **직전 글에서 보던 위치**부터 보였다(실측: 글 A를 끝까지 스크롤 → 닫기 → 글 B 열기에서 `scrollTop` 1021).
- 원인: 모달을 닫으면 `hidden` 이 붙고, 브라우저는 그때의 스크롤 위치를 기억한다. `showContent()` 의 `panel.scrollTop = 0` 은 `hidden` 상태에서 호출되어 브라우저가 되살린 값을 지우지 못했다(`startModal()` 이 그 뒤에 `hidden` 을 푼다).
- 처방: `startModal()` 에서 `hidden` 을 풀고 리플로(`void modal.offsetWidth`)를 강제한 직후 `panel.scrollTop = 0` 을 둔다(`assets/main.js`, v20261213v20). 아카이브 ↔ 글 이동처럼 모달이 열린 채 바뀌는 경로는 기존 `showContent()` 초기화가 그대로 처리한다.
- 확인: 같은 순서에서 `scrollTop` 0, 콘솔 에러 0(1440·390).

## 칼럼 섹션 문구 (2026-12-13)

- `brief-count` 에서 `· 매주 일요일 한 편씩 올립니다` 를 빼고 `전체 N편` 만 남긴다(캡틴 `"매주 일요일 1편씩 올립니다도 삭제하자"`). 아카이브 상단 `archive-note`(`assets/main.js`)도 같은 문구를 빼고 `"제도와 기준은 공고 시점에 따라 달라지므로, 실제 적용 전에는 공고문과 규정 원문을 다시 확인합니다."` 만 남긴다. main.js 캐시버스터 `v20261213v17`.

## 업무영역 탭 — C안 슬림 폰트 + 탭↔카드 색 연동 (2026-12-13, 방향 1)

배경: C안 배포 뒤 캡틴 `"1번으로 하되, 글 굵기나 두께를 줄이자 더 촌스럽게 느껴져"` — 두꺼운 라벨을 가볍게 빼고, 탭과 아래 카드가 같은 영역 색으로 이어지게(방향 1) 잡았다.

- **라벨**: `.svc-tab` 자체가 라벨 폰트를 갖는다 — Gmarket Sans **500**(`@font-face` 500 = `GmarketSansMedium.woff2`), 데스크톱 **15px** / 1020 이하 **14px** / 880 이하 **13.5px**, `letter-spacing: -0.015em`. 비선택 `#64748B`, 선택·호버 `#0A2342` — 선택 상태에서도 웨이트는 500 그대로라 두꺼워지지 않고 색 대비로만 구분된다.
- **넘버 뱃지**: `min-width 32px · height 23px · padding 0 9px · 11px · weight 600`(1020 이하 30/22/8px·10.5px, 880 이하 29/21/8px·10.5px).
- **파스텔 팔레트 한 벌로 통일**: `#svc-tab-N, .svc-panel[data-svc="N"]` 가 같은 커스텀 프로퍼티를 받는다 — `--svc-bar`(액센트) `--svc-bg`/`--svc-fg`(뱃지) `--svc-bg-on`/`--svc-fg-on`(호버) `--svc-soft`(선택 탭 면) `--svc-edge`(뱃지 테두리). 01 스카이 `#2B6CB0`/`#EDF4FD`, 02 민트 `#1F7A65`/`#EAF7F2`, 03 라벤더 `#5E46B2`/`#F2EEFC`, 04 피치 `#C26624`/`#FDF2E8`, 05 로즈 `#A84270`/`#FAEDF3`.
- **선택 탭**: `background: var(--svc-soft)` + `border-radius: 12px 12px 0 0` 로 하단 라인에 맞닿는 파스텔 면을 채운다(호버 중에도 선택 면이 유지되도록 선택 규칙을 뒤에 둔다). 하단 포인트 바는 `3px → 2px`.
- **카드 연동**: `assets/main.js` 의 `renderService()` 가 `.svc-panel` 에 `data-svc="1"~"5"` 를 세운다(`index.html` 초기값 `data-svc="1"`). 카드 상단 `::before` 얇은 액센트 라인(`height 2.5px`, 좌우 26px 인셋, `linear-gradient` 로 양끝 페이드, `opacity .6`)·`업무영역 0N` 뱃지 배경/테두리/글자색·`.svc-panel-body h4` 소제목 색이 모두 그 영역 색을 따른다. 카드 여백은 `margin-top 20px → 16px` 로 살짝 붙였다.
- **모션**: 호버 시 하단 2px 바 `scaleX(.6) opacity .55`, 뱃지 `scale(1.05)`, 라벨 `translateY(-1px)`, 탭 면 `#F7FAFD`. `prefers-reduced-motion` 은 전역 규칙이 끈다.
- **검증**: `python3 tools/verify_svc_v4.py` — 1440/1000/390에서 라벨 500·크기(15/14/13.5px)·Medium 파일 사용, 선택 탭 파스텔 면, 탭 1~5 클릭 시 `data-svc`·뱃지·상단 라인 색 연동, 호버 바 `scaleX(.6)`/뱃지 `scale(1.05)`, 콘솔 에러·가로 넘침 0을 확인하고 `downloads/ikbiz-svc-v3-desktop.png`·`ikbiz-svc-v3-mobile.png` 를 남긴다. `subset_fonts.py --check`·`verify_nav.py`·`verify_typography.py` 통과. style.css `?v=20261213v30`, main.js `?v=20261213v22`.

<details><summary>C안 1차(2026-12-13 오전) 기록</summary>

- 이전의 알약 트랙(둥근 배경·테두리·그림자)을 없애고, `.svc-tabs` 는 `border-bottom: 1px solid #E5EDF6` 하단 라인 하나만 남긴다(배경·테두리·그림자·`border-radius` 0). 데스크톱은 `flex: 1 1 0` 5등분 + `gap: clamp(10px, 3vw, 40px)`, 880 이하에서는 `overflow-x: auto` 가로 스크롤(`flex: 0 0 auto`).
- 라벨은 Gmarket Sans 700, 16.5 / 15 / 14.5px, 뱃지 38/27/11.5px — 두껍다는 피드백으로 위 v4에서 500·15px로 내렸다.
- 모션: 각 탭 `::after` `height: 3px`, 호버 `scaleX(.65) opacity .65`, 선택 `scaleX(1)`.
- 저장: `downloads/ikbiz-svc-pastel-c-desktop.png`·`ikbiz-svc-pastel-c-mobile.png`, style.css `?v=20261213v29`.

</details>

## 배경

- 히어로·문의 섹션: 사진 없이 딥블루 그라데이션 + 은은한 그리드.
- 히어로 중앙 소개 문구(`.hero-copy .sub`, 2026-12-11 캡틴 지시로 복원): "기업 현장에 필요한 다섯 영역을 아우르는 실무 중심의 경영지도를 제공합니다. 기업의 현황을 먼저 진단하고, 인증·조달·법무·노무·자금·행정 전반의 실행과 서류를 체계적으로 정리해 드립니다." — 같은 날 오전에 넣었던 '원문 대조·사규 직접 작성·현장 실사' 문구는 `"중앙에 소개문구는 이전이 낫네"` 지시로 되돌렸다. 업무영역 `.desc`·`.aside-note` 는 그대로 둔다.
- 동향 이슈(`#issues`): `assets/section-industry.jpg` 를 5.5% 블루톤 워시로 깔아 분위기만 냅니다(카드·글자 가독성 유지).

## 문의

- 전화 010-6315-4177
- 이메일 rcm79@naver.com
- 주소 전남광주통합특별시 북구 첨단연신로 45, 첨단리채비즈타워 B동 505호
- 폼 위 안심 문구(`.form-promise`, 2026-12-11): `#form-fields` 맨 앞의 `ul` 4항목 — 1차 상담 무료 · 비밀 유지 · 원치 않는 영업 연락 없음 · 영업일 기준 당일~익일 회신. 항목은 `white-space: nowrap` 이라 뜻이 끊기지 않고 항목 단위로만 줄바꿈된다(1440 한 줄 / 390 두 줄). 접수 화면으로 넘어가면 `#form-fields` 와 함께 숨는다.
- 검증: `python3 tools/verify_v3.py` — 히어로 하단 바·안심 문구·히어로 보조문구(복원본)를 1440·390에서 확인하고, 콘솔 에러·4xx/5xx·가로 넘침, 폼 제출 흐름(전송은 가로채 가짜 성공)까지 점검하며 `downloads/ikbiz-hero-v3.png`·`ikbiz-contact-v3.png`·`ikbiz-hero-mobile-v3.png`·`ikbiz-contact-mobile-v3.png` 를 남긴다.
