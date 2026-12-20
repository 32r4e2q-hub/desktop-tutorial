# -*- coding: utf-8 -*-
"""福冈OL分尸悬案 — 唯一内容源（30 镜 × 6 秒 = 180 秒悬疑动画）

本文件是流水线的唯一内容源。修改后需重新生成 story.json，并保证 CI
preflight 一致性闸门能逐字节比对通过。
"""

TITLE = "不可能的作案现场"
BRANCH = "arena/fukuoka-ol-desktop-tutorial"
FILM_NAME = "福冈OL悬案_三分钟_带声音.mp4"

# ---------- 风格 ----------
STYLE = (
    "【STYLE】cinematic anime, 1970s-2010s Japanese noir, 35mm film grain, "
    "cold teal-blue and amber contrast, shallow depth of field, "
    "mysterious suspense atmosphere, moody lighting, high contrast shadows, "
    "dramatic camera movement, moebius-inspired composition, "
    "detective thriller aesthetic, subdued color palette, "
    "film noir, slow dolly-in, rack focus, cinematic lighting"
)
STYLE_RUMOR_PREFIX = (
    "【STYLE】cinematic anime, 1970s-2010s Japanese noir, grainy film, "
    "cold teal-blue and amber contrast, shallow depth of field, mysterious suspense atmosphere"
)
NEGATIVE = (
    "【NEGATIVE】text, watermark, logo, signature, subtitle, caption, "
    "realistic photo, photorealistic, gore, blood, corpse, dead body, "
    "violence, brutal, mutilation, distorted hands, extra fingers, "
    "mutated limbs, vertical screen, letterbox, black bars, "
    "static shot, no camera movement, oversaturated, neon, cartoon, "
    "3d render, cgi, blurry low quality, jpeg artifacts"
)

# ---------- 角色锚点 ----------
CHARACTERS = {
    "C01": "Reiko Moroga, 32-year-old Japanese female office worker, "
           "pharmaceutical company employee, long black hair, business suit, "
           "neutral expression, cinematic lighting",
    "C02": "Japanese male colleague, business casual, concerned expression",
    "C03": "Japanese female neighbor, middle-aged, worried, apartment hallway",
    "C04": "Unknown man, shadowy silhouette, trench coat, face obscured",
    "C05": "Civilian worker, male, work uniform, discovering remains by the sea",
    "C06": "Police detective, male, uniform, flashlight, investigation",
    "C07": "The killer, pure shadow silhouette, face never revealed, menacing",
    "C08": "Forensic doctor, white lab coat, laboratory, cold lighting",
}

# ---------- 参考图设计 ----------
REFERENCE_DESIGNS = {
    "characters": [f"C{i:02d}" for i in range(1, 9)],
    "scenes": [f"P{i:02d}" for i in range(1, 31)],
    "props": [],
}

# ---------- 顶级角色列表（preflight 校验用） ----------
CHARACTERS_LIST = [f"C{i:02d}" for i in range(1, 9)]

# ---------- 输出规格 ----------
WIDTH = 1920
HEIGHT = 1080
FPS = 24

# ---------- Agnes 规格（generate.py validate 所需） ----------
MODEL = "agnes-video-2.5-flash"
SOURCE_SIZE = "720P"

# ---------- 旁白章节 ----------
CHAPTERS = [
    {"id": "序章", "start": 0, "duration": 30, "text": "2010年3月5日，傍晚六点。福冈市，一家药品公司。诸贺礼子，三十二岁，和往常一样下班。她和同事约好次日一起打高尔夫。可那天晚上，她再也没有出来。电话打不通，上门也无人应答。"},
    {"id": "第一章", "start": 30, "duration": 30, "text": "家属报案，警方搜查她的住处。房间里，没有打斗，没有流血。像是她只是暂时出门，随时会回来。邻居说，曾看到她与一个不明男子争吵。还有“交通纠纷”等可疑点，但都没有形成定论。"},
    {"id": "第二章", "start": 60, "duration": 30, "text": "3月15日，海岸发现一具臀部残骸。DNA鉴定确认，属于失踪的诸贺礼子。随后，遗体其他部位陆续在不同海域被发现。双臂装进垃圾袋，在竞艇场遮蔽壁旁被找到。头部浮在海面，被男性作业员偶然发现。"},
    {"id": "第三章", "start": 90, "duration": 30, "text": "颈部被锐利刃器切断，切断面与躯干吻合。尸体腐败严重，死亡时间估计在发现前一两个月。凶手把遗体分成多块，分散抛入博多湾。每个垃圾袋，装着一块无法拼合的谜团。司法解剖，依然查不出死因。"},
    {"id": "第四章", "start": 120, "duration": 30, "text": "4月28日，一块手表被典当换钱。一个三十多岁的打工男子，因另一起盗窃案被捕。他说，手表是“捡来的”。但手表序列号，属于诸贺礼子。然而，这条线索，没有锁定分尸案的凶手。"},
    {"id": "尾声", "start": 150, "duration": 30, "text": "事发十二年，案件至今未破。凶手是谁？第一现场在哪里？一个活生生的人，就这样消失在深夜。无血，无声，无解。凶手，至今逍遥法外。"},
]

