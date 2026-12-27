#!/usr/bin/env python3
"""《Morgan Bauer案：失踪七年，谁打破了沉默？》—— 唯一内容源：解说词、30 镜分镜、参考图、钩子/注释、发布文案。

这是这部片子**唯一需要动脑写的文件**（模板来自 production/templates/build_story.py，
流水线出处是 production/shanghai_freezer_case/build_story.py —— 一部出片、换声、重渲都跑完的成片）。

用法::

    python3 production/morgan_bauer2016/build_story.py            # 写 story.json + screenplay.md + 抖音脚本.md + 抖音发布文案.md

写法规则（都是前作踩出来的，别省）：

- 30 镜 × 6 秒规划网格，时间轴由本文件的 ROWS 顺序自动累加，合计必须正好 180 秒（结尾校验会卡）；
  时长只能是 2–13 秒的整数。每镜一句解说，TTS 一镜一条，字幕与音频逐字一致。
- 解说要有电影感：前 3 秒 = 反常事实 + 强视觉画面（禁静态 UI/波形/纯文字开场、禁绕弯设问）；
  中段每 20–30 秒一个信息钩子；结尾 8 秒 = 金句 → 互动提问 → 落版；记忆锚点数字 ≥ 5 次强调；
  单句 ≤ 屏显一行（≤16 字），关键词加粗放大。详见 `新题目开工手册.md` §3.1 / §10。
- 数字一律写成中文读法（"二零一六年十月十七日""年仅三十二岁"），TTS 和字幕才一致。
- 不写血腥/侵害过程的具体描写（TTS 审核会拒，红线也不允许）。
- STYLE 在每个提示词最前、NEGATIVE 在最后，generate.py 自动拼接；角色锚点原文插入对应镜头。
  提示词钉死"唯一场景"（去 AI 味：纪实感场景/背影侧脸/无唯美空镜），否定词对视频模型基本没用，
  想去掉某样东西就别给它出现的空间。画面按纪实感写法补手法：强明暗对比/浅景深/升格/暖冷对立。
- 参考图：每镜 __ 张（Agnes 2.5 Flash reference 模式 1–5 张），按 reference/approvals.json 登记；
  没有批准参考图，--validate 直接报错（这是设计：先开造型/场景参考，再烧视频额度）。
- 钩子 H1..Hn：白字黑边、居中偏下（MarginV=275）、每条严格 2 秒；金色注释 MarginV=200，只补可核实事实。
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "Morgan Bauer案：失踪七年，谁打破了沉默？"
BRANCH = "arena/315d3a6a-desktop-tutorial"
FILM_NAME = "Morgan Bauer案_失踪七年，谁打破了沉默？_三分钟_带声音.mp4"

# 全片统一的纪实动画质感。所有人物为不可识别的虚构演绎，不以AI肖像冒充真实人物。
STYLE = (
    "【STYLE】观察式真实案件纪录片情景重现，时间与地点为2016至2026年美国南达科他州、亚特兰大及佐治亚州波特代尔；"
    "像当地新闻摄影师在现场克制记录，不像广告、MV、剧情片海报或精致AI概念图；使用普通室内灯、路灯、窗光等现场可用光，"
    "保留轻微手持呼吸、构图不完全对称、前景偶尔遮挡、自然曝光起伏、房间与街道真实使用痕迹；"
    "皮肤、头发、布料与建筑材质自然真实，不过度磨皮、锐化、虚化或美化；少量自然景深，避免夸张光晕、雾、霓虹和滤镜；"
    "冷暖变化来自真实光源与地点，不套统一青橙滤镜；所有人物为原创虚构演员式示意，不模仿、不冒充真实当事人；"
    "16:9横画幅，底部字幕安全区；仅呈现单一连续场景与简单可信动作，不出现可读文字、品牌、真实地址或伤害过程。"
)
NEGATIVE = (
    "【NEGATIVE】血腥，遗体，尸体，肢解，焚烧，窒息过程，性暴力，伤口，凶器，犯罪过程，"
    "真人肖像复刻，真实姓名文字，警方徽章，品牌，门牌号，可读手机屏幕，伪文字，水印，字幕，"
    "卡通，动漫，Q版，塑料皮肤，蜡像脸，过度磨皮，完美对称摆拍，时尚大片，广告布光，MV霓虹，"
    "过度饱和，戏剧化光晕，体积雾，镜头光斑，夸张散景，过度锐化，过度浅景深，畸形手指，多余肢体，"
    "面部崩坏，凝视镜头，表情夸张，肢体抽搐，漂浮运镜，穿墙镜头，不可能的身体动作，物体变形，"
    "闪烁，画面融化，场景跳变，跨场景转场，慢动作，延时摄影，竖屏，黑边，静态照片加推拉，幻灯片，拼版。"
)

# 核心人物只用虚构、不可识别的外形锚点；配角（同事、陪审员、律师、警员）用普通背影示意。
CHARACTERS: dict[str, str] = {
    "MORGAN": "【C01锚点】虚构演员式角色示意，十九岁成年女性，棕色及肩发、旧蓝牛仔外套、朴素日常穿着，眼神沉静；不得模仿真实肖像或暗示AI画面是真人影像",
    "SHERRI": "【C02锚点】虚构演员式角色示意，中年母亲，棕灰发、深色冬衣、手持空白寻人传单，神情疲惫而坚毅；不还原真实人物",
    "KATELYN": "【C03锚点】虚构演员式角色示意，年轻成年女性，深色头发束起、深色日常外套，表情克制；不做邪恶化或哥特化，不还原真实人物",
    "WARREN": "【C04锚点】虚构演员式角色示意，年轻成年男性，短深发、炭灰夹克、神情克制；不还原真实人物肖像",
    "DAVID": "【C05锚点】虚构演员式角色示意，成年男性，浅棕短发、轻微胡茬、普通工作夹克，神情沉静；不还原真实人物",
    "INVESTIGATOR": "【C06锚点】虚构演员式角色示意，中年女性调查员，短深发、便装、无警徽无标识，专注查看地图；不还原真实人物"
}
CHARACTER_SEEDS: dict[str, int] = {
    "MORGAN": 20260201, "SHERRI": 20260202, "KATELYN": 20260203,
    "WARREN": 20260204, "DAVID": 20260205, "INVESTIGATOR": 20260206,
}
CHARACTER_REFERENCE_IDS: dict[str, str] = {
    "MORGAN": "C01", "SHERRI": "C02", "KATELYN": "C03",
    "WARREN": "C04", "DAVID": "C05", "INVESTIGATOR": "C06",
}

# duration, narration, visual beat, design references, character roles, camera, sound, color
ROWS = [
    (6, "十九岁来到大城，很快就失去了联系。", "亚特兰大清晨街口，年轻女性背着旧行李独自走向公交站，远处车流掠过。", "S02+P01", ["MORGAN"], "肩扛后方跟拍，按步行速度保持距离", "清晨车流、行李轮声", "冷青"),
    (6, "摩根·鲍尔离开南达科他，想在亚特兰大重新开始。", "南达科他冬末小镇，年轻女性登上一辆开往机场的车，玻璃映出雪后街景。", "S01+P01", ["MORGAN"], "车窗外平移", "风声、车门轻响", "灰蓝"),
    (6, "二零一六年二月，她抵达大城；临时住处却很快落空。", "简朴汽车旅馆房间，年轻女性把行李放在床边，窗外霓虹虚焦。", "S02+P01", ["MORGAN"], "门口缓慢推入", "行李落地、空调低鸣", "冷暖交界"),
    (6, "母亲雪莉记得，女儿平时总会联系家人和好友。", "母亲在家中餐桌旁看着安静的手机，翻看一张母女旧合影但不露清晰面孔。", "S01+P01", ["SHERRI"], "桌面侧移至背影", "手机轻振后归于安静", "暖灰"),
    (6, "旅馆、临时工作、陌生街区，她想办法撑过每一天。", "年轻女性走过亚特兰大人行道，手里攥着折起的公交线路纸，街灯渐亮。", "S02+P01", ["MORGAN"], "肩扛侧后方跟拍，速度自然不超越人物", "脚步、远处公交声", "蓝紫"),
    (6, "她在俱乐部工作；家人则追着每一条可能的消息。", "无招牌的夜间演出场所后巷，年轻女性穿普通外套走出员工门，镜头只拍背影。", "S02+P01", ["MORGAN"], "门内向外跟拍", "门轴、城市夜声", "暗紫"),
    (6, "二月二十五日前后，同事最后记得她来过工作地点。", "同事在空荡更衣走廊回望一扇关上的门，年轻女性背影已走远。", "S02", ["MORGAN"], "走廊尽头固定观察，带轻微手持呼吸", "门合拢、低声环境音", "冷紫"),
    (6, "社交账号月底仍有痕迹，电话却渐渐沉默下来。", "手机屏幕保持无字光块，母亲的手反复拨号，窗外夜色映在玻璃上。", "S02+P01", ["SHERRI"], "手机微距拉至人物侧影", "拨号提示后静音", "深蓝"),
    (6, "雪莉带着传单赶到亚特兰大，沿街寻找女儿。", "母亲与一位成年家人走过社区街道，递出空白寻人传单，画面不出现文字。", "S02+P02", ["SHERRI"], "手持稳定跟拍", "纸张摩擦、风声", "冷灰"),
    (6, "她不肯放弃：失联不像女儿平常的样子。", "母亲站在公交站边查看一张不含照片细节的传单，街上行人匆匆经过。", "S02+P02", ["SHERRI"], "肩后跟随至侧面停下，不环绕人物", "城市底噪、纸页轻响", "蓝灰"),
    (6, "警方手里只剩零散线索；摩根仍没有被找到。", "空荡的调查办公室，地图上只贴无字便签，调查员对照文件与时间线。", "S04+P03", ["INVESTIGATOR"], "调查员肩后中景，轻微侧移", "纸张翻动、挂钟声", "冷白"),
    (6, "最后一次见面、最后一条动态，哪一刻才是真正终点？", "一段普通河岸人行道，树叶被风吹动，一辆车从远处经过，长椅上留着雨水，不出现象征性道具。", "S03+P01", [], "肩扛跟随步道轻移", "河风、树叶声、远处车声", "自然暮色灰蓝"),
    (6, "调查后来聚焦两名相识者：凯特琳·戈布尔与乔纳森·沃伦。", "普通演出场所的后门外，两名年轻成年人各自站在巷口不同位置，一人整理外套、一人看向街边；路人经过，不对视、不作犯罪化造型。", "S02", ["KATELYN", "WARREN"], "肩扛中景缓慢横移，不切镜", "远处车辆、门响、人声底噪", "现场路灯自然色"),
    (6, "检方称，他们与摩根相识，并把她带到波特代尔一处住宅。", "波特代尔普通住宅外景，两位年轻人走在前方，摩根跟在稍远处；镜头停在门外。", "S03", ["MORGAN", "KATELYN", "WARREN"], "街对面保持距离跟拍，轻微手持", "脚步、河岸夜风", "冷青"),
    (6, "但案件没有立刻揭开；失踪案在沉默中停滞了七年。", "波特代尔一条普通住宅街的连贯实景，树叶轻晃，一辆旧轿车驶过，远处居民开门进屋；不表现跨年或时间跳变。", "S03", [], "街对面肩扛观察，轻微横移", "风声、轮胎经过、远处关门声", "阴天自然灰色"),
    (6, "二零二三年，调查人员重返波特代尔，重新搜查房产。", "阴天住宅外，一名调查员沿院子边缘查看地面并与同事简短交谈；画面不出现挖掘、遗骸或未公开证物。", "S03+P03", ["INVESTIGATOR"], "街边肩扛远中景轻移", "脚步、低声交谈、风声", "现场阴天自然光"),
    (6, "搜寻中发现摩根的遗骸，失踪调查出现重大突破。", "搜索区域边缘，一名调查员停下脚步，在纸本记录表上写下勘查备注；画面只见现场工作人员和封存文件，不出现遗骸或未公开证物。", "S03+P03", ["INVESTIGATOR"], "远中景肩后跟拍，不切换景别", "脚步停下、纸笔声、风声", "现场阴天自然光"),
    (6, "一位曾与戈布尔结婚的证人，后来选择开口。", "成年男性坐在律师办公室外的走廊，手里攥着文件夹，迟疑后起身走向门。", "S04+P03", ["DAVID"], "走廊纵深缓推", "椅脚轻响、门外脚步", "暗灰"),
    (6, "前夫大卫作证称，凯特琳曾向他透露参与处理遗体。", "法庭证人席上一位男性侧影作证，法官与律师仅为虚焦轮廓，无可读文件。", "S04+P03", ["DAVID"], "证人席侧移", "法庭混响、纸张翻动", "冷白"),
    (6, "调查人员重整线索，搜寻重心转向波特代尔。", "办公室桌边，一名调查员用手指核对摊开的普通道路地图，再把笔记放在地图旁；地址与文字均不可读，不离开这个房间。", "S03+P03", ["INVESTIGATOR"], "肩后中景缓慢侧移", "纸张摩擦、铅笔轻点、室内底噪", "办公室原有冷白灯"),
    (6, "沃伦在二零二四年认罪，获判终身监禁，不得假释。", "普通县法院审理结束后的空法庭，一位书记员收起文件、关上桌灯，木椅和法官席保持在同一真实空间，不出现监狱或被告画面。", "S04+P03", [], "从侧后方肩扛缓慢退出法庭", "纸张收拢、桌灯开关、房间底噪", "法院现场自然光"),
    (6, "凯特琳的辩方说，杀人者是沃伦，她因害怕而沉默。", "辩方律师与女被告坐在法庭桌旁低声交谈，只见侧影，镜头不作邪恶暗示。", "S04", ["KATELYN"], "桌边缓慢横移", "法庭底噪、翻页声", "中性冷白"),
    (6, "辩方承认她协助处理遗体，却否认她参与杀人。", "法庭辩方桌边，律师在一页不可读的纸上做手势说明，被告与律师同框，陪审席在后方保持自然清晰，不出现特写切换。", "S04+P03", ["KATELYN"], "固定肩后中景，轻微手持", "纸张轻响、法庭空调声", "法院原有冷白光"),
    (6, "检方则称，两人共同计划；陪审团必须判断证据。", "检方律师站在讲台前陈述，陪审员背影认真倾听，屏幕不显示文字。", "S04", [], "讲台侧面缓推", "法庭混响、木桌轻响", "冷白"),
    (6, "两套说法、证人证词与旧线索，终于汇进同一间法庭。", "法庭门外，母亲与家人安静并肩坐着；门内传来模糊庭审声。", "S04", ["SHERRI"], "走廊缓慢横移至门", "脚步停下、门内回声", "蓝灰"),
    (6, "二零二六年八月，陪审团裁定凯特琳多项罪名成立。", "空法庭中法官宣读判决，陪审员背影静止，律师和家属保持克制。", "S04", ["KATELYN"], "缓慢推进至法官席", "纸页声、法庭静默", "冷白"),
    (6, "判决之后，摩根的家人向法庭讲述这段等待的重量。", "母亲在家属席轻轻握住另一位家人的手，律师与法官保持远景。", "S04", ["SHERRI"], "近景停留后缓退", "法庭回声、深呼吸", "暖灰"),
    (6, "九月一日，戈布尔被判终身监禁，不得假释。", "法庭外的台阶空镜，家人离开画面，记者只以虚焦背影出现。", "S04", ["KATELYN"], "台阶侧面固定观察，记者与家属自然经过", "风声、远处快门", "冷灰"),
    (6, "案件有了判决，摩根仍不只是卷宗里的一个名字。", "母亲把一张旧照片放回盒中，镜头不展示照片正脸，只停在手与盒沿。", "S01+P02", ["SHERRI", "MORGAN"], "桌边手持中近景，轻微侧移", "纸盒合拢、室内静音", "柔暖灰"),
    (6, "当关键线索来自亲密关系，你会怎样判断证词与真相？", "法庭走廊尽头的门缓缓合上，镜头停在空椅与晨光之间，留下安静余韵。", "S04", [], "缓慢后拉定格前微动", "门声、低风声", "冷暖交界"),
]

# 章节边界（start 秒, end 秒, 章名）。TODO：按解说节奏重切；章内镜头自动归章。
CHAPTER_BOUNDS = [
    (0, 30, "从家乡出发"),
    (30, 60, "联系中断"),
    (60, 90, "七年沉默"),
    (90, 120, "线索转向"),
    (120, 150, "法庭对峙"),
    (150, 180, "裁决之后"),
]

SEED_OVERRIDES: dict[int, int] = {
    # 个别镜头对种子重新抽样时登记：3: 20261020,
}
AUTO_RETRY_SEEDS_PATH = HERE / "qa" / "auto-retry-seeds.json"

# 9个两秒钩子，节奏从失踪推进到庭审裁决，不用暴力画面制造惊吓。
HOOKS = [
    {"id":"H1","start":0.0,"end":2.0,"text":"十九岁，新生活","style":"big_white_black_outline"},
    {"id":"H2","start":24.0,"end":26.0,"text":"最后踪迹","style":"big_white_black_outline"},
    {"id":"H3","start":48.0,"end":50.0,"text":"失联七年","style":"big_white_black_outline"},
    {"id":"H4","start":66.0,"end":68.0,"text":"谁先开口？","style":"big_white_black_outline"},
    {"id":"H5","start":90.0,"end":92.0,"text":"搜查重启","style":"big_white_black_outline"},
    {"id":"H6","start":108.0,"end":110.0,"text":"证词出现","style":"big_white_black_outline"},
    {"id":"H7","start":126.0,"end":128.0,"text":"两套说法","style":"big_white_black_outline"},
    {"id":"H8","start":150.0,"end":152.0,"text":"陪审团裁决","style":"big_white_black_outline"},
    {"id":"H9","start":168.0,"end":170.0,"text":"她不只是案名","style":"big_white_black_outline"},
]
EXPLAINERS = [
    {"start":3.0,"end":5.7,"text":"摩根十九岁 · 二零一六年抵达亚特兰大","color":"gold"},
    {"start":42.0,"end":44.8,"text":"家人称失联不符合她平日习惯","color":"gold"},
    {"start":96.0,"end":98.8,"text":"二零二三年 · 波特代尔","color":"gold"},
    {"start":126.0,"end":128.8,"text":"检方与辩方提出不同版本","color":"gold"},
    {"start":156.0,"end":158.8,"text":"沃伦：二零二四年认罪","color":"gold"},
    {"start":162.0,"end":164.8,"text":"戈布尔：二零二六年陪审团定罪","color":"gold"},
]
HIGHLIGHT_PHRASES = ["十九岁", "二月二十五日", "七年", "二零二三年", "二零二四年认罪", "两套说法", "不得假释"]


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def build() -> dict:
    retry_seeds = json.loads(AUTO_RETRY_SEEDS_PATH.read_text(encoding="utf-8")) if AUTO_RETRY_SEEDS_PATH.is_file() else {}
    cursor = 0.0
    shots = []
    for index, row in enumerate(ROWS, 1):
        duration, narration, visual, refs, roles, camera, sound, grade = row
        sid = f"S{index:02d}"
        start = cursor
        cursor += duration
        chapter = next(
            f"N{i:02d}" for i, (lo, hi, _) in enumerate(CHAPTER_BOUNDS, 1)
            if lo <= start < hi
        )
        prompt = (
            f"{visual} 这是一个六秒不间断的现场纪录片式镜头，只在上述单一地点发生一个可信动作；"
            "人物像被摄影师偶然观察到，不看镜头、不摆拍、不走秀，动作克制自然；保留房间和街道的使用痕迹、轻微杂乱、"
            "自然光源与不均匀曝光，不做广告式美化。摄影机运镜：" + camera + "；"
            "摄影机有轻微真实手持呼吸和惯性，不漂浮、不穿越物体、不突然环绕或变焦；构图不必完美居中，"
            "可让门框、车窗等真实前景自然遮挡一部分画面；16:9横屏，底部字幕安全区保持低干扰。"
            "镜头内不切换地点、不做延时、季节跳变、蒙太奇或生成式变形；不要任何可读文字、标签、时间戳、招牌或品牌。"
        )
        shots.append({
            "id": sid, "kind": "agnes", "start": start, "duration": duration,
            "seconds": duration, "aspect": "16:9", "source_size": "720P",
            "narration_id": chapter, "narration": narration,
            "prompt": prompt, "purpose": visual, "characters": roles,
            "seed": SEED_OVERRIDES.get(index, retry_seeds.get(sid, 20260101 + index)),
            "camera": camera, "sound_design": sound,
            "color_grade": grade, "reference_ids": refs,
            "transition_in": "剪辑硬切进入当前实景；不做生成式变形、溶解或光效",
            "transition_out": "剪辑硬切离开当前实景；镜头内保持单一地点与自然环境微动",
        })
    if len(shots) != 30 or abs(cursor - 180) > 1e-6:
        raise AssertionError(f"Expected 30 shots / 180s, got {len(shots)} / {cursor}s")

    chapters = []
    for i, (start, end, name) in enumerate(CHAPTER_BOUNDS, 1):
        text = "".join(s["narration"] for s in shots if start <= s["start"] < end)
        chapters.append({"id": f"N{i:02d}", "title": name, "start": start,
                         "duration": end - start, "text": text})

    approvals_path = HERE / "reference" / "approvals.json"
    approvals = json.loads(approvals_path.read_text(encoding="utf-8")) if approvals_path.exists() else {"assets": {}}
    ref_images = []
    for asset_id, record in approvals.get("assets", {}).items():
        path = HERE / record.get("file", "")
        if record.get("status") == "approved" and path.is_file() and digest(path) == record.get("sha256"):
            ref_images.append({"id": asset_id, **record})
    revision_path = HERE / "reference" / "revision.txt"
    revision = revision_path.read_text(encoding="utf-8").strip() if revision_path.exists() else ""
    voice_path = HERE / "audio" / "voice.json"
    voice = json.loads(voice_path.read_text(encoding="utf-8")) if voice_path.exists() else {}
    voice_id = voice.get("voice_id") or "pending_voice_selection"

    presentation = {
        "onscreen_label": "AI动画情景重现 · 非真实影像",
        "highlight_phrases": HIGHLIGHT_PHRASES,
        "hooks": HOOKS,
        "explainers": EXPLAINERS,
        "end_title": "Morgan Bauer案",
        "end_subtitle": "失踪七年 · 沉默被打破",
        "title_start": 174.6,
        "title_end": 179.5,
        "cover_text": "失踪七年",
        "cover_concept": "成年女性背影、空旷城市街道与法庭门廊的双重剪影；不出现遗体、凶器或真实人物肖像。成片封面只用本片已生成视频截图。",
        "publish_title": "十九岁女孩失踪七年，谁打破了沉默？｜Morgan Bauer案",
        "hashtags": ["#真实案件", "#案件解说", "#MorganBauer", "#悬案", "#非真实影像"],
        "caption_policy": {
            "regular": "白字黑边，底部居中安全区（MarginV=62），逐镜与旁白逐句同步；关键词金色高亮并放大",
            "hook": "白字黑边，大号字幕，居中偏下（MarginV=275），每条停留2秒，不挡主体",
            "explainer": "金色小字，画面中间偏下（MarginV=200），只补充可核实事实，帮助读者看懂",
            "end_title": "只在最后一镜由后期添加标题文字，AI源片禁止自绘文字",
        },
    }

    fact_check = {
        "status": "已与FBI、NBC News、FOX 5、Court TV、Atlanta News First及WSB-TV交叉核对；庭审双方观点均标注归属",
        "as_of": "2026-12-05",
        "legal_note": "Jonathan Alexander Warren于2024年认罪并获不得假释的终身监禁；Katelyn Goble于2026-08-31被陪审团裁定多项罪名成立，2026-09-01获不得假释的终身监禁。脚本不推断后续上诉程序结果。",
        "sources": [
            {"publisher":"FBI Atlanta","date":"2024-01-12","url":"https://www.fbi.gov/contact-us/field-offices/atlanta/news/guilty-plea-in-murder-of-morgan-bauer","supports":"摩根从南达科他搬到亚特兰大、2023年在波特代尔发现遗骸、沃伦认罪及判刑"},
            {"publisher":"NBC News / Dateline","date":"2016-03-21; updated 2026-09-23","url":"https://www.nbcnews.com/dateline/thousands-searching-teen-morgan-bauer-who-disappeared-after-moving-atlanta-n542596","supports":"母亲雪莉的寻人叙述、搬迁背景、联系中断、后续法律更新"},
            {"publisher":"FOX 5 Atlanta","date":"2026-09-01","url":"https://www.fox5atlanta.com/news/morgan-bauer-case-katelyn-goble-found-guilty-2016-killing","supports":"最后可核实的露面与社媒时间窗、庭审双方主张、戈布尔陪审团定罪"},
            {"publisher":"Court TV","date":"2026-08-25","url":"https://www.courttv.com/news/defense-dismisses-defendants-obsession-with-death-and-murder-as-cosplay/","supports":"检辩双方庭审立场、辩方对戈布尔角色的主张"},
            {"publisher":"Court TV","date":"2026-09-01","url":"https://www.courttv.com/news/judge-shows-no-mercy-for-killer-who-said-i-wanna-cut-her-up-before-victims-murder/","supports":"戈布尔判刑、法庭家属陈述与辩方求情"},
            {"publisher":"Atlanta News First","date":"2026-09-01","url":"https://www.atlantanewsfirst.com/2026/09/01/woman-convicted-murder-morgan-bauer-face-sentencing/","supports":"戈布尔定罪罪名、判刑及2023年搜查时间线"},
            {"publisher":"WSB-TV","date":"2026-09-01","url":"https://www.wsbtv.com/news/local/newton-county/judge-sentences-woman-who-killed-friend-dismembered-body/7OQRHY6DDJG5VL2S7FQWHZL55U/","supports":"判刑结果、母亲与家人陈述、辩方关于沃伦角色的主张"},
        ],
        "editorial_cautions": [
            "最后工作露面与社交媒体最后活动不是同一时点；口播使用前后范围，不制造精确消失时刻。",
            "摩根只以虚构、不可识别的演员式形象出现；不使用真实肖像或责怪受害者的措辞。",
            "检方和辩方版本分别归属；不把沃伦的陈述当作独立目击事实。",
            "不展示遗体、肢解、焚烧、窒息或性暴力；不复述猎奇的食人细节。",
            "陪审团定罪与判刑事实按2026年9月公开报道表述；不推断后续上诉/新审判程序。",
        ],
    }

    project = {
        "title": TITLE,
        "film_name": FILM_NAME,
        "target_duration": 180, "width": 1920, "height": 1080, "fps": 24,
        "model": "agnes-video-2.5-flash", "source_size": "720P", "branch": BRANCH,
        "style_prefix": STYLE, "negative_prompt": NEGATIVE, "style_rumor_prefix": STYLE,
        "characters": CHARACTERS, "character_seeds": CHARACTER_SEEDS,
        "character_reference_ids": CHARACTER_REFERENCE_IDS,
        "narration_spec": {
            "voice_id": voice_id,
            "description": voice.get("description", "待用户试听选择的普通话旁白音色"),
            "language": "zh-CN", "target_characters_per_second": 4.2,
            "alignment": "一镜一句，一镜一条TTS与一条字幕；只在确有必要时加速，不慢放",
        },
        "chapters": chapters, "shots": shots,
        "reference_images": ref_images,
        "reference_revision": revision,
        "reference_designs": {
            "characters": ["C01", "C02", "C03", "C04", "C05", "C06"],
            "scenes": ["S01", "S02", "S03", "S04"],
            "props": ["P01", "P02", "P03"],
            "note": "13项虚构人物/场景/道具参考图；需人工审阅批准后才允许提交Agnes请求。",
        },
        "presentation": presentation,
        "sfx_only": True,
        "fact_check": fact_check,
        "production_rules": [
            "全片1920x1080、16:9、24fps、180秒，30段连续运动视频；源片720P，后期高质量放大到1080P。",
            "所有Agnes提示词由generate.py自动组合：STYLE在最前，角色锚点逐字插入，NEGATIVE在末尾；文字全部禁止AI自绘，由后期烧录。",
            "镜头每5条抽查一次人物脸和服装漂移；出现漂移则以同一批准参考图只重生成对应镜头。",
            "全片无BGM；旁白与字幕逐句锁定，音效/环境声只做轻量辅助，不盖住解说。",
        ],
    }
    (HERE / "story.json").write_text(json.dumps(project, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    rows = [
        f"# {TITLE}", "",
        "抖音横屏｜1920×1080｜16:9｜24fps｜180秒｜30个Agnes Video 2.5 Flash动画片段｜无BGM。",
        "", "| 镜头 / 时间 | 旁白 | 画面与运镜 | 参考图 | 音效/环境声备注 |", "|---|---|---|---|---|",
    ]
    for shot, row in zip(shots, ROWS):
        _, narration, visual, refs, roles, camera, sound, grade = row
        end = shot["start"] + shot["duration"]
        ts = lambda sec: f"{int(sec) // 60:02d}:{int(sec) % 60:02d}"
        rows.append(f"| {shot['id']} / {ts(shot['start'])}–{ts(end)} | {narration} | {visual}（{camera}；{grade}） | {refs} + {','.join(roles) or '无角色'} | {sound} |")
    screenplay = "\n".join(rows) + "\n"
    (HERE / "screenplay.md").write_text(screenplay, encoding="utf-8")
    (HERE / "抖音脚本.md").write_text(screenplay, encoding="utf-8")

    publish = "\n".join([
        f"# {presentation['publish_title']}", "",
        "## 抖音标题", "", presentation["publish_title"], "",
        "## 简短介绍", "",
        "十九岁的摩根搬到亚特兰大后失联，七年后，一段证词让调查重新推进。沃伦认罪；戈布尔经陪审团定罪并获不得假释的终身监禁。AI动画情景重现，非真实影像；人物均为虚构示意。",
        "", "## 提问读者一句话", "", "当关键线索来自亲密关系，你会如何判断证词与真相？", "",
        "## 话题", "", " ".join(presentation["hashtags"]), "",
        "## 片尾", f"{presentation['end_title']}｜{presentation['end_subtitle']}",
    ]) + "\n"
    (HERE / "抖音发布文案.md").write_text(publish, encoding="utf-8")
    print(f"WROTE {len(shots)} shots / {cursor}s / {len(chapters)} chapters / narration chars={sum(len(s['narration']) for s in shots)}")
    return project


if __name__ == "__main__":
    build()
