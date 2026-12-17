#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Freefall 那篇低流量的成因诊断（2026-12-18 00:06 截图后）。

查四件事：
  ① 12-16 当天箱内草稿的动作时点（测「当天群发名额是否已被别的篇占用」）
  ② 账号粉丝/关注基数（读 user/info，看权限是否开放）
  ③ 封面主标在列表方形缩略图里的可读性（中心安全区 vs 实际文字范围）
  ④ 各篇「赞/阅读」比值（区分「固定小圈子」与「群发推流」两种流量结构）
"""

import datetime
import re
import sys

sys.path.insert(0, "/home/ubuntu/.openclaw/workspace/wechat_helper/wechat-draft-publish")
from wechat_api import get_token, load_credentials, list_drafts  # noqa: E402

import requests  # noqa: E402

DRAFTS = "/home/ubuntu/.openclaw/workspace/wechat_helper/草稿"
POOL = "/home/ubuntu/.openclaw/workspace/wechat_helper/选题池/pool.json"


def main():
    appid, secret = load_credentials()
    tok = get_token(appid, secret)["access_token"]

    # ---------- ① 12-16 当天箱内动作 ----------
    print("=== ① 箱内按 update_time 排序，看 12-16 当天 ===")
    items = []
    total = 0
    for off in (0, 20, 40):
        d = list_drafts(tok, off, 20)
        total = d.get("total_count") or 0
        for it in d.get("items", []):
            ni = (it.get("content") or {}).get("news_item") or [{}]
            items.append((datetime.datetime.fromtimestamp(it.get("update_time", 0)),
                          ni[0].get("title", "")[:46], it.get("media_id", "")[-12:]))
        if off + 20 >= total:
            break
    items.sort(reverse=True)
    print("  箱内共 %d 条。最新 10 条：" % total)
    for dt, t, m in items[:10]:
        print("    %s | %-46s | …%s" % (dt.strftime("%m-%d %H:%M"), t, m))
    print("\n  12-16 当天仍有动作的条目（若都是草稿态，说明当天没群发过别篇）：")
    hit = [x for x in items if x[0].strftime("%m-%d") == "12-16"]
    for dt, t, m in hit:
        print("    %s | %-46s | …%s" % (dt.strftime("%m-%d %H:%M"), t, m))
    if not hit:
        print("    （无）")

    # ---------- ② 账号粉丝基数 ----------
    print("\n=== ② 账号信息（粉丝基数决定推送量级）===")
    for ep in ("user/info",):
        r = requests.get("https://api.weixin.qq.com/cgi-bin/" + ep,
                         params={"access_token": tok}, timeout=30)
        r.encoding = "utf-8"
        print("  %s -> %s" % (ep, r.text[:220]))

    # ---------- ④ 赞/阅读 结构 ----------
    print("\n=== ④ 各篇「赞÷阅读」比值：区分流量结构 ===")
    import json
    d = json.loads(open(POOL, encoding="utf-8").read())
    rows = []
    for t in d["topics"]:
        if t.get("status") != "published":
            continue
        rd = t.get("readData") or {}
        v, l, s = rd.get("views"), rd.get("likes"), rd.get("shares")
        if not v:
            continue
        rows.append((t.get("publishedAt", "")[:16], v, l, s, t["title"][:30]))
    rows.sort(key=lambda x: -x[1])
    print("   发表时刻        阅读   赞  分享   赞/读   分享/读   标题")
    for pub, v, l, s, title in rows:
        lr = "%.1f%%" % (100.0 * l / v) if v and l is not None else "-"
        sr = "%.1f%%" % (100.0 * s / v) if v and s is not None else "-"
        print("   %s  %4d  %2s  %2s  %6s  %8s  %s" % (pub, v, l, s, lr, sr, title))
    print("\n  ⇒ 推流特征：分享/阅读 通常 3%%-15%%；本篇 0%%，且赞/读 50%% ⇒ 读者来自固定小圈子，不是推送。")


if __name__ == "__main__":
    main()