# ---------- 演示文案（preflight / render 依赖 story["presentation"]） ----------
PRESENTATION = {
    "onscreen_label": "AI动画情景重现 · 非真实影像",
    "hooks": [
        {"id": "H1", "start": 0.0, "end": 2.0, "text": "2010年3月5日，福冈市，一名32岁女职员下班后失踪。", "style": "big_white_black_outline"},
        {"id": "H2", "start": 30.0, "end": 32.0, "text": "警方搜查她的公寓，没有打斗，没有流血，无血无声。", "style": "big_white_black_outline"},
        {"id": "H3", "start": 60.0, "end": 62.0, "text": "3月15日，博多湾海岸发现一具臀部残骸，DNA确认为诸贺礼子。", "style": "big_white_black_outline"},
        {"id": "H4", "start": 90.0, "end": 92.0, "text": "遗体被肢解成多块，分散抛入博多湾不同海域，死因不明。", "style": "big_white_black_outline"},
        {"id": "H5", "start": 120.0, "end": 122.0, "text": "一块手表被典当，嫌疑人被捕却辩称“捡来的”，线索未闭环。", "style": "big_white_black_outline"},
        {"id": "H6", "start": 150.0, "end": 152.0, "text": "事发十二年，案件至今未破，凶手逍遥法外。", "style": "big_white_black_outline"},
        {"id": "H7", "start": 6.0, "end": 8.0, "text": "诸贺礼子，三十二岁，和往常一样下班。", "style": "big_white_black_outline"},
        {"id": "H8", "start": 36.0, "end": 38.0, "text": "房间里，没有打斗，没有流血。", "style": "big_white_black_outline"},
        {"id": "H9", "start": 168.0, "end": 170.0, "text": "无血，无声，无解。", "style": "big_white_black_outline"},
    ],
    "explainers": [
        {"start": 5.0, "end": 10.0, "text": "受害者：诸贺礼子，32岁，药品公司女职员", "color": "gold"},
        {"start": 35.0, "end": 40.0, "text": "公寓无打斗痕迹，无血无声", "color": "gold"},
        {"start": 65.0, "end": 70.0, "text": "博多湾，残骸分散多地", "color": "gold"},
        {"start": 95.0, "end": 100.0, "text": "专业肢解，死因不明", "color": "gold"},
        {"start": 125.0, "end": 130.0, "text": "手表线索，嫌疑人未落网", "color": "gold"},
        {"start": 155.0, "end": 160.0, "text": "十二年悬案，至今未破", "color": "gold"},
    ],
    "cover_text": "无血，无声，无解 · 凶手至今逍遥",
    "cover_concept": "封面只用本片已生成视频截图；禁止用参考图或另造图冒充本期视频帧。",
    "end_title": "福冈OL分尸悬案",
    "end_subtitle": "十二年未破 · 凶手成谜",
    "title_start": 174.6,
    "title_end": 179.5,
    "publish_title": "【X档案员】不可能的作案现场：日本福冈女白领悬案，三分钟悬疑动画",
    "hashtags": "#悬疑案件 #日本冷案 #福冈分尸案 #未解之谜 #三分钟动画",
    "caption_policy": {
        "regular": "白字黑边，底部居中安全区，逐镜与旁白逐句同步",
        "hook": "白字黑边，大号字幕，居中偏下，每条停留2秒，不挡主体",
        "explainer": "金色小字，画面中间偏下，只补充可核实事实"
    },
    "highlight_phrases": [],
}

