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
     각 섹션은 자기 종류의 최신 2편을 그리고, 아카이브는 전체를 보여 줍니다.
     kind: "column" = 실무 칼럼, "issue" = 동향 이슈
     date: YYYY-MM-DD (아카이브의 월 구분과 정렬에 쓰입니다) */
  var COLS = [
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
      src: "col-1", kind: "issue", date: "2026-12-09", cat: "공공조달",
      title: "지방계약법 시행령 개정 이후, 소부장·뿌리기업이 확인할 두 개의 가점 표",
      sub: "2026년 11월 24일 시행 · 지방계약법 시행령 제36853호",
      one: "지자체 자체 단가계약의 문이 열렸습니다. 같은 인증이 어느 입찰에서 몇 점이 되는지 정리했습니다."
    },
    {
      src: "col-2", kind: "issue", date: "2026-12-09", cat: "기업인증",
      title: "관급 납품 제조기업이 가족친화인증을 먼저 보는 이유",
      sub: "아스콘·레미콘 MAS 2단계와 조달청 총액입찰의 신인도 항목",
      one: "메인비즈·소부장이 점수가 되지 않는 입찰에도 남아 있는 항목이 있습니다."
    }
  ];

  COLS.sort(function (a, b) { return a.date < b.date ? 1 : a.date > b.date ? -1 : 0; });

  function kindLabel(kind) { return kind === "issue" ? "동향 이슈" : "실무 칼럼"; }
  function pad(n) { return (n < 10 ? "0" : "") + n; }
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
    b.innerHTML =
      '<span class="brief-top"><span class="chip"></span><span class="brief-idx">' + pad(idx) + '</span></span>' +
      '<h3></h3>' +
      '<span class="one-line"></span>' +
      '<span class="read">전문 읽기 <span aria-hidden="true">→</span></span>';
    b.querySelector(".chip").textContent = c.cat;
    b.querySelector("h3").textContent = c.title;
    b.querySelector(".one-line").textContent = c.one;
    return b;
  }

  function renderSections() {
    [["column", "column-grid"], ["issue", "issue-grid"]].forEach(function (pair) {
      var grid = document.getElementById(pair[1]);
      if (!grid) return;
      var list = ofKind(pair[0]);
      list.slice(0, 2).forEach(function (c, i) {
        grid.appendChild(buildCard(c, i + 1));
      });
      document.querySelectorAll('[data-count="' + pair[0] + '"]').forEach(function (el) {
        el.textContent = String(list.length);
      });
    });
  }

  renderSections();

  /* ── services — split view on wide screens, modal on narrow ───────── */
  var svcWide = window.matchMedia("(min-width: 1021px)");
  var svcRailEl = document.querySelector(".svc-rail");
  var svcItems = Array.prototype.slice.call(document.querySelectorAll(".svc-item"));
  var svcPanel = document.getElementById("svc-panel");
  var svcPanelInner = document.getElementById("svc-panel-inner");
  var svcKicker = document.getElementById("svc-panel-kicker");
  var svcTitle = document.getElementById("svc-panel-title");
  var svcSub = document.getElementById("svc-panel-sub");
  var svcBody = document.getElementById("svc-panel-body");
  var svcIndex = 0;

  function setSvcRoles() {
    var wide = svcWide.matches;
    if (svcRailEl) {
      if (wide) {
        svcRailEl.setAttribute("role", "tablist");
        svcRailEl.setAttribute("aria-orientation", "vertical");
      } else {
        svcRailEl.removeAttribute("role");
        svcRailEl.removeAttribute("aria-orientation");
      }
    }
    svcItems.forEach(function (b, i) {
      if (wide) {
        b.setAttribute("role", "tab");
        b.setAttribute("aria-controls", "svc-panel");
        b.setAttribute("aria-selected", i === svcIndex ? "true" : "false");
        b.tabIndex = i === svcIndex ? 0 : -1;
      } else {
        b.removeAttribute("role");
        b.removeAttribute("aria-controls");
        b.removeAttribute("aria-selected");
        b.tabIndex = 0;
      }
    });
  }

  function renderService(i, animate) {
    var btn = svcItems[i];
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

    svcItems.forEach(function (b, j) {
      b.setAttribute("aria-selected", j === i ? "true" : "false");
      b.tabIndex = j === i ? 0 : -1;
    });

    if (animate && !reduced()) {
      svcPanelInner.classList.remove("swap");
      void svcPanelInner.offsetWidth;
      svcPanelInner.classList.add("swap");
    }
    svcPanel.scrollTop = 0;
  }

  function ensurePanelVisible() {
    if (!svcWide.matches) return;
    var r = svcPanel.getBoundingClientRect();
    var top = (head.offsetHeight || 68) + 18;
    if (r.top < top) {
      var y = r.top + (window.pageYOffset || doc.scrollTop) - top;
      scrollToY(Math.max(0, y));
    }
  }

  function syncSvcMode() {
    setSvcRoles();
    if (svcWide.matches && svcBody && !svcBody.childElementCount) renderService(0, false);
  }

  svcItems.forEach(function (btn, i) {
    btn.addEventListener("click", function () {
      if (!svcWide.matches) return;          // narrow: data-modal opens the sheet
      renderService(i, true);
      ensurePanelVisible();
    });

    btn.addEventListener("keydown", function (e) {
      if (!svcWide.matches) return;
      var step = e.key === "ArrowDown" ? 1 : e.key === "ArrowUp" ? -1 : 0;
      if (!step) return;
      e.preventDefault();
      var next = (i + step + svcItems.length) % svcItems.length;
      svcItems[next].focus();
      renderService(next, true);
      ensurePanelVisible();
    });
  });

  syncSvcMode();
  if (svcWide.addEventListener) svcWide.addEventListener("change", syncSvcMode);
  else if (svcWide.addListener) svcWide.addListener(syncSvcMode);

  /* touch feedback on the service rows — narrow screens open the sheet */
  svcItems.forEach(function (btn) {
    btn.addEventListener("pointerdown", function (e) {
      if (e.pointerType === "mouse" || reduced() || svcWide.matches) return;

      var r = btn.getBoundingClientRect();
      var size = Math.max(r.width, r.height) * 1.15;
      var x = e.clientX - r.left;
      var y = e.clientY - r.top;
      if (!x && !y) { x = r.width / 2; y = r.height / 2; }

      var ripple = document.createElement("span");
      ripple.className = "svc-ripple";
      ripple.setAttribute("aria-hidden", "true");
      ripple.style.width = size + "px";
      ripple.style.height = size + "px";
      ripple.style.left = x + "px";
      ripple.style.top = y + "px";
      btn.appendChild(ripple);

      var gone = false;
      function clear() {
        if (gone) return;
        gone = true;
        if (ripple.parentNode) ripple.parentNode.removeChild(ripple);
      }
      ripple.addEventListener("animationend", clear);
      window.setTimeout(clear, 900);
    });
  });

  /* ── mobile swipe carousels ─────────────────────────────────────────
     the briefing cards and the case cards scroll sideways with snapping on
     phones; the dots below follow the position and jump on tap. */
  var swipeGroups = [];

  function cardStep(host) {
    var first = host.firstElementChild;
    if (!first) return 0;
    var s = window.getComputedStyle(host);
    var gap = parseFloat(s.columnGap || s.gap || "0") || 0;
    return first.getBoundingClientRect().width + gap;
  }

  function swipeIndex(host) {
    var step = cardStep(host);
    if (!step) return 0;
    var i = Math.round(host.scrollLeft / step);
    return Math.max(0, Math.min(host.children.length - 1, i));
  }

  function syncDots(group) {
    var host = group.host;
    var dots = group.dots;
    var range = host.scrollWidth - host.clientWidth;
    dots.style.display = range > 4 ? "" : "none";
    var i = swipeIndex(host);
    Array.prototype.forEach.call(dots.children, function (d, j) {
      if (j === i) d.setAttribute("aria-current", "true");
      else d.removeAttribute("aria-current");
    });
  }

  function buildSwipe(id, label) {
    var host = document.getElementById(id);
    if (!host || !host.children.length) return;

    var dots = document.createElement("div");
    dots.className = "swipe-dots";
    dots.setAttribute("role", "group");
    dots.setAttribute("aria-label", label + " 카드 넘기기");

    Array.prototype.forEach.call(host.children, function (card, i) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "swipe-dot";
      b.setAttribute("aria-label", label + " " + (i + 1) + "번째 카드 보기");
      if (i === 0) b.setAttribute("aria-current", "true");
      b.addEventListener("click", function () {
        var left = i * cardStep(host);
        if (reduced() || !host.scrollTo) host.scrollLeft = left;
        else host.scrollTo({ left: left, behavior: "smooth" });
      });
      dots.appendChild(b);
    });

    host.parentNode.insertBefore(dots, host.nextSibling);

    var group = { host: host, dots: dots };
    swipeGroups.push(group);

    var queued = false;
    host.addEventListener("scroll", function () {
      if (queued) return;
      queued = true;
      window.requestAnimationFrame(function () { queued = false; syncDots(group); });
    }, { passive: true });

    syncDots(group);
  }

  buildSwipe("column-grid", "실무 칼럼");
  buildSwipe("issue-grid", "동향 이슈");
  buildSwipe("case-grid", "수행 사례");

  var swipeMQ = window.matchMedia("(max-width: 768px)");
  function refreshSwipes() {
    swipeGroups.forEach(function (g) { syncDots(g); });
  }
  if (swipeMQ.addEventListener) swipeMQ.addEventListener("change", refreshSwipes);
  else if (swipeMQ.addListener) swipeMQ.addListener(refreshSwipes);

  var swipeTimer = null;
  window.addEventListener("resize", function () {
    window.clearTimeout(swipeTimer);
    swipeTimer = window.setTimeout(refreshSwipes, 150);
  });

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

    var offset = hash === "#top" ? 0 : (head.offsetHeight || 68) + 14;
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
    lockScroll();
  }

  function showContent(kicker, title, sub, src) {
    mKicker.textContent = kicker || "";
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
                src);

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
    date.textContent = c.date.slice(5).replace("-", ".");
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
    note.textContent = "매주 일요일 한 편씩 올립니다. 제도와 기준은 공고 시점에 따라 달라지므로, 실제 적용 전에는 공고문과 규정 원문을 다시 확인합니다.";
    frag.appendChild(note);

    return frag;
  }

  function openArchive(kind) {
    archiveKind = kind || "all";

    if (modal.hasAttribute("hidden")) startModal();
    mBack.hidden = true;
    mKicker.textContent = "아카이브 · 실무 브리핑";
    mTitle.textContent = "칼럼 아카이브";
    mSub.textContent = "실무 칼럼 " + ofKind("column").length + "편 · 동향 이슈 " + ofKind("issue").length + "편";
    mBody.innerHTML = "";
    mBody.appendChild(buildArchive());
    panel.scrollTop = 0;
  }

  function openColumn(c) {
    showContent(kindLabel(c.kind) + " · " + c.cat, c.title, c.sub, c.src);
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
      if (trigger.classList.contains("svc-item") && svcWide.matches) return;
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
    document.querySelectorAll(".case-grid .case-item, .brief-card").forEach(function (el) {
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
})();
