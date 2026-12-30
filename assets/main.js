/* 일광경영연구원 — interface behaviour
   header state / column data / archive / hero entry / scroll reveal /
   eased anchors / modal / inquiry form */

(function () {
  "use strict";

  var mq = window.matchMedia("(prefers-reduced-motion: reduce)");
  function reduced() { return mq.matches; }

  var doc = document.documentElement;

  /* ── header state / scroll progress ───────────────────────────────── */
  var head = document.getElementById("head");
  var prog = document.getElementById("scroll-progress");
  var ticking = false;

  function syncHead() {
    var y = window.pageYOffset || doc.scrollTop;
    head.classList.toggle("solid", y > 36);
    ticking = false;
  }

  function syncProgress() {
    if (!prog) return;
    var range = doc.scrollHeight - window.innerHeight;
    var p = range > 0 ? (window.pageYOffset || doc.scrollTop) / range : 0;
    p = p < 0 ? 0 : p > 1 ? 1 : p;
    prog.style.transform = "scaleX(" + p.toFixed(4) + ")";
  }

  window.addEventListener("scroll", function () {
    if (!ticking) {
      ticking = true;
      window.requestAnimationFrame(function () { syncHead(); syncProgress(); });
    }
  }, { passive: true });
  syncHead();
  syncProgress();

  /* ── column data ──────────────────────────────────────────────────────
     새 글을 올릴 때: 아래 COLS 맨 앞에 한 줄 추가하고,
     <template id="col-N"> 본문을 index.html 아래쪽에 추가하면 됩니다.
     각 섹션은 자기 종류의 글을 모두 슬라이드 트랙에 그리고, 아카이브는 전체를 보여 줍니다.
     kind: "column" = 실무 칼럼, "issue" = 동향 이슈
     date: YYYY-MM-DD (정렬과 카드·아카이브·본문 모달의 작성일자에 쓰입니다) */
  var COLS = [
    {
      src: "col-11", kind: "issue", date: "2026-12-27", cat: "세제·정책",
      title: "2027년 달라지는 세법, 우리 회사에 뭐가 바뀌나",
      sub: "12.22 공포 · 2027.1.1 시행 · 지방 연구·투자 공제 확대 · 중소기업 감면 단계적 축소 · 가업상속 7.1",
      one: "지방에서 연구하고 투자하면 세금을 더 돌려받고, 중소기업 감면은 3년에 걸쳐 절반으로 줄어듭니다."
    },
    {
      src: "col-12", kind: "column", date: "2026-12-27", cat: "조달 실무",
      title: "2027년 조달청 비수도권 기업 우대 개편과 호남권 권역별 전략",
      sub: "지방우대지수 기준 · 적격심사 지역 가점 0.5~1.5점 · 광주 5구 2권역 · 목포 등 3권역 · 전남 16개 군 4권역",
      one: "회사가 있는 지역에 따라 입찰 가점이 달라집니다. 아직 추진 중인 개정이라 확정된 것부터 가려 봤습니다."
    },
    {
      src: "col-9", kind: "issue", date: "2026-12-20", cat: "제조·공급망",
      title: "가공할만한 중국 선전의 제조 경쟁력",
      sub: "화창베이 · 공장점 · 2시간 공급망 · AI 설계 20분 · 시제품 2시간",
      one: "부품·설계·시제품·물류가 한 건물에서 끝납니다. 국내 기업이 옮길 것과 경계할 것을 갈랐습니다."
    },
    {
      src: "col-10", kind: "column", date: "2026-12-20", cat: "조달 실무",
      title: "나라장터 종합쇼핑몰 원산지증명서 제도",
      sub: "2026.12.1 사전 제출 개시 · 2027.1.1 미제출 품목 '조립국(가공국) 대한민국' · 51%·85% 기준",
      one: "증명서를 내지 않아도 등록·계약은 유지됩니다. 달라지는 것은 쇼핑몰에 찍히는 원산지 표기입니다."
    },
    {
      src: "col-7", kind: "issue", date: "2026-12-13", cat: "지역·산업",
      title: "광주 군공항 250만 평, 반도체 산단은 어디까지 왔나",
      sub: "826만㎡ · 입주협약 1월 7일 · 1단계 63만 평 · 2030년 6월 양산",
      one: "부지와 전력·용수는 숫자가 나왔습니다. 남은 것은 주민투표와 미군 시설입니다."
    },
    {
      src: "col-8", kind: "issue", date: "2026-12-13", cat: "정책·예산",
      title: "2027년 중기부 예산 18조 2,869억 원, 어디에 실렸나",
      sub: "본예산 대비 10.7% · 정부안 대비 2,145억 증액 · R&D 2조 5,644억",
      one: "증액의 중심은 보증과 소상공인 융자, 그리고 창업·R&D입니다."
    },
    {
      src: "col-6", kind: "column", date: "2026-12-13", cat: "정책자금",
      title: "2027년 연초 정책자금, 12월에 먼저 정리할 서류 순서",
      sub: "중진공·기보·신보 · 결산·인증·체납 3단계 · 접수 1월 첫 주",
      one: "공고를 기다리는 동안 묶어 둘 서류가 정해져 있습니다."
    },
    {
      src: "col-5", kind: "issue", date: "2026-12-13", cat: "지역·성장",
      title: "5극3특 성장엔진 사업화 지원, 컨소시엄 2년 최대 10억 원",
      sub: "2027년 국비 543억 원 · 공고 12월 21일",
      one: "권역 안 중소기업 2개사 이상이 한 컨소시엄을 이뤄야 신청할 수 있습니다."
    },
    {
      src: "col-3", kind: "column", date: "2026-12-09", cat: "기업인증",
      title: "메인비즈 현장평가, 600점과 700점 사이에서 갈리는 것",
      sub: "2026년 개정 평가지표 45문항 1,000점 기준",
      one: "자가진단 600점으로는 부족합니다. 배점 구조와 증빙 준비 순서를 봅니다."
    },
    {
      src: "col-4", kind: "column", date: "2026-12-09", cat: "조달 실무",
      title: "벤처나라·MAS 진입 전, 물품식별번호부터 정리하는 순서",
      sub: "물품목록번호 16자리 · 세부품명번호 10자리 · 목록화 처리기간",
      one: "'등록'이 세 가지입니다. 번호 구조를 알면 일정이 보입니다."
    },
    {
      src: "col-1", kind: "column", date: "2026-12-09", cat: "공공조달",
      title: "지방계약법 시행령 개정 이후, 소부장·뿌리기업이 확인할 두 개의 가점 표",
      sub: "2026년 11월 24일 시행 · 지방계약법 시행령 제36853호",
      one: "지자체 자체 단가계약의 문이 열렸습니다. 같은 인증이 어느 입찰에서 몇 점이 되는지 정리했습니다."
    },
    {
      src: "col-2", kind: "column", date: "2026-12-09", cat: "기업인증",
      title: "관급 납품 제조기업이 가족친화인증을 먼저 보는 이유",
      sub: "아스콘·레미콘 MAS 2단계와 조달청 총액입찰의 신인도 항목",
      one: "메인비즈·소부장이 점수가 되지 않는 입찰에도 남아 있는 항목이 있습니다."
    }
  ];

  COLS.sort(function (a, b) { return a.date < b.date ? 1 : a.date > b.date ? -1 : 0; });

  function kindLabel(kind) { return kind === "issue" ? "동향 이슈" : "실무 칼럼"; }
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function dateDots(iso) { return (iso || "").replace(/-/g, "."); }
  function ofKind(kind) {
    return COLS.filter(function (c) { return c.kind === kind; });
  }
  function findCol(src) {
    for (var i = 0; i < COLS.length; i++) { if (COLS[i].src === src) return COLS[i]; }
    return null;
  }

  function buildCard(c, idx) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = "brief-card";
    b.setAttribute("data-modal", "");
    b.setAttribute("data-kicker", kindLabel(c.kind) + " " + pad(idx) + " · " + c.cat);
    b.setAttribute("data-title", c.title);
    b.setAttribute("data-sub", c.sub);
    b.setAttribute("data-src", c.src);
    b.setAttribute("data-date", c.date);
    b.innerHTML =
      '<span class="brief-top"><span class="chip"></span><span class="brief-idx">' + pad(idx) + '</span></span>' +
      '<span class="brief-date">작성 <time></time></span>' +
      '<h3></h3>' +
      '<span class="one-line"></span>' +
      '<span class="read">전문 읽기 <span aria-hidden="true">→</span></span>';
    b.querySelector(".chip").textContent = c.cat;
    var cardDate = b.querySelector(".brief-date time");
    cardDate.setAttribute("datetime", c.date);
    cardDate.textContent = dateDots(c.date);
    b.querySelector("h3").textContent = c.title;
    b.querySelector(".one-line").textContent = c.one;
    return b;
  }

  function renderSections() {
    [["column", "column-grid"], ["issue", "issue-grid"]].forEach(function (pair) {
      var grid = document.getElementById(pair[1]);
      if (!grid) return;
      var list = ofKind(pair[0]);
      list.forEach(function (c, i) {
        grid.appendChild(buildCard(c, i + 1));
      });
      document.querySelectorAll('[data-count="' + pair[0] + '"]').forEach(function (el) {
        el.textContent = String(list.length);
      });
    });
  }

  renderSections();

  /* ── services — five tabs on top, one detail card below ───────────── */
  var svcTabs = Array.prototype.slice.call(document.querySelectorAll(".svc-tab"));
  var svcPanel = document.getElementById("svc-panel");
  var svcPanelInner = document.getElementById("svc-panel-inner");
  var svcKicker = document.getElementById("svc-panel-kicker");
  var svcTitle = document.getElementById("svc-panel-title");
  var svcSub = document.getElementById("svc-panel-sub");
  var svcBody = document.getElementById("svc-panel-body");
  var svcIndex = -1;
  var narrowTabs = window.matchMedia("(max-width: 768px)");

  function renderService(i, animate) {
    var btn = svcTabs[i];
    if (!btn) return;
    var tpl = document.getElementById(btn.getAttribute("data-src"));
    if (!tpl) return;

    svcIndex = i;
    svcKicker.textContent = btn.getAttribute("data-kicker") || "";
    svcTitle.textContent = btn.getAttribute("data-title") || "";
    svcSub.textContent = btn.getAttribute("data-sub") || "";
    svcBody.innerHTML = "";
    svcBody.appendChild(tpl.content.cloneNode(true));
    svcPanel.setAttribute("aria-labelledby", btn.id);
    /* the card carries its tab's palette — style.css keys .svc-panel[data-svc] */
    svcPanel.setAttribute("data-svc", String(i + 1));

    svcTabs.forEach(function (b, j) {
      b.setAttribute("aria-selected", j === i ? "true" : "false");
      b.tabIndex = j === i ? 0 : -1;
    });

    if (animate && !reduced()) {
      svcPanelInner.classList.remove("swap");
      void svcPanelInner.offsetWidth;      // restart the transition
      svcPanelInner.classList.add("swap");
    }

    /* the tab bar scrolls sideways on phones — keep the chosen tab in view.
       Only on a real tab change: on the first render the bar is far below the
       fold and "nearest" dragged the whole page down to it as the site opened. */
    if (animate && narrowTabs.matches && btn.scrollIntoView) {
      btn.scrollIntoView({ block: "nearest", inline: "nearest" });
    }
  }

  svcTabs.forEach(function (btn, i) {
    btn.addEventListener("click", function () {
      if (i === svcIndex) return;
      renderService(i, true);
    });

    btn.addEventListener("keydown", function (e) {
      var next = i;
      if (e.key === "ArrowRight") next = (i + 1) % svcTabs.length;
      else if (e.key === "ArrowLeft") next = (i - 1 + svcTabs.length) % svcTabs.length;
      else if (e.key === "Home") next = 0;
      else if (e.key === "End") next = svcTabs.length - 1;
      else return;
      e.preventDefault();
      renderService(next, true);
      svcTabs[next].focus();
    });
  });

  if (svcTabs.length) renderService(0, false);

  /* ── briefing carousels — 실무 칼럼 · 동향 이슈 ─────────────────────
     두 섹션의 카드는 수행 사례와 같은 한 줄 트랙에 모두 늘어섭니다.
     넓은 화면은 두 장씩, 폰은 한 장씩(다음 카드가 살짝 보임) 보이고,
     좌우 화살표·페이지 카운터·점이 스냅된 위치를 그대로 따라갑니다. */
  var slideGroups = [];

  function buildSlides(cfg) {
    var track = document.getElementById(cfg.track);
    var dots = document.getElementById(cfg.dots);
    var prev = document.getElementById(cfg.prev);
    var next = document.getElementById(cfg.next);
    var count = document.getElementById(cfg.count);
    if (!track || !dots || !prev || !next || !count) return;
    if (!track.children.length) return;

    function gap() {
      var s = window.getComputedStyle(track);
      return parseFloat(s.columnGap || s.gap || "0") || 0;
    }

    function cardStep() {
      var first = track.children[0];
      return first ? first.getBoundingClientRect().width + gap() : 0;
    }

    function perView() {
      var step = cardStep();
      if (!step || !track.clientWidth) return 1;
      return Math.max(1, Math.round((track.clientWidth + gap()) / step));
    }

    function pageCount() {
      return Math.max(1, Math.ceil(track.children.length / perView()));
    }

    function maxScroll() {
      return Math.max(0, track.scrollWidth - track.clientWidth);
    }

    /* +1px: 마지막 페이지는 스크롤이 끝에서 잘려 정확히 반 페이지 지점에
       서므로, 0.5 경계에서 반올림이 흔들리지 않게 살짝 민다. */
    function page() {
      var pageStep = cardStep() * perView();
      if (!pageStep) return 0;
      var pages = pageCount();
      /* 끝까지 스크롤한 상태는 반올림 경계(카드 수가 홀수면 정확히 반 페이지)에
         걸려 1~2px 차이로 한 페이지 전으로 읽히므로, 끝에 닿았으면 마지막 페이지다. */
      if (track.scrollLeft >= maxScroll() - 2) return pages - 1;
      var cur = Math.round((track.scrollLeft + 1) / pageStep);
      return Math.max(0, Math.min(pages - 1, cur));
    }

    function sync() {
      var pages = pageCount();
      var cur = page();
      count.textContent = (cur + 1) + " / " + pages;
      Array.prototype.forEach.call(dots.children, function (d, j) {
        if (j === cur) d.setAttribute("aria-current", "true");
        else d.removeAttribute("aria-current");
      });
      prev.disabled = cur <= 0;
      next.disabled = cur >= pages - 1;
    }

    function goTo(p, smooth) {
      var target = Math.max(0, Math.min(pageCount() - 1, p));
      var left = Math.min(target * cardStep() * perView(), maxScroll());
      if (smooth && !reduced() && track.scrollTo) {
        track.scrollTo({ left: left, behavior: "smooth" });
      } else {
        track.scrollLeft = left;
        sync();
      }
    }

    function buildDots() {
      var pages = pageCount();
      dots.innerHTML = "";
      for (var i = 0; i < pages; i++) {
        (function (idx) {
          var b = document.createElement("button");
          b.type = "button";
          b.className = "brief-dot";
          b.setAttribute("aria-label", (idx + 1) + "번째 페이지 보기");
          b.addEventListener("click", function () { goTo(idx, true); });
          dots.appendChild(b);
        })(i);
      }
      dots.style.display = pages > 1 ? "" : "none";
    }

    function rebuild() {
      track.scrollLeft = 0;          // 화면 폭이 바뀌면 카드 1부터 다시
      buildDots();
      sync();
    }

    buildDots();
    sync();

    prev.addEventListener("click", function () { goTo(page() - 1, true); });
    next.addEventListener("click", function () { goTo(page() + 1, true); });

    var queued = false;
    track.addEventListener("scroll", function () {
      if (queued) return;
      queued = true;
      window.requestAnimationFrame(function () { queued = false; sync(); });
    }, { passive: true });

    /* the track is focusable, so the keyboard can page it too */
    track.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") { e.preventDefault(); goTo(page() + 1, true); }
      else if (e.key === "ArrowLeft") { e.preventDefault(); goTo(page() - 1, true); }
    });

    slideGroups.push({ rebuild: rebuild });
  }

  buildSlides({ track: "column-grid", dots: "column-dots", prev: "column-prev", next: "column-next", count: "column-count" });
  buildSlides({ track: "issue-grid", dots: "issue-dots", prev: "issue-prev", next: "issue-next", count: "issue-count" });

  var slideTimer = null;
  window.addEventListener("resize", function () {
    window.clearTimeout(slideTimer);
    slideTimer = window.setTimeout(function () {
      slideGroups.forEach(function (g) { g.rebuild(); });
    }, 160);
  });

  /* 서체가 놓인 뒤 카드 폭이 미세하게 달라지므로 페이지 계산을 한 번 더 맞춘다 */
  if (document.fonts && document.fonts.ready && document.fonts.ready.then) {
    document.fonts.ready.then(function () {
      slideGroups.forEach(function (g) { g.rebuild(); });
    });
  }

  /* ── cases — field filter over a horizontal snap carousel ───────────
     two cards per view on wide screens, one per view on phones; the arrows,
     the page counter and the dots all follow the snapped position. */

  var caseTrack = document.getElementById("case-track");
  var casePrev = document.getElementById("case-prev");
  var caseNext = document.getElementById("case-next");
  var caseCount = document.getElementById("case-count");
  var caseDots = document.getElementById("case-dots");
  var caseFilters = Array.prototype.slice.call(document.querySelectorAll(".case-filter"));
  var caseCat = "all";

  function caseCards() {
    if (!caseTrack) return [];
    return Array.prototype.slice.call(caseTrack.children).filter(function (el) {
      return el.classList && el.classList.contains("case-item");
    });
  }

  function caseVisible() {
    return caseCards().filter(function (el) { return !el.hasAttribute("hidden"); });
  }

  function caseGap() {
    var s = window.getComputedStyle(caseTrack);
    return parseFloat(s.columnGap || s.gap || "0") || 0;
  }

  function caseStep() {
    var first = caseVisible()[0];
    return first ? first.getBoundingClientRect().width + caseGap() : 0;
  }

  function casePerView() {
    var step = caseStep();
    if (!step || !caseTrack.clientWidth) return 1;
    return Math.max(1, Math.round((caseTrack.clientWidth + caseGap()) / step));
  }

  function casePages() {
    return Math.max(1, Math.ceil(caseVisible().length / casePerView()));
  }

  function caseMaxScroll() {
    return Math.max(0, caseTrack.scrollWidth - caseTrack.clientWidth);
  }

  function casePage() {
    var pageStep = caseStep() * casePerView();
    if (!pageStep) return 0;
    var cur = Math.round(caseTrack.scrollLeft / pageStep);
    return Math.max(0, Math.min(casePages() - 1, cur));
  }

  function syncCase() {
    if (!caseTrack) return;
    var pages = casePages();
    var cur = casePage();
    if (caseCount) caseCount.textContent = (cur + 1) + " / " + pages;
    if (caseDots) {
      Array.prototype.forEach.call(caseDots.children, function (d, j) {
        if (j === cur) d.setAttribute("aria-current", "true");
        else d.removeAttribute("aria-current");
      });
    }
    if (casePrev) casePrev.disabled = cur <= 0;
    if (caseNext) caseNext.disabled = cur >= pages - 1;
  }

  function goToPage(p, smooth) {
    if (!caseTrack) return;
    var target = Math.max(0, Math.min(casePages() - 1, p));
    var left = Math.min(target * caseStep() * casePerView(), caseMaxScroll());
    if (smooth && !reduced() && caseTrack.scrollTo) {
      caseTrack.scrollTo({ left: left, behavior: "smooth" });
    } else {
      caseTrack.scrollLeft = left;
      syncCase();
    }
  }

  function buildCaseDots() {
    if (!caseDots) return;
    var pages = casePages();
    caseDots.innerHTML = "";
    for (var i = 0; i < pages; i++) {
      (function (idx) {
        var b = document.createElement("button");
        b.type = "button";
        b.className = "case-dot";
        b.setAttribute("aria-label", (idx + 1) + "번째 페이지 보기");
        b.addEventListener("click", function () { goToPage(idx, true); });
        caseDots.appendChild(b);
      })(i);
    }
    caseDots.style.display = pages > 1 ? "" : "none";
  }

  function applyCaseFilter(cat) {
    if (!caseTrack) return;
    caseCat = cat || "all";
    caseCards().forEach(function (el) {
      var on = caseCat === "all" || el.getAttribute("data-cat") === caseCat;
      if (on) el.removeAttribute("hidden");
      else el.setAttribute("hidden", "");
    });
    caseFilters.forEach(function (b) {
      var on = b.getAttribute("data-cat") === caseCat;
      b.setAttribute("aria-pressed", on ? "true" : "false");
    });
    caseTrack.scrollLeft = 0;          // every filter starts again at card 1
    buildCaseDots();
    syncCase();
  }

  if (caseTrack) {
    var allCards = caseCards();
    caseFilters.forEach(function (b) {
      var cat = b.getAttribute("data-cat");
      var n = cat === "all" ? allCards.length : allCards.filter(function (el) {
        return el.getAttribute("data-cat") === cat;
      }).length;
      var out = b.querySelector("[data-cat-count]");
      if (out) out.textContent = String(n);
      if (!n && cat !== "all") b.hidden = true;

      b.addEventListener("click", function () { applyCaseFilter(cat); });
    });

    applyCaseFilter("all");

    if (casePrev) casePrev.addEventListener("click", function () { goToPage(casePage() - 1, true); });
    if (caseNext) caseNext.addEventListener("click", function () { goToPage(casePage() + 1, true); });

    var caseQueued = false;
    caseTrack.addEventListener("scroll", function () {
      if (caseQueued) return;
      caseQueued = true;
      window.requestAnimationFrame(function () { caseQueued = false; syncCase(); });
    }, { passive: true });

    caseTrack.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") { e.preventDefault(); goToPage(casePage() + 1, true); }
      else if (e.key === "ArrowLeft") { e.preventDefault(); goToPage(casePage() - 1, true); }
    });

    var caseTimer = null;
    window.addEventListener("resize", function () {
      window.clearTimeout(caseTimer);
      caseTimer = window.setTimeout(function () {
        caseTrack.scrollLeft = 0;
        buildCaseDots();
        syncCase();
      }, 160);
    });
  }

  /* ── scroll reveal ────────────────────────────────────────────────── */
  var revealEls = document.querySelectorAll(".reveal");

  // give each child of a staggered group its index, so they rise in sequence
  document.querySelectorAll("[data-stagger]").forEach(function (group) {
    Array.prototype.forEach.call(group.children, function (child, i) {
      child.style.setProperty("--i", i);
    });
  });

  if (!reduced() && "IntersectionObserver" in window) {
    var narrowView = window.matchMedia("(max-width: 768px)");
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("in");
          io.unobserve(entry.target);
        }
      });
    }, {
      rootMargin: narrowView.matches ? "0px 0px -6% 0px" : "0px 0px -10% 0px",
      threshold: narrowView.matches ? 0.08 : 0.12
    });

    revealEls.forEach(function (el) { io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add("in"); });
  }

  /* ── eased anchor scrolling ───────────────────────────────────────── */
  var scrolling = false;
  var scrollToken = 0;

  function scrollToY(targetY) {
    if (reduced()) {
      window.scrollTo(0, targetY);
      return;
    }

    var startY = window.pageYOffset || doc.scrollTop;
    var dist = targetY - startY;
    if (Math.abs(dist) < 2) return;

    var dur = Math.min(1050, Math.max(480, Math.abs(dist) * 0.5));
    var t0 = null;
    var token = ++scrollToken;

    // the document's native smooth scroll would fight the frame-by-frame loop
    var prevBehavior = doc.style.scrollBehavior;
    doc.style.scrollBehavior = "auto";
    scrolling = true;

    function ease(t) {
      return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
    }

    function step(now) {
      if (token !== scrollToken) return;      // superseded or cancelled
      if (t0 === null) t0 = now;
      var p = Math.min(1, (now - t0) / dur);
      window.scrollTo(0, Math.round(startY + dist * ease(p)));
      if (p < 1) {
        window.requestAnimationFrame(step);
      } else {
        doc.style.scrollBehavior = prevBehavior;
        scrolling = false;
      }
    }

    window.requestAnimationFrame(step);
  }

  function stopScroll() {
    if (!scrolling) return;
    scrollToken++;
    scrolling = false;
    doc.style.scrollBehavior = "";
  }

  // 착지 오프셋: 헤더 높이 + 여유. CSS scroll-margin-top 이 더 넉넉하면 그 값을 따른다
  // (회사소개 #about 처럼 섹션 머리 여백 없이 시작하는 블록은 착지 위치를 따로 잡아 둔다).
  function anchorOffset(target, hash) {
    if (hash === "#top") return 0;
    var offset = (head.offsetHeight || 68) + 14;
    var margin = parseFloat(window.getComputedStyle(target).scrollMarginTop);
    if (margin && margin > offset) offset = margin;
    return offset;
  }

  // 주소에 #앵커를 달고 바로 들어온 경우, 폰트·이미지가 놓이기 전에 브라우저가 먼저 스크롤해
  // 제목이 헤더에 붙거나 가린다. 레이아웃이 자리 잡은 뒤 같은 오프셋으로 한 번 더 맞춘다.
  function snapToHash() {
    var hash = window.location.hash;
    if (!hash || hash.length < 2 || hash === "#top") return;
    var target = document.getElementById(hash.slice(1));
    if (!target) return;
    var y = Math.max(0, target.getBoundingClientRect().top + (window.pageYOffset || doc.scrollTop) - anchorOffset(target, hash));
    var prev = doc.style.scrollBehavior;
    doc.style.scrollBehavior = "auto";
    window.scrollTo(0, y);
    doc.style.scrollBehavior = prev;
  }

  window.addEventListener("load", function () { window.setTimeout(snapToHash, 80); });
  if (document.fonts && document.fonts.ready && document.fonts.ready.then) {
    document.fonts.ready.then(function () { window.setTimeout(snapToHash, 80); });
  }

  ["wheel", "touchstart"].forEach(function (evt) {
    window.addEventListener(evt, stopScroll, { passive: true });
  });

  document.addEventListener("click", function (e) {
    var link = e.target.closest ? e.target.closest('a[href^="#"]') : null;
    if (!link) return;

    var hash = link.getAttribute("href");
    if (!hash || hash.length < 2) return;

    var target = document.getElementById(hash.slice(1));
    if (!target) return;

    e.preventDefault();

    var offset = anchorOffset(target, hash);
    var y = Math.max(0, target.getBoundingClientRect().top + (window.pageYOffset || doc.scrollTop) - offset);

    scrollToY(y);

    if (hash !== "#top") {
      target.setAttribute("tabindex", "-1");
      target.focus({ preventScroll: true });
    }

    if (window.history && window.history.pushState) {
      window.history.pushState(null, "", hash);
    }
  });

  /* ── modal ────────────────────────────────────────────────────────── */
  var modal = document.getElementById("modal");
  var panel = modal.querySelector(".modal-panel");
  var mKicker = document.getElementById("modal-kicker");
  var mDate = document.getElementById("modal-date");
  var mDateTime = document.getElementById("modal-date-time");
  var mTitle = document.getElementById("modal-title");
  var mSub = document.getElementById("modal-sub");
  var mBody = document.getElementById("modal-body");
  var mBack = document.getElementById("modal-back");
  var closeBtn = modal.querySelector(".modal-close");
  var lastFocus = null;
  var closing = false;
  var archiveKind = "all";

  function lockScroll() {
    var bar = window.innerWidth - doc.clientWidth;
    doc.style.setProperty("--sbw", bar > 0 ? bar + "px" : "0px");
    document.body.classList.add("is-locked");
  }

  function unlockScroll() {
    document.body.classList.remove("is-locked");
    doc.style.setProperty("--sbw", "0px");
  }

  function startModal() {
    closing = false;
    modal.classList.remove("is-closing");
    modal.removeAttribute("hidden");
    void modal.offsetWidth;           // restart the entry animations
    modal.setAttribute("open", "");
    panel.scrollTop = 0;              // 닫힌 동안 브라우저가 되살리는 직전 글의 스크롤 위치를 지운다
    lockScroll();
  }

  function showContent(kicker, title, sub, src, date) {
    mKicker.textContent = kicker || "";
    if (date) {
      mDate.hidden = false;
      mDateTime.setAttribute("datetime", date);
      mDateTime.textContent = dateDots(date);
    } else {
      mDate.hidden = true;
      mDateTime.removeAttribute("datetime");
      mDateTime.textContent = "";
    }
    mTitle.textContent = title || "";
    mSub.textContent = sub || "";
    mBody.innerHTML = "";
    if (src) {
      var tpl = document.getElementById(src);
      if (tpl) mBody.appendChild(tpl.content.cloneNode(true));
    }
    panel.scrollTop = 0;
  }

  function openModal(trigger) {
    var src = trigger.getAttribute("data-src");
    if (!src || !document.getElementById(src)) return;

    if (modal.hasAttribute("hidden")) lastFocus = trigger;
    archiveKind = "all";
    mBack.hidden = true;

    showContent(trigger.getAttribute("data-kicker"),
                trigger.getAttribute("data-title"),
                trigger.getAttribute("data-sub"),
                src,
                trigger.getAttribute("data-date"));

    startModal();
    closeBtn.focus({ preventScroll: true });
  }

  /* archive — 전체 / 실무 칼럼 / 동향 이슈 */

  function archiveRow(c) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = "arch-row";

    var meta = document.createElement("span");
    meta.className = "arch-meta";
    var kind = document.createElement("span");
    kind.className = "arch-kind " + c.kind;
    kind.textContent = kindLabel(c.kind);
    var cat = document.createElement("span");
    cat.className = "arch-cat";
    cat.textContent = c.cat;
    var date = document.createElement("span");
    date.className = "arch-date";
    date.appendChild(document.createTextNode("작성 "));
    var time = document.createElement("time");
    time.setAttribute("datetime", c.date);
    time.textContent = dateDots(c.date);
    date.appendChild(time);
    meta.appendChild(kind);
    meta.appendChild(cat);
    meta.appendChild(date);

    var title = document.createElement("span");
    title.className = "arch-title";
    title.textContent = c.title;

    var one = document.createElement("span");
    one.className = "arch-one";
    one.textContent = c.one;

    var arrow = document.createElement("span");
    arrow.className = "arch-arrow";
    arrow.setAttribute("aria-hidden", "true");
    arrow.textContent = "→";

    b.appendChild(meta);
    b.appendChild(title);
    b.appendChild(one);
    b.appendChild(arrow);

    b.addEventListener("click", function () { openColumn(c); });
    return b;
  }

  function buildArchive() {
    var frag = document.createDocumentFragment();

    var filters = document.createElement("div");
    filters.className = "archive-filters";
    filters.setAttribute("role", "group");
    filters.setAttribute("aria-label", "글 분류");
    [["all", "전체"], ["column", "실무 칼럼"], ["issue", "동향 이슈"]].forEach(function (f) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "arch-filter";
      b.textContent = f[1] + " " + (f[0] === "all" ? COLS.length : ofKind(f[0]).length);
      b.setAttribute("aria-pressed", f[0] === archiveKind ? "true" : "false");
      b.addEventListener("click", function () { openArchive(f[0]); });
      filters.appendChild(b);
    });
    frag.appendChild(filters);

    var list = archiveKind === "all" ? COLS : ofKind(archiveKind);
    var lastMonth = "";

    list.forEach(function (c) {
      var month = c.date.slice(0, 7).replace("-", "년 ") + "월";
      if (month !== lastMonth) {
        var h = document.createElement("p");
        h.className = "archive-month";
        h.textContent = month + " · " + list.filter(function (x) {
          return x.date.slice(0, 7) === c.date.slice(0, 7);
        }).length + "편";
        frag.appendChild(h);
        lastMonth = month;
      }
      frag.appendChild(archiveRow(c));
    });

    var note = document.createElement("p");
    note.className = "archive-note";
    note.textContent = "제도와 기준은 공고 시점에 따라 달라지므로, 실제 적용 전에는 공고문과 규정 원문을 다시 확인합니다.";
    frag.appendChild(note);

    return frag;
  }

  function openArchive(kind) {
    archiveKind = kind || "all";

    if (modal.hasAttribute("hidden")) startModal();
    mBack.hidden = true;
    mKicker.textContent = "아카이브 · 실무 브리핑";
    mDate.hidden = true;
    mDateTime.removeAttribute("datetime");
    mDateTime.textContent = "";
    mTitle.textContent = "칼럼 아카이브";
    mSub.textContent = "실무 칼럼 " + ofKind("column").length + "편 · 동향 이슈 " + ofKind("issue").length + "편";
    mBody.innerHTML = "";
    mBody.appendChild(buildArchive());
    panel.scrollTop = 0;
  }

  function openColumn(c) {
    showContent(kindLabel(c.kind) + " · " + c.cat, c.title, c.sub, c.src, c.date);
    mBack.hidden = false;
    mBack.focus({ preventScroll: true });
  }

  mBack.addEventListener("click", function () {
    openArchive(archiveKind);
    var active = panel.querySelector('.arch-filter[aria-pressed="true"]');
    if (active) active.focus({ preventScroll: true });
  });

  document.querySelectorAll("[data-archive]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      if (modal.hasAttribute("hidden")) lastFocus = btn;
      openArchive(btn.getAttribute("data-archive"));
      closeBtn.focus({ preventScroll: true });
    });
  });

  function finishClose() {
    closing = false;
    modal.classList.remove("is-closing");
    modal.removeAttribute("open");
    modal.setAttribute("hidden", "");
    unlockScroll();
    if (lastFocus) lastFocus.focus({ preventScroll: true });
  }

  function closeModal() {
    if (modal.hasAttribute("hidden") || closing) return;

    if (reduced()) { finishClose(); return; }

    closing = true;
    modal.classList.add("is-closing");

    var done = false;
    function onEnd(ev) {
      if (ev.target !== panel || done) return;
      done = true;
      panel.removeEventListener("animationend", onEnd);
      finishClose();
    }
    panel.addEventListener("animationend", onEnd);
    window.setTimeout(function () {
      if (!done) { done = true; panel.removeEventListener("animationend", onEnd); finishClose(); }
    }, 420);
  }

  /* cards exist now that the sections are rendered */
  document.querySelectorAll("[data-modal]").forEach(function (trigger) {
    trigger.addEventListener("click", function () {
      openModal(trigger);
    });
  });

  modal.addEventListener("click", function (e) {
    if (e.target.closest("[data-close]")) closeModal();
  });

  document.addEventListener("keydown", function (e) {
    if (modal.hasAttribute("hidden")) return;

    if (e.key === "Escape") { closeModal(); return; }

    if (e.key === "Tab") {
      var f = panel.querySelectorAll('button, a[href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
      var visible = Array.prototype.filter.call(f, function (el) {
        return !el.closest("[hidden]") && el.offsetParent !== null;
      });
      if (!visible.length) return;
      var first = visible[0];
      var last = visible[visible.length - 1];
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    }
  });

  /* ── section rail ─────────────────────────────────────────────────── */
  var railLinks = Array.prototype.slice.call(document.querySelectorAll(".rail a"));
  var railSections = railLinks.map(function (a) {
    return document.getElementById(a.getAttribute("data-rail"));
  });
  var scrollTicking = false;

  function syncRail() {
    if (!railLinks.length) return;
    var y = (window.pageYOffset || doc.scrollTop) + window.innerHeight * 0.42;
    var active = null;
    railSections.forEach(function (sec) {
      if (!sec) return;
      var top = sec.getBoundingClientRect().top + (window.pageYOffset || doc.scrollTop);
      if (top <= y) active = sec.id;
    });
    railLinks.forEach(function (a) {
      var on = a.getAttribute("data-rail") === active;
      a.classList.toggle("is-active", on);
      if (on) a.setAttribute("aria-current", "true");
      else a.removeAttribute("aria-current");
    });
  }

  function onScrollFrame() {
    syncRail();
    syncProgress();
    scrollTicking = false;
  }

  window.addEventListener("scroll", function () {
    if (!scrollTicking) {
      scrollTicking = true;
      window.requestAnimationFrame(onScrollFrame);
    }
  }, { passive: true });
  window.addEventListener("resize", onScrollFrame);

  syncRail();
  syncProgress();

  /* pointer-tracked tilt, fine pointers only */
  var finePointer = window.matchMedia("(hover: hover) and (pointer: fine)");
  if (finePointer.matches && !reduced()) {
    document.querySelectorAll(".brief-card").forEach(function (el) {
      el.addEventListener("pointermove", function (e) {
        if (e.pointerType === "touch") return;
        var r = el.getBoundingClientRect();
        var px = (e.clientX - r.left) / r.width - 0.5;
        var py = (e.clientY - r.top) / r.height - 0.5;
        el.classList.add("is-tilting");
        el.style.setProperty("--ry", (px * 4.2).toFixed(2) + "deg");
        el.style.setProperty("--rx", (-py * 3.2).toFixed(2) + "deg");
      });
      el.addEventListener("pointerleave", function () {
        el.classList.remove("is-tilting");
        el.style.removeProperty("--rx");
        el.style.removeProperty("--ry");
      });
    });
  }

  /* ── inquiry form ─────────────────────────────────────────────────── */
  var form = document.getElementById("inquiry");
  var fields = document.getElementById("form-fields");
  var doneBox = document.getElementById("form-done");
  var againBtn = document.getElementById("form-again");
  var status = document.getElementById("form-status");
  var sendBtn = document.getElementById("send-btn");
  var copyBtn = document.getElementById("copy-btn");
  var MAIL = "rcm79@naver.com";
  /* Static Forms (staticforms.dev) — rcm79@naver.com 으로 전달되는 폼 엔드포인트.
     apiKey는 공개되어도 제출만 할 수 있고, 받은 문의를 읽거나 대시보드에 들어갈 수는 없습니다. */
  var ENDPOINT = "https://api.staticforms.dev/submit";
  var API_KEY = "sf_2b54f61283547a8165faa476";
  var sending = false;

  function readForm() {
    return {
      company: (document.getElementById("f-company").value || "").trim(),
      name: (document.getElementById("f-name").value || "").trim(),
      phone: (document.getElementById("f-phone").value || "").trim(),
      area: document.getElementById("f-area").value || "",
      message: (document.getElementById("f-message").value || "").trim()
    };
  }

  function composeText(d) {
    return [
      "업체명: " + (d.company || "-"),
      "담당자: " + (d.name || "-"),
      "연락처: " + (d.phone || "-"),
      "관심 분야: " + (d.area || "-"),
      "",
      "문의 내용",
      (d.message || "-")
    ].join("\n");
  }

  function setStatus(text, isError) {
    status.textContent = text;
    status.classList.toggle("is-error", !!isError);
  }

  function markInvalid(ids) {
    ["f-company", "f-name", "f-phone", "f-message"].forEach(function (id) {
      document.getElementById(id).classList.remove("is-invalid");
      document.getElementById(id).removeAttribute("aria-invalid");
    });
    ids.forEach(function (id) {
      var el = document.getElementById(id);
      el.classList.add("is-invalid");
      el.setAttribute("aria-invalid", "true");
    });
  }

  function setSending(on) {
    sending = on;
    sendBtn.disabled = on;
    sendBtn.classList.toggle("loading", on);
    sendBtn.querySelector(".btn-label").textContent = on ? "보내는 중" : "문의 보내기";
    form.setAttribute("aria-busy", on ? "true" : "false");
  }

  function showDone() {
    fields.hidden = true;
    doneBox.hidden = false;
    setStatus("");
    panelTop();
  }

  function panelTop() {
    var card = form;
    if (card.getBoundingClientRect().top < 0) {
      var y = card.getBoundingClientRect().top + (window.pageYOffset || doc.scrollTop) - (head.offsetHeight || 68) - 20;
      window.scrollTo(0, Math.max(0, y));
    }
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (sending) return;

    var d = readForm();
    var missing = [];
    if (!d.company) missing.push("f-company");
    if (!d.name) missing.push("f-name");
    if (!d.phone && !d.message) missing.push("f-phone");

    if (missing.length) {
      markInvalid(missing);
      setStatus(
        !d.company || !d.name
          ? "업체명과 담당자를 적어 주십시오."
          : "연락처나 문의 내용 중 하나는 적어 주십시오.",
        true
      );
      document.getElementById(missing[0]).focus();
      return;
    }

    markInvalid([]);
    setSending(true);
    setStatus("문의를 보내는 중입니다…");

    var payload = {
      "apiKey": API_KEY,
      "subject": "[홈페이지 문의] " + d.company + (d.area ? " · " + d.area : ""),
      "업체명": d.company,
      "담당자": d.name,
      "연락처": d.phone || "-",
      "관심 분야": d.area || "-",
      "문의 내용": d.message || "-",
      "honeypot": ""
    };

    var ctrl = ("AbortController" in window) ? new AbortController() : null;
    var timer = window.setTimeout(function () { if (ctrl) ctrl.abort(); }, 12000);

    function fail() {
      window.clearTimeout(timer);
      setSending(false);
      setStatus("자동 전송이 지금 되지 않습니다. [문의 내용 복사]를 눌러 복사한 뒤 " + MAIL + " 으로 보내 주십시오.", true);
    }

    fetch(ENDPOINT, {
      method: "POST",
      headers: { "Content-Type": "application/json", "Accept": "application/json" },
      body: JSON.stringify(payload),
      signal: ctrl ? ctrl.signal : undefined
    })
      .then(function (res) { return res.json(); })
      .then(function (data) {
        window.clearTimeout(timer);
        if (data && data.success === true) {
          setSending(false);
          form.reset();
          showDone();
        } else {
          fail();
        }
      })
      .catch(fail);
  });

  ["f-company", "f-name", "f-phone", "f-message"].forEach(function (id) {
    var el = document.getElementById(id);
    el.addEventListener("input", function () {
      if (el.classList.contains("is-invalid")) {
        el.classList.remove("is-invalid");
        el.removeAttribute("aria-invalid");
      }
    });
  });

  againBtn.addEventListener("click", function () {
    doneBox.hidden = true;
    fields.hidden = false;
    setStatus("");
    document.getElementById("f-company").focus();
  });

  function copyInquiry() {
    var text = composeText(readForm());
    var done = function () { setStatus("문의 내용을 복사했습니다. 메일이나 문자에 붙여 넣어 주십시오."); };
    var failCopy = function () { setStatus("복사가 되지 않았습니다. 내용을 직접 선택해 주십시오.", true); };

    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(failCopy);
      return;
    }

    var ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand("copy"); done(); }
    catch (err) { failCopy(); }
    document.body.removeChild(ta);
  }

  copyBtn.addEventListener("click", copyInquiry);

  /* ── footer easter egg ──────────────────────────────────────────────
     푸터의 작은 로고(#foot-egg)를 눌렀을 때만 물상 그림을 불러와 띄운다.
     처음 페이지를 열 때는 이미지 요청이 없다 — src를 그 순간에 채우고,
     그림이 도착한 다음에야 흐림이 걷히는 전환을 시작한다. */
  var egg = document.getElementById("egg");
  var eggMark = document.getElementById("foot-egg");
  var eggArt = document.getElementById("egg-art");
  var eggFig = egg ? egg.querySelector(".egg-figure") : null;
  var eggTimer = 0;
  var EGG_SRC = "assets/mulsang-art.webp?v=20261211v3";

  function revealEgg() {
    if (!egg || !egg.classList.contains("is-in")) return;
    window.requestAnimationFrame(function () {
      if (eggFig) eggFig.classList.add("is-shown");
    });
  }

  function openEgg() {
    if (!egg || egg.classList.contains("is-in")) return;
    window.clearTimeout(eggTimer);
    egg.classList.remove("is-out");
    egg.hidden = false;
    void egg.offsetWidth;            /* 전환 시작점을 지금 상태로 고정 */
    egg.classList.add("is-in");

    if (!eggArt) return;
    if (eggArt.getAttribute("src")) { revealEgg(); return; }

    eggArt.addEventListener("load", revealEgg, { once: true });
    eggArt.addEventListener("error", function () {
      eggArt.removeAttribute("src");  /* 다음에 누르면 다시 시도 */
      closeEgg();
    }, { once: true });
    eggArt.src = EGG_SRC;
  }

  function closeEgg() {
    if (!egg || !egg.classList.contains("is-in")) return;
    egg.classList.remove("is-in");
    egg.classList.add("is-out");
    if (eggFig) eggFig.classList.remove("is-shown");
    window.clearTimeout(eggTimer);
    eggTimer = window.setTimeout(function () {
      egg.hidden = true;
      egg.classList.remove("is-out");
    }, 480);
  }

  if (eggMark) {
    eggMark.addEventListener("click", openEgg);
    eggMark.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " " || e.key === "Spacebar") {
        e.preventDefault();
        openEgg();
      }
    });
  }

  if (egg) {
    egg.addEventListener("click", function (e) {
      if (e.target && e.target.closest && e.target.closest("[data-egg-close]")) closeEgg();
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" || e.key === "Esc") closeEgg();
    });
  }
})();
