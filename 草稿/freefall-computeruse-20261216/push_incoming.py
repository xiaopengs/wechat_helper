#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把外来稿（原 HTML）内容建成草稿箱里的一条新草稿。

背景：用户 2026-12-16 21:00 指示「直接将 html 的内容贴进去到草稿」⇒
正文用外来稿原样内容（只做微信必要的标签等价转换，不改一个字）。
前一轮建的那条草稿已被删除（get_draft 回 40007，箱内 37 条无本篇），
所以这次是**新建**，不是 update_draft 覆盖。
"""

import pathlib
import re
import sys

sys.path.insert(0, "/home/ubuntu/.openclaw/workspace/wechat_helper/wechat-draft-publish")
from wechat_api import (  # noqa: E402
    get_token, load_credentials, create_draft, get_draft, list_drafts,
)

BASE = pathlib.Path(__file__).resolve().parent
TITLE = "OpenAI 刚让 AI 学会自己用电脑，隔天就有人把这事儿开源了"
DIGEST = ("OpenAI 刚把 computer use 塞进 ChatGPT 桌面 App，隔天就有人把这事儿开源了。"
          "真正有意思的不是它会点鼠标，是它开始知道什么时候该停。")
COVER_MEDIA_ID = "ZcYQQnSQkYyxy87FVQTFQvSKykJ8l0mOyayT9In35myEVT74t0zYbl1dxiKZGapY"
BODY = BASE / "incoming_body.html"


def width(s):
    return sum(1 if ord(c) > 0x2E80 else 0.5 for c in s)


def main():
    appid, secret = load_credentials()
    assert appid and secret, "凭证没取到"
    tok = get_token(appid, secret)["access_token"]
    h = BODY.read_text(encoding="utf-8")

    res = create_draft(tok, TITLE, h, COVER_MEDIA_ID, author="AI开源拆解", digest=DIGEST)
    print("create_draft success:", res.get("success"), res.get("errcode", ""), str(res.get("errmsg", ""))[:150])
    if not res.get("success"):
        print("detail:", str(res.get("detail"))[:400])
        return 1
    mid = res["media_id"]
    print("draft media_id:", mid)

    d = get_draft(tok, mid)
    art = d["news_item"][0]
    c = art["content"]
    print("\n=== 回读校验 ===")
    print("  title    :", art["title"])
    print("  author   :", art.get("author"))
    print("  digest   :", art.get("digest"))
    print("  thumb    :", art.get("thumb_media_id"))
    print("  content  :", len(c), "字符")
    print("  data-src :", len(re.findall(r'data-src="', c)), "| mmbiz:", len(re.findall(r"mmbiz\.qpic\.cn", c)))
    print("  base64 残留:", c.count("base64,"))
    print("  本地路径残留:", re.findall(r'src="[^"]*assets[^"]*"', c)[:3])
    print("  非白名单标签:", sorted({t.lower() for t in re.findall(r"<\s*([a-zA-Z0-9]+)", c)}
                                   - {"section", "span", "strong", "em", "br", "img", "a"}))
    print("  裸 <p>   :", len(re.findall(r"<p[ >]", c)))
    print("  占位符   :", c.count("{{"), "| U+FFFD:", c.count("�"))
    print("  标题重复 :", c.count("OpenAI 刚让 AI 学会自己用电脑"))
    print("  摘要宽   : %.1f (上限 120)" % width(DIGEST))
    print("\n  media_id :", mid)
    return 0


if __name__ == "__main__":
    sys.exit(main())