# ---------- 30 镜剧本 ----------
ROWS = [
    # ---------------- 序章：日常与失踪 (0-30s) ----------------
    {
        "id": "S01", "kind": "agnes", "start": 0.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "序章", "narration": "2010年3月5日，傍晚六点。福冈市，一家药品公司。",
        "prompt": "Office interior at dusk, 35mm film, cold teal lighting, a Japanese female office worker "
                  "packing her bag at a desk, cinematic composition, shallow depth of field, moody atmosphere, "
                  "no text, no blood, no gore",
        "purpose": "受害者下班前的办公室日常",
        "characters": ["C01"],
        "seed": 1979032501,
        "camera": "slow dolly-in",
        "sound_design": "office ambient, distant traffic, pen clicking",
        "color_grade": "cold teal-blue, 35mm film grain",
        "reference_ids": ["P01", "C01"],
    },
    {
        "id": "S02", "kind": "agnes", "start": 6.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "序章", "narration": "诸贺礼子，三十二岁，和往常一样下班。",
        "prompt": "Fukuoka city street at twilight, Japanese woman in business suit walking alone, "
                  "street lamps turning on, cold blue hour lighting, cinematic anime style, "
                  "shallow depth of field, mysterious, no text, no gore",
        "purpose": "受害者独自走在下班街道上",
        "characters": ["C01"],
        "seed": 1979032502,
        "camera": "tracking shot, follow from behind",
        "sound_design": "footsteps on pavement, distant city hum, wind",
        "color_grade": "blue hour, cold teal, film grain",
        "reference_ids": ["P02", "C01"],
    },
    {
        "id": "S03", "kind": "agnes", "start": 12.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "序章", "narration": "她和同事约好次日一起打高尔夫。",
        "prompt": "Apartment building exterior at night, Fukuoka residential area, cold teal lighting, "
                  "windows dimly lit, cinematic composition, mysterious noir atmosphere, "
                  "no text, no blood, no gore",
        "purpose": "受害者住所外观，冷色夜景",
        "characters": [],
        "seed": 1979032503,
        "camera": "slow push-in",
        "sound_design": "distant siren, night insects, building ambient",
        "color_grade": "cold blue, noir shadow",
        "reference_ids": ["P03"],
    },
    {
        "id": "S04", "kind": "agnes", "start": 18.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "序章", "narration": "可那天晚上，她再也没有出来。",
        "prompt": "Apartment entrance door, key turning in lock, door slightly ajar, "
                  "dark interior beyond, cold blue lighting, suspense, cinematic lighting, "
                  "no text, no gore, no blood",
        "purpose": "受害者进门后门关上，象征失踪",
        "characters": ["C01"],
        "seed": 1979032504,
        "camera": "slow zoom-in on door",
        "sound_design": "key turning, door latch, silence",
        "color_grade": "deep blue, high contrast shadow",
        "reference_ids": ["P04", "C01"],
    },
    {
        "id": "S05", "kind": "agnes", "start": 24.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "序章", "narration": "电话打不通，上门也无人应答。",
        "prompt": "Apartment window at night, single light flickering then going out, "
                  "cold teal moonlight, silhouette inside, cinematic composition, "
                  "mysterious suspense, no text, no gore",
        "purpose": "窗户灯光熄灭，暗示失踪",
        "characters": ["C01"],
        "seed": 1979032505,
        "camera": "slow zoom-out",
        "sound_design": "wind, window creak, silence",
        "color_grade": "cold moonlight blue, noir",
        "reference_ids": ["P05"],
    },

    # ---------------- 第一章：公寓无血无声 (30-60s) ----------------
    {
        "id": "S06", "kind": "agnes", "start": 30.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "第一章", "narration": "家属报案，警方搜查她的住处。",
        "prompt": "Police entering apartment, detective with flashlight, cold blue light, "
                  "forensic investigation atmosphere, cinematic noir, no text, no gore, no blood",
        "purpose": "警方进入公寓搜查",
        "characters": ["C06"],
        "seed": 1979032506,
        "camera": "handheld, slightly shaky",
        "sound_design": "flashlight click, radio chatter, footsteps",
        "color_grade": "cold blue, forensic lighting",
        "reference_ids": ["P06", "C06"],
    },
    {
        "id": "S07", "kind": "agnes", "start": 36.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "第一章", "narration": "房间里，没有打斗，没有流血。",
        "prompt": "Living room interior, furniture neatly arranged, no signs of struggle, "
                  "cold teal lighting, cinematic composition, mysterious emptiness, "
                  "no text, no blood, no gore",
        "purpose": "公寓内无打斗痕迹，无血无声",
        "characters": [],
        "seed": 1979032507,
        "camera": "slow pan across room",
        "sound_design": "silence, clock ticking, ambient",
        "color_grade": "cold teal-blue, high contrast",
        "reference_ids": ["P06"],
    },
    {
        "id": "S08", "kind": "agnes", "start": 42.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "第一章", "narration": "像是她只是暂时出门，随时会回来。",
        "prompt": "Bedroom interior, bed neatly made, personal items on desk, "
                  "cold blue moonlight, cinematic composition, still life, "
                  "no text, no gore, no blood",
        "purpose": "卧室物品摆放正常，暗示突发失踪",
        "characters": ["C01"],
        "seed": 1979032508,
        "camera": "slow dolly-in",
        "sound_design": "silence, fabric rustle, distant wind",
        "color_grade": "cold moonlight blue, noir",
        "reference_ids": ["P07", "C01"],
    },
    {
        "id": "S09", "kind": "agnes", "start": 48.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "第一章", "narration": "邻居说，曾看到她与一个不明男子争吵。",
        "prompt": "Apartment hallway at night, female neighbor silhouette talking to police, "
                  "cold teal lighting, shadowy man in background, cinematic suspense, "
                  "no text, no gore, no blood",
        "purpose": "邻居证词，不明男子出现",
        "characters": ["C03", "C04", "C06"],
        "seed": 1979032509,
        "camera": "over-the-shoulder, rack focus",
        "sound_design": "neighbor speaking, footsteps, door closing",
        "color_grade": "cold teal, shadowy silhouette",
        "reference_ids": ["P08", "C03", "C04", "C06"],
    },
    {
        "id": "S10", "kind": "agnes", "start": 54.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "第一章", "narration": "还有“交通纠纷”等可疑点，但都没有形成定论。",
        "prompt": "Street scene at night, car taillights, traffic dispute atmosphere, "
                  "cold blue lighting, cinematic noir, mystery, no text, no gore",
        "purpose": "交通纠纷线索，模糊不清",
        "characters": ["C04"],
        "seed": 1979032510,
        "camera": "long shot, shallow depth",
        "sound_design": "car engine, horn, city noise",
        "color_grade": "cold blue, neon reflections",
        "reference_ids": ["P09"],
    },

    # ---------------- 第二章：博多湾残骸 (60-90s) ----------------
    {
        "id": "S11", "kind": "agnes", "start": 60.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "第二章", "narration": "3月15日，海岸发现一具臀部残骸。",
        "prompt": "Hakata Bay coastline at dawn, thick fog, cold teal lighting, "
                  "human remains fragment on beach discovered by civilian, cinematic suspense, "
                  "no text, no blood, no gore, abstract silhouette",
        "purpose": "海岸发现残骸，悬疑开篇",
        "characters": ["C05"],
        "seed": 1979032511,
        "camera": "wide shot, foggy atmosphere",
        "sound_design": "waves, fog horn, distant sirens",
        "color_grade": "cold foggy teal, desaturated",
        "reference_ids": ["P10", "C05"],
    },
    {
        "id": "S12", "kind": "agnes", "start": 66.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "第二章", "narration": "DNA鉴定确认，属于失踪的诸贺礼子。",
        "prompt": "Forensic laboratory, cold blue lighting, scientist with microscope, "
                  "DNA analysis atmosphere, cinematic composition, mystery, "
                  "no text, no gore, no blood",
        "purpose": "DNA鉴定确认身份",
        "characters": ["C08"],
        "seed": 1979032512,
        "camera": "slow push-in on lab equipment",
        "sound_design": "lab equipment hum, microscope, pen writing",
        "color_grade": "cold clinical blue, sterile",
        "reference_ids": ["P11", "C08"],
    },
    {
        "id": "S13", "kind": "agnes", "start": 72.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "第二章", "narration": "随后，遗体其他部位陆续在不同海域被发现。",
        "prompt": "Noko Island coastline, foggy sea, cold blue hour lighting, "
                  "lonely atmosphere, cinematic composition, mysterious, "
                  "no text, no gore, no blood",
        "purpose": "其他部位在不同海域发现",
        "characters": ["C05"],
        "seed": 1979032513,
        "camera": "long shot, misty",
        "sound_design": "waves, seagulls, wind",
        "color_grade": "cold blue, foggy",
        "reference_ids": ["P12"],
    },
    {
        "id": "S14", "kind": "agnes", "start": 78.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "第二章", "narration": "双臂装进垃圾袋，在竞艇场遮蔽壁旁被找到。",
        "prompt": "Fukuoka racecourse at night, artificial lights, garbage bag near retaining wall, "
                  "cold teal lighting, cinematic suspense, mystery, no text, no gore, no blood",
        "purpose": "双臂在竞艇场被发现",
        "characters": ["C05", "C06"],
        "seed": 1979032514,
        "camera": "medium shot, shallow depth",
        "sound_design": "racecourse ambient, distant crowd, plastic rustle",
        "color_grade": "cold teal, artificial light contrast",
        "reference_ids": ["P13", "C05", "C06"],
    },
    {
        "id": "S15", "kind": "agnes", "start": 84.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "第二章", "narration": "头部浮在海面，被男性作业员偶然发现。",
        "prompt": "Port dock at dawn, foggy water, head silhouette floating on surface, "
                  "cold blue lighting, worker discovering, cinematic noir, "
                  "no text, no blood, no gore, abstract",
        "purpose": "头部在港口被发现",
        "characters": ["C05"],
        "seed": 1979032515,
        "camera": "slow push-in on water",
        "sound_design": "water lapping, fog, worker footsteps",
        "color_grade": "cold dawn blue, misty",
        "reference_ids": ["P14", "C05"],
    },

    # ---------------- 第三章：肢解与分散 (90-120s) ----------------
    {
        "id": "S16", "kind": "agnes", "start": 90.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "第三章", "narration": "颈部被锐利刃器切断，切断面与躯干吻合。",
        "prompt": "Forensic autopsy laboratory, cold clinical lighting, doctor examining remains, "
                  "cinematic composition, mystery, no text, no gore, no blood, abstract silhouette",
        "purpose": "法医解剖，专业肢解手法",
        "characters": ["C08"],
        "seed": 1979032516,
        "camera": "medium shot, clinical",
        "sound_design": "lab equipment, metallic sounds, silence",
        "color_grade": "cold clinical blue, sterile",
        "reference_ids": ["P15", "C08"],
    },
    {
        "id": "S17", "kind": "agnes", "start": 96.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "第三章", "narration": "尸体腐败严重，死亡时间估计在发现前一两个月。",
        "prompt": "Time-lapse calendar pages flipping, decay atmosphere, cold teal lighting, "
                  "cinematic composition, mystery, no text, no gore, no blood",
        "purpose": "尸体腐败，时间推断",
        "characters": [],
        "seed": 1979032517,
        "camera": "macro, shallow depth",
        "sound_design": "calendar flipping, ticking clock, wind",
        "color_grade": "cold teal, desaturated",
        "reference_ids": ["P18"],
    },
    {
        "id": "S18", "kind": "agnes", "start": 102.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "第三章", "narration": "凶手把遗体分成多块，分散抛入博多湾。",
        "prompt": "Map of Hakata Bay with multiple drop points marked, cold blue lighting, "
                  "cinematic composition, investigative atmosphere, mystery, "
                  "no text, no gore, no blood",
        "purpose": "遗体分散抛弃地点",
        "characters": ["C07"],
        "seed": 1979032518,
        "camera": "slow zoom-in on map",
        "sound_design": "map rustle, pen marking, ambient",
        "color_grade": "cold blue, investigative",
        "reference_ids": ["P16"],
    },
    {
        "id": "S19", "kind": "agnes", "start": 108.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "第三章", "narration": "每个垃圾袋，装着一块无法拼合的谜团。",
        "prompt": "Black garbage bags stacked in shadow, cold teal lighting, "
                  "cinematic suspense, mystery, no text, no gore, no blood, abstract",
        "purpose": "垃圾袋装着残缺遗体",
        "characters": ["C07"],
        "seed": 1979032519,
        "camera": "slow dolly-in",
        "sound_design": "plastic rustle, silence, heartbeat",
        "color_grade": "deep shadow, cold teal",
        "reference_ids": ["P17"],
    },
    {
        "id": "S20", "kind": "agnes", "start": 114.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "第三章", "narration": "司法解剖，依然查不出死因。",
        "prompt": "Forensic doctor shaking head in laboratory, cold blue lighting, "
                  "cinematic composition, mystery, unresolved, no text, no gore, no blood",
        "purpose": "死因不明，无解",
        "characters": ["C08"],
        "seed": 1979032520,
        "camera": "medium shot, shallow depth",
        "sound_design": "lab ambient, sigh, pen dropping",
        "color_grade": "cold clinical blue, sterile",
        "reference_ids": ["P15", "C08"],
    },

    # ---------------- 第四章：手表与嫌疑 (120-150s) ----------------
    {
        "id": "S21", "kind": "agnes", "start": 120.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "第四章", "narration": "4月28日，一块手表被典当换钱。",
        "prompt": "Wristwatch close-up on wooden table, serial number visible, cold teal lighting, "
                  "cinematic composition, mystery, no text, no gore, no blood",
        "purpose": "手表线索出现",
        "characters": ["C01"],
        "seed": 1979032521,
        "camera": "macro, rack focus on serial number",
        "sound_design": "watch ticking, table tap, silence",
        "color_grade": "cold teal, metallic reflections",
        "reference_ids": ["P19", "C01"],
    },
    {
        "id": "S22", "kind": "agnes", "start": 126.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "第四章", "narration": "一个三十多岁的打工男子，因另一起盗窃案被捕。",
        "prompt": "Male suspect silhouette in shadow, police station background, cold blue lighting, "
                  "cinematic noir, mystery, no text, no gore, no blood, face obscured",
        "purpose": "嫌疑人被捕，但身份不明",
        "characters": ["C04", "C06"],
        "seed": 1979032522,
        "camera": "low angle, shadowy",
        "sound_design": "police radio, handcuffs, footsteps",
        "color_grade": "cold blue, high contrast shadow",
        "reference_ids": ["P20", "C04", "C06"],
    },
    {
        "id": "S23", "kind": "agnes", "start": 132.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "第四章", "narration": "他说，手表是“捡来的”。",
        "prompt": "Interrogation room, cold fluorescent lighting, suspect speaking, "
                  "cinematic composition, mystery, no text, no gore, no blood",
        "purpose": "嫌疑人辩解，手表来源不明",
        "characters": ["C04", "C06"],
        "seed": 1979032523,
        "camera": "over-the-shoulder, two-shot",
        "sound_design": "interrogation room ambient, speaking, chair creak",
        "color_grade": "cold fluorescent, sterile",
        "reference_ids": ["P21", "C04", "C06"],
    },
    {
        "id": "S24", "kind": "agnes", "start": 138.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "第四章", "narration": "但手表序列号，属于诸贺礼子。",
        "prompt": "Watch serial number close-up, magnifying glass, cold teal lighting, "
                  "cinematic composition, investigative, mystery, no text, no gore, no blood",
        "purpose": "序列号匹配受害者",
        "characters": ["C01", "C06"],
        "seed": 1979032524,
        "camera": "extreme close-up, rack focus",
        "sound_design": "magnifying glass, watch ticking, pen writing",
        "color_grade": "cold teal, metallic",
        "reference_ids": ["P22", "C01", "C06"],
    },
    {
        "id": "S25", "kind": "agnes", "start": 144.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "第四章", "narration": "然而，这条线索，没有锁定分尸案的凶手。",
        "prompt": "Case file folder closing, cold blue lighting, police desk, "
                  "cinematic composition, mystery, unresolved, no text, no gore, no blood",
        "purpose": "线索未闭环，凶手未落网",
        "characters": ["C06"],
        "seed": 1979032525,
        "camera": "slow push-in on folder",
        "sound_design": "folder closing, stamp, silence",
        "color_grade": "cold blue, bureaucratic",
        "reference_ids": ["P23", "C06"],
    },

    # ---------------- 尾声：悬案未破 (150-180s) ----------------
    {
        "id": "S26", "kind": "agnes", "start": 150.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "尾声", "narration": "事发十二年，案件至今未破。",
        "prompt": "Calendar pages flipping rapidly, years passing, cold teal lighting, "
                  "cinematic composition, time passage, mystery, no text, no gore, no blood",
        "purpose": "十二年时间流逝",
        "characters": [],
        "seed": 1979032526,
        "camera": "macro, time-lapse",
        "sound_design": "calendar flipping fast, ticking clock, wind",
        "color_grade": "cold teal, desaturated",
        "reference_ids": ["P24"],
    },
    {
        "id": "S27", "kind": "agnes", "start": 156.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "尾声", "narration": "凶手是谁？第一现场在哪里？",
        "prompt": "Hakata Bay empty shoreline at night, cold blue lighting, fog, "
                  "cinematic composition, lonely, mysterious, unresolved, "
                  "no text, no gore, no blood",
        "purpose": "博多湾空镜头，悬念",
        "characters": [],
        "seed": 1979032527,
        "camera": "slow pan across empty shore",
        "sound_design": "waves, fog horn, silence",
        "color_grade": "cold blue, foggy",
        "reference_ids": ["P25"],
    },
    {
        "id": "S28", "kind": "agnes", "start": 162.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "尾声", "narration": "一个活生生的人，就这样消失在深夜。",
        "prompt": "Old photograph of young Japanese woman, warm amber lighting, "
                  "cinematic composition, nostalgic, mysterious, no text, no gore, no blood",
        "purpose": "受害者生前照片，暖色对比",
        "characters": ["C01"],
        "seed": 1979032528,
        "camera": "slow zoom-in on photo",
        "sound_design": "photo paper rustle, nostalgic music box, silence",
        "color_grade": "warm amber, nostalgic",
        "reference_ids": ["P26", "C01"],
    },
    {
        "id": "S29", "kind": "agnes", "start": 168.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "尾声", "narration": "无血，无声，无解。",
        "prompt": "Dark room, single cold blue light source, mysterious silhouette, "
                  "cinematic noir, suspense, unresolved, no text, no gore, no blood",
        "purpose": "无血无声无解，核心主题",
        "characters": ["C07"],
        "seed": 1979032529,
        "camera": "slow dolly-in on shadow",
        "sound_design": "heartbeat, silence, distant wind",
        "color_grade": "deep shadow, cold blue, high contrast",
        "reference_ids": ["P27", "C07"],
    },
    {
        "id": "S30", "kind": "agnes", "start": 174.0, "duration": 6, "seconds": 6,
        "aspect": "16:9", "source_size": "720P",
        "narration_id": "尾声", "narration": "凶手，至今逍遥法外。",
        "prompt": "Black screen, faint shadow silhouette in distance, cold blue lighting, "
                  "cinematic noir, mystery, unresolved ending, no text, no gore, no blood",
        "purpose": "黑屏结尾，凶手逍遥",
        "characters": ["C07"],
        "seed": 1979032530,
        "camera": "static, slow fade to black",
        "sound_design": "silence, faint footsteps fading",
        "color_grade": "pure black, cold blue edge",
        "reference_ids": ["P28", "C07"],
    },
]

