#!/usr/bin/env bash
# ============================================================
# deploy.sh —— 把拾零集（ai.limzero.com/free/）的 Hugo 产物与根门户页同步到阿里云 ECS
#
# 用法：
#   本地构建 + 同步：      bash deploy/deploy.sh
#   仅同步（产物已构建）：  bash deploy/deploy.sh --sync-only
#
# 【为什么用 rsync 而不是 git clone】
#   站点目录只保留网站真正需要的静态文件（HTML/CSS/JS/图片/sitemap）。
#   仓库只作为「内容源」放在 ECS 的缓存目录里，源码与部署脚本不上线，
#   避免 README.md / scripts/ / .git 等开发文件暴露在公网上。
#
# 【目录约定（1Panel 静态网站）】
#   宿主机：/opt/1panel/apps/openresty/openresty/www/sites/ai.limzero.com/index
#   容器内：/www/sites/ai.limzero.com/index
#   注意子目录名是 index（1Panel 静态站点默认约定），不是默认的 html。
#   OpenResty 容器把宿主机 .../www 挂载为容器内 /www。
#
#   2026-11-29 起站点拆成三层：
#     index/index.html   ← 首页（由 scripts/gen_portal.py 生成，源在 portal-template.html）
#     index/blog/        ← 笔记（正文 posts/<slug>.md，由 scripts/gen_blog.py 生成）
#     index/free/        ← 免费资源导航（本脚本的 DEPLOY_DIR）
#     index/dsh/         ← DSH 插件图谱（dsh-plugin-hub 仓库单独部署）
#
# 【前提】
#   1. ECS 上已通过 1Panel 创建「静态网站」：主域名 + 代号均为 ai.limzero.com
#   2. DNS 已解析：ai.limzero.com A → 服务器公网 IP（阿里云万网 DNS）
#   3. 证书已签发（80 端口被合规拦截，只能 HTTPS + DNS-01）：
#      宿主机 .../sites/ai.limzero.com/ssl/{fullchain.pem,privkey.pem}
#   4. 本机已装 hugo（extended）+ python3/pyyaml
# ============================================================
set -euo pipefail

DOMAIN="ai.limzero.com"
SSH_KEY="${SSH_KEY:-$HOME/.ssh/id_aliyun}"
REMOTE_HOST="${REMOTE_HOST:-root@121.40.250.144}"

# 宿主机路径：OpenResty 容器 .../www ↔ 宿主机 .../www
# 2026-11-29 起站点拆成三层：根目录是门户页，免费资源在 /free/，DSH 图谱在 /dsh/。
SITE_ROOT="/opt/1panel/apps/openresty/openresty/www/sites/${DOMAIN}/index"
DEPLOY_DIR="${SITE_ROOT}/free"
# 仓库在 ECS 上的缓存目录（内容源，不对外提供）
REPO_TMP="/root/.ai-hub-repo-cache"

# 本地仓库根目录（本脚本所在位置的上级）
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PUBLIC_DIR="${REPO_ROOT}/public"

# DSH 插件库（同级仓库）。首页的插件板块与分类构成从这里现取，
# 改了插件库不必回头手抄到首页上。
DSH_DIR="${DSH_DIR:-${REPO_ROOT}/../dsh-plugin-hub}"

# 🔴 必须用 GNU rsync 3.x：macOS 自带 openrsync（/usr/bin/rsync）会静默忽略
#    --filter 的 protect 规则，导致 --delete-excluded 把子站 index/dsh/ 整个删掉
#    （2026-11-09 实测：743 个文件会被删，规则形同虚设）。
RSYNC_BIN="${RSYNC_BIN:-/opt/homebrew/bin/rsync}"
[ -x "${RSYNC_BIN}" ] || RSYNC_BIN="$(command -v rsync)"

log() { printf '\033[36m[deploy]\033[0m %s\n' "$*"; }
die() { printf '\033[31m[deploy] ERROR:\033[0m %s\n' "$*" >&2; exit 1; }

if "${RSYNC_BIN}" --version 2>/dev/null | head -1 | grep -qi openrsync; then
  die "检测到 openrsync，它不支持 --filter protect 规则；请先 brew install rsync 或设置 RSYNC_BIN"
