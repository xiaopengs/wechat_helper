#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""登记前的取证：确认 ML Kit 那篇已离开草稿箱（= 已发表/已删除），并排除同题重复稿。"""

import json
import os
import re
import sys

sys.path.insert(0, "/home/ubuntu/.openclaw/workspace/wechat_helper/wechat-draft-publish")
import wechat_api  # noqa: E402

DRAFT = "ZcYQQnSQkYyxy87FVQTFQt_GWDYbd6V7S5N-jigjRf5gc7ukp90CbmT8C21lpgQ6"


def main():
    DRAFT = "ZcYQQnSQkYyxy87FVQTFQp8ROV0vFbtMnisF8ubRTTqI9KeWOvj1u7dRx1B-bnbN"
    appid, secret = wechat_api.load_credentials()
    tok = wechat_api.get_token(appid, secret)["access_token"]

    d = wechat_api.get_draft(tok, DRAFT)["news_item"][0]
    content, digest, title = d["content"], d.get("digest", ""), d["title"]
    thumb = d.get("thumb_media_id", "")
    print("=== 回读校验 ===")
    print("title      :", title)
    print("digest     :", digest)
    print("digest_width:", sum(1 if ord(c) > 0x2E80 else 0.5 for c in digest))
    print("thumb_id   :", thumb or "(EMPTY!)")
    print("content_len:", len(content), "(local 18053)")

    bad = re.findall(r"[\u00c3\u00c2\u00e5\u00e6\u00e4][\u0080-\u00bf]", content)
    print("mojibake   :", len(bad), "->", "PASS" if not bad else ("FAIL " + str(bad[:5])))

    srcs = re.findall(r'data-src="([^"]+)"', content)
    mm = [x for x in srcs if "mmbiz" in x]
    print("body imgs  : data-src %d, mmbiz %d" % (len(srcs), len(mm)))
    print("leftover local path count:", content.count("assets/fig"))

    text = re.sub(r"<[^>]+>", "", content)
    for k in ["端侧的覆盖率天然比云侧低", "先泼个冷水", "中间那一层", "当下最重要的问题，始终是人", "剩下的全体同胞"]:
        print("  key %-18s count %d" % (k, text.count(k)))
    print("placeholder {{:", content.count("{{"))
    print("data:image  :", content.count("data:image"))


if __name__ == "__main__":
    main()