# ---------- 章节边界 ----------
CHAPTER_BOUNDS = [
    (0, 30, "序章"),
    (30, 60, "第一章"),
    (60, 90, "第二章"),
    (90, 120, "第三章"),
    (120, 150, "第四章"),
    (150, 180, "尾声"),
]

# ---------- 钩子 ----------
HOOKS = {
    "H1": "2010年3月5日，福冈市，一名32岁女职员下班后失踪。",
    "H2": "警方搜查她的公寓，没有打斗，没有流血，无血无声。",
    "H3": "3月15日，博多湾海岸发现一具臀部残骸，DNA确认为诸贺礼子。",
    "H4": "遗体被肢解成多块，分散抛入博多湾不同海域，死因不明。",
    "H5": "一块手表被典当，嫌疑人被捕却辩称“捡来的”，线索未闭环。",
    "H6": "事发十二年，案件至今未破，凶手逍遥法外。",
    "CTA": "点赞关注，更多未解悬案持续更新。",
}

# ---------- 金色注释 ----------
EXPLAINERS = {
    "E1": {"t": 5.0, "text": "受害者：诸贺礼子，32岁，药品公司女职员", "color": "gold"},
    "E2": {"t": 35.0, "text": "公寓无打斗痕迹，无血无声", "color": "gold"},
    "E3": {"t": 65.0, "text": "博多湾，残骸分散多地", "color": "gold"},
    "E4": {"t": 95.0, "text": "专业肢解，死因不明", "color": "gold"},
    "E5": {"t": 125.0, "text": "手表线索，嫌疑人未落网", "color": "gold"},
    "E6": {"t": 155.0, "text": "十二年悬案，至今未破", "color": "gold"},
}

