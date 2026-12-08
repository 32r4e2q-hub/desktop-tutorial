# Morgan Bauer案：失踪七年，谁打破了沉默？

由 `production/new_topic.py` 从参考项目 `production/shanghai_freezer_case`（《上海冰柜藏尸案》，已成片、已换声重渲）
开出来的新项目目录。参考实现只被复制，没有被修改；本片的所有编辑都发生在这个目录里。
端到端流程见仓库根目录的 `新题目开工手册.md`。

- slug：`morgan_bauer2016`　出片分支：`arena/315d3a6a-desktop-tutorial`　成片文件名：`Morgan Bauer案_失踪七年，谁打破了沉默？_三分钟_带声音.mp4`
- 规格：1920×1080 / 24 fps / 180 秒；**30 个 Agnes Video 2.5 Flash 镜头，每个镜头只出现一次**；全片无 BGM
- 默认画面文字层：**光州胶带案风格**（`production/gwangju_style.py`）——画面内解说词字幕 + 画面中间偏下金色注释 + 钩子大字；
  在 `build_story.py` 填 `HOOKS` / `EXPLAINERS` / `HIGHLIGHT_PHRASES`，渲染时自动烧录。

## 当前进度（2026-12-05）

- 已完成 `FACT_CHECK.md` 与 `build_story.py`：30镜、180秒、六章、九个两秒钩子；公开来源及双方庭审主张分层归因。
- 已生成 `story.json`、`screenplay.md`、`抖音脚本.md`、`抖音发布文案.md`。
- 已选择普通话男声悬疑旁白并生成S01–S30全部30条；用MP3帧解析测量时长，最长适配为1.045倍，全部在1.55倍上限内。项目内基于`ffprobe`的复核脚本仍需在有ffmpeg的环境执行，自动时长结果不代替人工听检。
- 已完成13项参考图资产：S01–S04场景、C01–C06虚构人物参考、P01–P03道具。用户已逐项批准；C01–C06不模仿真实当事人。参考图锁定至`reference/revision.txt`与不可变Git快照。
- 按“去AI味”要求改写全片STYLE/NEGATIVE和每镜动作规则：现场可用光、轻微手持、真实杂乱与不均匀曝光；禁摆拍、塑料磨皮、漂浮运镜、场景跳变和生成式转场。S15季节跳变、S21跨场景剪辑已改成单一实景连续动作；S02街景参考也换成无霓虹招牌的自然路灯版本。
- 配音已完成30/30条；MP3时长测量最大适配1.045倍，全部低于1.55倍上限。逐镜听检仍须人工完成。
- 离线闸门已通过：`preflight.py` 显示13项批准，`generate.py --validate` 显示30镜可生成。
- 生成工作流 `48073155459` 已运行；`morgan_bauer2016-continue.yml` 会在全部30镜完成后自动提交渲染请求，成片技术预检通过后再自动触发视觉QC与逐字听检。遇到可定位的客观单镜技术缺陷（如持续黑/白屏、源片损坏），自动改种子定点重生成，最多每镜3次，再重渲并复检；全局渲染/音频错误或主观的“AI味”问题不会盲目重刷。自动检查不等于最终人工语义签收。

## 现在还不能出片（故意的）

先完成参考图创作、逐项人工审核并登记；配音选声、生成并校验后，`generate.py --validate` 才能放行。不要绕过参考图和音频闸门。

## 待办清单（上海冰柜藏尸案模式）

1. **事实与红线** → `FACT_CHECK.md`（先写这个文件）：公开资料口径、判决/进展、媒体口径 vs 日历口径的数字差异、
   受害者称谓、施害过程不展示。每句话都要能指到一个公开来源；未实时复核的，如实写在 `story.json` 的 `fact_check.status`。
2. **解说稿** → `build_story.py` 的 `ROWS`：30 句、一镜一句、数字中文读法、不写血腥细节；
   每句都要能对上参考图与 `FACT_CHECK.md` 的条目。
3. **分镜与参考图** → `ROWS` 的 visual / refs / characters / camera：提示词先钉死唯一场景，
   再明确排除别的场景，最后加运镜句。参考图批准后放 `reference/` 并登记 `reference/approvals.json`
   （`status=approved` + sha256）与 `reference/revision.txt`（git 里的 reference 快照 commit）。
4. **角色锚点** → `CHARACTERS` / `CHARACTER_SEEDS`：每个反复出现的角色一个锚点一句（虚构演员式形象），每角色固定 seed。
5. 写完跑：

   ```bash
   python3 production/morgan_bauer2016/build_story.py          # 写 story.json + screenplay.md + 抖音脚本.md + 抖音发布文案.md
   python3 production/morgan_bauer2016/generate.py --validate  # 闸门一（空内容会被它拦住）
   ```

