#!/usr/bin/env bash
# 生成 static/og-cover.png（1200×630 社交分享图）。
#
# 为什么是脚本：图上的数字（插件数 / 分类数 / 同名组 / 易错包名）必须与
# data/derived.json 一致。2026-11-30 之前是手写图，插件数停在 133、
# 视觉还是旧的 Almanac 档案风（浅灰底 + 方角 + 深色横线）；改成脚本后
# 数字实时读，站名/风格改版时也只改 og-template.html 一处。
#
# 运行环境：**仅 macOS 本机手工跑**（依赖 /Applications/Google Chrome.app）。
# 生成物 static/og-cover.png 提交进仓库，CI / build.sh 不执行本脚本。
#
# 用法：bash scripts/gen_og_image.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DATA="${ROOT}/data/derived.json"
TPL="${ROOT}/scripts/og-template.html"
OUT="${ROOT}/static/og-cover.png"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

[ -f "${DATA}" ] || { echo "找不到 ${DATA}"; exit 1; }
[ -f "${TPL}" ]  || { echo "找不到 ${TPL}"; exit 1; }
[ -x "${CHROME}" ] || { echo "找不到 Chrome：${CHROME}"; exit 1; }

read -r PLUGINS CATEGORIES SAME_NAME PACKAGE_NAME <<<"$(python3 - "${DATA}" <<'PY'
import sys, json
s = json.load(open(sys.argv[1], encoding="utf-8"))["stats"]
c = s.get("confusions") or {}
print(s["plugins"], s["categories"], c.get("same_name", 0), c.get("package_name", 0))
PY
)"

echo "数据：插件 ${PLUGINS} / 分类 ${CATEGORIES} / 同名 ${SAME_NAME} / 易错包名 ${PACKAGE_NAME}"

TMP_HTML="$(mktemp -t dsh-og).html"
sed -e "s/{{PLUGINS}}/${PLUGINS}/g" \
    -e "s/{{CATEGORIES}}/${CATEGORIES}/g" \
    -e "s/{{SAME_NAME}}/${SAME_NAME}/g" \
    -e "s/{{PACKAGE_NAME}}/${PACKAGE_NAME}/g" \
    "${TPL}" > "${TMP_HTML}"

# 每次用独立 user-data-dir：复用会导致 headless 静默退出且不写文件（本机踩过）。
PROFILE="$(mktemp -d)"
"${CHROME}" --headless=new --disable-gpu --no-sandbox --hide-scrollbars \
  --no-proxy-server --proxy-bypass-list='*' \
  --force-device-scale-factor=1 --window-size=1200,630 \
  --user-data-dir="${PROFILE}" \
  --screenshot="${OUT}" "file://${TMP_HTML}" 2>/dev/null

rm -rf "${PROFILE}" "${TMP_HTML}"

[ -f "${OUT}" ] || { echo "截图失败：${OUT} 未生成"; exit 1; }

W="$(sips -g pixelWidth "${OUT}" 2>/dev/null | awk '/pixelWidth/{print $2}')"
H="$(sips -g pixelHeight "${OUT}" 2>/dev/null | awk '/pixelHeight/{print $2}')"
if [ "${W}" != "1200" ] || [ "${H}" != "630" ]; then
  echo "尺寸异常：${W}×${H}，期望 1200×630"; exit 1
fi

echo "✅ ${OUT}（${W}×${H}，$(du -h "${OUT}" | cut -f1)）"
