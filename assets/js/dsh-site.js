/* 首页筛选 / 本地搜索 / 分类吸顶 / 复制命令，零依赖 */

/* ── 明暗切换：全站都要跑，必须放在下面 `if (!input) return` 之前 ── */
(function () {
  var root = document.documentElement;
  var btn = document.querySelector('[data-theme-toggle]');
  var meta = document.querySelector('meta[data-theme-color]');
  var mq = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;

  function apply(theme, save) {
    root.dataset.theme = theme;
    if (meta) meta.setAttribute('content', theme === 'dark' ? '#0b1120' : '#ffffff');
    if (btn) {
      var name = theme === 'dark' ? '切换到浅色模式' : '切换到暗色模式';
      btn.setAttribute('aria-label', name);
      btn.setAttribute('title', name);
      btn.setAttribute('aria-pressed', theme === 'dark' ? 'true' : 'false');
    }
    if (save) { try { localStorage.setItem('dsh-theme', theme); } catch (e) {} }
  }

  apply(root.dataset.theme === 'dark' ? 'dark' : 'light', false);

  if (btn) btn.addEventListener('click', function () {
    apply(root.dataset.theme === 'dark' ? 'light' : 'dark', true);
  });

  /* 系统主题变化只在用户没手动点过时跟随；点过之后以 localStorage 为准。 */
  if (mq) {
    var onChange = function (e) {
      var saved = null;
      try { saved = localStorage.getItem('dsh-theme'); } catch (err) {}
      if (saved !== 'light' && saved !== 'dark') apply(e.matches ? 'dark' : 'light', false);
    };
    if (mq.addEventListener) mq.addEventListener('change', onChange);
    else if (mq.addListener) mq.addListener(onChange);
  }
})();

/* ── 整卡可点：点卡片任意空白/摘要/页脚进详情页（2026-11-30） ──
   卡片出现在首页 / 分类页 / 标签页，里面只有两个链接：标题（进详情）与
   左上角分类徽章（进分类页）。徽章放过、其余区域点一下就进详情页；
   标题链接保持原生行为，键盘 Tab + 回车照常可用。
   两处防误触：拖选文字（按下到抬起位移 >6px）不跳；修饰键/中键开新标签。 */
(function () {
  var downX = 0, downY = 0;
  document.addEventListener('mousedown', function (e) {
    downX = e.clientX; downY = e.clientY;
  }, true);

  function targetCard(el) {
    return el && el.closest ? el.closest('.card') : null;
  }
  function openDetail(card, e) {
    var link = card.querySelector('h3 a');
    if (!link) return;
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) {
      window.open(link.href, '_blank', 'noopener');
    } else {
      window.location.href = link.href;
    }
  }

  document.addEventListener('click', function (e) {
    if (e.button !== 0 || e.defaultPrevented) return;
    var card = targetCard(e.target);
    if (!card || card.hidden) return;
    if (e.target.closest('.cat-badge')) return;   // 分类徽章仍进分类页
    if (e.target.closest('a')) return;            // 标题等真实链接走原生行为
    if (Math.abs(e.clientX - downX) > 6 || Math.abs(e.clientY - downY) > 6) return; // 拖选文字
    openDetail(card, e);
  });

  document.addEventListener('auxclick', function (e) {
    if (e.button !== 1) return;                   // 中键新标签
    var card = targetCard(e.target);
    if (!card || card.hidden || e.target.closest('a')) return;
    e.preventDefault();
    var link = card.querySelector('h3 a');
    if (link) window.open(link.href, '_blank', 'noopener');
  });
})();

