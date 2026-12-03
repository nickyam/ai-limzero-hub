#!/usr/bin/env bash
# ============================================================
# deploy.sh —— 把 ai.limzero.com 的 Hugo 产物同步到阿里云 ECS
#
# 用法：
#   本地构建 + 同步：      bash deploy/deploy.sh
#   仅同步（产物已构建）：  bash deploy/deploy.sh --sync-only
#
# 【2026-12-03 起：单 Hugo 站，根域直接托管，DSH 图谱已并入本仓库】
#   /              ← 门户首页（layouts/index.html）
#   /free/         ← AI 资源清单（content/free/）：总览、分类、全部条目
#   /dsh/          ← DSH 插件图谱（content/dsh/）：插件库、分类、标签、易混名单
#   /blog/         ← 札记（content/blog/）：长文与心得
#   /about/        ← 关于本站（content/about.md）
#   /search-index.json ← 全站搜索索引（主站 ⌘K 与 /dsh/ 浮层共用同一份）
#
# DSH 并入后只有一次构建、一次 rsync。合并当天的上线分两步走：
#   ① 先带着 --filter='P dsh/' 部署，确认主站与各跳转都正常（/dsh/ 保持旧产物）；
#   ② 再撤掉保护、重新部署，让 --delete 清掉旧站残留（search.json / sitemap.xml / 旧 css/js）。
# 现在这一步已经做完，/dsh/ 与其他 section 一样由 public/ 全量覆盖。
#
# 【目录约定（1Panel 静态网站）】
#   宿主机：/opt/1panel/apps/openresty/openresty/www/sites/ai.limzero.com/index
#   容器内：/www/sites/ai.limzero.com/index
#   注意子目录名是 index（1Panel 静态站点默认约定），不是默认的 html。
#   OpenResty 容器把宿主机 .../www 挂载为容器内 /www。
#
# 【前提】
#   1. ECS 上已通过 1Panel 创建「静态网站」：主域名 + 代号均为 ai.limzero.com
#   2. DNS 已解析：ai.limzero.com A → 服务器公网 IP（阿里云万网 DNS）
#   3. 证书已签发（80 端口被合规拦截，只能 HTTPS + DNS-01）
#   4. 本机已装 hugo（extended）+ python3/pyyaml
# ============================================================
set -euo pipefail

DOMAIN="ai.limzero.com"
SSH_KEY="${SSH_KEY:-$HOME/.ssh/id_aliyun}"
REMOTE_HOST="${REMOTE_HOST:-root@121.40.250.144}"

SITE_ROOT="/opt/1panel/apps/openresty/openresty/www/sites/${DOMAIN}/index"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PUBLIC_DIR="${REPO_ROOT}/public"

# 🔴 必须用 GNU rsync 3.x：macOS 自带 openrsync（/usr/bin/rsync）会静默忽略
#    --filter 的 protect 规则，导致 --delete 把子站 dsh/ 整个删掉。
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

  # DSH 板块：先把 data/dsh/*.yaml 编成 content/dsh/plugins/*.md 与 data/dsh/derived.json。
  # entry_updated.py 用 git 历史推算「条目最后整理日期」；浅克隆或没有 .git 时
  # 沿用已有产物，不阻断构建（与并入前的 build.sh 行为一致）。
  if git -C "${REPO_ROOT}" rev-parse --git-dir >/dev/null 2>&1 \
     && [ "$(git -C "${REPO_ROOT}" rev-parse --is-shallow-repository 2>/dev/null)" != "true" ]; then
    python3 "${REPO_ROOT}/tools/dsh/entry_updated.py" || log "⚠️  entry_updated.py 失败，沿用现有 entry_updated.json"
  else
    log "· 无完整 git 历史，沿用 data/dsh/entry_updated.json"
  fi
  log "生成插件页（tools/dsh/build_data.py）..."
  python3 "${REPO_ROOT}/tools/dsh/build_data.py"

  # 门户首页与全站搜索索引要用到插件/资源的汇总统计，构建前先汇成 data/portal.yaml。
  log "汇总门户数据（scripts/gen_portal_data.py）..."
  if python3 "${REPO_ROOT}/scripts/gen_portal_data.py"; then
    :
  else
    log "⚠️  门户数据生成失败，沿用现有 data/portal.yaml"
  fi

  log "Hugo 构建（根域，--cleanDestinationDir 清空目标目录）..."
  (cd "${REPO_ROOT}" && hugo --minify --cleanDestinationDir --baseURL "https://${DOMAIN}/")

  [ -f "${PUBLIC_DIR}/index.html" ] || die "构建产物缺失：${PUBLIC_DIR}/index.html"
  log "构建完成：$(find "${PUBLIC_DIR}" -name '*.html' | wc -l | tr -d ' ') 个 HTML"