# ---------- 片尾与封面 ----------
PRESENTATION_TEXTS = {
    "cover_title": "不可能的作案现场",
    "cover_subtitle": "日本福冈OL分尸悬案 · 三分钟悬疑动画",
    "cover_text": "无血，无声，无解 · 凶手至今逍遥",
    "end_title": "福冈OL分尸悬案",
    "end_subtitle": "十二年未破 · 凶手成谜",
    "publish_title": "【X档案员】不可能的作案现场：日本福冈女白领悬案，三分钟悬疑动画",
    "publish_copy": "2010年3月5日，福冈药品公司女职员诸贺礼子下班后失踪。遗体被肢解分散抛入博多湾，公寓无血无声，死因不明。事发十二年，凶手至今逍遥法外。#悬疑案件 #日本冷案 #福冈分尸案 #未解之谜 #三分钟动画",
}

# ---------- 旁白规格 ----------
NARRATION_SPEC = {
    "voice_id": "edge-yunjian",
    "voice": "zh-CN-YunjianNeural",
    "language": "zh-CN",
    "rate": "-8%",
    "gender": "masculine",
    "use_case": "narration",
    "description": "中文男性旁白，低沉磁性，适合悬疑纪录片",
    "total_chars": sum(len(r["narration"]) for r in ROWS),
}

