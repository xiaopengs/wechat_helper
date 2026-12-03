#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把中文标题合成到封面顶部预留带（满版 21:9 场景图 + PIL 文字）

为什么不让 AI 画中文：MiniMax image-01 实测中文必乱码（见 SKILL.md 环境事实）。
所以路线是「AI 画无字场景图 → PIL 合成中文标题」。

用法
----
python3 compose_title.py --bg cover_scene.png \
    --title "Agent 游戏开发套装到了地板" --sub "opengame 拆解" --out cover_final.png

    --bg      无字场景图（21:9）
    --title   主标题，'|' 分行（最多 2 行）
    --sub     副标题/角标（可选）
    --out     输出
    --top     主标题顶部距上边缘比例（默认 0.085，上游要求 8%~10%）
    --label   右下角小角标文字（可选）
"""

import argparse
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FR = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

INK = (34, 38, 43)          # #22262B
WHITE = (255, 255, 255)
ORANGE = (255, 107, 53)     # #ff6b35
MAX_W_RATIO = 0.88          # 文字最宽占画布比例
MIN_SIZE, MAX_SIZE = 26, 92
MAX_BYTES = 1024 * 1024        # 微信 uploadimg 单图上限


def band_luma(im: Image.Image, top_ratio: float) -> float:
    """顶部标题带的平均亮度（0~255）。场景图该带应为空，故取中位数更稳。"""
    w, h = im.size
    band = im.crop((0, 0, w, int(h * top_ratio * 1.9))).convert("L")
    a = np.asarray(band)
    return float(np.median(a))


def fit_font(text: str, max_w: int, size: int, font_path: str) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(font_path, size)
    while size > MIN_SIZE and f.getbbox(text)[2] > max_w:
        size -= 2
        f = ImageFont.truetype(font_path, size)
    return f


def main():
    ap = argparse.ArgumentParser(description="中文标题带合成")
    ap.add_argument("--bg", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", required=True, help="'|' 分行")
    ap.add_argument("--sub", default="")
    ap.add_argument("--label", default="")
    ap.add_argument("--top", type=float, default=0.085)
    ap.add_argument("--font", default=FB)
    ap.add_argument("--font-regular", default=FR)
    args = ap.parse_args()

    if not os.path.exists(args.bg):
        raise SystemExit(f"底图不存在: {args.bg}")
    base = Image.open(args.bg).convert("RGB")
    w, h = base.size
    ratio = w / h
    if abs(ratio - 2.35) > 0.06:
        print(f"⚠️ 底图比例 {ratio:.3f}，微信按 2.35:1 居中裁切会切掉 {abs(ratio-2.35)/ratio*100:.1f}% 宽度；"
              "先跑 safe_crop.py")

    luma = band_luma(base, args.top)
    dark_bg = luma < 128
    print(f"标题带亮度 {luma:.0f} → {'深底：纯白字 + 深色描边' if dark_bg else '亮底：墨黑字 + 白色描边'}")

    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    lines = [t for t in args.title.split("|") if t.strip()]
    if not lines:
        raise SystemExit("--title 为空")
    if len(lines) > 2:
        raise SystemExit("主标题最多 2 行（上游铁律：只放 1 句主标）")

    max_w = int(w * MAX_W_RATIO)
    size = MAX_SIZE
    for ln in lines:
        size = min(size, fit_font(ln, max_w, size, args.font).size)
    fonts = [fit_font(ln, max_w, size, args.font) for ln in lines]

    y = int(h * args.top)
    fill = WHITE if dark_bg else INK
    stroke = (10, 12, 16) if dark_bg else WHITE
    sw = 3 if dark_bg else 3

    for ln, f in zip(lines, fonts):
        bbox = f.getbbox(ln)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        d.text((int(w * 0.06) - bbox[0], y - bbox[1]), ln, font=f, fill=fill,
               stroke_width=sw, stroke_fill=stroke)
        y += th + int(h * 0.018)

    if args.sub:
        fs = max(20, int(size * 0.44))
        f = fit_font(args.sub, max_w, fs, args.font_regular)
        bbox = f.getbbox(args.sub)
        th = bbox[3] - bbox[1]
        y += int(h * 0.012)
        d.text((int(w * 0.06) - bbox[0], y - bbox[1]), args.sub, font=f,
               fill=(255, 255, 255) if dark_bg else INK,
               stroke_width=2, stroke_fill=(10, 12, 16) if dark_bg else WHITE)

    if args.label:
        fs = max(18, int(size * 0.38))
        f = ImageFont.truetype(args.font, fs)
        bbox = f.getbbox(args.label)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        pad = int(h * 0.016)
        lx, ly = w - tw - pad * 3, h - th - pad * 2
        d.rounded_rectangle([lx - pad, ly - pad // 2, lx + tw + pad, ly + th + pad // 2],
                            radius=pad, fill=ORANGE)
        d.text((lx - bbox[0], ly - bbox[1]), args.label, font=f, fill=WHITE)

    out = base.convert("RGBA")
    out.alpha_composite(layer)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)) or ".", exist_ok=True)
    rgb = out.convert("RGB")

    # 微信 uploadimg 单图上限 ~1MB（上游铁律）：PNG 超限时自动降级为 JPEG q=90
    rgb.save(args.out)
    size = os.path.getsize(args.out)
    if size > MAX_BYTES:
        alt = os.path.splitext(args.out)[0] + ".jpg"
        rgb.save(alt, quality=90, optimize=True, progressive=True)
        jsize = os.path.getsize(alt)
        if jsize < size:
            os.remove(args.out)
            args.out, size = alt, jsize
        else:
            os.remove(alt)
    print(f"OK → {args.out}  尺寸 {out.size} 比例 {out.size[0]/out.size[1]:.3f}  "
          f"{size/1024:.0f}KB  主标顶部 {args.top*100:.1f}%  "
          f"文字右缘 {(int(w*0.06)+fonts[0].getbbox(lines[0])[2])/w*100:.1f}%")
    if size > MAX_BYTES:
        print(f"⚠️ 仍超 {MAX_BYTES/1024:.0f}KB，微信 uploadimg 可能失败；"
              "改用 JPEG 或压缩底图后重试")


if __name__ == "__main__":
    main()
