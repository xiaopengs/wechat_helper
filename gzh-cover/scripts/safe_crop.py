#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2.35:1 安全视窗守卫 —— 微信按 2.35:1 居中裁切封面，内容超出视窗就会被切掉。

移植自上游 lukaij/gzh-article-pipeline `scripts/upload_to_wechat.py::ensure_safe_crop_cover`
（MIT）。上游在推草稿前自动调用；本脚本把同样逻辑独立出来，可在生成后手动跑。

用法
----
python3 safe_crop.py cover_final.png
    → 若内容在安全视窗内：原样返回，提示「通过」
    → 若超出：输出 cover_final_safe_crop.jpg（内容缩放进视窗、居中、背景补齐）

注意：底图若本就是原生 21:9（2.333），裁切量可忽略，本脚本一般只报「通过」。
"""

import os
import sys

from PIL import Image

TARGET_RATIO = 2.35
DIFF_THRESHOLD = 20
MIN_TOP_MARGIN = 0.03      # 顶部安全留白（占裁切高比例）
MIN_BOTTOM_MARGIN = 0.02


def content_rows(im, bg_color, step=4):
    """返回非背景像素所在的行区间。"""
    w, h = im.size
    ys = []
    for y in range(h):
        for x in range(0, w, step):
            px = im.getpixel((x, y))
            if sum(abs(px[i] - bg_color[i]) for i in range(3)) > DIFF_THRESHOLD:
                ys.append(y)
                break
    return (min(ys), max(ys)) if ys else (None, None)


def ensure_safe_crop(cover_path):
    if not os.path.exists(cover_path):
        raise SystemExit(f"文件不存在: {cover_path}")
    if cover_path.endswith("_safe_crop.jpg"):
        print("已是 safe_crop 版本，跳过")
        return cover_path

    im = Image.open(cover_path).convert("RGB")
    w, h = im.size
    crop_h = int(w / TARGET_RATIO)
    crop_y0 = (h - crop_h) // 2
    crop_y1 = crop_y0 + crop_h
    bg_color = im.getpixel((5, 5))

    # 原生 21:9（2.333）时裁切仅丢 4px，重构反而会把画面缩小并补出左右空边
    # —— 那正是「严禁左右拼纯色边条」要避免的。故原生比例直接放行。
    ratio = w / h
    if abs(ratio - TARGET_RATIO) <= 0.05:
        print(f"✓ 原生 {ratio:.3f}:1（≈2.35），微信裁切仅丢 {h - crop_h}px，无需重构；"
              "标题请自行确认落在 8%~18% 竖直安全带内")
        return cover_path

    y_min, y_max = content_rows(im, bg_color)
    if y_min is None:
        print("画面无内容，跳过")
        return cover_path

    min_top = int(crop_h * MIN_TOP_MARGIN)
    min_bottom = int(crop_h * MIN_BOTTOM_MARGIN)
    safe_top = crop_y0 + min_top
    safe_bottom = crop_y1 - min_bottom

    if y_min >= safe_top and y_max <= safe_bottom:
        print(f"✓ 安全视窗通过：内容 y=[{y_min},{y_max}]，视窗 y=[{safe_top},{safe_bottom}]")
        return cover_path

    print(f"⚠️ 封面安全视窗预警: 内容范围 y=[{y_min}, {y_max}]，"
          f"微信 2.35:1 裁切线 y=[{crop_y0}, {crop_y1}]（安全区 {safe_top}~{safe_bottom}）")
    print("   -> 正在自动重构居中安全视窗（防切字防呆自动处理）...")

    # 内容左右范围
    xs = []
    for y in range(y_min, y_max + 1):
        for x in range(0, w, 2):
            px = im.getpixel((x, y))
            if sum(abs(px[i] - bg_color[i]) for i in range(3)) > DIFF_THRESHOLD:
                xs.append(x)
    x_min, x_max = (min(xs), max(xs)) if xs else (0, w)

    content = im.crop((x_min, y_min, x_max, y_max))
    safe_h = crop_h - min_top - min_bottom
    scale = min(safe_h / max(1, y_max - y_min), (w - 60) / max(1, x_max - x_min), 1.0)
    new_w, new_h = int((x_max - x_min) * scale), int((y_max - y_min) * scale)
    content_resized = content.resize((new_w, new_h), Image.Resampling.LANCZOS)

    new_img = Image.new("RGB", (w, h), bg_color)
    paste_x = (w - new_w) // 2
    paste_y = crop_y0 + min_top + (safe_h - new_h) // 2
    new_img.paste(content_resized, (paste_x, paste_y))

    out = os.path.splitext(cover_path)[0] + "_safe_crop.jpg"
    new_img.save(out, quality=95)
    print(f"✓ 已生成防切字安全封面: {os.path.basename(out)}")
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("用法: python3 safe_crop.py <封面路径>")
    print("→", ensure_safe_crop(sys.argv[1]))
