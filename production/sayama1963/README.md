# 狭山事件：他到死都没等来无罪判决

第四十九期《迷案解码人》｜1963 年日本埼玉县狭山市「狭山事件」。
事实边界见 `FACT_CHECK.md`；唯一内容源是 `build_story.py`（生成物 story.json / screenplay.md /
抖音脚本.md / 抖音发布文案.md 禁止手改）。

- slug：`sayama1963`　出片分支：`arena/ewha2002-desktop-tutorial`
- 成片：`交付/狭山事件_他到死都没等来无罪判决_三分钟_带声音.mp4`
- 规格：1920×1080 / 24 fps / 180 秒；30 个 Agnes Video 2.5 Flash 镜头，每镜出现一次；全片无 BGM
- 画面文字层：光州胶带案风格（`production/gwangju_style.py`）——解说词字幕 + 金色注释 + 钩子大字

## 流水线（全部在 GitHub Actions 上执行）

引擎文件由 `bootstrap.py` 从已跑通的 `production/ewha2002_case/` 同步（幂等，仅副本）。
三份工作流已装到 `.github/workflows/`：`sayama1963.yml`、`sayama1963-verbatim.yml`、
`sayama1963-visual-qc.yml`。用 `GEN_REQUEST` 的 JSON payload 依次触发：

1. `{"mode":"references"}` → 生成 38 张参考图（C01–C08 人物 + P01–P30 场景）、自动审批并钉住 revision commit；
2. `{"mode":"clips","workers":2}` → preflight + generate --validate + 30 镜生成；
3. `{"mode":"render"}` → make_vo.py（edge-tts 逐镜配音）+ build_audio_manifest.py + 渲染成片；
4. `{"mode":"qc"}` → 接触表；
5. `VERBATIM_REQUEST` / `VISUAL_QC_REQUEST` → 逐字听检与成片技术 QC；
6. `{"mode":"cover"}` → 第 49 期 1080×1440 竖版系列封面。

GEN_REQUEST 内容不变不会触发新运行；重跑必须真改内容（加 `"attempt":N`）。
CI 运行中禁止再推任何提交。

## 红线

- 全片常驻「AI动画情景重现 · 非真实影像」；AI 源片零自绘文字。
- 不展示遗体、伤口、血迹、绑缚、窒息过程或任何武器；不展示《龙猫》角色形象。
- 不采信「2018 年三审无罪」误传：石川一雄至死仍为无期惩役确定判决者，第四次再审请求待审。
- 自动 QC PASS ≠ 人工签收；抖音发布由主创手动完成。
