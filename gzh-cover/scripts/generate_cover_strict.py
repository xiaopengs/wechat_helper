#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本地定制封面场景图生成（gzh-cover 变体）。

与 skills 版脚本的差异只有一处：NEGATIVES 增加「禁止一切会承载文字的物件」。
原因：MiniMax image-01 只要画面里出现「本该有字」的东西（显示器/窗玻璃/纸张/招牌/
书本/黑板），就会在上面长出一堆不可读伪文字。实测 7 版封面全部栽在这条上：
  v3 机器面板 →「文旦登 / 账国 低州饮业茶」
  v6 窗玻璃 + 桌上纸 → 涂鸦与手写体
  v7 显示器 → 四个巨大假汉字「执卜仮個古」
所以这里直接把这些物件从构图里删干净，而不是靠 prompt 里的 no text 去劝。

用法: python3 gen_cover_local.py --scene "..." --palette caramel-cafe --out out.png
"""

import argparse
import json
import os
import sys
import time

import requests

API_BASE = "https://api.minimaxi.com/v1"
AUTH_FILE = os.path.expanduser("~/.openclaw/provider-auth.json")
PROMPT_LIMIT = 1500

PALETTES = {
    "warm-wood": (
        "Japanese warm daylight study: slanted sunlight through venetian blinds, honey-oak desk, "
        "warm beige plaster wall, deep shadows, ink-black lettering with cobalt blue and vermilion "
        "accent ribbons"
    ),
    "cinema-navy": (
        "Deep-sea midnight navy room, warm cinema projector beam from upper right, glowing screen, "
        "amber gold ribbon accent, pure white lettering, film-grain depth"
    ),
    "retro-living": (
        "Retro warm-wood living room at night, amber floor lamp, dark wood wall paneling, old CRT "
        "television, cream-outlined title, cozy muted browns"
    ),
    "forest-holo": (
        "Deep forest ink-green wall, warm amber metal desk lamp, glowing cyan holographic light, "
        "white lettering, teal accents, nocturnal atmosphere"
    ),
    "caramel-cafe": (
        "Warm cream studio, pale plaster wall, soft daylight, honey-brown wooden floor, warm amber "
        "accent glow, muted caramel and cream tones"
    ),
    "bank-vault": (
        "Midnight obsidian bronze bank vault interior, brushed steel mechanical gears, matte amber key "
        "glow, cold steel and amber palette, restrained lighting"
    ),
    "teal-lab": (
        "Pale turquoise studio wall, light mint-grey floor, soft even daylight, cyan accent glow, "
        "cool teal and cream tones, clean minimal comic shading"
    ),
    "xuan-paper": (
        "Warm rice-paper studio with ink wash bamboo shadows, cinnabar red seal, brass magnifier, "
        "calligraphic humanistic mood, muted cream and ink"
    ),
}

# 通用禁字句（沿用 gzh-cover 原版）
NEGATIVES_BASE = (
    "absolutely no writing anywhere: no characters, no letters, no signs, no labels, no markings, "
    "every surface plain and unmarked; no speech bubbles, no watermark, no logo, "
    "no flat pale hospital-white wall, no neon nightclub glow, no rainbow capsules, "
    "no chunky cream text with black outline, no empty side bars, no border frame, no white margins"
)

# 本地追加：把「会承载文字的物件」整类删掉（模型一看到就长字）
NEGATIVES_EXTRA = (
    "; no monitor, no screen, no window, no glass pane, no blackboard, no poster, no banner, no flag, "
    "no book, no newspaper, no paper, no placard, no tag, no keyboard, no signature, no scribble, "
    "no squiggle, no tiny doodle, nothing that could carry a character"
)

BAND_RULE = (
    "The upper band of the picture is bare empty wall in soft light, completely plain and undecorated, "
    "with nothing on it. Every object and every full body sits in the lower three quarters, entirely "
    "inside the frame, with no bottom cutoff."
)

FULLBLEED_RULE = (
    "Native 21:9 full-bleed. Elements fill entire canvas edge to edge, x 3-97 percent, no side margins."
)

STYLE = (
    "Clean hand-drawn rage-comic illustration, high saturation, strong depth, two-panel contrast "
    "with a clear beam separating left and right sides."
)


def build_prompt(scene: str, palette: str, with_band: bool) -> str:
    if palette not in PALETTES:
        raise SystemExit(f"未知色板 {palette}")
    header = "A WeChat official account horizontal cover illustration, comic editorial style."
    negatives = NEGATIVES_BASE + NEGATIVES_EXTRA
    parts = [
        header,
        FULLBLEED_RULE,
        BAND_RULE if with_band else "Keep all main objects and full bodies completely inside the frame, no bottom cutoff.",
        "Scene: " + scene.strip(),
        "Lighting and palette: " + PALETTES[palette] + ".",
        STYLE,
        negatives,
    ]
    prompt = " ".join(p for p in parts if p)
    if len(prompt) <= PROMPT_LIMIT:
        return prompt

    # 超限：先砍 scene，再砍风格句；BAND/FULLBLEED/NEGATIVES 永不删
    room = PROMPT_LIMIT - len(prompt) + len(scene.strip())
    if room >= 80:
        trimmed = scene.strip()[:room].rsplit(" ", 1)[0]
        prompt = prompt.replace(scene.strip(), trimmed)
        print(f"⚠️ prompt 超长，scene 已自动截断至 {len(trimmed)} 字符（硬约束保留）")
        return prompt

    # 极限情况：砍掉风格句
    parts2 = [p for p in parts if p is not STYLE]
    prompt2 = " ".join(p for p in parts2 if p)
    room = PROMPT_LIMIT - len(prompt2) + len(scene.strip())
    if room < 60:
        raise SystemExit("硬约束已占满上限，scene 无处安放")
    trimmed = scene.strip()[:room].rsplit(" ", 1)[0]
    prompt2 = prompt2.replace(scene.strip(), trimmed)
    print(f"⚠️ 砍掉风格句后仍超长，scene 截断至 {len(trimmed)} 字符")
    return prompt2


def load_key() -> str:
    with open(AUTH_FILE, encoding="utf-8") as f:
        return json.load(f)["minimax"]["api_key"]


def generate(prompt: str, ratio: str, seed=None):
    payload = {
        "model": "image-01",
        "prompt": prompt,
        "aspect_ratio": ratio,
        "n": 1,
        "response_format": "url",
        "prompt_optimizer": False,
    }
    if seed is not None:
        payload["seed"] = seed
    resp = requests.post(
        f"{API_BASE}/image_generation",
        headers={"Authorization": f"Bearer {load_key()}", "Content-Type": "application/json"},
        json=payload,
        timeout=180,
    )
    resp.raise_for_status()
    data = resp.json()
    base = data.get("base_resp", {})
    if base.get("status_code", 0) != 0:
        raise SystemExit(f"MiniMax 报错: {base}")
    return data


def save_from(data, out):
    urls = (data.get("data") or {}).get("image_urls") or []
    if not urls:
        raise SystemExit(f"响应里没有图片 URL: {json.dumps(data, ensure_ascii=False)[:300]}")
    raw = requests.get(urls[0], timeout=120).content
    os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
    with open(out, "wb") as f:
        f.write(raw)
    return len(raw)


def main():
    ap = argparse.ArgumentParser(description="本地定制封面场景图生成")
    ap.add_argument("--scene", required=True)
    ap.add_argument("--palette", default="caramel-cafe", choices=sorted(PALETTES))
    ap.add_argument("--out", required=True)
    ap.add_argument("--ratio", default="21:9", choices=["21:9", "16:9"])
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--no-band", action="store_true")
    ap.add_argument("--retry", type=int, default=2)
    ap.add_argument("--dry-run", action="store_true", help="只打印 prompt 与长度")
    args = ap.parse_args()

    prompt = build_prompt(args.scene, args.palette, not args.no_band)
    print(f"prompt 长度 {len(prompt)}/{PROMPT_LIMIT}")
    if args.dry_run:
        print(prompt)
        return
    if len(prompt) > PROMPT_LIMIT:
        raise SystemExit("prompt 仍超长")

    last = None
    for attempt in range(args.retry + 1):
        try:
            data = generate(prompt, args.ratio, args.seed)
            size = save_from(data, args.out)
            print(f"OK: {size} bytes -> {args.out}")
            return
        except Exception as e:
            last = e
            print(f"第 {attempt + 1} 次失败: {str(e)[:180]}")
            if attempt < args.retry:
                time.sleep(4 * (attempt + 1))
    raise SystemExit(f"生成失败: {last}")


if __name__ == "__main__":
    main()
