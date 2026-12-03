(function () {
  // 站点是根域单 Hugo 站，资源详情页在 /free/resources/<slug>/。
  // 这个文件是纯 assets（走 minify+fingerprint，不执行 Hugo 模板），所以路径只能写死。
  // 写成旧的 /resources/ 会先吃到 nginx 的 301 再跳一次，弹窗里没必要多一跳。
  var detailBase = "/free/resources/";
  function el(id) { return document.getElementById(id); }
  function esc(s) {
    return (s == null ? "" : String(s)).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function row(k, v) {
    return "<dt>" + esc(k) + "</dt><dd>" + esc(v || "—") + "</dd>";
  }
  function open(slug) {
    var data = window.__limzeroData || [];
    var d = data.find(function (x) { return x.slug === slug; });
    if (!d) return;
    var tags = (d.tags || []).map(function (t) { return '<span class="tag">' + esc(t) + "</span>"; }).join(" ");
    el("modal-card").innerHTML =
      '<button class="modal-close" data-close aria-label="关闭">×</button>' +
      "<h2>" + esc(d.name) + (d.model_name ? ' <span class="model">· ' + esc(d.model_name) + "</span>" : "") + "</h2>" +
      '<dl class="fields">' +
      row("分类", d.type) + row("免费类型", d.free_type) + row("额度说明", d.quota) +
      row("有效期", d.validity) + row("是否实名", d.need_realname) +
      row("是否需信用卡", d.need_credit_card) + row("OpenAI 兼容", d.openai_compatible) +
      row("访问备注", d.access_note) + row("收录日期", d.added_on) +
      "</dl>" +
      '<p class="remark"><b>避坑备注：</b>' + esc(d.remark) + "</p>" +
      '<div class="card-tags">' + tags + "</div>" +
      '<div class="detail-actions">' +
      '<a class="btn primary" href="' + esc(d.official_url) + '" target="_blank" rel="noopener noreferrer">官方领取 ↗</a>' +
      '<a class="btn ghost" href="' + esc(d.rule_url) + '" target="_blank" rel="noopener noreferrer">官方规则 ↗</a>' +
      '<a class="btn link" href="' + detailBase + encodeURIComponent(d.slug) + '/">查看详情页 ↗</a>' +
      "</div>";
    var m = el("modal");
    m.classList.remove("hidden");
    m.setAttribute("aria-hidden", "false");
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.addEventListener("click", function (e) {
      if (e.target.closest("[data-close]")) {
        el("modal").classList.add("hidden");
        return;
      }
      // 点中卡片内的真实链接（标题/详情/分类/官方领取）就交给浏览器正常跳转
      if (e.target.closest("a[href]")) return;
      var card = e.target.closest(".card");
      if (card && card.dataset.slug) open(card.dataset.slug);
    });
    document.addEventListener("keydown", function (e) {
      var m = el("modal");
      if (e.key === "Escape" && m) { m.classList.add("hidden"); }
      // 键盘可达：聚焦卡片时按 Enter / 空格打开弹窗
      if ((e.key === "Enter" || e.key === " ") && e.target.classList && e.target.classList.contains("card")) {
        e.preventDefault();
        if (e.target.dataset.slug) open(e.target.dataset.slug);
      }
    });
  });
})();