(function () {
  /* ── 详情页：复制安装命令（所有页面都跑，和首页搜索无关） ── */
  function bindCopy() {
    document.querySelectorAll('[data-copy]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var text = btn.getAttribute('data-copy') || '';
        var done = function () {
          var old = btn.textContent;
          btn.textContent = '已复制';
          btn.classList.add('is-done');
          setTimeout(function () { btn.textContent = old; btn.classList.remove('is-done'); }, 1600);
        };
        var fallback = function () {
          var ta = document.createElement('textarea');
          ta.value = text;
          ta.setAttribute('readonly', '');
          ta.style.position = 'fixed';
          ta.style.opacity = '0';
          document.body.appendChild(ta);
          ta.select();
          try { document.execCommand('copy'); done(); } catch (e) {}
          document.body.removeChild(ta);
        };
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(done, fallback);
        } else {
          fallback();
        }
      });
    });
  }
  bindCopy();

  /* ── 仓库最近提交：把绝对日期换成「N 天前有提交」（所有页面都跑） ──
     2026-11-27：这句话以前由构建脚本写死进 HTML，参照物是构建那一刻的时钟，
     于是只要某个仓库的提交时刻一过，标签就从「昨天」翻成「2 天前」，
     每天都有上百个页面无意义地变脏、被重传。改成产物只带 data-pushed 绝对日期、
     由浏览器现算：HTML 稳定了，标签在任何时候看都是准的（含无缓存的老页面）。 */
  function relativeDays(pushed) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(pushed || '');
    if (!m) return '';
    var then = Date.UTC(+m[1], +m[2] - 1, +m[3]);
    var now = new Date();
    var today = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate());
    var days = Math.round((today - then) / 86400000);
    if (days <= 0) return '今天有提交';
    if (days === 1) return '昨天有提交';
    if (days < 30) return days + ' 天前有提交';
    if (days < 365) return Math.floor(days / 30) + ' 个月前有提交';
    return Math.floor(days / 365) + ' 年前有提交';
  }
  document.querySelectorAll('[data-pushed]').forEach(function (el) {
    var label = relativeDays(el.getAttribute('data-pushed'));
    if (!label) return;
    el.setAttribute('title', '仓库最近提交：' + el.getAttribute('data-pushed'));
    el.textContent = label;
  });

  /* ── 卡片摘要：按每张卡的实际剩余高度决定显示几行（2026-11-30 v3） ──
     CSS 写死行数会留白（短卡）或切出半行字（长卡）。这里让摘要 flex 占满剩余空间，
     再用「实测像素高 ÷ 行高取整」写 inline -webkit-line-clamp：
     空间多就多显示几行，空间少就少显示几行，省略号永远落在完整的末行。
     测量必须避开 hidden 卡片（高度为 0），字体加载与窗口 resize 后都要重算。 */
  function fitSummaries() {
    var cards = document.querySelectorAll('.card');
    cards.forEach(function (card) {
      var sm = card.querySelector('.card-summary');
      var inner = sm && sm.querySelector('.card-summary-in');
      if (!sm || !inner || !card.offsetParent) return;   // hidden 卡片跳过
      var lh = parseFloat(getComputedStyle(inner).lineHeight);
      if (!lh || lh <= 0) return;
      /* 先清掉内层上次的 max-height 再量外层：否则 resize 变大后量到的还是旧值。
         外层 .card-summary 是 flex:1 + justify-content:center，负责占满剩余空间并
         把文字垂直居中；内层 .card-summary-in 才做 line-clamp 截断。
         必须把内层高度钉成「行数 × 行高」的整数倍——flex 分配的剩余高度常带零头，
         只写 line-clamp 的话，多出的零头会让浏览器把下一行上半截画出来（半行字）。 */
      inner.style.maxHeight = '';
      var h = sm.getBoundingClientRect().height;
      var lines = Math.max(1, Math.floor(h / lh));
      inner.style.maxHeight = (lines * lh) + 'px';
      inner.style.webkitLineClamp = String(lines);
    });
  }
  fitSummaries();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitSummaries);
  window.addEventListener('resize', fitSummaries, { passive: true });
  /* 翻页/筛选把 hidden 卡片放出来时，offsetParent 从无到有，补算一次。
     用 ResizeObserver 盯卡片区，尺寸一变就重算，比挂在 apply 里更可靠。 */
  var cardsWrap = document.getElementById('cards');
  if (cardsWrap && window.ResizeObserver) {
    var fitRaf = 0;
    new ResizeObserver(function () {
      cancelAnimationFrame(fitRaf);
      fitRaf = requestAnimationFrame(fitSummaries);
    }).observe(cardsWrap);
  }

  var input = document.getElementById('q');
  if (!input) return;

  var cards = Array.prototype.slice.call(document.querySelectorAll('#cards .card'));
  var filters = Array.prototype.slice.call(document.querySelectorAll('.filter'));
  var count = document.getElementById('result-count');
  var noResult = document.getElementById('no-result');
  /* 2026-11-29：只保留「安装命令就是裸包名」的条目。和分类是叠加关系，
     不是同一组互斥筛选——分类选「记忆」再勾这个，得到的是记忆类里能一键装的。 */
  var onlyPlain = document.getElementById('only-plain');
  /* 2026-11-29：按宿主版本筛。只隐藏「README 写了区间、且区间不含这个版本」的卡片；
     data-host 为空的（没声明，或只给了版本对照表）一律照常显示。
     宁可多显示一条让人自己去核，也不要因为我的分类不准把能装的藏掉。 */
  var hostInput = document.getElementById('host-ver');
  var hostClear = document.getElementById('host-clear');
  var hostPick = document.getElementById('host-pick');
  var hostUnknown = 0;

  /* semver 够用的部分：0.2.2-rc.1 这种带预发布段的比较。
     预发布段按 semver 规则：有预发布 < 无预发布；段内数字比字符串小。 */
  function parseVer(s) {
    var m = /^v?(\d+)\.(\d+)(?:\.(\d+))?(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?$/.exec(String(s || '').trim());
    if (!m) return null;
    return {
      nums: [+m[1], +m[2], +(m[3] || 0)],
      pre: m[4] ? m[4].split('.') : []
    };
  }
  function cmpPre(a, b) {
    if (!a.length && !b.length) return 0;
    if (!a.length) return 1;   // 正式版高于同号预发布
    if (!b.length) return -1;
    for (var i = 0; i < Math.max(a.length, b.length); i++) {
      if (a[i] === undefined) return -1;
      if (b[i] === undefined) return 1;
      var an = /^\d+$/.test(a[i]), bn = /^\d+$/.test(b[i]);
      if (an && bn) {
        if (+a[i] !== +b[i]) return +a[i] < +b[i] ? -1 : 1;
      } else if (an !== bn) {
        return an ? -1 : 1;    // 数字标识符低于字母标识符
      } else if (a[i] !== b[i]) {
        return a[i] < b[i] ? -1 : 1;
      }
    }
    return 0;
  }
  function cmpVer(x, y) {
    for (var i = 0; i < 3; i++) {
      if (x.nums[i] !== y.nums[i]) return x.nums[i] < y.nums[i] ? -1 : 1;
    }
    return cmpPre(x.pre, y.pre);
  }
  /* range 形如 ">=0.2.2-rc.1 <0.3.0-0"，由 build_data.py 规范化过。
     解析失败一律判「满足」，避免把条目误藏。 */
  function satisfies(ver, range) {
    if (!ver || !range) return true;
    var toks = String(range).split(/\s+/);
    for (var i = 0; i < toks.length; i++) {
      var m = /^(>=|<=|>|<|=)?(.+)$/.exec(toks[i]);
      if (!m) return true;
      var bound = parseVer(m[2]);
      if (!bound) return true;
      var d = cmpVer(ver, bound);
      var op = m[1] || '>=';
      var ok = op === '=' ? d === 0
        : op === '>=' ? d >= 0
        : op === '>' ? d > 0
        : op === '<=' ? d <= 0
        : d < 0;
      if (!ok) return false;
    }
    return true;
  }
  var pager = document.getElementById('pager');
  var pagerPages = document.getElementById('pager-pages');
  var active = 'all';
  var PAGE_SIZE = 24;
  var filtersWrap = document.querySelector('.filters-wrap');
  var headerEl = document.querySelector('.site-header');
  function headerH() { return headerEl ? headerEl.offsetHeight : 64; }
  var page = 1;
  var visible = []; // 当前筛选下命中的卡片（按页面顺序）

  /* 筛选 / 搜索 / 页码写回地址栏：以前刷新即丢，也没法把「桌宠这一类」发出去 */
  function syncUrl() {
    if (!window.history || !history.replaceState) return;
    var params = new URLSearchParams(location.search);
    if (active === 'all') params.delete('c'); else params.set('c', active);
    var q = input.value.trim();
    if (q) params.set('q', q); else params.delete('q');
    if (onlyPlain && onlyPlain.checked) params.set('k', 'plain'); else params.delete('k');
    if (hostInput && parseVer(hostInput.value)) params.set('v', hostInput.value.trim()); else params.delete('v');
    if (page > 1) params.set('p', String(page)); else params.delete('p');
    var qs = params.toString();
    var url = location.pathname + (qs ? '?' + qs : '') + location.hash;
    history.replaceState(null, '', url);
  }

  function renderPager(totalPages) {
    if (!pager || !pagerPages) return;
    pager.hidden = totalPages <= 1;
    pagerPages.textContent = '';
    function addNum(p) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'pager-num' + (p === page ? ' is-current' : '');
      b.textContent = String(p);
      b.setAttribute('aria-label', '第 ' + p + ' 页');
      if (p === page) b.setAttribute('aria-current', 'page');
      b.addEventListener('click', function () { goto(p); });
      pagerPages.appendChild(b);
    }
    function addEllipsis() {
      var s = document.createElement('span');
      s.className = 'pager-ellipsis';
      s.textContent = '…';
      pagerPages.appendChild(s);
    }
    // 页数不多时全列；多了只显示首尾与当前页附近，中间用省略号
    if (totalPages <= 9) {
      for (var i = 1; i <= totalPages; i++) addNum(i);
    } else {
      addNum(1);
      var from = Math.max(2, page - 2);
      var to = Math.min(totalPages - 1, page + 2);
      if (from > 2) addEllipsis();
      for (var j = from; j <= to; j++) addNum(j);
      if (to < totalPages - 1) addEllipsis();
      addNum(totalPages);
    }
    var prev = pager.querySelector('[data-page="prev"]');
    var next = pager.querySelector('[data-page="next"]');
    if (prev) prev.disabled = page <= 1;
    if (next) next.disabled = page >= totalPages;
  }

  function apply(resetPage) {
    if (resetPage) page = 1;
    var q = input.value.trim().toLowerCase();
    var wantPlain = !!(onlyPlain && onlyPlain.checked);
    var ver = hostInput ? parseVer(hostInput.value) : null;
    hostUnknown = 0;
    if (hostPick) hostPick.classList.toggle('is-invalid', !!hostInput.value.trim() && !ver);
    if (hostClear) hostClear.hidden = !hostInput.value.trim();
    visible = [];
    cards.forEach(function (card) {
      var okCat = active === 'all' || card.getAttribute('data-category') === active;
      var okQuery = !q || (card.getAttribute('data-hay') || '').indexOf(q) !== -1;
      var okKind = !wantPlain || card.getAttribute('data-install') === 'plain';
      var cardHost = card.getAttribute('data-host') || '';
      var okHost = true;
      if (okCat && okQuery && okKind) {
        if (!cardHost) hostUnknown++;
        else if (ver) okHost = satisfies(ver, cardHost);
      }
      card.hidden = true;
      if (okCat && okQuery && okKind && okHost) visible.push(card);
    });
    var totalPages = Math.max(1, Math.ceil(visible.length / PAGE_SIZE));
    if (page > totalPages) page = totalPages;
    var start = (page - 1) * PAGE_SIZE;
    visible.slice(start, start + PAGE_SIZE).forEach(function (card) { card.hidden = false; });
    if (count) {
      var label = visible.length + ' 个插件';
      if (ver) label = hostInput.value.trim() + ' 兼容 ' + visible.length + ' 个';
      if (ver && hostUnknown) label += '（另 ' + hostUnknown + ' 条未标版本，未隐藏）';
      count.textContent = label + (totalPages > 1 ? '（第 ' + page + '/' + totalPages + ' 页）' : '');
    }
    if (noResult) noResult.hidden = visible.length !== 0;
    renderPager(totalPages);
    syncUrl();
    /* 翻页/筛选后新放出来的卡片要重算摘要行数（hidden 时测不到高度） */
    fitSummaries();
  }

  // 翻页后回到卡片区顶部，并让开头避开吸顶的 header + 分类栏
  function scrollToCardsTop() {
    var el = document.getElementById('cards');
    if (!el) return;
    var barH = filtersWrap ? filtersWrap.offsetHeight : 0;
    var y = el.getBoundingClientRect().top + window.pageYOffset - headerH() - barH - 8;
    window.scrollTo({ top: Math.max(0, y), behavior: 'smooth' });
  }

  function goto(p) {
    var totalPages = Math.max(1, Math.ceil(visible.length / PAGE_SIZE));
    var target = p === 'prev' ? page - 1 : p === 'next' ? page + 1 : p;
    if (target < 1 || target > totalPages || target === page) return;
    page = target;
    apply(false);
    scrollToCardsTop();
  }

  if (pager) {
    pager.addEventListener('click', function (e) {
      var btn = e.target.closest('[data-page]');
      if (btn) goto(btn.getAttribute('data-page'));
    });
  }

  function setActive(id) {
    active = id;
    filters.forEach(function (b) {
      var on = b.getAttribute('data-filter') === id;
      b.classList.toggle('is-active', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
  }

  filters.forEach(function (btn) {
    btn.setAttribute('aria-pressed', btn.classList.contains('is-active') ? 'true' : 'false');
    btn.addEventListener('click', function () {
      setActive(btn.getAttribute('data-filter'));
      apply(true);
    });
  });

  input.addEventListener('input', function () { apply(true); });

  if (onlyPlain) {
    onlyPlain.addEventListener('change', function () { apply(true); });
  }

  if (hostInput) {
    /* 输入即筛，但版本号是「打到一半也能匹配」的东西（0.2 → 0.2.0），
       所以不做防抖也不做格式拒绝：解析不了就只标红、不筛。 */
    hostInput.addEventListener('input', function () { apply(true); });
    hostInput.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { hostInput.value = ''; apply(true); }
    });
  }
  if (hostClear) {
    hostClear.addEventListener('click', function () {
      if (hostInput) hostInput.value = '';
      apply(true);
      if (hostInput) hostInput.focus();
    });
  }

  // 分类栏横向滚动提示：还有内容时显示渐隐 + 右箭头，滚到头自动隐藏
  var filtersTrack = document.querySelector('.filters');
  var nextBtn = document.querySelector('.filters-next');
  if (filtersWrap && filtersTrack && nextBtn) {
    function syncMore() {
      var max = filtersTrack.scrollWidth - filtersTrack.clientWidth;
      // 留 8px 容差，避免在终点因亚像素误差反复闪烁
      filtersWrap.classList.toggle('has-more', max > 8 && filtersTrack.scrollLeft < max - 8);
    }
    nextBtn.addEventListener('click', function () {
      filtersTrack.scrollBy({ left: Math.max(filtersTrack.clientWidth - 80, 240), behavior: 'smooth' });
    });
    filtersTrack.addEventListener('scroll', syncMore, { passive: true });
    window.addEventListener('resize', syncMore);
    // 字体加载完成后文字宽度会变，重算一次避免初始判断偏差
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(syncMore);
    syncMore();
  }

  // 分类栏吸顶：滚过搜索框后固定在 header 下方，加一道分隔线提示已吸附
  if (filtersWrap) {
    // 移动端 --header-h 是 auto（header 会折行），calc 会失效，这里把实测高度写进变量
    function syncHeaderVar() {
      document.documentElement.style.setProperty('--header-real-h', headerH() + 'px');
    }
    function syncStuck() {
      filtersWrap.classList.toggle('is-stuck', filtersWrap.getBoundingClientRect().top <= headerH() + 0.5);
    }
    var stuckRaf = false;
    window.addEventListener('scroll', function () {
      if (stuckRaf) return;
      stuckRaf = true;
      requestAnimationFrame(function () { stuckRaf = false; syncStuck(); });
    }, { passive: true });
    window.addEventListener('resize', function () { syncHeaderVar(); syncStuck(); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(syncStuck);
    syncHeaderVar();
    syncStuck();
  }

  document.addEventListener('keydown', function (e) {
    if (e.key === '/' && document.activeElement !== input &&
        !/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName)) {
      e.preventDefault();
      input.focus();
      input.scrollIntoView({ block: 'center', behavior: 'smooth' });
    }
    if (e.key === 'Escape' && document.activeElement === input) {
      input.value = '';
      apply(true);
      input.blur();
    }
  });

  // 初始状态：优先按地址栏里的 ?c= / ?q= / ?p= 还原（刷新、分享都能落回同一个视图）
  var params = new URLSearchParams(location.search);
  var initQ = params.get('q') || '';
  var initC = params.get('c') || 'all';
  var initP = parseInt(params.get('p') || '1', 10);
  if (initQ) input.value = initQ;
  if (onlyPlain && params.get('k') === 'plain') onlyPlain.checked = true;
  if (hostInput && params.get('v')) hostInput.value = params.get('v');
  if (initC !== 'all' && filters.some(function (b) { return b.getAttribute('data-filter') === initC; })) {
    setActive(initC);
  }
  page = initP > 0 ? initP : 1;
  apply(false);
})();
