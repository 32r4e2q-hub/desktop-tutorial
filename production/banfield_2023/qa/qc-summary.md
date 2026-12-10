# 成片技术 QC

状态：**FAIL**

## 成片规格

{
  "duration_seconds": 180.0,
  "width": 1920,
  "height": 1080,
  "fps": "24/1",
  "frames": 4320,
  "video_codec": "h264",
  "audio_codec": "aac",
  "audio_sample_rate": 48000,
  "audio_seconds": 180.0,
  "subtitle_cues": 30,
  "cues_without_speech": [
    4
  ]
}

## 源片抽样警告

未检出超过阈值的持续近黑/近白/近静止采样窗（不代表不存在面部或手部形变）。

## 必须修复

- Subtitle cues with no speech energy: [4]

自动采样不能代替逐镜完整播放和人工畸变签核。
