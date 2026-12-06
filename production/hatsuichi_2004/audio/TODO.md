# 配音状态：10/30

本文件是从 `leibel_case` 复制来的模板，第 37 期开工时清空重写。

## 已完成（2026-12-05，实测时长）

全部 atempo = 1.0000x，无一条需要加速。

| 镜头 | 字数 | 实测 | 余量 |
|---|---|---|---|
| S01 | 17 | 5.68s | +0.32 |
| S02 | 21 | 4.76s | +1.24 |
| S03 | 22 | 5.92s | +0.08 |
| S04 | 20 | 6.00s | +0.00 |
| S05 | 14 | 3.60s | +2.40 |
| S06 | 23 | 5.84s | +0.16 |
| S07 | 16 | 4.00s | +2.00 |
| S08 | 22 | 5.84s | +0.16 |
| S09 | 19 | 4.52s | +1.48 |
| S10 | 22 | 5.24s | +0.76 |

## 待办：S11–S30（20 条）

文本已定稿在 `story.json`，尚未生成音频。生成后必须逐条实测时长：

    python3 -c "
    import av, json
    s = json.load(open('production/hatsuichi_2004/story.json'))
    ref = {x['id']: x for x in s['shots']}
    for i in range(11, 31):
        sid = f'S{i:02d}'
        c = av.open(f'production/hatsuichi_2004/audio/{sid}.mp3')
        d = float(c.duration)/av.time_base
        print(sid, len(ref[sid]['narration']), round(d,2), 'OK' if d <= 6.0 else '超时')
    "

**超时就改词，不加速。** 第 36 期实证：同 20 字可产出 4.44 / 5.04 / 6.36 / 6.72 s，
删字还可能变长 —— 只能实测，不能按字数估算。

## 全部 30 条齐了之后

    cd production/hatsuichi_2004
    python3 build_audio_manifest.py     # 会报 max atempo

要求：**max atempo 必须 1.0000x**。若有加速，说明该镜旁白太长，改词重录。
