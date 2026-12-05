# 视频上传区

两种用法，别混：

## 1. 接收服务（**给 Agent 看片用**）—— `server.py` + `upload.html`

主创把参考视频 / 成片拖进浏览器，文件落到仓库 `incoming_uploads/`（已在 `.gitignore`，不进 Git），
Agent 之后就能抽帧、读节奏、对着风格开工。

```bash
python3 production/video-upload-area/server.py     # http://localhost:8767/
```

- 分片上传（8 MiB 一片，断在中途重拖同一个文件即可），单个视频上限 4 GiB。
- `GET /api/list` 列已传文件；`GET /files/<名>` 支持 Range，浏览器里能直接拖进度条。
- 同名不覆盖（自动 `-2`），上传失败不会留下半个文件。
- 只用 Python 标准库，没有额外依赖。

> 沙箱外访问时，把服务绑到 `0.0.0.0`（默认已是），走预览地址；`PORT=xxxx` 可换端口。

## 2. 纯本地预检页（**不需要服务、不传任何文件**）—— `video-upload.html`

直接双击 `video-upload.html`，把成片拖进来：本机预览 + 按根目录 `AGENTS.md` 的交付硬指标
（≥1080P / ≥15 Mbps / 24 fps / 有音轨）自动对照，可复制或下载 Markdown 预检报告。

`index.html` + `media-rules.js` 是同一个页面的开发版；改完跑：

```bash
python3 production/video-upload-area/build_single.py          # 重新生成单文件版
python3 production/video-upload-area/build_single.py --check  # CI 用：不一致就红
```

预检只是浏览器能读到的信息，不替代 `verify_master.py`、ASR 听检和人工抽帧复核。

## 判定规则（预检页）

| 项 | 判定 | 阈值 |
|---|---|---|
| 分辨率 | 硬指标 | ≥ 1920 × 1080；竖版 / 非 16:9 单独提示 |
| 帧率 | 硬指标 | 24 fps ± 0.5（「实测帧率」按钮静音解码 ≈2 s 后数帧） |
| 码率（估算） | 硬指标 | ≥ 15 Mbps（`大小 × 8 ÷ 时长`，含音轨，属保守下限） |
| 音轨 | 硬指标 | 必须有旁白轨；浏览器不暴露时显示「待确认」 |
| 时长 | 参考 | 约 180 s ± 3 s |
| 体积 | 参考 | ≤ 100 MiB（GitHub 单文件上限） |

## 测试

```bash
python3 -m pytest production/tests/test_video_upload_area.py production/tests/test_video_upload_area_server.py -q
node production/tests/video_upload_area_check.js production/video-upload-area/index.html production/video-upload-area/media-rules.js
```

覆盖：格式化与六项判定（含仓库当前母版 ≈2.65 Mbps 必须判 fail 的回归用例）、报告内容与免责声明、
页面无联网能力、单文件版与开发版一致、假 DOM 交互；接收服务的分片上传字节一致、Range、越界分片、
坏 id、同名不覆盖、半截文件拒收。
