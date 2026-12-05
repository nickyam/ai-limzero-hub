/* 全量检索台过滤
   ------------------------------------------------------------
   6 个 <select> 的 <option> 由 Hugo 在构建期渲染（layouts/_default/section.html），
   这里只做过滤，不再往 DOM 里塞选项——无 JS 时下拉框也有内容可选。
   搜索与筛选都走 #resource-data 的 JSON，卡片上不各背一份搜索文本。
*/
(function () {
  function el(id) { return document.getElementById(id); }

  function parseData(raw) {
    if (!raw) return [];
    var text = String(raw).trim();
    if (!text) return [];
    try {
      var data = JSON.parse(text);
      if (typeof data === "string") data = JSON.parse(data);
      return Array.isArray(data) ? data : [];
    } catch (e) {
      return [];
    }
  }

  document.addEventListener("DOMContentLoaded", function () {
    var raw = el("resource-data");
    if (!raw) return;
    var data = parseData(raw.textContent);
    if (!data.length) return;

    var bySlug = {};
    data.forEach(function (d) {
      d._direct = (d.access_note || "").indexOf("国内可直连") >= 0;
      /* 额度 / 备注 / 有效期都是详情页读者可见字段，也是高频搜索口径：
         「免费额度」「100 美元」「1 年有效」都靠这里命中。 */
      d._hay = [d.name, d.model_name, (d.tags || []).join(" "), d.type,
        d.quota, d.remark, d.validity].join(" ").toLowerCase();
      bySlug[d.slug] = d;
    });

    var state = { type: "", free: "", realname: "", credit: "", direct: "", openai: "", q: "" };
    var fmap = {
      "f-type": "type", "f-free": "free", "f-realname": "realname",
      "f-credit": "credit", "f-direct": "direct", "f-openai": "openai"
    };

    Object.keys(fmap).forEach(function (id) {
      var node = el(id);
      if (!node) return;
      node.addEventListener("change", function () {
        state[fmap[id]] = node.value;
        apply();
      });
    });

    var searchInput = el("search-input");
    if (searchInput) {
      searchInput.addEventListener("input", function () {
        state.q = searchInput.value.trim().toLowerCase();
        apply();
      });
    }

    var resetBtn = el("reset-filters");
    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        Object.keys(state).forEach(function (k) { state[k] = ""; });
        Object.keys(fmap).forEach(function (id) { var n = el(id); if (n) n.value = ""; });
        if (searchInput) searchInput.value = "";
        apply();
      });
    }

    var note = el("filter-note");
    var total = document.querySelectorAll("#resource-list .card").length;

    function hasFilter() {
      return !!(state.type || state.free || state.realname || state.credit ||
                state.direct || state.openai || state.q);
    }

    function apply() {
      var shown = 0;
      var cards = document.querySelectorAll("#resource-list .card");
      for (var i = 0; i < cards.length; i++) {
        var c = cards[i];
        var d = bySlug[c.dataset.slug];
        var ok = true;
        if (!d) {
          ok = false;
        } else {
          if (state.type && d.type !== state.type) ok = false;
          else if (state.free && d.free_type !== state.free) ok = false;
          else if (state.realname && d.need_realname !== state.realname) ok = false;
          else if (state.credit && d.need_credit_card !== state.credit) ok = false;
          else if (state.direct && (d._direct ? "是" : "否") !== state.direct) ok = false;
          else if (state.openai && d.openai_compatible !== state.openai) ok = false;
          else if (state.q && d._hay.indexOf(state.q) < 0) ok = false;
        }
        c.hidden = !ok;
        if (ok) shown++;
      }
      var nr = el("no-results");
      if (nr) nr.hidden = shown !== 0;
      if (note) {
        note.textContent = hasFilter()
          ? "筛出 " + shown + " 条 / 共 " + total + " 条"
          : "共 " + total + " 条";
      }
    }
  });
})();
