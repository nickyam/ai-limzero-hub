#!/usr/bin/env python3
"""重画 og-image.png（主站）与 og-cover.png（DSH 板块）的社交分享图。

改动口径（2026-12-03）：
  1. 站名从旧的「拾零集 / LIMZERO FREE HUB」统一为「凌零集 / LIMZERO AI HUB」；
  2. 按用户要求，图上不再出现任何数据（删除 161/9/60、150/13/8/10 等数字卡片，
     副标题里的「150 个插件」也去掉，只留描述性文字）。
  3. logo 方块里的旧「拾」改为「凌」，与页头 / favicon 一致。
字体：标题 Hiragino Sans GB W6（index 2），正文 W3（index 0），方块字同用 W6。
产物直接覆盖 static/ 下同名文件，构建与部署无需额外步骤。
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
HIRA = "/System/Library/Fonts/Hiragino Sans GB.ttc"
W6, W3 = 2, 0  # Hiragino Sans GB 字重 index

# 颜色（与 main.css 变量对齐）
INK = (20, 22, 26)      # --fg #14161a
MUTED = (102, 110, 125) # --muted #666e7d
SOFT = (154, 163, 176)  # 浅灰小字
ACCENT = (60, 93, 255)  # --accent #3c5dff
MARK = (31, 35, 40)    # 深色 logo 方块
DOSH = (47, 84, 224)   # DSH 蓝方块

def font(sz, w=W6):
    return ImageFont.truetype(HIRA, sz, index=w)

def lerp(c1, c2, t):
    return tuple(int(round(c1[i] + (c2[i] - c1[i]) * t)) for i in range(3))

def diag_bg(top, bot):
    """对角线性渐变（左上 top → 右下 bot），纯 PIL 实现。"""
    base = Image.new("RGB", (W, H))
    px = base.load()
    for y in range(H):
        for x in range(W):
            t = (x / (W - 1) + y / (H - 1)) / 2.0
            px[x, y] = lerp(top, bot, t)
    return base

def color_band(img, stops):
    """图底部一条横向多段渐变彩带，高 16px。"""
    n = img.width
    band_h = 16
    px = img.load()
    # 预计算每列颜色：在 stops 之间线性插值
    seg = [s for s in range(len(stops) - 1)]
    def col_at(x):
        t = x / (n - 1) * (len(stops) - 1)
        i = min(int(t), len(stops) - 2)
        return lerp(stops[i], stops[i + 1], t - i)
    for xx in range(n):
        c = col_at(xx)
        for yy in range(H - band_h, H):
            px[xx, yy] = c

def tracked(d, x, y, text, f, fill, sp):
    """逐字符画、字距 sp（用于英文小标签）。"""
    cx = x
    for ch in text:
        d.text((cx, y), ch, font=f, fill=fill)
        cx += d.textlength(ch, font=f) + sp
    return cx

def seg_title(d, x, y, segs, f):
    """按颜色段拼接画一行大标题。segs=[(text,color),...]。"""
    cx = x
    for txt, col in segs:
        d.text((cx, y), txt, font=f, fill=col)
        cx += d.textlength(txt, font=f)

def mark(d, box, radius, color, glyph, gsize):
    d.rounded_rectangle(box, radius=radius, fill=color)
    cx0, cy0, cx1, cy1 = box
    g = font(gsize)
    w_ = d.textlength(glyph, font=g)
    bh = g.getbbox(glyph)[3] - g.getbbox(glyph)[1]
    gx = cx0 + (cx1 - cx0 - w_) / 2
    gy = cy0 + (cy1 - cy0 - bh) / 2 - g.getbbox(glyph)[1]
    d.text((gx, gy), glyph, font=g, fill=(255, 255, 255))

# =========================================================
# 1) og-image.png —— 主站（/free/ 板块）
# =========================================================
img = diag_bg((233, 236, 242), (244, 245, 248))
d = ImageDraw.Draw(img)

# 底部彩带（紫→蓝→青→橙）
color_band(img, [(124, 58, 237), (60, 93, 255), (18, 182, 200), (245, 158, 11)])

# logo + 站名（上下堆叠，与页头同一套识别）
mark(d, (90, 70, 160, 140), 18, MARK, "凌", 42)
d.text((182, 84), "凌零集", font=font(42), fill=INK)
tracked(d, 184, 134, "LIMZERO AI HUB", font(18), SOFT, 4)

# 大标题（两行，"免费"蓝色强调）
seg_title(d, 90, 214, [("官方", INK), ("免费", ACCENT), ("的 AI 开发资源", INK)], font(86))
seg_title(d, 90, 318, [("逐条核过，标注门槛", INK)], font(86))

# 副标题（无数字）
d.text((90, 436), "免费大模型 API · Token 额度 · 云服务器 · 静态托管 · 向量数据库", font=font(30, W3), fill=MUTED)

# 页脚 URL
d.text((90, 556), "ai.limzero.com/free", font=font(22, W3), fill=SOFT)

img.save("static/og-image.png")

# =========================================================
# 2) og-cover.png —— DSH 板块（插件图谱）
# =========================================================
img2 = diag_bg((233, 236, 242), (244, 245, 248))
d2 = ImageDraw.Draw(img2)

# logo（蓝色方块 DSH）+ 站名
mark(d2, (90, 68, 160, 138), 18, DOSH, "DSH", 24)
d2.text((182, 80), "插件图谱", font=font(40), fill=INK)
tracked(d2, 184, 130, "非官方中文资料库", font(17, W3), SOFT, 1)

# 右上角板块 URL
url = "ai.limzero.com/dsh"
uf = font(22, W3)
uw = d2.textlength(url, font=uf)
d2.text((1110 - uw, 80), url, font=uf, fill=ACCENT)

# 大标题（两行，"哪一个"蓝色强调）
seg_title(d2, 90, 214, [("同名插件满天飞，", INK)], font(86))
seg_title(d2, 90, 318, [("先确认你要装的是", INK), ("哪一个", ACCENT)], font(86))

# 副标题（去掉「150 个插件」这个数字）
d2.text((90, 436), "逐个回到官方 GitHub 仓库读 README，整理成简介、安装命令与功能亮点。", font=font(30, W3), fill=MUTED)

# 页脚（无数字）
d2.text((90, 556), "只收需要额外安装、且能核实到官方仓库的插件 · 未做安装实测", font=font(19, W3), fill=SOFT)

img2.save("static/og-cover.png")
print("og-image.png / og-cover.png 重画完成（去数据、站名统一为凌零集）")
