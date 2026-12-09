/* 일광경영연구원 — interface behaviour
   header state / hero entry / scroll reveal / eased anchors / modal / inquiry form */

(function () {
  "use strict";

  var mq = window.matchMedia("(prefers-reduced-motion: reduce)");
  function reduced() { return mq.matches; }

  var doc = document.documentElement;

  /* ── header state ─────────────────────────────────────────────────── */
  var head = document.getElementById("head");
  var ticking = false;

  function syncHead() {
    var y = window.pageYOffset || doc.scrollTop;
    head.classList.toggle("solid", y > 36);
    ticking = false;
  }

  window.addEventListener("scroll", function () {
    if (!ticking) {
      ticking = true;
      window.requestAnimationFrame(syncHead);
    }
  }, { passive: true });
  syncHead();

  /* ── scroll reveal ────────────────────────────────────────────────── */
  var revealEls = document.querySelectorAll(".reveal");

  // give each child of a staggered group its index, so they rise in sequence
  document.querySelectorAll("[data-stagger]").forEach(function (group) {
    Array.prototype.forEach.call(group.children, function (child, i) {
      child.style.setProperty("--i", i);
    });
  });

  if (!reduced() && "IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("in");
          io.unobserve(entry.target);
        }
      });
    }, { rootMargin: "0px 0px -10% 0px", threshold: 0.12 });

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
  var closeBtn = modal.querySelector(".modal-close");
  var lastFocus = null;
  var closing = false;

  function lockScroll() {
    var bar = window.innerWidth - doc.clientWidth;
    doc.style.setProperty("--sbw", bar > 0 ? bar + "px" : "0px");
    document.body.classList.add("is-locked");
  }

  function unlockScroll() {
    document.body.classList.remove("is-locked");
    doc.style.setProperty("--sbw", "0px");
  }

  function openModal(trigger) {
    var tpl = document.getElementById(trigger.getAttribute("data-src"));
    if (!tpl) return;

    lastFocus = trigger;
    closing = false;

    mKicker.textContent = trigger.getAttribute("data-kicker") || "";
    mTitle.textContent = trigger.getAttribute("data-title") || "";
    mSub.textContent = trigger.getAttribute("data-sub") || "";
    mBody.innerHTML = "";
    mBody.appendChild(tpl.content.cloneNode(true));

    modal.classList.remove("is-closing");
    modal.removeAttribute("hidden");
    void modal.offsetWidth;           // restart the entry animations
    modal.setAttribute("open", "");
    lockScroll();
    panel.scrollTop = 0;
    closeBtn.focus({ preventScroll: true });
  }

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

  document.querySelectorAll("[data-modal]").forEach(function (trigger) {
    trigger.addEventListener("click", function () { openModal(trigger); });
  });

  modal.addEventListener("click", function (e) {
    if (e.target.closest("[data-close]")) closeModal();
  });

  document.addEventListener("keydown", function (e) {
    if (modal.hasAttribute("hidden")) return;

    if (e.key === "Escape") { closeModal(); return; }

    if (e.key === "Tab") {
      var f = panel.querySelectorAll('button, a[href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
      if (!f.length) return;
      var first = f[0];
      var last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    }
  });

  /* ── inquiry form ─────────────────────────────────────────────────── */
  var form = document.getElementById("inquiry");
  var status = document.getElementById("form-status");
  var copyBtn = document.getElementById("copy-btn");
  var MAIL = "rcm79@naver.com";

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

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var d = readForm();

    if (!d.company || !d.name) {
      status.textContent = "업체명과 담당자를 적어 주십시오.";
      (!d.company ? document.getElementById("f-company") : document.getElementById("f-name")).focus();
      return;
    }

    var subject = "[홈페이지 문의] " + d.company + (d.area ? " · " + d.area : "");
    var href = "mailto:" + MAIL +
      "?subject=" + encodeURIComponent(subject) +
      "&body=" + encodeURIComponent(composeText(d));

    status.textContent = "메일 앱을 엽니다. 보내기 전에 내용을 한 번 확인해 주십시오.";
    window.location.href = href;
  });

  copyBtn.addEventListener("click", function () {
    var text = composeText(readForm());
    var done = function () { status.textContent = "문의 내용을 복사했습니다. 메일이나 메시지에 붙여 넣어 주십시오."; };
    var fail = function () { status.textContent = "복사가 되지 않았습니다. 내용을 직접 선택해 주십시오."; };

    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(fail);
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
    catch (err) { fail(); }
    document.body.removeChild(ta);
  });
})();
