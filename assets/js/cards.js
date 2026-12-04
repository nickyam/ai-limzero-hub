/* 卡片整体可点：点空白处进详情页，点中卡内真实链接则交给浏览器。
   原来用的是弹窗（要额外背一份 60KB 的 JSON），改成直接跳详情页，
   详情页信息更全、可索引，也少一次数据同步。 */
(function () {
  function go(card) {
    var href = card.getAttribute("data-href");
    if (href) window.location.href = href;
  }
  var SEL = ".card[data-href], .board[data-href]";
  document.addEventListener("click", function (e) {
    if (e.target.closest("a[href]")) return;
    var card = e.target.closest(SEL);
    if (card) go(card);
  });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Enter" && e.key !== " ") return;
    var card = e.target.closest && e.target.closest(SEL);
    if (!card) return;
    e.preventDefault();
    go(card);
  });
})();