fi

# ---------- 1. 本地构建 ----------
if [ "${1:-}" != "--sync-only" ]; then
  log "校验数据（scripts/validate.py）..."
  python3 "${REPO_ROOT}/scripts/validate.py"

  log "生成资源页（scripts/gen_resources.py）..."
  python3 "${REPO_ROOT}/scripts/gen_resources.py"

  log "Hugo 构建（--cleanDestinationDir 清空目标目录，避免旧指纹产物累积）..."
  (cd "${REPO_ROOT}" && hugo --minify --cleanDestinationDir --baseURL "https://${DOMAIN}/free/")

  [ -f "${PUBLIC_DIR}/index.html" ] || die "构建产物缺失：${PUBLIC_DIR}/index.html"
  log "构建完成：$(find "${PUBLIC_DIR}" -name '*.html' | wc -l | tr -d ' ') 个 HTML"
fi

# ---------- 1.5 生成首页 ----------
# 首页要展示两个子站的真实内容（分类构成 + 精选条目），数字和文案都从数据源现取，
# 所以 portal/index.html 是产物而非手写稿，源在 scripts/portal-template.html。
# 生成失败不中断部署：仓库里存着上一次的产物，首页顶多是旧几条，不至于开天窗。
if [ -f "${REPO_ROOT}/scripts/gen_portal.py" ]; then
  log "生成首页（scripts/gen_portal.py）..."
  if python3 "${REPO_ROOT}/scripts/gen_portal.py" --dsh-dir "${DSH_DIR}"; then
    :
  else
    log "⚠️  首页生成失败，沿用仓库里现有的 portal/index.html"
  fi
else
  log "⚠️  未找到 scripts/gen_portal.py，沿用现有 portal/index.html"
fi

# ---------- 1.6 生成笔记 ----------
# 文章正文是 posts/<slug>.md，元数据在 posts.yaml，页面由 gen_blog.py 渲染。
# 与首页同理：产物入库，但每次部署先重渲染，保证线上与 md 一致。
if [ -f "${REPO_ROOT}/scripts/gen_blog.py" ]; then
  log "生成笔记（scripts/gen_blog.py）..."
  if python3 "${REPO_ROOT}/scripts/gen_blog.py"; then
    :
  else
    log "⚠️  笔记生成失败，沿用仓库里现有的 portal/blog/ 产物"
  fi
else
  log "⚠️  未找到 scripts/gen_blog.py，沿用现有 portal/blog/ 产物"
fi

[ -f "${PUBLIC_DIR}/index.html" ] || die "未找到构建产物 ${PUBLIC_DIR}/index.html，请先构建（或去掉 --sync-only）"

# ---------- 2. rsync 同步 ----------
log "同步到 ${REMOTE_HOST}:${DEPLOY_DIR}"

# --delete-excluded 必须加：否则被 --exclude 排除的旧文件不会被删除，
# 开发文件/过期产物会残留在站点目录里。
# 2026-11-29 起同步目标收窄到 index/free/，dsh 子站（index/dsh/）已不在同步范围内，
# 原先的 --filter='P dsh/' 保护规则随之取消；反过来，这里也绝不能用 index/ 作目标，
# 否则 --delete 会连 dsh 一起清掉。
ssh -i "${SSH_KEY}" -o StrictHostKeyChecking=no "${REMOTE_HOST}" \
  "mkdir -p '${DEPLOY_DIR}'"

"${RSYNC_BIN}" -az --delete \
  --delete-excluded \
  -e "ssh -i ${SSH_KEY} -o StrictHostKeyChecking=no" \
  --exclude '.git/' \
  --exclude '.github/' \
  --exclude '.workbuddy/' \
  --exclude 'scripts/' \
  --exclude 'deploy/' \
  --exclude 'data/' \
  --exclude 'inbox/' \
  --exclude 'layouts/' \
  --exclude 'content/' \
  --exclude 'assets/' \
  --exclude 'static/' \
  --exclude 'nginx/' \
  --exclude 'README.md' \
  --exclude 'config.toml' \
  --exclude '*.py' \
  --exclude '*.yaml' \
  --exclude '*.yml' \
  "${PUBLIC_DIR}/" \
  "${REMOTE_HOST}:${DEPLOY_DIR}/"