fi

[ -f "${PUBLIC_DIR}/index.html" ] || die "未找到构建产物 ${PUBLIC_DIR}/index.html，请先构建（或去掉 --sync-only）"

# ---------- 2. 同步到站点根 ----------
log "同步到 ${REMOTE_HOST}:${SITE_ROOT}"

ssh -i "${SSH_KEY}" -o StrictHostKeyChecking=no "${REMOTE_HOST}" \
  "mkdir -p '${SITE_ROOT}'"

# --delete 只作用于本站产物。dsh/ 自 2026-12-03 起也是本仓库产物，不再需要保护规则；
# 但 .well-known/ 留给证书与校验文件，必须挡住。
"${RSYNC_BIN}" -az --delete \
  --filter='P .well-known/' \
  --exclude '.DS_Store' \
  -e "ssh -i ${SSH_KEY} -o StrictHostKeyChecking=no" \
  "${PUBLIC_DIR}/" \
  "${REMOTE_HOST}:${SITE_ROOT}/"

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
  "ls -1 '${SITE_ROOT}/free/resources' 2>/dev/null | wc -l | tr -d ' '")"

check "/"                200
check "/free/"           200
check "/blog/"           200
check "/blog/tags/"      200
check "/about/"          200
check "/search-index.json" 200
check "/free/pick.json"   200
check "/dsh/"            200
check "/dsh/plugins/"    200
check "/dsh/tags/"       200
check "/dsh/categories/" 200
check "/dsh/confusions/" 200
check "/dsh/about/"      200
check "/sitemap.xml"     200
check "/robots.txt"      200
check "/ads.txt"         200
check "/resources/"      301
check "/blog/index.xml"  200
# DSH 并入后应当 301 掉的地址：两个根级 taxonomy 总览 + 板块自带的旧文件
check "/plugin_tags/"    301
check "/categories/"     301
check "/dsh/sitemap.xml" 301
check "/dsh/search.json" 301

# /about/ 必须直出（旧 nginx 的 301 正则曾把它打到 /free/about/），单独验证一次
ABOUT_IP="${REMOTE_IP:-}"
if [ -n "${ABOUT_IP}" ]; then
  ABOUT_LOC=$(curl -sS -o /dev/null -w '%{redirect_url}' --max-time 15 \
    --resolve "${DOMAIN}:443:${ABOUT_IP}" "https://${DOMAIN}/about/" 2>/dev/null || true)
else
  ABOUT_LOC=$(curl -sS -o /dev/null -w '%{redirect_url}' --max-time 15 \
    "https://${DOMAIN}/about/" 2>/dev/null || true)
fi
[ -z "${ABOUT_LOC}" ] && log "✅ /about/ 未跳转" || log "⚠️  /about/ 被跳转到 ${ABOUT_LOC}（检查 nginx 旧路径 301 正则是否仍含 about）"

# 搜索索引的缓存头（期望 max-age=300）
if [ -n "${ABOUT_IP}" ]; then
  SI_HDR=$(curl -sSI --max-time 15 --resolve "${DOMAIN}:443:${ABOUT_IP}" "https://${DOMAIN}/search-index.json" 2>/dev/null | tr -d '\r' | grep -i '^cache-control' || true)
else
  SI_HDR=$(curl -sSI --max-time 15 "https://${DOMAIN}/search-index.json" 2>/dev/null | tr -d '\r' | grep -i '^cache-control' || true)
fi
log "search-index.json ${SI_HDR:-（无 Cache-Control 头）}"
