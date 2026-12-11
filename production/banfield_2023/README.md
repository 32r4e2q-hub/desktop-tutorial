# Banfield双尸案：他说救妻，陪审团判双重谋杀

由 `production/new_topic.py` 从参考项目 `production/shanghai_freezer_case`（《上海冰柜藏尸案》，已成片、已换声重渲）
开出来的新项目目录。参考实现只被复制，没有被修改；本片的所有编辑都发生在这个目录里。
端到端流程见仓库根目录的 `新题目开工手册.md`。

- slug：`banfield_2023`　出片分支：`arena/315d3a6a-desktop-tutorial`　成片文件名：`Banfield双尸案_他说救妻，陪审团判双重谋杀_三分钟_带声音.mp4`
- 规格：1920×1080 / 24 fps / 180 秒；**30 个 Agnes Video 2.5 Flash 镜头，每个镜头只出现一次**；全片无 BGM
- 默认画面文字层：**光州胶带案风格**（`production/gwangju_style.py`）——画面内解说词字幕 + 画面中间偏下金色注释 + 钩子大字；
  在 `build_story.py` 填 `HOOKS` / `EXPLAINERS` / `HIGHLIGHT_PHRASES`，渲染时自动烧录。

## 当前状态：新版已重渲；人工语义签收待完成

用户指出此前叙事混乱，尤其未解释陌生男子是谁、为何赴约及他以为要参加什么。现已按人物关系 → 控方所述婚外情与动机 → 假身份如何诱约、瑞安所相信的约会及携刀理由 → 当天等候与通知路线 → 侦查、认罪、控辩证词冲突 → 裁决和量刑，重写 `build_story.py` 并生成 `story.json`、`screenplay.md`、`抖音脚本.md`。关键争议细节都标明来自检方、朱莉安娜证词或布伦丹庭上说法；Fact-check 已补入官方调查与起诉时间线。

用户选择了更低沉的普通话男声 `voice-07`；30 条配音、manifest 与旁白时长表已重制，最大加速 1.284 倍。30 个镜头素材已按提示词更新并重渲；新版 MP4、SRT、封面和技术报告已写入 `交付/`。自动技术 QC 通过：180 秒、1920×1080、24 fps、H.264/AAC、30 条字幕均检测到语音。报告状态为 `TECHNICAL_PASS_VISUAL_REVIEW_PENDING`。

最新 ASR 逐字检查报告已生成。章节 N01–N04、N06 在 0.15 CER 阈值内；**N05 CER 为 0.2768，报告标记 `needs_human_listen`**。转写在句尾出现与剧本无关的“请不吝点赞、订阅、转发、打赏……”等字样，可能是静音段 ASR 幻觉，不能据此判断配音真的说了这些话；必须播放 N05 原音核实。报告：`delivery/verbatim-check.json`。因此目前**不标为最终人工签收，也不建议直接发布**。

**最新微调待重渲：** 用户指出 S13–S16 连续出现“检方称/控方称”影响听感。现将检方归因放在段首，后续用连贯语句展开，并重制这四句配音；最大加速仍为 1.284 倍。当前 MP4/SRT 仍是微调前版本，待本次重渲后重新听检。

完工前仍须人工完整播放 180 秒：确认 N05 是否仅为 ASR 幻觉，并检查配音、字幕、画面对应、AI 伪文字/人脸手部瑕疵和片尾。自动 QC 或 ASR 均不能代替人工签收。

## 待办清单（上海冰柜藏尸案模式）

1. **事实与红线** → `FACT_CHECK.md`（已完成初稿；成片前仍须逐句复核）：公开资料口径、判决/进展、媒体口径 vs 日历口径的数字差异、
   受害者称谓、施害过程不展示。每句话都要能指到一个公开来源；未实时复核的，如实写在 `story.json` 的 `fact_check.status`。
2. **解说稿** → `build_story.py` 的 `ROWS`（30 句初稿已完成）：30 句、一镜一句、数字中文读法、不写血腥细节；
   每句都要能对上参考图与 `FACT_CHECK.md` 的条目。