# ---------- 2.5 门户页与手写页面 ----------
# portal/ 承载站点根的页面：index.html（首页，由 scripts/gen_portal.py 生成）
# 与 blog/（笔记落地页，手写）。同步整个目录，新增页面放进去即可。
# 🔴 绝不能加 --delete：站点根同时挂着 free/ 与 dsh/ 两个子站，
#    一旦 --delete 会把它们整体删掉。只做增量覆盖。
# featured.yaml 是精选清单（内部维护用），不对外提供。
if [ -f "${REPO_ROOT}/portal/index.html" ]; then
  log "同步门户页与手写页面 → ${SITE_ROOT}/"
  ssh -i "${SSH_KEY}" -o StrictHostKeyChecking=no "${REMOTE_HOST}" \
    "mkdir -p '${SITE_ROOT}'"
  "${RSYNC_BIN}" -az \
    --exclude '.DS_Store' \
    --exclude '*.yaml' \
    --exclude '*.md' \
    --exclude 'blog/' \
    -e "ssh -i ${SSH_KEY} -o StrictHostKeyChecking=no" \
    "${REPO_ROOT}/portal/" \
    "${REMOTE_HOST}:${SITE_ROOT}/"
else
  log "⚠️  portal/index.html 不存在，跳过门户页同步"
fi

# ---------- 2.6 笔记单独同步 ----------
# blog/ 下全是生成产物（index.html + <slug>/index.html + sitemap.xml），
# 可以放心用 --delete：删掉文章时线上目录会跟着消失。
# 但 --delete 只能限定在 blog/ 这一层，绝不能扩到站点根。
if [ -d "${REPO_ROOT}/portal/blog" ]; then
  log "同步笔记 → ${SITE_ROOT}/blog/"
  ssh -i "${SSH_KEY}" -o StrictHostKeyChecking=no "${REMOTE_HOST}" \
    "mkdir -p '${SITE_ROOT}/blog'"
  "${RSYNC_BIN}" -az --delete \
    --exclude '.DS_Store' \
    --exclude '*.yaml' \
    --exclude '*.md' \
    --exclude 'posts/' \
    -e "ssh -i ${SSH_KEY} -o StrictHostKeyChecking=no" \
    "${REPO_ROOT}/portal/blog/" \
    "${REMOTE_HOST}:${SITE_ROOT}/blog/"
fi

# ---------- 3. 校验线上 ----------
# 本机 curl 走系统代理偶发 TLS 握手失败，校验前先摘掉代理变量。
unset HTTP_PROXY HTTPS_PROXY http_proxy https_proxy ALL_PROXY all_proxy

REMOTE_IP=$(ssh -i "${SSH_KEY}" -o StrictHostKeyChecking=no "${REMOTE_HOST}" \
  'curl -sS --max-time 5 ifconfig.me' 2>/dev/null | tr -d '[:space:]' || true)

check() {
  local path="$1" want="${2:-200}" code
  if [ -n "${REMOTE_IP}" ]; then
    code=$(curl -sS -o /dev/null -w '%{http_code}' --max-time 15 \
      --resolve "${DOMAIN}:443:${REMOTE_IP}" "https://${DOMAIN}${path}" 2>/dev/null || echo "000")
  else
    code=$(curl -sS -o /dev/null -w '%{http_code}' --max-time 15 \
      "https://${DOMAIN}${path}" 2>/dev/null || echo "000")
  fi
  if [ "${code}" = "${want}" ]; then
    log "✅ ${path} → ${code}"
  else
    log "⚠️  ${path} → ${code}（期望 ${want}；nginx 未改或证书未配时会如此）"
  fi
}

log "资源页数量（线上）：$(ssh -i "${SSH_KEY}" -o StrictHostKeyChecking=no "${REMOTE_HOST}" \
  "ls -1 '${DEPLOY_DIR}/resources' 2>/dev/null | wc -l | tr -d ' '")"

check "/"            200
check "/free/"       200
check "/dsh/"        200
check "/robots.txt"  200
check "/ads.txt"     200
check "/resources/"  301
