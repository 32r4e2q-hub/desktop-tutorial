# 夏威夷曼诺阿一家五口悲剧：第一通911之后

新项目目录 `production/manoa2024/`，在当前 PR 分支 `arena/315d3a6a-desktop-tutorial` 上创建。事实口径与来源见 `FACT_CHECK.md`。

## 当前进度（2026-12-05）

- 已整理公开报道核查备忘、30 镜旁白与视觉方案、抖音发布文案；当前精简稿 673 字，按 30×6 秒规划为 180 秒。
- **不是成片。** 已试听并选定 voice-01；30 条当前旁白音频均已生成并逐帧测量，全部处于 5.30–5.85 秒窗口，`atempo=1.0000x`；完整 manifest 已生成。主创全片听检尚未完成，细目见 `qa/audio-duration-review.md`。
- 16 张参考草稿已齐，全部**尚未批准**；P01 已重做为空白计算器屏幕。`reference/approvals.json` 的 `assets` 批准项仍为空，`drafts` 区记录文件哈希与尺寸。视频生成与成片交付尚未启动，也没有消耗视频生成额度。
- 公开事实依据主要是 2024 年警方新闻发布会的媒体报道；尚未取得警方原始报告全文，最终调查状态未核实。动机口径均明确归属警方。
- 期数未由主创明确指定，目前不生成系列封面。

## 待办

1. 对 30 条旁白进行完整主创听检；如需调整，只改 `build_story.py` 内容源，重录并重新实测，`atempo=1.0000x`。
2. 主创逐张审核 16 张参考草稿；如需修改，更新草稿哈希、尺寸和 reference revision。只有明确批准后才登记 `assets`。**未经批准，不跑 Agnes 视频生成**。
3. 更新 `reference/approvals.json` 和 `reference/revision.txt`，重跑 `build_story.py`，再执行 `preflight.py` 与 `generate.py --validate`。
4. 只有检查放行且主创确认视频额度后，才触发 clips；逐镜复核生成素材后再渲染。
5. 成片需核对字幕、AI 标识、音画、实测时长、码率与响度，并完整观看；抖音由主创手动发布。

## 项目文件

- `build_story.py`：唯一内容源；不得直接手改 `story.json`、`screenplay.md`、`抖音脚本.md`、`抖音发布文案.md`。
- `story.json`：30 镜时间线、旁白、画面方案与发布元数据。
- `screenplay.md` / `抖音脚本.md`：逐镜口播和画面方案。
- `抖音发布文案.md`：标题、简介、话题、提问。
- `audio/manifest.json`：30 条实测音频与 SHA-256；`audio/VOICE_REVIEW.html`：逐条播放听检页。
- `FACT_CHECK.md`：来源与事实边界。
- `reference/DRAFT_GALLERY.html`：16 张草稿图审核页；`reference/REFERENCE_PACK.md`、`reference/approvals.json`：资产方案、哈希与批准记录。

## 内容边界

所有情景重现必须常驻「AI动画情景重现 · 非真实影像」；角色为虚构示意形象。不得出现血腥、遗体、凶器、施暴或自杀过程、儿童伤害画面；不能把警方调查结论写成法院判决，也不能暗示第一次回拨一定能改变结果。
