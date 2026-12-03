#!/usr/bin/env bash
# 生成 static/og-image.png（1200×630 社交分享图）。
#
# 为什么是脚本：图上的数字（总数 / 分类数 / 国内可直连）必须与 data/resources.yaml
# 一致，手改图必然对不上；站名改版时也只改模板一处。
#
# 运行环境：**仅 macOS 本机手工跑**（依赖 /Applications/Google Chrome.app）。
# 生成物 static/og-image.png 是提交进仓库的静态文件，CI 不执行本脚本。
#
# 用法：bash scripts/gen_og_image.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
YAML="${ROOT}/data/resources.yaml"
DSH="${ROOT}/data/dsh_index.yaml"
BLOG="${ROOT}/content/blog"
TPL="${ROOT}/scripts/og-template.html"
OUT="${ROOT}/static/og-image.png"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

[ -f "${YAML}" ] || { echo "找不到 ${YAML}"; exit 1; }
[ -f "${TPL}" ]  || { echo "找不到 ${TPL}"; exit 1; }
[ -x "${CHROME}" ] || { echo "找不到 Chrome：${CHROME}"; exit 1; }

# 统计口径与首页一致：资源取条目数，插件取 data/dsh_index.yaml，札记取 content/blog 下的实际文章，
# 国内可直连用子串匹配（access_note 可能带括号后缀）。
read -r TOTAL TYPES DIRECT <<<"$(python3 - "${YAML}" <<'PY'
import sys, yaml
rows = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))
total = len(rows)
types = len({r["type"] for r in rows})
direct = sum(1 for r in rows if "国内可直连" in (r.get("access_note") or ""))
print(total, types, direct)
PY
)"

PLUG="$(python3 -c "import sys,yaml;print(len(yaml.safe_load(open(sys.argv[1],encoding='utf-8'))))" "${DSH}" 2>/dev/null || echo 0)"
NOTES="$(find "${BLOG}" -maxdepth 1 -name '*.md' ! -name '_index.md' | wc -l | tr -d ' ')"

echo "数据：资源 ${TOTAL} / 插件 ${PLUG} / 札记 ${NOTES} / 分类 ${TYPES} / 国内可直连 ${DIRECT}"

TMP_HTML="$(mktemp -t og-template).html"
sed -e "s/{{TOTAL}}/${TOTAL}/g" \
    -e "s/{{TYPES}}/${TYPES}/g" \
    -e "s/{{DIRECT}}/${DIRECT}/g" \
    -e "s/{{PLUG}}/${PLUG}/g" \
    -e "s/{{NOTES}}/${NOTES}/g" \
    "${TPL}" > "${TMP_HTML}"

# 每次用独立 user-data-dir：复用会导致 headless 静默退出且不写文件。
PROFILE="$(mktemp -d)"
"${CHROME}" --headless=new --disable-gpu --no-sandbox --hide-scrollbars \
  --force-device-scale-factor=1 --window-size=1200,630 \
  --user-data-dir="${PROFILE}" \
  --screenshot="${OUT}" "file://${TMP_HTML}" 2>/dev/null

rm -rf "${PROFILE}" "${TMP_HTML}"

[ -f "${OUT}" ] || { echo "截图失败：${OUT} 未生成"; exit 1; }

W="$(sips -g pixelWidth "${OUT}" 2>/dev/null | awk '/pixelWidth/{print $2}')"
H="$(sips -g pixelHeight "${OUT}" 2>/dev/null | awk '/pixelHeight/{print $2}')"
if [ "${W}" != "1200" ] || [ "${H}" != "630" ]; then
  echo "尺寸异常：${W}×${H}，期望 1200×630"
  exit 1
fi

echo "✅ ${OUT}（${W}×${H}，$(du -h "${OUT}" | cut -f1)）"
