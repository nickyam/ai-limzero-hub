/* 「随机推荐」卡片：每次打开 /free/ 从条目池里抽一条。
   服务端已经渲染了最新一条做兜底，这里只在拿到数据后替换；
   抓取失败就保持兜底内容，不显示错误、不阻塞渲染。 */
(function () {
  var box = document.querySelector("[data-rp]");
  if (!box) return;

  var card = box.querySelector("[data-rp-card]");
  var link = box.querySelector("[data-rp-link]");
  var label = box.querySelector("[data-rp-label]");
  var nameEl = box.querySelector("[data-rp-name]");
  var typeEl = box.querySelector("[data-rp-type]");
  var freeEl = box.querySelector("[data-rp-free]");
  var directEl = box.querySelector("[data-rp-direct]");
  var descEl = box.querySelector("[data-rp-desc]");
  var btn = box.querySelector("[data-rp-reroll]");
  if (!card || !link || !nameEl) return;

  var src = box.getAttribute("data-rp-src");
  var pool = null;
  var current = -1;

  function fill(item) {
    nameEl.textContent = item.n || "";
    link.setAttribute("href", item.u || "#");
    if (typeEl) {
      typeEl.textContent = item.t || "";
      typeEl.hidden = !item.t;
    }
    if (freeEl) {
      freeEl.textContent = item.f || "";
      freeEl.hidden = !item.f;
    }
    if (directEl) directEl.hidden = !item.d;
    if (descEl) descEl.textContent = item.q || "";
    if (label) label.textContent = "随机推荐";
    // 换过内容后给一点淡入，避免文字"跳"一下
    card.classList.remove("is-swap");
    void card.offsetWidth;
    card.classList.add("is-swap");
  }

  function pick() {
    if (!pool || !pool.length) return;
    var i = current;
    // 池子大于 1 时避免连抽同一条
    if (pool.length > 1) {
      while (i === current) i = Math.floor(Math.random() * pool.length);
    } else {
      i = 0;
    }
    current = i;
    fill(pool[i]);
  }

  if (btn) {
    btn.addEventListener("click", function () {
      if (pool) pick();
    });
  }

  fetch(src, { credentials: "omit" })
    .then(function (r) {
      return r.ok ? r.json() : null;
    })
    .then(function (data) {
      if (!data || !data.length) return;
      pool = data;
      pick();
    })
    .catch(function () {
      /* 保持服务端渲染的最新一条 */
    });
})();
