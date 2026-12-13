#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本稿封面用图（本地变体：cinema-navy 去掉 "glowing screen"）。

为什么要本地改色板：原色板描述里含 "glowing screen"，模型一看到屏幕就会在上面长出
不可读汉字（ML Kit 那篇实测第 7 版，显示器上直接长出「执卜仮個古」四个大字）。
negatives 里写 no screen 挡不住——得把物件从色板描述里删干净。

用法: python3 gen_cover_local.py --scene "..." --out assets/cover_scene.png
"""

import argparse
import importlib.util
import os
import sys

STRICT = "/home/ubuntu/.openclaw/workspace/wechat_helper/gzh-cover/scripts/generate_cover_strict.py"

spec = importlib.util.spec_from_file_location("strict", STRICT)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# 本稿专用色板：去屏幕、去纸张类物件
LOCAL_PALETTES = dict(m.PALETTES)
# 原 xuan-paper 色板含 "cinnabar red seal" —— 印章是典型的「会写字的物件」，
# 模型必然在印面长出假汉字，本地删掉该物件。
LOCAL_PALETTES["xuan-paper"] = (
    "Warm cream studio, pale plaster wall with soft ink wash bamboo shadows low on the wall, "
    "honey-brown wooden floor, muted cream and ink palette, soft even daylight"
)


def build_prompt(scene: str, palette: str, with_band: bool) -> str:
    hdr = "A WeChat official account horizontal cover illustration, comic editorial style."
    style = ("Clean hand-drawn rage-comic illustration, high saturation, strong depth, "
             "two-panel contrast with a clear beam separating left and right sides.")
    negatives = m.NEGATIVES_BASE + m.NEGATIVES_EXTRA
    parts = [
        hdr,
        m.FULLBLEED_RULE,
        m.BAND_RULE if with_band else
        "Keep all main objects and full bodies completely inside the frame, no bottom cutoff.",
        "Scene: " + scene.strip(),
        "Lighting and palette: " + LOCAL_PALETTES[palette] + ".",
        style,
        negatives,
    ]
    prompt = " ".join(p for p in parts if p)
    if len(prompt) <= m.PROMPT_LIMIT:
        return prompt
    room = m.PROMPT_LIMIT - len(prompt) + len(scene.strip())
    if room >= 80:
        trimmed = scene.strip()[:room].rsplit(" ", 1)[0]
        print("⚠️ scene 自动截断至 %d 字符" % len(trimmed))
        return prompt.replace(scene.strip(), trimmed)
    raise SystemExit("硬约束已占满上限，scene 无处安放")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scene", required=True)
    ap.add_argument("--palette", default="cinema-navy", choices=sorted(LOCAL_PALETTES))
    ap.add_argument("--out", required=True)
    ap.add_argument("--ratio", default="21:9", choices=["21:9", "16:9"])
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    prompt = build_prompt(args.scene, args.palette, True)
    print("prompt 长度 %d/%d" % (len(prompt), m.PROMPT_LIMIT))
    if args.dry_run:
        print(prompt)
        return
    if len(prompt) > m.PROMPT_LIMIT:
        raise SystemExit("prompt 仍超长")
    data = m.generate(prompt, args.ratio, None)
    size = m.save_from(data, args.out)
    print("OK: %d bytes -> %s" % (size, args.out))


if __name__ == "__main__":
    main()
