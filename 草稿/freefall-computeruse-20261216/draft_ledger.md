# draft ledger · freefall-computeruse-20261216

| 项 | 值 |
| --- | --- |
| 标题 | OpenAI 刚让 AI 学会自己用电脑，隔天就有人把这事儿开源了 |
| 摘要 | OpenAI 刚把 computer use 塞进 ChatGPT 桌面 App，隔天就有人把这事儿开源了。真正有意思的不是它会点鼠标，是它开始知道什么时候该停。 |
| 作者 | AI开源拆解 |
| 正文 | **外来稿原样内容**，微信回读 20560 字符 |
| 正文图 | 2 张（外来稿自带：仓库主页实拍 + 外来稿那张架构图），base64 已上传换链 |
| 封面 | assets/cover_final.png（满版 21:9 场景图 + PIL 中文标题带，teal-lab 色板，seed 7，标题带按原标题重合成） |
| 草稿 media_id | `ZcYQQnSQkYyxy87FVQTFQsp1Ny7w7JdVIelf7cL90bunQE_yhcbKtScuFOct0SSz` |
| 封面 media_id | `ZcYQQnSQkYyxy87FVQTFQvSKykJ8l0mOyayT9In35myEVT74t0zYbl1dxiKZGapY` |
| 状态 | **已发表**（2026-12-16 21:42，用户后台「已发表内容」列表截图确认） |
| 读数 | 👁 2 / 💬 0 / 👍 1 / ↗ 0 / ♡ 0（2026-12-18 00:06 截图时点，发表后约 46 小时） |
| 池登记 | `topic-20261216-001`（status=published，publishedAtSource=backend-screenshot） |

## 〇、第二轮：用户 21:00 指示「直接将 html 的内容贴进去到草稿」

**用户要的是外来稿原样内容，不是我重写的那版。** 上一轮推的草稿（`…kJNDQBW4lZEbhjd…`）
已被用户删除（`get_draft` 回 40007 invalid media_id，箱内 37 条无本篇）⇒ 本轮是**新建**，
不是 `update_draft` 覆盖。

正文处理：**只做微信必要的标签等价转换，不改一个字**。

| 原标签 | 转成 | 为什么 |
| --- | --- | --- |
| `header` / `figure` / `figcaption` / `div` | `section` | 微信剥这些标签，转换后 inline style 原样保留，视觉不变 |
| `h1` | 摘掉（那行文字另作草稿标题字段） | 草稿标题字段已承载它，正文再留一份会重复 |
| `p` | `section` | 与本号版式一致（正文段是 section，不是裸 `<p>`） |
| `code` | `span` | 微信剥 `<code>`，inline 样式保留 |

两张 base64 内嵌图上传后换成 mmbiz 链（`sz_mmbiz_png` / `mmbiz_png`），正文零 base64 残留。
回读全绿：非白名单标签 0、裸 `<p>` 0、占位符 0、U+FFFD 0、本地路径残留 0、标题重复 0、摘要宽 64。

**同时清了一处痕迹**：被删草稿上传的封面永久素材（`…QW1tpZQGTkIqbooznr6ZL3ss`）
不会随草稿删除自动回收 ⇒ `material/del_material` 手动删掉（errcode 0）。
新封面在用，保留。

**保留意见（用户已知情并选择原文）**：正文与那张外来稿架构图仍含 `ChangeGate` / `VAD` /
`confirmed_to_agent` 三个源码里不存在的名字，以及 `2,081 个 pytest`、96×60 缩略图、
1.5 差异阈值、2 秒心跳、0.7 阈值这些查不到出处的数字。

## 一、来路：外来稿，不是本号 build

用户丢来一份成品 HTML（带「一键复制到公众号」工具条 + 两张 base64 内嵌图）。
按 `ai-topic-scouting` 的规矩，这份稿子要当**外来稿**处理：
① 事实全部回一手源核过 ② 主角换成背后的范式 ③ 版式按本号 jerry 规格重建
④ 架构图重画（外来稿那张用了源码里不存在的名字）。

外来稿原版的问题（已全部修掉，见下）：