# ---------- 验证 ----------
TARGET_DURATION = 180.0
TARGET_FPS = 24
TARGET_RESOLUTION = "1920x1080"
TARGET_SHOTS = 30


# ---------- 生成 story.json ----------
def build_story():
    shots = []
    for r in ROWS:
        shots.append({
            "id": r["id"],
            "kind": r["kind"],
            "start": r["start"],
            "duration": r["duration"],
            "seconds": r["seconds"],
            "aspect": r["aspect"],
            "source_size": r["source_size"],
            "narration_id": r["narration_id"],
            "narration": r["narration"],
            "prompt": r["prompt"],
            "purpose": r["purpose"],
            "characters": r["characters"],
            "seed": r["seed"],
            "camera": r["camera"],
            "sound_design": r["sound_design"],
            "color_grade": r["color_grade"],
            "reference_ids": "+".join(r["reference_ids"]),
        })

    story = {
        "title": TITLE,
        "branch": BRANCH,
        "film_name": FILM_NAME,
        "model": MODEL,
        "source_size": SOURCE_SIZE,
        "target_duration": TARGET_DURATION,
        "target_fps": TARGET_FPS,
        "target_resolution": TARGET_RESOLUTION,
        "target_shots": TARGET_SHOTS,
        "width": WIDTH,
        "height": HEIGHT,
        "fps": FPS,
        "style": STYLE,
        "style_rumor_prefix": STYLE_RUMOR_PREFIX,
        "negative_prompt": NEGATIVE,
        "style_prefix": STYLE,
        "sfx_only": True,
        "narration_spec": NARRATION_SPEC,
        "chapter_bounds": CHAPTER_BOUNDS,
        "chapters": CHAPTERS,
        "hooks": HOOKS,
        "explainers": EXPLAINERS,
        "presentation_texts": PRESENTATION_TEXTS,
        "presentation": PRESENTATION,
        "reference_designs": REFERENCE_DESIGNS,
        "character_reference_ids": {f"C{i:02d}": f"C{i:02d}" for i in range(1, 9)},
        "characters": CHARACTERS,
        "reference_images": {},
        "reference_revision": None,
        "shots": shots,
    }
    return story


