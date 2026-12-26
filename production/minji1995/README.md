# 闵记旅馆灭门案：他潜逃二十二年成了作家

第五十期《迷案解码人》｜1995 年浙江湖州织里镇「11·29」闵记旅馆抢劫杀人案，
电视剧《悬案》第二案《卞记旅馆抢劫案》的现实原型。
事实边界见 `FACT_CHECK.md`；唯一内容源是 `build_story.py`（生成物 story.json / screenplay.md /
抖音脚本.md / 抖音发布文案.md 禁止手改）。

- slug：`minji1995`　出片分支：`arena/ewha2002-desktop-tutorial`
- 成片：`交付/闵记旅馆灭门案_他潜逃二十二年成了作家_三分钟_带声音.mp4`
- 规格：1920×1080 / 24 fps / 180 秒；30 个 Agnes Video 2.5 Flash 镜头，每镜出现一次；全片无 BGM
- 画面文字层：光州胶带案风格（`production/gwangju_style.py`）——解说词字幕 + 金色注释 + 钩子大字
- 抖音精选计划适配：获得感（26枚烟蒂/Y-STR/核准追诉/剧与史实对照）＋共鸣感（22年守物证）＋惊喜感（热播剧切入）

## 流水线（全部在 GitHub Actions 上执行）

引擎文件由 `bootstrap.py` 从已跑通的 `production/ewha2002_case/` 同步（幂等，仅副本）。
四份工作流已装到 `.github/workflows/`：`minji1995.yml`、`minji1995-verbatim.yml`、
`minji1995-visual-qc.yml`、`minji1995-release.yml`。用 `GEN_REQUEST` 的 JSON payload 依次触发：

1. `{"mode":"references"}` → 生成 38 张参考图（C01–C08 人物 + P01–P30 场景）、自动审批并钉住 revision commit；
2. `{"mode":"clips","workers":2}` → preflight + generate --validate + 30 镜生成；
3. `{"mode":"render"}` → make_vo.py（edge-tts 逐镜配音）+ build_audio_manifest.py + 渲染成片；
4. `{"mode":"qc"}` → 接触表；
5. `VERBATIM_REQUEST` / `VISUAL_QC_REQUEST` → 逐字听检与成片技术 QC；
6. `{"mode":"cover"}` → 第 50 期 1080×1440 竖版系列封面；
7. `RELEASE_REQUEST` → 纯英文手机可下载 MP4 资产。

GEN_REQUEST 内容不变不会触发新运行；重跑必须真改内容（加 `"attempt":N`）。
CI 运行中禁止再推任何提交。

## 红线

- 全片常驻「AI动画情景重现 · 非真实影像」；AI 源片零自绘文字。
- 不展示遗体、伤口、血迹、锤击、施暴、绑缚、窒息过程或任何武器；12 岁被害人只以书包与课本意象呈现。
- 剧与史实严格分栏：赌债、灭口、翻供推责属戏剧改编；不使用剧照、演员肖像或影视片段。
- 不诱导点赞/关注/转发，不用绝对化用语；自动 QC PASS ≠ 人工签收；抖音发布由主创手动完成。
