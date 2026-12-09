/* 일광경영연구원 — interface behaviour
   modal / reveal / header / inquiry form */

(function () {
  "use strict";

  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ── header state ─────────────────────────────────────────────────── */
  var head = document.getElementById("head");
  var onScroll = function () {
    if (window.scrollY > 24) head.classList.add("solid");
    else head.classList.remove("solid");
  };
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* ── reveal on scroll ─────────────────────────────────────────────── */
  var revealEls = document.querySelectorAll(".reveal");
  if (!reduced && "IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("in");
          io.unobserve(entry.target);
        }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    revealEls.forEach(function (el) { io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add("in"); });
  }

  /* ── modal ────────────────────────────────────────────────────────── */
  var modal = document.getElementById("modal");
  var panel = modal.querySelector(".modal-panel");
  var mKicker = document.getElementById("modal-kicker");
  var mTitle = document.getElementById("modal-title");
  var mSub = document.getElementById("modal-sub");
  var mBody = document.getElementById("modal-body");
  var closeBtn = modal.querySelector(".modal-close");
  var lastFocus = null;

  function openModal(trigger) {
    var srcId = trigger.getAttribute("data-src");
    var tpl = document.getElementById(srcId);
    if (!tpl) return;

    lastFocus = trigger;
    mKicker.textContent = trigger.getAttribute("data-kicker") || "";
    mTitle.textContent = trigger.getAttribute("data-title") || "";
    mSub.textContent = trigger.getAttribute("data-sub") || "";
    mBody.innerHTML = "";
    mBody.appendChild(tpl.content.cloneNode(true));

    modal.removeAttribute("hidden");
    modal.setAttribute("open", "");
    document.body.classList.add("is-locked");
    panel.scrollTop = 0;
    closeBtn.focus({ preventScroll: true });
  }

  function closeModal() {
    modal.setAttribute("hidden", "");
    modal.removeAttribute("open");
    document.body.classList.remove("is-locked");
    if (lastFocus) lastFocus.focus({ preventScroll: true });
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
        e.preventDefault(); last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault(); first.focus();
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
