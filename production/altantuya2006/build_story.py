#!/usr/bin/env python3
"""《蒙古女郎炸尸案：388块碎骨，现场却一滴血都没有》—— 第五十五期 · 唯一内容源。

2006年马来西亚雪兰莪州沙亚南阿尔丹杜雅·沙丽布（Altantuya Shaariibuu）遇害案。
事实见 FACT_CHECK.md，凡该文件未列出的细节一律不进脚本；「纳吉下令」等只作法定声明指控层表述。

按抖音精选计划「获得感 / 惊喜感 / 表达力 / 感染力」四维与「人感 + 加工度」设计：
1. 首秒抛本案最反常且经法医证供确认的事实「388块碎骨，现场却一滴血都没有」，不先铺背景；
2. 单案深挖，每 30 秒一次转折（零血现场 → 谁带她走 → 388块证词与来源不明炸药 →
   两特警判死与主谋释放 → 上诉庭无罪与联邦法院复判 → 死囚爆料与二十年未完的追问）；
3. 金色注释给出可核实时间线与证据清单，设计「收藏点」；片尾金句 + 开放提问 + 落版；
4. 去 AI 味：纪实摄影式质感、真实皮肤纹理与瑕疵、实用光源、胶片颗粒、非对称构图，
   NEGATIVE 明确排除塑料磨皮、CGI 光滑、过饱和与对称完美构图；
5. 严格畸变审查由 CI 的 distortion_audit.py 执行，不合格镜通过 qa/auto_retry_*.json
   回灌本文件生成新 seed/提示词变体后自动重做，不手改生成物。
   本文件仅在 CI 上运行，本地只编写不执行。

    python3 production/altantuya2006/build_story.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "蒙古女郎炸尸案_388块碎骨却一滴血都没有"
BRANCH = "arena/ewha2002-desktop-tutorial"
FILM_NAME = "蒙古女郎炸尸案_388块碎骨却一滴血都没有_三分钟_带声音.mp4"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def retry_params() -> tuple[dict[str, int], dict[str, str]]:
    """CI 自动重做回灌参数；文件不存在时为空，不影响首次生成。"""
    seeds: dict[str, int] = {}
    variants: dict[str, str] = {}
    seed_file = HERE / "qa" / "auto_retry_seeds.json"
    if seed_file.is_file():
        try:
            seeds = {str(k): int(v) for k, v in
                     json.loads(seed_file.read_text(encoding="utf-8")).get("seeds", {}).items()}
        except (ValueError, TypeError, json.JSONDecodeError):
            seeds = {}
    variant_file = HERE / "qa" / "auto_retry_variants.json"
    if variant_file.is_file():
        try:
            variants = {str(k): str(v) for k, v in
                        json.loads(variant_file.read_text(encoding="utf-8")).get("variants", {}).items()}
        except (ValueError, TypeError, json.JSONDecodeError):
            variants = {}
    return seeds, variants


# 【去 AI 味 · STYLE】纪实摄影式情景复原，不追求「精致假」，追求「拍得到」。
# 二零零六年马来西亚沙亚南：热带黄昏的黄泥林地、旧住宅门廊与铁门、湿冷车道、
# 调查室台灯、法医档案桌、法庭长廊、监狱会面室、机场玻璃廊；真实皮肤毛孔与瑕疵，
# 衣物褶皱与磨损，生活杂物随机摆放；非对称构图、手持微晃；胶片颗粒、柔和高光滚降、
# 极轻色差与光学暗角；低饱和冷灰蓝对暖琥珀，绝不过曝。
STYLE = (
    "【STYLE】纪实摄影风格的真实情景复原，明确标注为非真实历史影像；35mm胶片实拍质感、"
    "手持摄影的自然微晃与呼吸感、轻微失焦与真实光学暗角、柔和高光滚降、细密胶片颗粒与极轻色差；"
    "二零零六年马来西亚沙亚南与吉隆坡：热带黄昏的黄泥林地与灌木坡、旧住宅门廊与铁门、"
    "湿冷车道与钠灯、调查室百叶窗、法医档案长桌、法庭高窗长廊、监狱会面室磨砂玻璃、机场玻璃廊；"
    "以实用光源为主（手电光斑、台灯、街灯、百叶窗、阴天散射光、高窗光带），自然明暗过渡，"
    "整体压暗、绝不过曝、低饱和，冷灰蓝打底，暖琥珀只留给线索与记忆；"
    "真实人体比例与自然皮肤纹理（可见毛孔、细纹、轻微瑕疵与真实油光），绝不磨皮；"
    "衣物褶皱与磨损，生活杂物随机且克制地摆放，非对称构图、不完美但有生活逻辑；"
    "人物均为虚构演员式形象，只给背影、侧脸阴影、肩线或手部局部，不出现清晰正脸，"
    "不还原任何真实人物肖像；每个镜头内部两个真实连续动作节拍"
    "（呼吸、纸页被风扇吹动、衣角轻晃、手电光斑掠过草丛、光斑移过百叶窗、门链轻响、木门合拢），"
    "慢推、慢摇、过肩、监控高角度、门缝低视角、长焦压缩，禁止甩镜与无意义旋转；"
    "16:9横屏宽银幕，主体置于三分线，底部六分之一留作字幕安全区；"
    "所有文字一律后期烧录，AI源片禁止自绘文字。"
)

# 【去 AI 味 · NEGATIVE】重点排除塑料感、蜡像脸、CGI 光滑、过饱和与解剖畸变。
NEGATIVE = (
    "【NEGATIVE】卡通，动漫，Q版，3D渲染，CGI，游戏引擎画面，AI塑料感，磨皮，蜡像脸，"
    "过度光滑皮肤，完美对称五官，网红脸，过度锐化，高饱和霓虹，梦幻光斑，镜头炫光堆砌，"
    "HDR过曝，白色天空空镜，夸张广角拉伸，完美摆拍感，文字，水印，字幕，可读文字，"
    "真实姓名，真实肖像，血腥，伤口，遗体，尸体，骸骨，碎骨，血液，血迹，焦黑痕迹，"
    "绑缚，绳结，窒息过程，施暴动作，暴力过程，武器，刀具，枪支，炸药，塑胶炸药，"
    "畸形手指，多余肢体，融合手指，人物面部崩坏，身体比例失调，低清晰度，画面闪烁，"
    "风格突变，竖屏构图，黑边，静态图加推拉，幻灯片，拼版，伪招牌，恐怖片海报感，"
    "新闻台标，法院或警方徽章，婴儿或幼童形象。"
)

# 角色锚点（虚构演员式形象）。全部只给背影/侧脸阴影/局部，不出现清晰正脸。
CHARACTERS = {
    "VICTIM_BACK": "【C01锚点】二十八岁蒙古女性的背影与肩线，深色素净长袖上衣与长裤，长发松散束起，"
                   "手边常有一只旧皮包或素色笔记本，站在住宅门廊或街灯下；只见背影与肩线，不出现正脸，"
                   "虚构演员式形象，真实皮肤纹理无磨皮",
    "VICTIM_HANDS": "【C02锚点】同一名女性的手与小臂局部：指节自然、无修饰，捏着笔记本边角或包带，"
                    "袖口有轻微褶皱；只见手与物件，不出现面部",
    "ANALYST_BACK": "【C03锚点】四十岁上下东南亚男性的逆光背影与肩线，深色衬衫长裤，身形普通，"
                    "站在百叶窗前或旧办公室桌旁，面孔沉在暗部不可辨；只见轮廓与肩线，不出现清晰正脸；"
                    "虚构演员式形象，不还原任何真实人物肖像",
    "ANALYST_SIDE": "【C04锚点】同一名男性的侧脸阴影与手：下颌与颧骨沉在暗部不可辨认，"
                    "手指搭在桌面空杯或纸页边缘，有真实皮肤纹理；不出现清晰正脸",
    "OFFICER_BACK": "【C05锚点】三十岁上下东南亚男性的背影与肩线，深色无标识衬衫与长裤，"
                    "站在夜间车道或门廊阴影里，面孔不可辨；只见轮廓与肩线；"
                    "虚构演员式形象，不还原任何真实人物肖像",
    "OFFICER_SIDE": "【C06锚点】另一名同龄男性的侧脸阴影与手部局部：下颌沉在暗部，"
                    "手指按在方向盘或空白纸页边缘，有真实皮肤纹理；不出现清晰正脸",
    "FORENSIC_HANDS": "【C07锚点】法医或调查员的手与小臂局部：薄手套指尖按住空白证物袋、无字文件夹"
                      "或空白纸页边缘，袖口朴素；只见手与纸，不出现面部",
    "FATHER_BACK": "【C08锚点】六十岁上下蒙古男性的门廊背影与手部局部：素色外套，"
                   "手扶旧木椅背或停在半开的门后，肩背微倦；只见背影与手，不出现清晰正脸",
}
CHARACTER_SEEDS = {
    "VICTIM_BACK": 2006101801, "VICTIM_HANDS": 2006101801,
    "ANALYST_BACK": 2006101802, "ANALYST_SIDE": 2006101802,
    "OFFICER_BACK": 2006101803, "OFFICER_SIDE": 2006101804,
    "FORENSIC_HANDS": 2006101805, "FATHER_BACK": 2006101806,
}
CHARACTER_REFERENCE_IDS = {
    "VICTIM_BACK": "C01", "VICTIM_HANDS": "C02",
    "ANALYST_BACK": "C03", "ANALYST_SIDE": "C04",
    "OFFICER_BACK": "C05", "OFFICER_SIDE": "C06",
    "FORENSIC_HANDS": "C07", "FATHER_BACK": "C08",
}

# duration, narration, visual beat, design references, character roles, camera, sound, color
# 30 镜 × 6 秒 = 180 秒。数字一律中文读法，旁白一镜一句。
ROWS = [
    # ---------------- N01 零滴血的现场（0–30s）首秒强反常 ----------------
    (6, "三百八十八块碎骨，现场却一滴血都没有。",
     "冷白法医档案桌：薄手套指尖按住一只空白透明证物袋，桌面无字标签，台灯把阴影拉长，"
     "塑料袋微微起伏；镜头手持微晃后缓推",
     "P01", ["FORENSIC_HANDS"], "手持微晃后缓推", "纸袋轻擦，一声快门后骤静", "冷白顶光对深暗桌面，强明暗对比"),
    (6, "二零零六年十月，马来西亚沙亚南郊外。",
     "黄昏热带丛林边缘的黄泥空地：湿冷树影与积水反光，一道手电光斑缓缓扫过地面却照不见任何人体，"
     "远处暮色压暗；镜头低角度缓推",
     "P02", [], "低角度缓推", "晚风，虫鸣压低，脚步轻响", "暮色灰蓝对暖黄光斑"),
    (6, "失踪的是蒙古女子阿尔丹杜雅，时年二十八岁。",
     "旧住宅门廊与街灯：一只素色旧皮包搁在藤椅边，一道年轻女性背影站在门廊尽头，"
     "长发松散束起，面孔沉在暗部；镜头过肩浅景深缓推",
     "P03", ["VICTIM_BACK"], "过肩浅景深缓推", "门链轻响，远处车声", "钠灯暖琥珀对深暗门廊，强明暗对比"),
    (6, "她受过教师训练，也曾赴法国短期进修模特课程。",
     "公寓窗边与书桌：笔记本纸页被风扇吹动，一枚无字旧护照边角压在书下，"
     "女性的手轻轻按住纸页；镜头侧面微距缓推",
     "P04", ["VICTIM_HANDS"], "侧面微距缓推", "风扇低鸣，纸页轻响", "窗边散射光对室内余暖"),
    (6, "十一月六日，有人在一片黄泥林地里发现碎骨。",
     "灌木坡地俯拍：手电光斑在落叶与碎石间缓慢移动，调查员靴尖停在坡沿，"
     "画面不见任何人体或血色；镜头固定高角度微推",
     "P05", [], "固定高角度微推", "草叶摩擦，风声，呼吸放轻", "冷青暗部，强明暗对比"),

    # ---------------- N02 她来见谁（30–60s）转折 ----------------
    (6, "最终靠基因检测确认身份，出入境记录却已消失。",
     "调查室桌面：几张无字卡片与空白档案被重新并排，薄手套把一张卡片推到台灯下，"
     "纸面无任何文字；镜头俯拍缓摇",
     "P06", ["FORENSIC_HANDS"], "俯拍缓摇", "纸卡轻擦，钟摆声放大", "台灯暖黄对冷暗桌面"),
    (6, "她此行来找的，是政治分析员巴金达。",
     "旧办公室落地窗：一道中年男性逆光背影站在百叶窗前，窗外热带暮雨，"
     "手边搁着一只空玻璃杯；镜头长焦缓慢前推",
     "P07", ["ANALYST_BACK"], "长焦缓慢前推", "雨打玻璃，杯沿轻碰", "暮雨冷灰对室内余暖，浅景深"),
    (6, "法国媒体称，她曾随行参与潜艇军购谈判。",
     "泛黄旧纸与剪报边缘：只留模糊的图表色块与空白栏位，绝无可读文字，"
     "一只手把两页轻轻对齐；镜头微距缓推",
     "P08", ["ANALYST_SIDE"], "微距缓推", "纸页摩擦，雨声渐远", "旧纸暖黄对深暗背景"),
    (6, "十月中旬，她在巴金达住家门外与人争执。",
     "住宅铁门与门廊灯：门链轻晃、半开的门缝漏出一线暖光，一道女性背影停在台阶下，"
     "面孔不可辨；镜头门缝低视角缓推",
     "P09", ["VICTIM_BACK"], "门缝低视角缓推", "门链轻响，压低的争执余音", "一线暖光对浓黑门廊，强明暗对比"),
    (6, "口供称，两名特警将她带往十几公里外丛林。",
     "夜间湿冷车道：一辆旧轿车尾灯亮起缓缓驶离，路灯把树影拉长，"
     "车窗后一道模糊侧影沉在暗部；镜头长焦缓慢横移",
     "P10", ["OFFICER_SIDE"], "长焦缓慢横移", "引擎远去，湿叶碾过", "钠灯暖橙对冷黑夜色"),

    # ---------------- N03 三百八十八块的证词（60–90s）收藏点：证据清单 ----------------
    (6, "法医在庭上证言：现场共找到三百八十八块骨片。",
     "法医档案室长桌：一叠空白编号卡与透明证物袋整齐排开，薄手套指尖沿纸边缓慢划过，"
     "冷白顶光；镜头俯拍极缓推近",
     "P11", ["FORENSIC_HANDS"], "俯拍极缓推近", "纸页翻动，低声回音", "冷白顶光，阴影浓重"),
    (6, "头骨只剩约一成，连族裔都无法从骨骼判断。",
     "放大镜与无字骨骼示意轮廓：只有抽象线条与空白标注栏，不出现任何真实遗骸，"
     "手指停在镜片边缘；镜头浅景深微距缓推",
     "P12", ["FORENSIC_HANDS"], "浅景深微距缓推", "镜片轻放，极静", "一束侧光，暗部占比大"),
    (6, "草地没有大面积烧焦，推断是站立状态下引爆。",
     "林间空地白天俯视：草地完好，一束侧光掠过黄泥地，空无一人，风吹动灌木，"
     "画面不留焦痕；镜头固定高角度极缓拉远",
     "P13", [], "固定高角度极缓拉远", "风穿树冠，远处鸟声", "阴天散射光，低饱和"),
    (6, "用的是军用塑胶炸药，来源至今没有查清。",
     "证物柜与冷光：金属柜门半掩，里面只有空白封条与一只无字信封，"
     "一道手电光扫过金属边缘；镜头侧面缓推后定格",
     "P14", [], "侧面缓推后定格", "金属轻响，骤静", "冷白窄光，强明暗对比"),
    (6, "一名出租车司机记下车牌，成为最初的线索。",
     "出租车内夜色：仪表盘微光映着方向盘与一张空白纸片，一只手把纸片折起收进上衣口袋，"
     "司机面孔沉在暗部；镜头车内低视角缓推",
     "P15", ["OFFICER_SIDE"], "车内低视角缓推", "纸片折响，电台底噪压低", "仪表冷光对浓黑夜色，浅景深"),

    # ---------------- N04 判死与无罪（90–120s）大反转 ----------------
    (6, "二零零九年，两名特警被判死刑，举国震动。",
     "法庭长廊：高窗投下斜长光带，厚重木门缓缓合拢，长椅上搁着一份无字卷宗，"
     "画面无人；镜头沿走廊缓推",
     "P16", [], "沿走廊缓推", "木门合拢，脚步回音", "冷灰高窗光，暗角，强明暗对比"),
    (6, "被控教唆杀人的巴金达，却当庭获判无罪。",
     "法院外台阶与热带雨：一名年长女性的伞沿背影走下台阶，水洼映着灰白天空，"
     "面孔不可辨；镜头长焦缓慢横移",
     "P17", ["ANALYST_BACK"], "长焦缓慢横移", "雨打伞面，远处车流", "灰白阴天，低饱和"),
    (6, "法庭上，两名特警作案动机始终没有合理解释。",
     "调查室空椅与台灯：两把空椅相对，桌面空白记录纸被空调风吹起一角，"
     "百叶窗光影缓慢移过；镜头侧面极缓横移",
     "P18", [], "侧面极缓横移", "空调低鸣，纸角轻颤", "百叶窗条纹光对深暗"),
    (6, "二零一三年，上诉庭突然改判两人无罪释放。",
     "上诉庭木门与走廊：门缝透出一线冷光，一只手停在门把上没有推开，"
     "脚步声远去；镜头门内低视角缓推",
     "P19", ["FORENSIC_HANDS"], "门内低视角缓推", "门把轻触，脚步渐远", "一线冷光对浓黑走廊"),
    (6, "其中一人弃保潜逃澳洲，另一人仍在死囚牢房。",
     "机场玻璃廊与夜雨：一道男性逆光背影拖着旧行李箱经过闸机，冷光把影子拉长，"
     "面孔不可辨；镜头长焦缓慢横移",
     "P20", ["OFFICER_BACK"], "长焦缓慢横移", "滚轮声，模糊广播", "冷蓝玻璃光对深暗"),

    # ---------------- N05 死囚爆料（120–150s）转折 ----------------
    (6, "二零一五年，联邦法院推翻无罪判决，恢复死刑。",
     "高窗光带下的长廊：一份无字判决纸页被手缓缓抚平，光带移过纸面，"
     "画面不见任何徽章或文字；镜头俯拍缓推",
     "P21", ["FORENSIC_HANDS"], "俯拍缓推", "纸面轻响，钟摆声", "冷灰高窗光，暗角深"),
    (6, "二零一九年，死囚阿兹拉发表法定声明，指认纳吉。",
     "监狱会面室：桌面隔着一道磨砂玻璃，一只手按在空白声明纸页边缘，"
     "纸页无字，冷白顶光；镜头侧面极缓推近",
     "P22", ["FORENSIC_HANDS"], "侧面极缓推近",
     "玻璃轻碰，低声压过", "冷白顶光对磨砂暗影，浅景深"),
    (6, "他称当年奉高层之命；纳吉全盘否认，称是政治构陷。",
     "旧办公室与百叶窗：一道中年男性背影背对镜头站在窗前，手撑窗台，"
     "窗外夜雨与钠灯，面孔不可辨；镜头长焦缓慢横移",
     "P23", ["ANALYST_BACK"], "长焦缓慢横移", "雨声，窗框轻响", "钠灯暖橙对冷灰夜雨，强明暗对比"),
    (6, "二零二四年，联邦法院将阿兹拉改判监禁四十年。",
     "法庭长廊尽头：厚重木门与一束斜光，长椅上留着一份合拢的空卷宗，"
     "画面无人，光斑缓移；镜头极缓拉远",
     "P24", [], "极缓拉远", "木门轻合，脚步回音", "一束斜光对满廊暗"),
    (6, "法院只复核死刑，未触及定罪；真相仍留有空白。",
     "泛黄纸页与旧木桌：两只手把一叠空白纸页整齐叠好，窗外天光渐暗，"
     "画面保留一瞬留白；镜头俯拍微升格",
     "P25", ["FORENSIC_HANDS"], "俯拍微升格", "纸页叠合，留白", "暖黄旧纸褪色转暗"),

    # ---------------- N06 二十年后的追问（150–180s）收束与开放提问 ----------------
    (6, "民事案里，上诉庭认定政府无须承担雇主责任。",
     "档案室与旧卷宗：一叠装订卷宗靠墙排开，一只手抽出一册又轻轻推回，"
     "冷白侧光与深暗背景；镜头侧面缓推",
     "P26", ["FORENSIC_HANDS"], "侧面缓推", "书脊摩擦，纸页闷响", "冷白侧光，深暗背景"),
    (6, "三名被告仍须赔偿，金额降至约一百四十万令吉。",
     "无字赔偿清单与旧相框：相框里只有模糊背影色块，无清晰五官，"
     "一只手把纸页与相框边缘对齐；镜头微距缓推",
     "P27", ["FORENSIC_HANDS"], "微距缓推", "相框轻放，极静", "暖琥珀线索光对冷暗，浅景深"),
    (6, "她父亲说，二十年过去，他只想要一句道歉。",
     "简朴门廊与旧藤椅：一位年长男性背影坐在门廊里，手扶木椅背，"
     "暮色从屋檐漫进来，面孔不可辨；镜头门内低视角缓推后微升格",
     "P28", ["FATHER_BACK"], "门内低视角缓推后微升格", "木椅轻响，晚风，留白", "暮色暖余光对深暗屋檐"),
    (6, "两名特警已定罪，可谁下令，至今没有司法答案。",
     "深夜空走廊与一盏灯：一份空白卷宗合拢在长椅上，灯影缓缓摇动，"
     "通道尽头是浓黑，画面无人；镜头沿走廊极缓推近",
     "P29", [], "沿走廊极缓推近", "灯丝电流声，脚步渐停", "冷黄孤灯对浓黑，强明暗对比"),
    (6, "如果只能追问一个人，你最想问谁？",
     "旧木桌与年长双手：两只手缓缓合拢一份泛黄空白卷宗，窗外天光渐暗，"
     "画面淡出黑屏；只见手与纸边；镜头极缓拉远后淡出",
     "P30", ["FATHER_BACK"], "极缓拉远后淡出", "纸页轻响，风声，留白", "暖黄旧纸褪色转黑"),
]

CHAPTER_BOUNDS = [
    (0, 30, "零滴血的现场"),
    (30, 60, "她来见谁"),
    (60, 90, "三百八十八块证词"),
    (90, 120, "判死与无罪"),
    (120, 150, "死囚爆料"),
    (150, 180, "二十年后的追问"),
]

SEED_OVERRIDES: dict[int, int] = {}

# 钩子大字：白字黑边、居中偏下（MarginV=275），每条严格 2 秒。
HOOKS = [
    {"id": "H1", "start": 0.0, "end": 2.0, "text": "388块碎骨，0滴血", "style": "big_white_black_outline"},
    {"id": "H2", "start": 6.0, "end": 8.0, "text": "2006年·沙亚南", "style": "big_white_black_outline"},
    {"id": "H3", "start": 24.0, "end": 26.0, "text": "只剩一成头骨", "style": "big_white_black_outline"},
    {"id": "H4", "start": 42.0, "end": 44.0, "text": "她来见谁？", "style": "big_white_black_outline"},
    {"id": "H5", "start": 60.0, "end": 62.0, "text": "388块骨片", "style": "big_white_black_outline"},
    {"id": "H6", "start": 78.0, "end": 80.0, "text": "炸药来源不明", "style": "big_white_black_outline"},
    {"id": "H7", "start": 90.0, "end": 92.0, "text": "两特警判死", "style": "big_white_black_outline"},
    {"id": "H8", "start": 108.0, "end": 110.0, "text": "突然无罪释放", "style": "big_white_black_outline"},
    {"id": "H9", "start": 126.0, "end": 128.0, "text": "死囚指认高层", "style": "big_white_black_outline"},
    {"id": "CTA", "start": 174.0, "end": 176.0, "text": "你会追问谁？", "style": "big_white_black_outline"},
]

# 金色注释：MarginV=200，只补可核实事实，构成可收藏的时间线与证据清单。
EXPLAINERS = [
    {"start": 6.1, "end": 11.9, "text": "2006年10月18／19日 · 沙亚南梳邦大坝一带（日期双口径）", "color": "gold"},
    {"start": 12.1, "end": 17.9, "text": "阿尔丹杜雅·沙丽布 · 蒙古籍 · 遇害时28岁", "color": "gold"},
    {"start": 18.1, "end": 23.9, "text": "受训教师 · 赴法短期进修模特课 · 母亲否认以模特为业", "color": "gold"},
    {"start": 30.1, "end": 35.9, "text": "身份由 DNA 确认 · 媒体报道其出入境记录被删", "color": "gold"},
    {"start": 36.1, "end": 41.9, "text": "阿都拉萨·巴金达 · 政治分析员、时任国防部顾问", "color": "gold"},
    {"start": 42.1, "end": 47.9, "text": "法国媒体称随行参与鲉鱼级潜艇谈判 · 未经法院认定", "color": "gold"},
    {"start": 48.1, "end": 53.9, "text": "2006年10月中旬 · 巴金达住家门外争执（口供层）", "color": "gold"},
    {"start": 54.1, "end": 59.9, "text": "西鲁口供：两名特警将其带往十几公里外丛林", "color": "gold"},
    {"start": 60.1, "end": 65.9, "text": "2008年庭证：法医 Dr Mohd Shah Mahmood · 388块骨骼碎片", "color": "gold"},
    {"start": 66.1, "end": 71.9, "text": "法医人类学家：头骨仅约10% · 女性24–35岁 · 约164公分", "color": "gold"},
    {"start": 72.1, "end": 77.9, "text": "草地未大幅烧焦 · 推断站立状态下引爆", "color": "gold"},
    {"start": 78.1, "end": 83.9, "text": "PETN／RDX 军用塑胶炸药 · 来源至今未查清", "color": "gold"},
    {"start": 84.1, "end": 89.9, "text": "早期中文报道「40多块」仅指头骨碎块，非总数", "color": "gold"},
    {"start": 90.1, "end": 95.9, "text": "2008-10-31 巴金达教唆罪不成立 · 2009-04-09 两特警判死", "color": "gold"},
    {"start": 96.1, "end": 101.9, "text": "159天审讯 · 作案动机在法庭上未获合理解释", "color": "gold"},
    {"start": 108.1, "end": 113.9, "text": "2013-08-23 上诉庭改判无罪 · 西鲁弃保潜逃澳洲", "color": "gold"},
    {"start": 120.1, "end": 125.9, "text": "2015-01-13 联邦法院推翻上诉庭，恢复死刑", "color": "gold"},
    {"start": 126.1, "end": 131.9, "text": "2019年法定声明指认纳吉 · 纳吉全盘否认（未经司法认定）", "color": "gold"},
    {"start": 138.1, "end": 143.9, "text": "2024-10-10 改判阿兹拉监禁40年＋鞭笞12下（只复核死刑）", "color": "gold"},
    {"start": 150.1, "end": 155.9, "text": "上诉庭：政府免责 · 三名被告仍须赔约140万9000令吉", "color": "gold"},
    {"start": 162.1, "end": 167.9, "text": "2025-08 父亲入禀司法复核 · 2027-01-12 聆审", "color": "gold"},
]

HIGHLIGHT_PHRASES = [
    "三百八十八块", "一滴血都没有", "一成头骨", "基因检测", "军用塑胶炸药",
    "来源不明", "判死刑", "当庭无罪", "弃保潜逃", "恢复死刑",
    "法定声明", "全盘否认", "监禁四十年", "政府免责", "一句道歉",
]

# 38 张参考图：C01–C08 人物、P01–P30 场景。ID 列表须与 build_reference.py 的 ALL 键一致。
REFERENCE_DESIGNS = {
    "characters": [f"C{i:02d}" for i in range(1, 9)],
    "scenes": [f"P{i:02d}" for i in range(1, 31)],
    "props": [],
    "note": "参考图需人工审核后写入 reference/approvals.json（含 sha256/dimensions）。"
            "各图设计说明见 build_reference.py 的 CHARACTER_PROMPTS / SCENE_PROMPTS。",
}

END_FADES = {30: 1.6}

PRESENTATION_TEXTS = {
    "end_title": "马来西亚 · 阿尔丹杜雅案",
    "end_subtitle": "2006 – 388块碎骨，谁下的令至今没有司法答案",
    "cover_text": "388块碎骨，现场却一滴血都没有",
    "publish_title": "388块碎骨，现场却一滴血都没有｜2006年蒙古女郎炸尸案，死囚爆料之后仍未闭合的真相",
    "publish_intro": (
        "2006年10月，28岁的蒙古女子阿尔丹杜雅·沙丽布在马来西亚沙亚南郊外失踪。11月6日，"
        "人们在梳邦大坝附近的黄泥林地里发现碎骨，法医在2008年庭上证言：现场共找到388块人类骨骼碎片，"
        "两天搜查没有发现人体软组织或血迹，头骨只剩约一成，身份最终靠DNA确认，军用塑胶炸药来源至今不明。"
        "两名曾担任时任副首相兼国防部长纳吉保镖的特警，在2009年被判死刑、2013年上诉庭改判无罪、"
        "2015年联邦法院恢复死刑；2024年其中一人改判监禁40年。他在2019年法定声明中指认纳吉下令，"
        "纳吉全盘否认，至今没有司法认定。民事案里上诉庭裁定政府免责、三名被告仍须赔偿；"
        "受害者父亲要求警方调查这份爆料，案件已展延至2027年1月12日聆审。"
        "视频为AI动画情景重现、非真实影像，已按平台要求自主声明；人物为虚构演员式形象，不作任何真相对应。"
    ),
    "publish_question": "两名特警已定罪，但「谁下的令」至今没有司法答案——如果只能向一个人发问，你会问谁？",
    "hashtags": [
        "#真实案件", "#案件解说", "#蒙古女郎炸尸案", "#马来西亚真实案件", "#悬疑案件", "#迷案解码人",
    ],
    "collection_note": (
        "【可收藏 · 二十年时间线】2006-10 失踪 → 2006-11-06 发现碎骨 → 2008 法医证言388块骨片、"
        "巴金达教唆罪不成立 → 2009-04-09 两特警判死 → 2013-08-23 上诉庭改判无罪、西鲁潜逃澳洲 → "
        "2015-01-13 联邦法院恢复死刑 → 2019 阿兹拉法定声明指认高层、纳吉否认 → "
        "2024-10-10 阿兹拉改判监禁40年 → 上诉庭裁定政府免责、三被告赔约140万9000令吉 → "
        "2027-01-12 父亲司法复核案聆审。"
    ),
}


def build() -> dict:
    cursor = 0.0
    retry_seeds, retry_variants = retry_params()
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
            f"{visual} 真实连续运动贯穿全镜，镜头运镜：{camera}；构图保持16:9横屏，"
            "主体置于三分线，非对称但克制，底部字幕安全区保持低干扰；不要任何文字、标签、时间戳或招牌。"
        )
        variant = retry_variants.get(sid, "").strip()
        if variant:
            prompt = f"{prompt} {variant}"
        shots.append({
            "id": sid, "kind": "agnes", "start": start, "duration": duration,
            "seconds": duration, "aspect": "16:9", "source_size": "720P",
            "narration_id": chapter, "narration": narration,
            "prompt": prompt, "purpose": visual, "characters": roles,
            "seed": retry_seeds.get(sid, SEED_OVERRIDES.get(index, 2006101800 + index)),
            "camera": camera, "sound_design": sound,
            "color_grade": grade, "reference_ids": refs,
            "transition_in": "按本片冷灰蓝纪实色调执行的短促电影转场，不改变事实内容",
            "transition_out": "以悬念句与短暂停顿收束，环境保持微动",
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
    voice_id = voice.get("voice_id") or "edge-yunjian"

    presentation = {
        "onscreen_label": "AI动画情景重现 · 非真实影像",
        "highlight_phrases": HIGHLIGHT_PHRASES,
        "hooks": HOOKS,
        "explainers": EXPLAINERS,
        "end_title": PRESENTATION_TEXTS["end_title"],
        "end_subtitle": PRESENTATION_TEXTS["end_subtitle"],
        "title_start": 174.6,
        "title_end": 179.5,
        "cover_text": PRESENTATION_TEXTS["cover_text"],
        "cover_concept": "封面只用本片已生成视频截图；禁止用参考图或另造图冒充本期视频帧。",
        "publish_title": PRESENTATION_TEXTS["publish_title"],
        "hashtags": PRESENTATION_TEXTS["hashtags"],
        "caption_policy": {
            "regular": "白字黑边，底部居中安全区（MarginV=62），逐镜与旁白逐句同步；关键词金色高亮并放大",
            "hook": "白字黑边，大号字幕，居中偏下（MarginV=275），每条停留2秒，不挡主体",
            "explainer": "金色小字，画面中间偏下（MarginV=200），只补充可核实事实与时间线证据清单",
            "end_title": "只在最后一镜由后期添加标题文字，AI源片禁止自绘文字",
        },
    }

    fact_check = {
        "status": "马来西亚与中文权威公开报道交叉核实（Malaysia Today、The Star、New Straits Times、当今大马、中国报、东方日报、环球时报）",
        "as_of": "2027-01-01",
        "legal_note": "阿兹拉、西鲁谋杀罪成（2015年联邦法院终审确认）；2024年阿兹拉改判监禁40年、鞭笞12下，"
                      "法院只复核死刑不触及定罪；西鲁滞留澳洲。阿都拉萨教唆谋杀罪不成立。"
                      "「纳吉下令」仅为阿兹拉2019年法定声明中的指控，纳吉全盘否认，至今无司法认定，正片不作定论。",
        "sources": [
            {"publisher": "Malaysia Today", "date": "2008-02-27", "url": "https://www.malaysia-today.net/2008/02/27/the-altantuya-kill-site",
             "supports": "法医 Dr Mohd Shah Mahmood 庭上证言388块骨骼碎片、两天搜查无血迹无软组织"},
            {"publisher": "Malaysia Crime Watch / The Star", "date": "2008-03-19", "url": "https://malaysiacrimewatch.lokety.com/?p=902",
             "supports": "法医人类学家 Dr Nurliza Abdullah：头骨仅约10%、女性24–35岁、约164公分、无法判定族裔"},
            {"publisher": "当今大马", "date": "2025", "url": "https://www.malaysiakini.com/news/766062",
             "supports": "上诉庭裁定政府免责、赔偿减至140万9000令吉、维持三名被告担责"},
            {"publisher": "中国报", "date": "2026", "url": "https://www.chinapress.com.my/?p=4774822",
             "supports": "家属拟上诉联邦法院、父亲「只想要一句真诚道歉」"},
            {"publisher": "东方日报", "date": "2026-10-06", "url": "https://boron.orientaldaily.com.my/news/nation/2026/10/06/852987",
             "supports": "父亲司法复核案展延至2027年1月12日聆审"},
            {"publisher": "当今大马", "date": "2025", "url": "http://www.malaysiakini.com/news/753622",
             "supports": "2024年9月24日补充宣誓书与2019年10月17日法定声明、要求警方调查幕后"},
            {"publisher": "环球时报", "date": "2019-12", "url": "https://world.huanqiu.com/exclusive/2019-12/15828428.html",
             "supports": "阿兹拉法定声明内容、纳吉否认、法国媒体潜艇佣金报道"},
            {"publisher": "CCTV / 信息时报", "date": "2006-11-20", "url": "https://news.cctv.com/world/20061120/100032.shtml",
             "supports": "11月6日发现碎骨、早期40多块头骨碎块口径、司机线索（媒体转述层）"},
        ],
        "editorial_cautions": [
            "首秒钩子取自本案法医证供「388块骨骼碎片、无血迹无软组织」，不挪用任何前作情节。",
            "「388块」表述为现场找到388块骨骼碎片；早期「40多块」仅指头骨碎块，不写「精确炸成388块」。",
            "「纳吉下令」必须双向表述为「法定声明指认 · 纳吉否认 · 无司法认定」，不写成既定事实。",
            "不展示遗体、碎骨具象、血迹、伤口、枪击与爆炸过程、绑缚或窒息过程、C-4／枪支实物。",
            "全部人物为虚构演员式形象，不使用真实照片做再创作；全片常驻「AI动画情景重现 · 非真实影像」。",
            "抖音精选标准：单案深挖、首秒反常事实、每30秒一次转折、金色注释给可核实时间线与证据清单；发布页自主声明内容由AI生成。",
            "去AI味：纪实摄影质感、真实皮肤纹理与瑕疵、实用光源、胶片颗粒、非对称构图；不规避AI生成标识。",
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
            "description": voice.get("description", "悬疑纪录片向低沉普通话男声，克制压抑"),
            "language": "zh-CN", "target_characters_per_second": 4.2,
            "alignment": "一镜一句，一镜一条TTS与一条字幕；只在确有必要时加速，不慢放",
        },
        "chapters": chapters, "shots": shots,
        "reference_images": ref_images,
        "reference_revision": revision,
        "reference_designs": REFERENCE_DESIGNS,
        "presentation": presentation,
        "sfx_only": True,
        "fact_check": fact_check,
        "production_rules": [
            "全片1920x1080、16:9、24fps、180秒，30段连续运动视频；源片720P，后期高质量放大到1080P。",
            "所有Agnes提示词由generate.py自动组合：STYLE在最前，角色锚点逐字插入，NEGATIVE在末尾；文字全部禁止AI自绘，由后期烧录。",
            "逐镜执行严格畸变审查（distortion_audit.py）：正脸、解剖比例、肤色连通域、闪烁、过曝过饱和、AI塑料感、光流形变；不合格自动换seed重做，最多3轮。",
            "渲染后执行胶片化去AI味后期（film_finish.py），保持180秒/4320帧/48kHz并通过qc.py与verify_master.py复检。",
            "全片无BGM；旁白与字幕逐句锁定，音效/环境声只做轻量辅助，不盖住解说。",
        ],
    }
    (HERE / "story.json").write_text(json.dumps(project, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    rows = [
        f"# {TITLE}", "",
        "抖音横屏｜1920×1080｜16:9｜24fps｜180秒｜30个Agnes Video 2.5 Flash动画片段｜无BGM。",
        "抖音精选结构：单案深挖｜首秒抛388块碎骨却一滴血都没有｜每30秒一次转折｜金色注释时间线与证据清单作为收藏点。",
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
        "## 简短介绍", "", PRESENTATION_TEXTS["publish_intro"], "",
        "## 提问读者一句话", "", PRESENTATION_TEXTS["publish_question"], "",
        "## 可收藏时间线（评论/合集补充）", "", PRESENTATION_TEXTS["collection_note"], "",
        "## AI 内容自主声明", "", "本视频画面为AI动画情景重现、非真实历史影像；发布时请在「高级设置→发文助手自主声明」勾选「内容由AI生成」。", "",
        "## 话题", "", " ".join(presentation["hashtags"]), "",
        "## 片尾", f"{presentation['end_title']}｜{presentation['end_subtitle']}",
    ]) + "\n"
    (HERE / "抖音发布文案.md").write_text(publish, encoding="utf-8")
    print(f"WROTE {len(shots)} shots / {cursor}s / {len(chapters)} chapters / narration chars={sum(len(s['narration']) for s in shots)}")
    return project


if __name__ == "__main__":
    build()
