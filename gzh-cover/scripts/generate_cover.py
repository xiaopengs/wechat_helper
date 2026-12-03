#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""满版 21:9 封面「场景图」生成（MiniMax image-01 直连，无 env 依赖）

只画画面、不画文字：中文标题由 compose_title.py 落在顶部预留带里。
理由见 SKILL.md「本机环境事实」：MiniMax 中文渲染必乱码。

用法
----
python3 generate_cover.py \
    --scene "left side: a stick figure with a shattered laptop ...; right side: ..." \
    --palette warm-wood --out cover_scene.png

    --scene      英文画面描述（剧情/人物/道具），≤ 1100 字符
    --palette    色板键：warm-wood / cinema-navy / retro-living / forest-holo /
                 caramel-cafe / bank-vault / xuan-paper（默认 warm-wood）
    --out        输出 png 路径
    --seed       随机种子（可复现）
    --ratio      默认 21:9
    --no-band    不预留顶部标题带（默认预留；仅在确需满版出血时用）
"""

import argparse
import json
import os
import sys
import time

import requests

API_BASE = "https://api.minimaxi.com/v1"
AUTH_FILE = os.path.expanduser("~/.openclaw/provider-auth.json")
PROMPT_LIMIT = 1500          # MiniMax 硬上限，超了报 2013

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
        "Deep forest ink-green wall, warm amber metal desk lamp, glowing cyan holographic screen, "
        "white lettering, teal accents, nocturnal atmosphere"
    ),
    "caramel-cafe": (
        "Warm caramel coffee bar, brown oak counter, dusk window light, warm terracotta ribbon "
        "accent, a stick figure wearing large headphones calmly working"
    ),
    "bank-vault": (
        "Midnight obsidian bronze bank vault interior, brushed steel mechanical gears, matte amber key "
        "glow, cold steel and amber palette, restrained lighting"
    ),
    "xuan-paper": (
        "Warm rice-paper studio with ink wash bamboo shadows, cinnabar red seal, brass magnifier, "
        "calligraphic humanistic mood, muted cream and ink"
    ),
}

NEGATIVES = (
    "absolutely no writing anywhere: no characters, no letters, no signs, no labels, no markings, "
    "no printed documents, no blank papers with scribbles, every surface and every sheet is plain "
    "and unmarked; no speech bubbles, no watermark, no logo, no English placeholder, "
    "no flat pale hospital-white wall, no neon nightclub glow, no rainbow capsules, "
    "no chunky cream text with black outline, no empty side bars, no border frame, no white margins"
)

BAND_RULE = (
    "The upper band of the picture is bare empty wall in soft light: completely plain, empty and "
    "undecorated, with nothing on it at all. Every object and every full body sits in the lower "
    "three quarters, entirely inside the frame, with no bottom cutoff."
)

FULLBLEED_RULE = (
    "Native 21:9 full-bleed. Elements fill entire canvas edge to edge, x 3-97 percent, no side margins."
)


def build_prompt(scene: str, palette: str, with_band: bool) -> str:
    if palette not in PALETTES:
        raise SystemExit(f"未知色板 {palette}，可选: {', '.join(PALETTES)}")
    header = "A WeChat official account horizontal cover illustration, comic editorial style."
    style = ("Clean hand-drawn rage-comic illustration with believable material shading, high saturation, "
             "strong depth, two-panel contrast with a clear beam separating left and right sides.")
    parts = [
        header,
        FULLBLEED_RULE,
        BAND_RULE if with_band else "Keep all main objects and full bodies completely inside the frame, no bottom cutoff.",
        "Scene: " + scene.strip(),
        "Lighting and palette: " + PALETTES[palette] + ".",
        style,
        NEGATIVES,
    ]
    prompt = " ".join(p for p in parts if p)
    if len(prompt) <= PROMPT_LIMIT:
        return prompt

    # 超限时的降级顺序：先砍风格句（最可省），再截 scene；硬约束（BAND/FULLBLEED/NEGATIVES）永不删
    prompt = " ".join(p for p in [header, FULLBLEED_RULE,
                                 BAND_RULE if with_band else "",
                                 "Scene: " + scene.strip(),
                                 "Lighting and palette: " + PALETTES[palette] + ".",
                                 NEGATIVES] if p)
    if len(prompt) <= PROMPT_LIMIT:
        return prompt

    room = PROMPT_LIMIT - len(prompt) + len(scene.strip())
    if room < 80:
        raise SystemExit(f"硬约束已占满 {PROMPT_LIMIT} 字符上限，scene 无处安放；请换更短色板/描述。")
    trimmed = scene.strip()[:room].rsplit(" ", 1)[0]
    prompt = prompt.replace(scene.strip(), trimmed)
    print(f"⚠️ prompt 超长，scene 已自动截断至 {len(trimmed)} 字符（硬约束保留）")
    return prompt


def load_key() -> str:
    try:
        with open(AUTH_FILE, encoding="utf-8") as f:
            return json.load(f)["minimax"]["api_key"]
    except Exception as e:
        raise SystemExit(f"读不到 MiniMax key（{AUTH_FILE}）: {e}")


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
    ap = argparse.ArgumentParser(description="满版 21:9 封面场景图生成")
    ap.add_argument("--scene", required=True, help="英文画面描述")
    ap.add_argument("--palette", default="warm-wood", choices=sorted(PALETTES))
    ap.add_argument("--out", required=True)
    ap.add_argument("--ratio", default="21:9", choices=["21:9", "16:9"])
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--no-band", action="store_true", help="不预留顶部标题带")
    ap.add_argument("--retry", type=int, default=2, help="失败重试次数")
    args = ap.parse_args()

    prompt = build_prompt(args.scene, args.palette, not args.no_band)
    n = len(prompt)
    print(f"prompt 长度 {n}/{PROMPT_LIMIT} 字符")
    if n > PROMPT_LIMIT:
        raise SystemExit(
            f"prompt 超长（{n} > {PROMPT_LIMIT}）：MiniMax 会直接报 2013。"
            "缩短 --scene 描述，不要删 BAND_RULE / NEGATIVES 这两句硬约束。"
        )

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
    raise SystemExit(f"生成失败: {last}\n兜底建议：改 --palette 或 --scene 换构图变体；"
                     "再不行回退 wechat_helper/cover-kit 旧版式。")


if __name__ == "__main__":
    main()
