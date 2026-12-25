# 荒唐的妄想（梨花女大学生案）

以《消失在电梯里的人》（`wang1979_case`，第三十八期）为模板开出的新项目。
引擎、渲染器、闸门脚本与三条工作流均沿用已验证流水线；**本片所有编辑只发生在 `production/ewha2002_case/` 与对应工作流副本**。

- slug：`ewha2002_case`　出片分支：`arena/ewha2002-desktop-tutorial`
- 成片文件名：`荒唐的妄想_三分钟_带声音.mp4`　交付前缀：`荒唐的妄想`
- 规格：1920×1080 / 24 fps / 180 秒；**30 个 Agnes Video 2.5 Flash 镜头，每个镜头只出现一次**；全片无 BGM
- 默认画面文字层：**光州胶带案风格**（`production/gwangju_style.py`）——画面内解说词字幕 + 金色注释 + 钩子大字
- 唯一内容源：`build_story.py`（生成 `story.json` / `screenplay.md` / `抖音脚本.md` / `抖音发布文案.md`，四个文件禁手改）

## 制作顺序（与 `wang1979_case` 完全一致）

1. `python3 production/ewha2002_case/build_story.py` —— 从唯一内容源写出分镜与发布文案。
2. `GEN_REQUEST` 写 `{"mode":"references"}` 并 push —— CI runner 调 Agnes 图像接口生成 38 张参考图（C01–C08 + P01–P30），自动审批 sha256/尺寸并钉 `revision.txt`。
3. `GEN_REQUEST` 写 `{"mode":"clips","workers":2}` 并 push —— `preflight.py` + `generate.py --validate` 全绿后烧 30 镜视频；坏镜头只改其 prompt 后 `{"mode":"clips","only":"Sxx"}` 重做。
4. `GEN_REQUEST` 写 `{"mode":"render"}` 并 push —— runner 用 `edge-tts`（`zh-CN-YunjianNeural`，-8%）生成 30 条逐镜配音，回填 manifest，渲染成片并 commit 回 `交付/`。
5. 写 `VISUAL_QC_REQUEST`（或手动派发 `ewha2002_case-visual-qc.yml`）跑技术 QC；写 `VERBATIM_REQUEST`（或手动派发 `ewha2002_case-verbatim.yml`）跑逐字听检（每镜 CER ≤ 0.15）。
6. 人工逐镜完整播放签收（伪文字、面部/手部形变、字幕遮挡、片尾卡）；抖音发布由主创手动。

## 目录

| 路径 | 作用 |
|---|---|
| `FACT_CHECK.md` | 事实边界、A 级锚点、待复核项与合规红线 |
| `build_story.py` | **唯一内容源**：旁白、30 镜、STYLE/NEGATIVE、角色锚点、钩子、金色注释、发布文案 |
| `build_reference.py` | 38 张参考图提示词与 Agnes 图像接口客户端 |
| `story.json` / `screenplay.md` / `抖音脚本.md` / `抖音发布文案.md` | `build_story.py` 生成物，禁手改 |
| `reference/` + `approvals.json` + `revision.txt` | 批准的参考图、sha256 登记与不可变快照 commit |
| `audio/Sxx.mp3` / `audio/voice.json` / `audio/manifest.json` | 逐镜配音、音色选定与收据 |
| `generate.py` / `render.py` / `preflight.py` / `qc.py` | 生成、确定性渲染、离线闸门与技术 QC |
| `workflows/` | 生成出片、逐字听检、技术 QC 三份工作流副本 |