- **版式不是本号的**：带 `<h1>` 大标题、署名行、md 卡片风格，配色（#1f5ce0/#2a3040）与本号不同
- **主角是「我翻完源码」的叙事**（个人叙事型 ⇒ 主体错位）
- **架构图用了源码里不存在的名字**：`ChangeGate`、`VAD`、`confirmed_to_agent`
- **四个数字查不到出处**：96×60 灰度缩略图、差异 <1.5、最长 2 秒心跳、0.7 概率阈值
- **`2,081 个 pytest`** 查不到出处（仓库是 tests/ 下 161 个 .py、155 个 test_*.py）
- **外部数据三处硬伤**（见下）

## 二、核账：外部 13 条 + 仓库源码逐处

外部数据交给子代理核（`verify-industry-stats`），13 条全部回一手源。三处硬伤：

| # | 外来稿说法 | 实际（一手源） |
| --- | --- | --- |
| 1 | 「73% 的人每天用 coding assistant 或 agent」 | 73% 的分母是**用 AI 编码助手/agent 的开发者**，不是全体受访者；agent/自动化工作流单独看是 63.1% |
| 2 | 「新架构比旧 computer use 快 17 到 26 倍」 | 这是**动作响应速度**（Default 17×、Fastest 26×），不是端到端任务提速；任务级在 OSWorld 2.1 上是 2 分钟 vs 11 分钟（>5 倍），官方首屏写的是「超过 10 倍」 |
| 3 | 「每周默认时长约 5/10/25 小时」 | 是「把共享额度全部用于 Skydive」折算的**上限**，不是硬性周限额；2.7 小时仅限 Pro 500 的 Fastest 模式 |

另两处口径修正：DORA 2025 官方博文原话是「AI 采纳已与更高交付吞吐量**正相关**」（「交付不稳定性仍上升」是报告正文口径，不能写成博文原话）；Anthropic 那份研究是 **Claude Code 专项**（不是泛指 Anthropic 使用研究）。

仓库内部逐处核对（`src/freefall/brain/loop.py`、`brain/prompt.py`、`safety/gate.py`、
`decide/local.py`、`clients/brain/gate/src/rules.rs`、`protocol/freefall-protocol.v1.json`，
树 711 条目 / 630 文件）：

- ✅ 在源码里搜得到：`SafetyGate`（四道闸，逐条对应 gate.py 顶部注释）、`KillSwitch`、
  `Executor`、`LineParser`、`asyncio.Queue`、dispatcher、`ScreenCaptureKit`、
  `confirmations=False`、Esc 两次停机
- ✅ Planner 提示词原文逐字取自 `brain/prompt.py`：
  「Reply with command lines ONLY: one command per line, no prose, no numbering, no markdown, no code fences.」
- ✅ Decider 两个判定项真名：`addressed_to_agent` / `needs_replan`（`decide/local.py`）
- ✅ README 官方 mermaid 图确认：屏幕流是 **change-gated**（不是 ChangeGate）、语音是
  **partial transcripts**（不是 VAD）
- ✅ `fake:demo`、`--decider` 全部选项（Decisions API / structured / Jev / nemotron / local）、
  provider 全表（openai / anthropic / gemini / openrouter / deepseek / ollama / lmstudio / vllm …）
- ✅ 未签名未公证、Windows/Linux/Live 预览、内置更新检查默认关闭（release notes v0.2.0）
- ❌ **查不到出处的四个数字全部不进正文**：96×60 缩略图、差异阈值 1.5、最长 2 秒心跳、0.7 概率阈值
- ❌ **`2,081 个 pytest` 不进正文**（仓库是 155 个 test_*.py）
- ❌ **`ChangeGate` / `VAD` / `confirmed_to_agent` 三个名字不进正文与图**（源码里不存在）

## 三、两张自制图（外来稿那张不能用）

- **fig1_pipeline** —— 按 README 官方 mermaid 重画，六步流水线，
  名字全部是源码真名（change-gated / partial transcripts / addressed_to_agent /
  needs_replan / SafetyGate / Executor / KillSwitch）
- **fig2_scarcity** —— 稀缺性上移三段（中间那层被抽干 / 往上：模型与算力 / 往下：把模型送进真实世界）
- SVG 源文件随稿入库，几何审计 0 问题、字号 ≥32px（屏上 ≥10.2px）

## 四、撞车检查