3. **分镜与参考图** → `ROWS` 的 visual / refs / characters / camera：提示词先钉死唯一场景，
   再明确排除别的场景，最后加运镜句。参考图批准后放 `reference/` 并登记 `reference/approvals.json`
   （`status=approved` + sha256）与 `reference/revision.txt`（git 里的 reference 快照 commit）。
4. **角色锚点** → `CHARACTERS` / `CHARACTER_SEEDS`：每个反复出现的角色一个锚点一句（虚构演员式形象），每角色固定 seed。
5. 写完跑：

   ```bash
   python3 production/banfield_2023/build_story.py          # 写 story.json + screenplay.md + 抖音脚本.md + 抖音发布文案.md
   python3 production/banfield_2023/generate.py --clips-only --validate  # 校验批准参考图与镜头结构
   ```

6. **配音** → 用户已选择较低沉的普通话男性音色，`audio/voice.json` 已登记；30 条音频及 `audio/manifest.json` 已完成，`narration_fit.py` 检查通过。
7. **生成素材** → 三份 GitHub Actions 工作流已接入 `.github/workflows/`；写 `GEN_REQUEST`
   （`{"mode":"clips","workers":2}`）并 push；逐镜看 `qa/Sxx.jpg`，坏镜头只改它的 prompt 后
   `{"mode":"clips","only":"S03,S08"}` 重做，其余按 SHA-256 复用。
8. **出片** → `GEN_REQUEST` 写 `{"mode":"render"}` 并 push；由 `render_retry.sh` 渲染并跑 QC。只对可客观识别的单镜技术缺陷定点重生成，单镜最多重试三次，再渲染复检；系统性故障或主观画面问题保留日志并交人工判断，不会无限重试。成片 commit 回 `交付/Banfield双尸案_他说救妻，陪审团判双重谋杀_三分钟_带声音.mp4`；复检：按 EDL 逐段抽帧看画面/字幕/标签。
9. **听检** → 写 `VERBATIM_REQUEST` 并 push（或 Actions 手动触发 `banfield_2023-verbatim.yml`）；
   `delivery/verbatim-check.json` 每镜 CER 都要 ≤ 0.15，否则人工听。
10. **技术 QC** → 写 `VISUAL_QC_REQUEST` 并 push（或手动触发 `banfield_2023-visual-qc.yml`）；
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
| `auto_continue.py` / `render_retry.sh` | 定点自动重生成与有上限的重渲；只处理可客观定位的单镜技术缺陷，主观问题需人工复核 |
| `render.py` | 剪辑引擎：逐镜归一化、字幕/钩子/注释烧录、混音、成品测量 |
| `qc.py` / `preflight.py` | 源片与成片技术 QC；开工前硬闸 |
| `build_audio_manifest.py` / `build_sfx.py` / `narration_fit.py` / `throttle.py` | 配音收据 / 逐镜音效（无 BGM）/ TTS 适配 / 节流 |
| `workflows/` | 三份工作流（合一出片 / 逐字听检 / 技术 QC），复制到 `.github/workflows/` 才生效 |
| `GEN_REQUEST` / `CANCEL_REQUEST` / `VERBATIM_REQUEST` / `VISUAL_QC_REQUEST` / `RELEASE_UPLOAD_REQUEST` | push 触发工作流的 marker 文件（按需创建） |
| `qa/` | 接触表、QC 报告（CI 写回） |

## 红线（继承自参考项目，不要删）

- AI 画面一律标注「AI动画情景重现 · 非真实影像」，不冒充真实影像；
- 真实人物只以 AI 虚构演员式形象出现，不用 AI 生成的脸冒充本人；受害者不以人像出现；
- 不展示遗体、血腥或侵害过程；未定论的事不写成结论；
- 中文姓名、日期、字幕一律后期烧录，不交给视频模型拼写；
- 成片必须实测电平与时长（`python3 production/verify_master.py ...`），无声/时长不对不许交付；
- 每个镜头只出现一次，不复用；
- **成片交付前必须人工完整播放**：QC 绿 ≠ 可交付。