if __name__ == "__main__":
    import json, os
    HERE = os.path.dirname(os.path.abspath(__file__))
    story = build_story()

    # 写 story.json（流水线核心数据文件）
    out = os.path.join(HERE, "story.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(story, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"Wrote story.json: {len(story['shots'])} shots / {story['target_duration']}s / "
          f"narration chars={story['narration_spec']['total_chars']}")

    # 生成 screenplay.md 和 抖音脚本.md（与 engine/build_story.py 格式一致，供 CI 一致性校验）
    def ts(sec):
        return f"{int(sec) // 60:02d}:{int(sec) % 60:02d}"

    rows = [
        f"# {TITLE}", "",
        "抖音横屏｜1920×1080｜16:9｜24fps｜180秒｜30个Agnes Video 2.5 Flash动画片段｜无BGM。",
        "", "| 镜头 / 时间 | 旁白 | 画面与运镜 | 参考图 | 音效/环境声备注 |", "|---|---|---|---|---|",
    ]
    for r in ROWS:
        end = r["start"] + r["duration"]
        scene_refs = "+".join(x for x in r["reference_ids"] if x.startswith("P"))
        char_refs = "+".join(x for x in r["reference_ids"] if x.startswith("C"))
        ref_line = f"{scene_refs} + {char_refs}" if char_refs else scene_refs
        if not ref_line:
            ref_line = "无参考图"
        visual = f"{r['prompt']}（{r['camera']}；{r['color_grade']}）"
        rows.append(
            f"| {r['id']} / {ts(r['start'])}–{ts(end)} | {r['narration']} | {visual} | {ref_line} | {r['sound_design']} |"
        )

    # 钩子与解释字幕
    rows += [
        "", "## H1–H9 钩子与解释字幕", "",
        "钩子字幕：白字黑边、大字、居中偏下，每条严格 2 秒；解释字幕：金色小字，画面中间偏下，只补充可核实事实。",
        "", "| 钩子 | 时间 | 大字字幕 | 对应解释时间 / 金字 |", "|---|---:|---|---|",
    ]
    PRESENTATION = story["presentation"]

    def stamp(seconds):
        minutes, rest = divmod(float(seconds), 60)
        return f"{int(minutes):02d}:{rest:05.2f}"

    for hook in PRESENTATION["hooks"]:
        explainer = min(PRESENTATION["explainers"], key=lambda item: abs(float(item["end"]) - float(hook["end"])))
        explanation = f"{stamp(explainer['start'])}–{stamp(explainer['end'])} / {explainer['text']}"
        rows.append(f"| {hook['id']} | {stamp(hook['start'])}–{stamp(hook['end'])} | {hook['text']} | {explanation} |")
    rows += ["", "## 事实与安全口径", "",
             "- 人物均为虚构演员式形象；片头与全片常驻“AI动画情景重现 · 非真实影像”。",
             "- 施害过程不展示；不展示遗体、血迹、绑缚、窒息过程或性相关细节。",
             "- 每个钩子有对应解释字幕；常规字幕白色黑边、关键词金色放大，均后期制作。",
             ""]
    screenplay = "\n".join(rows) + "\n"
    with open(os.path.join(HERE, "screenplay.md"), "w", encoding="utf-8") as f:
        f.write(screenplay)
    with open(os.path.join(HERE, "抖音脚本.md"), "w", encoding="utf-8") as f:
        f.write(screenplay)
    print(f"Wrote screenplay.md / 抖音脚本.md: {len(ROWS)} shots")

    # 生成 抖音发布文案.md
    publish = "\n".join([
        f"# {PRESENTATION['publish_title']}", "",
        "## 抖音标题", "", PRESENTATION["publish_title"], "",
        "## 简短介绍", "",
        "2010年3月5日，福冈药品公司女职员诸贺礼子下班后失踪。遗体被肢解分散抛入博多湾，公寓无血无声，死因不明。事发十二年，凶手至今逍遥法外。AI动画情景重现，非真实影像。",
        "", "## 提问读者一句话", "", "如果你是她的亲友，第几天会发现不对劲？", "",
        "## 话题", "", PRESENTATION["hashtags"], "",
        "## 片尾", f"{PRESENTATION['end_title']}｜{PRESENTATION['end_subtitle']}",
    ]) + "\n"
    with open(os.path.join(HERE, "抖音发布文案.md"), "w", encoding="utf-8") as f:
        f.write(publish)
    print(f"Wrote 抖音发布文案.md")