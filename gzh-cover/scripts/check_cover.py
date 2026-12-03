#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""封面发前终检 —— 上游 7 维视觉卡扣的可自动化部分 + 人眼核对清单

用法
----
python3 check_cover.py cover_final.png [--label "A2UI 拆解"]

自动项（本脚本判定）：比例 / 体积 / 顶部标题带干净度 / 文字对比度 / 底边截断迹象 / 灰底空洞
人眼项（脚本只打印清单）：错字 / 人物写实化 / 撞脸撞色 / 上下完整 / 风格一致 / 点击诱因
"""

import argparse
import os
import sys

import numpy as np
from PIL import Image

TARGET_RATIO = 2.35
MAX_BYTES = 1024 * 1024


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--scene", default="",
                    help="合成前的无字场景图。顶部标题带干净度必须量这张（合成后标题本就占据该带）")
    ap.add_argument("--label", default="")
    args = ap.parse_args()

    path = args.image
    if not os.path.exists(path):
        raise SystemExit(f"文件不存在: {path}")

    size_bytes = os.path.getsize(path)
    im = Image.open(path).convert("RGB")
    w, h = im.size
    ratio = w / h
    a = np.asarray(im.convert("L"))

    results = []

    def check(name, ok, detail):
        results.append((name, ok, detail))

    # 1 比例
    check("尺寸比例 ≈2.35:1", abs(ratio - TARGET_RATIO) <= 0.05,
          f"{w}×{h} = {ratio:.3f}（差 {abs(ratio-TARGET_RATIO):.3f}）")

    # 2 体积
    check("单图 < 1MB", size_bytes < MAX_BYTES,
          f"{size_bytes/1024:.0f}KB / 上限 1024KB")

    # 3 顶部标题带干净度 —— 必须量「合成前」的场景图；合成后标题本就占据该带，量成品必误报
    if args.scene:
        sa = np.asarray(Image.open(args.scene).convert("L"))
        sh = sa.shape[0]
        sband = sa[int(sh * 0.06):int(sh * 0.20)]
        sbg = float(np.median(sband))
        sink = float((np.abs(sband.astype(int) - sbg) > 28).mean())
        check("顶部标题带干净（场景图 ink <12%）", sink < 0.12,
              f"场景图 ink 占比 {sink*100:.1f}%  带宽中位亮度 {sbg:.0f}")
    else:
        results.append(("顶部标题带干净（场景图 ink <12%）", True,
                        "SKIP：未传 --scene，无法判定（该指标是场景图属性，量成品必然误报）"))

    # 4 文字对比度：标题带内最亮/最暗像素差（合成后应显著）
    band2 = a[int(h * 0.06):int(h * 0.22)]
    if band2.size:
        contrast = float(np.percentile(band2, 99) - np.percentile(band2, 1))
    else:
        contrast = 0.0
    check("标题与背景对比度 ≥ 60", contrast >= 60, f"对比度 {contrast:.0f}")

    # 5 底边截断迹象：最底 1.5% 行暗像素骤增且与上一行差异大 = 物体被切断
    strip = a[int(h * 0.985):, :]
    prev = a[int(h * 0.985) - 4:int(h * 0.985), :]
    if strip.size and prev.size:
        edge_jump = float(np.abs(strip.mean() - prev.mean()))
        dense = float((strip < 128).mean())
    else:
        edge_jump, dense = 0.0, 0.0
    check("底边无明显截断", edge_jump < 26 or dense < 0.25,
          f"底行亮度跳变 {edge_jump:.0f}  底行暗像素占比 {dense*100:.0f}%")

    # 6 灰底空洞：整体暗像素占比过低 = 画面太空
    ink_all = float((a < 200).mean())
    check("画面不空洞（暗像素 3%~85%）", 0.03 <= ink_all <= 0.85,
          f"暗像素占比 {ink_all*100:.0f}%")

    # 7 中间灰平涂检测（医院冷白墙）：饱和度极低 + 亮度高 + 占比大
    hsv = np.asarray(im.convert("HSV"))
    sat = hsv[:, :, 1].astype(int)
    bright = hsv[:, :, 2].astype(int)
    flat = ((sat < 18) & (bright > 190)).mean()
    check("无大面积冷白平涂（<18%）", flat < 0.18, f"冷白平涂占比 {flat*100:.1f}%")

    print(f"=== 封面终检 · {os.path.basename(path)}" + (f" · {args.label}" if args.label else "") + " ===")
    fails = 0
    for name, ok, detail in results:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name:32s} {detail}")
        fails += (not ok)
    print("\n--- 以下需人眼核对（脚本无法判定）---")
    for i, item in enumerate([
        "文字零错字、无生造字、无英文占位符、无冷门黑话",
        "白圆头火柴人没被画成写实人类（无真人头发/耳朵/鼻梁）",
        "与上一篇不撞色、不撞构图、不撞光源",
        "顶部主标距上边缘 8%~10%，底部人物/桌椅完整未截断",
        "除主标 + 1 条副丝带外，没有第三块长句气泡",
        "一眼看出「省了什么 / 解除了什么 / 省了什么苦力」",
    ], 1):
        print(f"  [{i}] {item}")

    if fails:
        print(f"\n⚠️ 自动项有 {fails} 条不通过，先修再推草稿箱。")
    else:
        print("\n✓ 自动项全通过；人眼项核对完再推。")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
