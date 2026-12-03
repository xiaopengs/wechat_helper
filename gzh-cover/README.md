# gzh-cover · 封面技能实现体

技能入口（agent 加载用，含 frontmatter）：
`~/.openclaw/workspace/skills/gzh-cover/SKILL.md`

本目录是**脚本与参考资料**的实现体，随 `wechat_helper` 仓库版本化。

## 结构

| 路径 | 作用 |
| --- | --- |
| `scripts/generate_cover.py` | 满版 21:9 无字场景图生成（MiniMax `image-01` 直连，key 取 `~/.openclaw/provider-auth.json`；内置 1500 字符自检与自动截断） |
| `scripts/compose_title.py` | PIL 中文标题带合成（自动判别深/亮底；PNG 超 1MB 自动降级 JPEG） |
| `scripts/check_cover.py` | 发前终检：自动 7 项 + 人眼 6 项清单（顶部带干净度用 `--scene` 量场景图） |
| `scripts/safe_crop.py` | 2.35:1 安全视窗守卫（移植上游 `ensure_safe_crop_cover`；原生 21:9 直接放行） |
| `references/visual_system.md` | 上游封面标准 + 本机适配批注（含 7 套色板、构图铁律、本号适配取舍） |
| `references/sample/` | 端到端实测产物（无字场景图 / 合成标题后成品） |
| `references/upstream/` | 上游原件存档（`lukaizj/gzh-article-pipeline`，MIT）：`visual_system.md` / `generate_image_unified.py` / `gemini_web_bridge.py` / LICENSE |

## 上游来源

`https://github.com/lukaizj/gzh-article-pipeline`（MIT，2026-12-01 最后推送，31★ / 5 fork）。
上游整条流水线含选题 / 写作 / 排版 / 推送全部环节；本目录**只取其封面策略**并按本机能力适配
（详见 `references/visual_system.md` 第一节：本机无 Gemini key、无 macOS Chrome 桥接、MiniMax 中文必乱码）。

## 与旧版式的关系

`wechat_helper/cover-kit/`（左文右图 · 火柴人讽刺画）是上一代版式，保留供历史稿复现，新稿不再使用。
