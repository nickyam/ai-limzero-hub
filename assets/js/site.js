/* 凌零集 · 全站交互
   ------------------------------------------------------------
   一个文件负责：主题、页头滚动态、移动端菜单、⌘K 命令面板、
   滚动淡入、数字滚动、板块卡光斑。所有逻辑都做能力检测，
   缺任何一个 JSON/接口都不影响页面阅读。

   命令面板的索引来自 /search-index.json（构建期生成，含
   161 资源 + 154 插件 + 全部笔记 + 政策页），首次打开时才 fetch。
*/
(function () {
  "use strict";

  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ── 主题 ── */
  (function () {
    var KEY = "lz-theme";
    var btn = document.getElementById("themeBtn");
    if (!btn) return;
    btn.addEventListener("click", function () {
      var next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      document.documentElement.dataset.theme = next;
      try { localStorage.setItem(KEY, next); } catch (e) {}
    });
  })();

  /* ── 页头：滚动后加分隔线 ── */
  (function () {
    var hd = document.getElementById("hd");
    if (!hd) return;
    var on = function () { hd.classList.toggle("stuck", window.scrollY > 6); };
    window.addEventListener("scroll", on, { passive: true });
    on();
  })();

  /* ── 移动端菜单 ── */
  (function () {
    var btn = document.getElementById("mBtn"), menu = document.getElementById("mnav");
    if (!btn || !menu) return;
    btn.addEventListener("click", function () {
      var open = menu.classList.toggle("on");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
  })();

  /* ── 滚动淡入 ── */
  (function () {
    var els = document.querySelectorAll(".rv");
    if (!els.length) return;
    if (!("IntersectionObserver" in window) || reduceMotion) {
      Array.prototype.forEach.call(els, function (e) { e.classList.add("in"); });
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.06 });
    Array.prototype.forEach.call(els, function (e) { io.observe(e); });
  })();

  /* ── 数字滚动：元素用 data-n 给出终值，无 JS 时 Hugo 已渲染终值 ── */
  (function () {
    var nodes = document.querySelectorAll(".stat b[data-n]");
    if (!nodes.length) return;
    Array.prototype.forEach.call(nodes, function (el) {
      var target = parseInt(el.getAttribute("data-n"), 10);
      if (isNaN(target)) return;
      if (reduceMotion) { el.textContent = target; return; }
      var t0 = 0, dur = 1100;
      function step(ts) {
        if (!t0) t0 = ts;
        var k = Math.min(1, (ts - t0) / dur);
        var e = 1 - Math.pow(1 - k, 3);
        el.textContent = Math.round(target * e);
        if (k < 1) requestAnimationFrame(step);
      }
      el.textContent = "0";
      requestAnimationFrame(step);
    });
  })();

  /* ── 板块卡：指针位置驱动径向光斑（只改 CSS 变量，不触发重排） ── */
  (function () {
    if (reduceMotion) return;
    Array.prototype.forEach.call(document.querySelectorAll(".board[data-glow]"), function (c) {
      c.addEventListener("pointermove", function (e) {
        var r = c.getBoundingClientRect();
        c.style.setProperty("--mx", (e.clientX - r.left) + "px");
        c.style.setProperty("--my", (e.clientY - r.top) + "px");
      });
    });
  })();

  /* ── ⌘K 命令面板 ── */
  (function () {
    var ov = document.getElementById("ov");
    var pal = document.getElementById("pal");
    var input = document.getElementById("palInput");
    var list = document.getElementById("palList");
    var count = document.getElementById("palCount");
    if (!ov || !pal || !input || !list) return;

    var INDEX_URL = "/search-index.json";
    var data = null, loading = false, cursor = 0, current = [];
    var TYPE_CLASS = { "资源": "ty res", "插件": "ty plug", "札记": "ty note", "笔记": "ty note", "页面": "ty page", "板块": "ty page" };

    function esc(s) {
      return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
        return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
      });
    }

    function load(cb) {
      if (data) return cb();
      if (loading) return;
      loading = true;
      fetch(INDEX_URL, { credentials: "same-origin" })
        .then(function (r) { return r.ok ? r.json() : Promise.reject(r.status); })
        .then(function (j) { data = Array.isArray(j) ? j : (j.items || []); loading = false; cb(); })
        .catch(function () { data = []; loading = false; cb(); });
    }

    function render(q) {
      q = (q || "").trim().toLowerCase();
      if (!data) { list.innerHTML = '<div class="pal-empty">正在载入索引…</div>'; return; }
      var matched;
      if (!q) {
        matched = data;
        current = data.slice(0, 8);
      } else {
        var terms = q.split(/\s+/);
        matched = data.filter(function (x) {
          var hay = (x.t + " " + x.n + " " + (x.m || "") + " " + (x.k || "")).toLowerCase();
          return terms.every(function (t) { return hay.indexOf(t) > -1; });
        });
        current = matched.slice(0, 30);
      }
      cursor = 0;
      if (count) {
        count.textContent = q
          ? (matched.length ? "找到 " + matched.length + " 条" : "")
          : "共 " + data.length + " 条";
      }
      if (!current.length) {
        list.innerHTML = '<div class="pal-empty">没有匹配的条目，换个关键词试试。</div>';
        return;
      }
      list.innerHTML = current.map(function (x, i) {
        return '<a class="pal-item" role="option" href="' + esc(x.u) + '" data-i="' + i + '"' +
          (i === 0 ? ' aria-selected="true"' : ' aria-selected="false"') + ">" +
          '<span class="' + (TYPE_CLASS[x.t] || "ty page") + '">' + esc(x.t) + "</span>" +
          '<span class="nm">' + esc(x.n) + "</span>" +
          (x.m ? '<span class="mt">' + esc(x.m) + "</span>" : "") +
          "</a>";
      }).join("");
    }

    function open() {
      ov.classList.add("on");
      pal.classList.add("on");
      document.documentElement.classList.add("pal-open");
      input.value = "";
      render("");
      load(function () { render(input.value); });
      setTimeout(function () { input.focus(); }, 30);
    }
    function close() {
      ov.classList.remove("on");
      pal.classList.remove("on");
      document.documentElement.classList.remove("pal-open");
    }
    function isOpen() { return pal.classList.contains("on"); }

    function move(delta) {
      if (!current.length) return;
      var items = list.querySelectorAll(".pal-item");
      cursor = (cursor + delta + current.length) % current.length;
      Array.prototype.forEach.call(items, function (el, i) {
        el.setAttribute("aria-selected", i === cursor ? "true" : "false");
      });
      if (items[cursor]) items[cursor].scrollIntoView({ block: "nearest" });
    }

    Array.prototype.forEach.call(document.querySelectorAll("[data-search-open]"), function (el) {
      el.addEventListener("click", function (e) { e.preventDefault(); open(); });
    });

    ov.addEventListener("click", close);
    input.addEventListener("input", function () { render(input.value); });

    list.addEventListener("click", function (e) {
      var it = e.target.closest(".pal-item");
      if (it) { window.location.href = it.getAttribute("href"); }
    });

    document.addEventListener("keydown", function (e) {
      if ((e.metaKey || e.ctrlKey) && (e.key === "k" || e.key === "K")) {
        e.preventDefault();
        isOpen() ? close() : open();
        return;
      }
      if (!isOpen()) return;
      if (e.key === "Escape") { e.preventDefault(); close(); }
      else if (e.key === "ArrowDown") { e.preventDefault(); move(1); }
      else if (e.key === "ArrowUp") { e.preventDefault(); move(-1); }
      else if (e.key === "Enter") {
        e.preventDefault();
        if (current[cursor]) window.location.href = current[cursor].u;
      }
    });

    // 面板里的链接是 <a>，键盘 Enter 交给浏览器默认行为，无需额外处理
  })();
})();