6. **配音** → `add_voice`（先让用户试听并选定）→ 30 条 TTS 放 `audio/Sxx.mp3` → 写 `audio/voice.json` →
   `python3 production/morgan_bauer2016/build_audio_manifest.py` 回填 sha256/时长。
7. **生成素材** → 把 `workflows/` 下三份复制到 `.github/workflows/`（需要 workflows 写权限），写 `GEN_REQUEST`
   （`{"mode":"clips","workers":2}`）并 push；逐镜看 `qa/Sxx.jpg`，坏镜头只改它的 prompt 后
   `{"mode":"clips","only":"S03,S08"}` 重做，其余按 SHA-256 复用。
8. **出片** → `GEN_REQUEST` 写 `{"mode":"render"}` 并 push；成片 commit 回 `交付/Morgan Bauer案_失踪七年，谁打破了沉默？_三分钟_带声音.mp4`；
   复检：按 EDL 逐段抽帧看画面/字幕/标签。
9. **听检** → 写 `VERBATIM_REQUEST` 并 push（或 Actions 手动触发 `morgan_bauer2016-verbatim.yml`）；
   `delivery/verbatim-check.json` 每镜 CER 都要 ≤ 0.15，否则人工听。
10. **技术 QC** → 写 `VISUAL_QC_REQUEST` 并 push（或手动触发 `morgan_bauer2016-visual-qc.yml`）；
    工作流跑 `qc.py` 并把 `qa/qc-report.json` / `qa/qc-summary.md` commit 回分支。**自动结果只是分诊，不是签收。**
11. **人工语义签收** → 逐镜完整播放：伪文字、面部/手部形变、字幕与画面冲突、钩子/注释有没有被裁、片尾卡是否完整。
    发现问题回对应步骤修完重渲。
12. **发布** → 抖音发布由主创手动上传（本仓库不自动发布）；`build_story.py` 已生成 `抖音发布文案.md`；
    系列封面走 `production/mystery-cover-template/`；需要 Release 时写 `RELEASE_UPLOAD_REQUEST`。

## 目录

| 路径 | 作用 |
|---|---|
| `FACT_CHECK.md` | 事实边界与来源（先写它） |
| `build_story.py` | **唯一内容源**：解说词、30 镜、STYLE/NEGATIVE、角色锚点、钩子、注释、发布文案 |
| `story.json` | 分镜计划（由 build_story.py 写入，含 `presentation` 块） |
| `screenplay.md` / `抖音脚本.md` | 解说稿 + 分镜表（生成物，禁手改） |
| `抖音发布文案.md` | 标题/介绍/提问/话题（生成物，禁手改） |
| `reference/` + `reference/approvals.json` + `revision.txt` | 批准的参考图 + sha256 登记 + git 快照 commit |
| `audio/Sxx.mp3` / `audio/voice.json` / `audio/manifest.json` | 每镜配音 / 选定音色 / 收据 |
| `generate.py` | Agnes 生成（节流、断点续跑、--validate 闸门、--render-only 出片） |
| `render.py` | 剪辑引擎：逐镜归一化、字幕/钩子/注释烧录、混音、成品测量 |
| `qc.py` / `preflight.py` | 源片与成片技术 QC；开工前硬闸 |
| `build_audio_manifest.py` / `build_sfx.py` / `narration_fit.py` / `throttle.py` | 配音收据 / 逐镜音效（无 BGM）/ TTS 适配 / 节流 |
| `workflows/` | 四份工作流（生成/出片 / 逐字听检 / 技术 QC / 片段完成后自动续接出片与检查），复制到 `.github/workflows/` 才生效 |
| `GEN_REQUEST` / `CANCEL_REQUEST` / `VERBATIM_REQUEST` / `VISUAL_QC_REQUEST` / `RELEASE_UPLOAD_REQUEST` | push 触发工作流的 marker 文件（按需创建） |
| `qa/` | 接触表、QC 报告（CI 写回） |

## 红线（继承自参考项目，不要删）

- AI 画面一律标注「AI动画情景重现 · 非真实影像」，不冒充真实影像；
- 真实人物只以明确标注的AI虚构演员式形象出现，不用AI生成的脸冒充本人；用户允许为角色制作人物参考图，但受害者参考形象须为原创虚构、不得声称或暗示是真实肖像；
- 不展示遗体、血腥或侵害过程；未定论的事不写成结论；
- 中文姓名、日期、字幕一律后期烧录，不交给视频模型拼写；
- 成片必须实测电平与时长（`python3 production/verify_master.py ...`），无声/时长不对不许交付；
- 每个镜头只出现一次，不复用；
- **成片交付前必须人工完整播放**：QC 绿 ≠ 可交付。