池内已发表的 Agent/GUI 相关篇目角度：CodeGraph 工程哲学（6/16）、Agent Skills（5/14）、
Grok Build（5/15）、Steipete 账单（5/17）、Codex harness API（9/12）、
Android Agent 代码之争（9/13）、OpenDots 与 OpenMuse（10/4）、6 个 Agent Harness（11/18）、
OpenMinis 浏览器沙箱（11/14）、ML Kit 端侧（11/11）。

**本篇角度不重复**：那几篇是「谁的架构好 / 谁的控制权」，本篇走
「桌面 computer use 这一层把稀缺性挪到哪」+「移动端视角下这套编排会碎在哪」，
主角是范式转移（会用 AI 这层被抽干）+ 端侧迁移的摩擦力，不是又一篇 harness 拆解。

## 五、本轮踩的坑（可复用）

1. **SVG 文字的渲染盒顶 = 基线 − 1.4×字号**。首行基线放框顶之下一点点，文字就「半进半出」，
   审计报「文字跨框边」——几何审计连报 3 版。修法：首行基线 ≥ 框顶 + 1.4×字号。
2. **SVG 里 rect 必须先画**（在下层），再画文字。实心填充的矩形后画会把文字整个盖住，
   渲出来是**空卡片**（框在、字无）——几何审计查不出来，只有目视能发现。
3. **折行宽度必须等于该行真实可用宽**：卡片正文 = INNER − 左内边距 − 右内边距 − 编号圆占位；
   结论条 = INNER − 2×内边距。我一开始两处都算多，文字冲出框外。
4. **`one_click_publish` 传相对路径 ⇒ 正文图全丢**：`os.path.dirname("公众号稿.html")` 是空串 ⇒
   `image_dir` 为假 ⇒ 图片一张没上传，但微信把 `src` 也剥了，草稿里留下 `<img style=... />` 空标签。
   ⇒ **要么传绝对路径，要么自己 upload_content_image + 替换 + update_draft 原地覆盖**。
   教训：**回读校验必须查 `data-src` 数**，只看「推送成功」会漏掉图全丢。
5. **MiniMax 伪文字第三次现形**：方块是「会被贴标签的载体」，第一版方块上长出字母「C」。
   `cv2.inpaint` 擦过一次，**擦花了**（方块表面成了糊斑）——比原来更糟。
   正解是**换载体**：方块 → 发光球体，重新出图两个 seed 选干净的。
   ⇒ 规范里「把该物件从构图里删掉」是首选，局部擦除是次选且有翻车风险。
6. **封面提示词 1500 字符硬上限**：teal-lab 色板 + 共享脚本的固定段落 ≈ 1329，
   留给 scene 的只有 ~171；我第一版 scene 写了 287 字 ⇒ API 直接拒。
   ⇒ **写脚本就把 `assert len(PROMPT) < 1500` 加进去**，别等 API 拒了再回头删。


## 三、发表后登记（2026-12-18 00:06）

用户发来后台「已发表内容」列表截图 ⇒ **已发表**，时刻 2026-12-16 21:42。

发表后核账（三步）：
1. `get_draft` 本篇 media_id ⇒ **40007 invalid media_id**（已离箱）；
   同期对照组草稿 `get_draft` ⇒ success ⇒ 端点与凭证整体正常，不是接口坏了。
2. 草稿箱全量翻页（38 条）⇒ 同题草稿 **0 条**，无重复发表风险。
3. 标题与所建草稿**逐字一致** ⇒ 后台没被改过标题。

选题池登记：`topic-20261216-001`，status=published。
- `publishedAt` = 2026-12-16T21:42:00+08:00，source=`backend-screenshot`
  （这次比 ML Kit 那条强：截图直接给了到分的时刻，不用再取窗口上界）
- `readData` 五项读数取自同一张截图的图标序位
- `publishedMediaId` 留 null（本号从未调 publish_draft，无 publish_id 可查）
- `caveats` 记了三条要紧的：① 已发表版本正文是**外来稿原样内容**，
  `ChangeGate`/`VAD`/`confirmed_to_agent` 三个不存在的名字与五个查不到出处的数字**仍在**，
  用户知情后选择保留原文；② 本号另有一版核校过的重写稿随稿入库，但角度接近，
  **二选一，勿同时发**；③ 已发表版本正文那几处外部数据口径问题
  （73% 的分母 / 17–26 倍口径 / 每周时长算法 / DORA 原话 / Claude Code 专项）在重写版已修正。
