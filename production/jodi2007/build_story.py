#!/usr/bin/env python3
"""《乔迪案：她九岁被偷窥的十年》—— 第五十六期 · 唯一内容源。

2007年美国堪萨斯州阿肯色城乔迪·桑德霍姆（Jodi Sanderholm，1987–2007）遇害案。
事实见 FACT_CHECK.md，凡该文件未列出的细节一律不进脚本；「9岁被偷窥」按庭证
「他13岁时偷看乔迪与姐姐」＋出生年份推算，并在金色注释标注口径。

按抖音精选计划「获得感 / 惊喜感 / 表达力 / 感染力」四维与「人感 + 加工度」设计：
1. 首秒抛本案最反常且可核实的事实「九岁被隔着玻璃偷看，十年毫无察觉」，不先铺背景；
2. 单案深挖，每 30 秒一次转折（隐形偷窥 → 排练后消失 → 不在场证明崩塌 →
   公厕证物与沉车 → 指甲里的DNA与判死 → 十八年拉锯与「乔迪法」）；
3. 金色注释给出可核实时间线与证据清单，设计「收藏点」；片尾金句 + 开放提问 + 落版；
4. 生动短句解说：每镜一句、主动语态、设问与反差、关键数字中文读法、留白不抢字幕；
5. 去 AI 味：纪实摄影式质感、真实皮肤纹理与瑕疵、实用光源、胶片颗粒、非对称构图；
   严格畸变审查由 CI 的 distortion_audit.py 执行，不合格镜自动换 seed 重做。
   本文件仅在 CI 上运行，本地只编写不执行。

    python3 production/jodi2007/build_story.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "乔迪案_九岁被偷窥的十年"
BRANCH = "arena/ewha2002-desktop-tutorial"
FILM_NAME = "乔迪案_九岁被偷窥的十年_三分钟_带声音.mp4"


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
# 二零零七年冬天美国堪萨斯州阿肯色城：校园礼堂木地板、储物柜走廊、住宅门廊与空邮箱、
# 赛百味暖灯、浅蓝色旧轿车、钓鱼湖泥泞土路与公厕、冬季枯枝林地、调查室台灯、
# 法庭木长椅与纪念碑白烛；真实皮肤毛孔与瑕疵，衣物褶皱与磨损，非对称构图、手持微晃；
# 胶片颗粒、柔和高光滚降、极轻色差与光学暗角；低饱和冷灰蓝对暖琥珀，绝不过曝。
STYLE = (
    "【STYLE】纪实摄影风格的真实情景复原，明确标注为非真实历史影像；35mm胶片实拍质感、"
    "手持摄影的自然微晃与呼吸感、轻微失焦与真实光学暗角、柔和高光滚降、细密胶片颗粒与极轻色差；"
    "二零零七年冬天美国堪萨斯州阿肯色城：社区学院礼堂木地板与舞台侧幕、储物柜走廊、"
    "旧住宅门廊与空邮箱、浴室瓷砖、赛百味暖灯柜台、浅蓝色旧轿车与湿冷沥青、"
    "钓鱼湖泥泞土路与公厕外墙、冬季枯枝林地与薄雾、调查室百叶窗与台灯、法庭木长椅、纪念碑与白烛；"
    "以实用光源为主（窗外冬日灰白天光、门廊灯、柜台暖光、车灯、台灯、手电光斑、高窗光带），"
    "自然明暗过渡，整体压暗、绝不过曝、低饱和，冷灰蓝打底，暖琥珀只留给线索与记忆；"
    "真实人体比例与自然皮肤纹理（可见毛孔、细纹、轻微瑕疵与真实油光），绝不磨皮；"
    "衣物褶皱与磨损，生活杂物随机且克制地摆放，非对称构图、不完美但有生活逻辑；"
    "人物均为虚构演员式形象，只给背影、侧脸阴影、肩线或手部局部，不出现清晰正脸，"
    "不还原任何真实人物肖像或真实体貌特征；每个镜头内部两个真实连续动作节拍"
    "（呼吸、纸页被风扇吹动、邮箱铁盖轻合、车灯掠过湿路面、枯枝被风轻晃、"
    "窗帘微动、光斑移过百叶窗、木门合拢），慢推、慢摇、过肩、监控高角度、门缝低视角、长焦压缩，"
    "禁止甩镜与无意义旋转；16:9横屏宽银幕，主体置于三分线，底部六分之一留作字幕安全区；"
    "所有文字一律后期烧录，AI源片禁止自绘文字。"
)

# 【去 AI 味 · NEGATIVE】重点排除塑料感、蜡像脸、CGI 光滑、过饱和与解剖畸变。
NEGATIVE = (
    "【NEGATIVE】卡通，动漫，Q版，3D渲染，CGI，游戏引擎画面，AI塑料感，磨皮，蜡像脸，"
    "过度光滑皮肤，完美对称五官，网红脸，过度锐化，高饱和霓虹，梦幻光斑，镜头炫光堆砌，"
    "HDR过曝，白色天空空镜，夸张广角拉伸，完美摆拍感，文字，水印，字幕，可读文字，"
    "真实姓名，真实肖像，真实面部特征，斜视，宽鼻，突耳，伤口，血迹，遗体，尸体，裸露，"
    "性侵动作，施暴动作，暴力过程，绑缚，绳结，窒息过程，勒颈动作，武器，刀具，枪支，"
    "树枝塞入身体，枯枝堆下的身体，畸形手指，多余肢体，融合手指，人物面部崩坏，身体比例失调，"
    "低清晰度，画面闪烁，风格突变，竖屏构图，黑边，静态图加推拉，幻灯片，拼版，伪招牌，"
    "恐怖片海报感，新闻台标，法院或警方徽章，婴儿或幼童清晰面部。"
)

# 角色锚点（虚构演员式形象）。全部只给背影/侧脸阴影/局部，不出现清晰正脸。
CHARACTERS = {
    "VICTIM_BACK": "【C01锚点】十九岁女性的背影与肩线，深色素净舞蹈夹克与长裤，长发整齐束起，"
                   "站在礼堂门廊、窗边或校园小径；只见背影与肩线，不出现正脸，"
                   "虚构演员式形象，真实皮肤纹理无磨皮",
    "VICTIM_HANDS": "【C02锚点】同一名年轻女性的手与小臂局部：指节自然、无修饰，"
                    "指尖按住一双旧舞鞋或笔记本边角，袖口有轻微褶皱；只见手与物件，不出现面部",
    "MOTHER_BACK": "【C03锚点】四十五岁上下女性的门廊背影与手部局部：素色针织外套，"
                   "手搭在空邮箱铁盖或握住手机，肩线微微绷紧；只见背影与手，不出现清晰正脸；"
                   "虚构演员式形象",
    "STALKER_BACK": "【C04锚点】二十出头男性的逆光背影与肩线，浅色旧夹克与深色长裤，身形普通偏瘦，"
                    "站在车窗旁、校园边缘或门廊阴影里，面孔沉在暗部完全不可辨；不描摹任何真实体貌特征；"
                    "虚构演员式形象，不还原任何真实人物肖像",
    "STALKER_HANDS": "【C05锚点】同一名男性的手与小臂局部：手指搭在旧车方向盘或空白纸卡边缘，"
                     "指节自然，有真实皮肤纹理；只见手与物件，不出现面部",
    "OFFICER_BACK": "【C06锚点】三十岁上下调查员的背影与肩线，深色无标识外套与长裤，"
                    "站在调查室百叶窗前或湖岸泥地，面孔不可辨；只见轮廓与肩线；"
                    "虚构演员式形象，不还原任何真实人物肖像",
    "FORENSIC_HANDS": "【C07锚点】调查员的手与小臂局部：薄手套指尖按住空白透明证物袋、"
                      "无字文件夹或空白记录纸边缘，袖口朴素；只见手与纸，不出现面部",
    "SISTER_BACK": "【C08锚点】二十出头女性的侧背与手部局部：素色外套，"
                   "手扶空白纪念册边缘或轻放在旧木椅背上，肩线微倦；只见背影与手，不出现清晰正脸",
}
CHARACTER_SEEDS = {
    "VICTIM_BACK": 2007010501, "VICTIM_HANDS": 2007010501,
    "MOTHER_BACK": 2007010502, "STALKER_BACK": 2007010503,
    "STALKER_HANDS": 2007010503, "OFFICER_BACK": 2007010504,
    "FORENSIC_HANDS": 2007010505, "SISTER_BACK": 2007010506,
}
CHARACTER_REFERENCE_IDS = {
    "VICTIM_BACK": "C01", "VICTIM_HANDS": "C02",
    "MOTHER_BACK": "C03", "STALKER_BACK": "C04",
    "STALKER_HANDS": "C05", "OFFICER_BACK": "C06",
    "FORENSIC_HANDS": "C07", "SISTER_BACK": "C08",
}

# duration, narration, visual beat, design references, character roles, camera, sound, color
# 30 镜 × 6 秒 = 180 秒。数字一律中文读法，旁白一镜一句。
ROWS = [
    # ---------------- N01 九岁那道目光（0–30s）首秒强反常 ----------------
    (6, "她九岁被人隔着玻璃偷看，整整十年毫无察觉。",
     "冬日旧住宅泳池玻璃与窗沿：一道细窄反光掠过玻璃，玻璃外侧只剩模糊阴影与一杯没喝完的水，"
     "屋内一小双舞鞋整齐摆在门边，画面不见任何人；镜头贴着玻璃浅景深缓推",
     "P01", [], "贴玻璃浅景深缓推", "玻璃轻响，水波微动，骤静", "冷灰冬光对室内余暖，强明暗对比"),
    (6, "十九岁的乔迪，是全校最耀眼的舞者。",
     "社区学院礼堂木地板：舞台侧幕漏出一道暖光，一双旧舞鞋在地板上轻轻转了半圈，"
     "年轻女性的背影站在光带尽头，长发束起；镜头低角度缓推后微升格",
     "P02", ["VICTIM_BACK"], "低角度缓推后微升格", "木地板轻响，远处掌声残响", "暖琥珀舞台光对深暗礼堂，强明暗对比"),
    (6, "国家荣誉协会成员、毕业致辞，还是舞蹈队队长。",
     "礼堂长桌与奖章局部：空白证书边框与一枚素色奖章被手指轻轻推正，无可读文字，"
     "旁边压着一本舞蹈排练笔记本；镜头俯拍微距缓推",
     "P03", ["VICTIM_HANDS"], "俯拍微距缓推", "纸页轻擦，木椅轻响", "窗边散射光对深暗桌面，浅景深"),
    (6, "可有个男人，从她还是孩子时就盯上了她。",
     "住宅门廊与灌木阴影：门廊灯把树影拉长，一道男性逆光背影停在街边阴影里，"
     "没有靠近，只安静望着窗的方向，面孔完全沉在暗部；镜头过肩浅景深缓推",
     "P04", ["STALKER_BACK"], "过肩浅景深缓推", "晚风，衣角轻晃，门链微响", "街灯暖橙对浓黑树影，强明暗对比"),
    (6, "按出生年份推算，那时她九岁上下。",
     "旧家庭相册与窗台：一本合拢的空白相册搁在木桌上，一只手把一页透明保护膜轻轻抚平，"
     "页内只有模糊色块，绝无清晰人像；镜头侧面微距缓推后定格",
     "P05", ["MOTHER_BACK"], "侧面微距缓推后定格", "塑料膜轻响，留白", "冬日灰蓝散射光，低饱和"),

    # ---------------- N02 消失的周五（30–60s）转折 ----------------
    (6, "二零零七年一月五日，排练在中午前结束。",
     "礼堂时钟与空走廊：指针停在十一时五十分附近，木地板上留着一段渐渐淡去的光带，"
     "走廊尽头木门缓缓合拢，画面无人；镜头沿走廊缓推",
     "P06", [], "沿走廊缓推", "木门合拢，脚步回音渐远", "高窗冷光对深暗走廊，强明暗对比"),
    (6, "她说先买三明治，再回家洗澡，晚上准时吃饭。",
     "住宅门廊与手机屏：一只手把手机屏幕朝下扣在窗台，门廊铁盖轻轻合上，"
     "一只素色购物袋靠在门边；镜头门内低视角缓推",
     "P07", ["VICTIM_HANDS"], "门内低视角缓推", "门链轻响，远处车声", "门廊暖灯对灰蓝暮色"),
    (6, "可邮箱空了，浴室是干的，电话没人接。",
     "空邮箱与干爽浴室瓷砖：邮箱铁盖被掀开又合上，里面空无一物；"
     "切到水滴早已蒸发的淋浴玻璃，指尖轻轻碰了一下干燥的玻璃；镜头侧面缓摇",
     "P08", ["MOTHER_BACK"], "侧面缓摇", "铁盖轻磕，电话忙音压低", "冷白瓷砖光，浓重暗角"),
    (6, "同一时间，校园监控拍到一辆浅蓝凯迪拉克。",
     "监控高角度下的校园停车场：浅蓝色旧轿车缓慢驶过一排车位，车窗反光看不清司机，"
     "地面湿冷映着路灯；镜头固定高角度微推",
     "P09", [], "固定高角度微推", "引擎低鸣，湿路面碾过", "钠灯冷灰对湿沥青，监控颗粒感"),
    (6, "车主贾斯汀，在舞蹈队早就是个甩不掉的影子。",
     "储物柜走廊与一朵玫瑰：一只无字信封与一朵白玫瑰搁在柜门把手上，"
     "走廊尽头一道男性背影转身没入暗处，面孔不可辨；镜头长焦缓慢前推",
     "P10", ["STALKER_BACK"], "长焦缓慢前推", "储物柜轻响，脚步放轻", "荧光冷光对深暗尽头，浅景深"),

    # ---------------- N03 沿途的谎言（60–90s）转折 ----------------
    (6, "警方当晚找到他，他浑身湿透，满是泥。",
     "住宅门廊与湿鞋：一双沾泥的旧鞋搁在毛巾上，门廊灯把水渍照得发亮，"
     "一道男性背影站在门内阴影里，面孔沉暗；镜头门缝低视角缓推",
     "P11", ["STALKER_BACK"], "门缝低视角缓推", "雨滴落在门廊，毛巾轻擦", "门廊暖光对室外冷雨，强明暗对比"),
    (6, "他说车陷进泥坑，自己走了六个小时回家。",
     "乡间泥路与车辙：一道车辙在田间土路尽头陷进湿泥，雨雾压低地平线，"
     "路面空无一人，远处只有一盏孤灯；镜头固定高角度极缓拉远",
     "P12", [], "固定高角度极缓拉远", "风穿枯枝，雨声，留白", "灰白阴天，低饱和"),
    (6, "可他提到的三个朋友，全说那天没见过他。",
     "调查室桌子与三把空椅：三张空白记录纸被并排推到台灯下，"
     "薄手套指尖依次点过纸边，纸面无任何文字；镜头俯拍缓摇",
     "P13", ["FORENSIC_HANDS"], "俯拍缓摇", "纸页摩擦，钟摆声放大", "台灯暖黄对冷暗桌面，强明暗对比"),
    (6, "前一天夜里，他还尾随过乔迪的好友。",
     "夜间停车场与警局门口：浅蓝色旧轿车在空车位间缓缓掉头，车灯扫过湿地面，"
     "前方亮着警局的一线暖光；镜头车内低视角缓推",
     "P14", ["STALKER_HANDS"], "车内低视角缓推", "转向灯轻响，引擎放轻", "车灯冷白对浓黑夜色，浅景深"),
    (6, "他的前女友，带警方去了那片野生动物区。",
     "冬季野生动物区土路与枯树：一道手电光斑缓缓扫过枯枝与湿土，"
     "调查员靴尖停在坡沿，画面不见任何人体；镜头低角度缓推",
     "P15", ["OFFICER_BACK"], "低角度缓推", "枯枝轻折，风声，呼吸放轻", "冷青暗部，强明暗对比"),

    # ---------------- N04 厕所里的证物（90–120s）收藏点：证据清单 ----------------
    (6, "湖边公厕里，竟扔着寄给乔迪父母的信。",
     "湖边公厕外墙与木门：一枚无字信封被薄手套指尖夹起，边缘微微发潮，"
     "旁边是一小摊泥水与鞋印；镜头微距缓推",
     "P16", ["FORENSIC_HANDS"], "微距缓推", "木门轻响，纸页潮声", "冷白手电光对深暗厕所，强明暗对比"),
    (6, "还有舞鞋、钱包、人字拖和绣名夹克。",
     "证物长桌俯拍：空白编号卡旁依次摆着一双旧舞鞋、一只素色钱包、"
     "一只人字拖与折叠的深色夹克，全部无可读文字；镜头俯拍极缓推近",
     "P17", ["FORENSIC_HANDS"], "俯拍极缓推近", "证物袋轻擦，快门一声后骤静", "冷白顶光，阴影浓重"),
    (6, "鞋印对他，人字拖印却通向野生动物区。",
     "泥地与鞋印特写：两组清晰鞋印在湿泥中并行延伸，"
     "手电光斑沿印迹缓慢移向枯枝坡地；镜头贴地浅景深缓推",
     "P18", [], "贴地浅景深缓推", "靴底碾过湿泥，风声", "一束侧光，暗部占比大"),
    (6, "一月九日，潜水员在湖里打捞出她的车。",
     "冬日湖面与缆绳：平静灰蓝水面被一圈细涟漪推开，一根湿缆绳慢慢绷紧，"
     "车顶轮廓只在浑浊水光里隐约浮出；镜头长焦缓慢横移",
     "P19", [], "长焦缓慢横移", "水花轻落，缆绳摩擦，压低", "阴天灰蓝，低饱和"),
    (6, "同一天，野生动物区的树枝堆下找到了乔迪。",
     "冬季枯枝林地高角度俯视：一道手电光停在刻意垒起的枯枝边缘，"
     "周围落叶与薄雾微动，画面不见人体、不见血色；镜头固定高角度极缓拉远后淡出",
     "P20", ["OFFICER_BACK"], "固定高角度极缓拉远后淡出", "枯枝摩擦，风声，骤静", "暮色冷青，强明暗对比"),

    # ---------------- N05 指甲里的答案（120–150s）大反转与判死 ----------------
    (6, "她右手指甲里的DNA，无法排除贾斯汀。",
     "法医档案桌与放大镜：薄手套把一只空白透明证物袋推到冷白台灯下，"
     "放大镜边缘掠过纸面，袋内空无实物；镜头浅景深微距缓推",
     "P21", ["FORENSIC_HANDS"], "浅景深微距缓推", "镜片轻放，纸袋轻响，极静", "冷白窄光，强明暗对比"),
    (6, "驾驶座的一根头发，线粒体检测也指向他。",
     "旧车驾驶座椅与检测记录：一束侧光照出座椅织物的磨损纹理，"
     "一只手把一张无字记录卡轻轻对齐在座椅边；镜头侧面极缓推近",
     "P22", ["STALKER_HANDS"], "侧面极缓推近", "纸卡轻擦，车内静默", "侧光暖灰对浓暗车内，浅景深"),
    (6, "二零零九年，陪审团裁定谋杀与绑架罪名成立。",
     "法庭长廊：高窗投下斜长光带，厚重木门缓缓合拢，长椅上搁着一份无字卷宗，"
     "画面无人；镜头沿走廊缓推",
     "P23", [], "沿走廊缓推", "木门合拢，脚步回音", "冷灰高窗光，暗角，强明暗对比"),
    (6, "三月二十日，判死刑，另加十四年八个月。",
     "法院台阶与热带之外的冷雨：一名年长女性的伞沿背影缓缓走下台阶，"
     "水洼映着灰白天空，面孔不可辨；镜头长焦缓慢横移",
     "P24", ["SISTER_BACK"], "长焦缓慢横移", "雨打伞面，远处车流", "灰白阴天，低饱和"),
    (6, "可智力障碍之争，让判决十八年没落定。",
     "档案室与一叠装订卷宗：一册又一册空白卷宗被轻轻放回书架，"
     "百叶窗光影缓慢移过书脊，窗外天色渐暗；镜头侧面极缓横移",
     "P25", ["FORENSIC_HANDS"], "侧面极缓横移", "书脊摩擦，空调低鸣", "百叶窗条纹光对深暗"),

    # ---------------- N06 她留下的法（150–180s）收束与开放提问 ----------------
    (6, "二零一八年，最高法院维持定罪，发回复核。",
     "高窗光带下的长廊：一份无字判决纸页被手缓缓抚平，光带移过纸面，"
     "画面不见任何徽章或文字；镜头俯拍缓推",
     "P26", ["FORENSIC_HANDS"], "俯拍缓推", "纸面轻响，钟摆声", "冷灰高窗光，暗角深"),
    (6, "二零二三年法院再驳回，二零二六年仍在辩论。",
     "空会议长桌与两排座椅：桌面只剩一只空水杯与一叠无字纸页，"
     "窗外冬光渐暗，画面无人；镜头门内低视角极缓推近",
     "P27", [], "门内低视角极缓推近", "木椅轻响，留白", "冷白侧光对深暗长桌"),
    (6, "她家人推动修订反跟踪法，被称为乔迪法。",
     "旧木桌与空白法案文本：一只手把一页无字文本与一支旧钢笔轻轻对齐，"
     "旁边压着一朵已经褪色的白玫瑰；镜头微距缓推",
     "P28", ["SISTER_BACK"], "微距缓推", "钢笔轻放，纸页摩擦", "暖琥珀线索光对冷暗，浅景深"),
    (6, "十年无人察觉的目光，本可以被更早拦下。",
     "简朴门廊与纪念白烛：一位年长几岁的女性背影坐在旧木椅上，"
     "手扶空白纪念册，烛火在冬风里轻轻摇动，面孔不可辨；镜头门内低视角缓推后微升格",
     "P29", ["SISTER_BACK"], "门内低视角缓推后微升格", "烛芯轻响，晚风，留白", "烛光暖余晖对深暗屋檐"),
    (6, "如果当年有人报警，结局会不会不同？",
     "深夜空走廊与一盏灯：一份空白卷宗合拢在长椅上，灯影缓缓摇动，"
     "通道尽头是浓黑，画面淡出黑屏；镜头沿走廊极缓拉远后淡出",
     "P30", [], "沿走廊极缓拉远后淡出", "灯丝电流声，风声，留白", "冷黄孤灯对浓黑，强明暗对比"),
]

CHAPTER_BOUNDS = [
    (0, 30, "九岁那道目光"),
    (30, 60, "消失的周五"),
    (60, 90, "沿途的谎言"),
    (90, 120, "厕所里的证物"),
    (120, 150, "指甲里的答案"),
    (150, 180, "她留下的法"),
]

SEED_OVERRIDES: dict[int, int] = {}

# 钩子大字：白字黑边、居中偏下（MarginV=275），每条严格 2 秒。
HOOKS = [
    {"id": "H1", "start": 0.0, "end": 2.0, "text": "9岁被偷窥 · 10年不知情", "style": "big_white_black_outline"},
    {"id": "H2", "start": 6.0, "end": 8.0, "text": "19岁 · 天才舞者", "style": "big_white_black_outline"},
    {"id": "H3", "start": 24.0, "end": 26.0, "text": "他13岁那年", "style": "big_white_black_outline"},
    {"id": "H4", "start": 36.0, "end": 38.0, "text": "11:50后失联", "style": "big_white_black_outline"},
    {"id": "H5", "start": 48.0, "end": 50.0, "text": "浅蓝凯迪拉克", "style": "big_white_black_outline"},
    {"id": "H6", "start": 66.0, "end": 68.0, "text": "三个朋友全否认", "style": "big_white_black_outline"},
    {"id": "H7", "start": 90.0, "end": 92.0, "text": "公厕里的证物", "style": "big_white_black_outline"},
    {"id": "H8", "start": 120.0, "end": 122.0, "text": "指甲里的DNA", "style": "big_white_black_outline"},
    {"id": "H9", "start": 138.0, "end": 140.0, "text": "2009判死刑", "style": "big_white_black_outline"},
    {"id": "CTA", "start": 174.0, "end": 176.0, "text": "结局本可改写？", "style": "big_white_black_outline"},
]

# 金色注释：MarginV=200，只补可核实事实，构成可收藏的时间线与证据清单。
EXPLAINERS = [
    {"start": 6.1, "end": 11.9, "text": "1987-09-26 出生 · 堪萨斯州阿肯色城", "color": "gold"},
    {"start": 12.1, "end": 17.9, "text": "国家荣誉协会 · 高中四名毕业致辞代表之一", "color": "gold"},
    {"start": 18.1, "end": 23.9, "text": "考利县社区学院药剂学预科 · Tigerette 舞蹈队队长", "color": "gold"},
    {"start": 24.1, "end": 29.9, "text": "庭证：他13岁时曾偷看乔迪与姐姐（年龄按出生年份推算）", "color": "gold"},
    {"start": 30.1, "end": 35.9, "text": "2007-01-05 上午排练结束 · 此后与家人失联", "color": "gold"},
    {"start": 36.1, "end": 41.9, "text": "母亲16:00到家：邮箱空、浴室干 → 傍晚报警", "color": "gold"},
    {"start": 42.1, "end": 47.9, "text": "校园监控：10:18–11:48 浅蓝凯迪拉克多次进出", "color": "gold"},
    {"start": 48.1, "end": 53.9, "text": "目击者：中午后她坐副驾，驾驶者为高大男性", "color": "gold"},
    {"start": 54.1, "end": 59.9, "text": "庭证：10名女性陈述2001–2007遭骚扰、跟踪或掳走", "color": "gold"},
    {"start": 60.1, "end": 65.9, "text": "其父约18:50在钓鱼湖以西接他，当时浑身湿透沾泥", "color": "gold"},
    {"start": 66.1, "end": 71.9, "text": "他称车陷泥坑、步行六小时；同行三人否认同行", "color": "gold"},
    {"start": 72.1, "end": 77.9, "text": "1月2日夜：好友被同一辆浅蓝车尾随至警局", "color": "gold"},
    {"start": 78.1, "end": 83.9, "text": "前女友证言：他常带她去 Kaw 野生动物区", "color": "gold"},
    {"start": 84.1, "end": 89.9, "text": "1月6日 21:45 以非法侵入校园等罪名被捕", "color": "gold"},
    {"start": 90.1, "end": 95.9, "text": "湖边公厕：寄给父母的信、舞鞋、钱包、一只人字拖", "color": "gold"},
    {"start": 96.1, "end": 101.9, "text": "鞋印与他吻合；人字拖印通向卡瓦野生动物区", "color": "gold"},
    {"start": 102.1, "end": 107.9, "text": "1月9日：潜水员打捞沉车；同日于木堆下发现遗体", "color": "gold"},
    {"start": 108.1, "end": 113.9, "text": "右手指甲 Y-STR：无法排除他，可排除约99%男性", "color": "gold"},
    {"start": 114.1, "end": 119.9, "text": "驾驶座头发线粒体DNA：可排除约99.77%人口", "color": "gold"},
    {"start": 120.1, "end": 125.9, "text": "2009-02 陪审团裁定资本谋杀＋加重绑架罪成", "color": "gold"},
    {"start": 126.1, "end": 131.9, "text": "2009-03-20 判死刑＋176个月；2018-06-15 发回复核", "color": "gold"},
    {"start": 132.1, "end": 137.9, "text": "2023-04 驳回智力障碍主张；2026-01-27 最高法院辩论", "color": "gold"},
    {"start": 138.1, "end": 143.9, "text": "2008年「乔迪法」扩大跟踪定义、允许执法提前介入", "color": "gold"},
    {"start": 144.1, "end": 149.9, "text": "截至2027-01-02 死刑未执行、无执行排期", "color": "gold"},
    {"start": 150.1, "end": 155.9, "text": "2018年最高法院维持定罪，仅就智力障碍问题发回", "color": "gold"},
    {"start": 162.1, "end": 167.9, "text": "遗体发现两日后，追悼会约两千人参加", "color": "gold"},
]

HIGHLIGHT_PHRASES = [
    "九岁", "十年", "天才舞者", "隔着玻璃", "十一点五十", "浅蓝凯迪拉克",
    "三个朋友", "公厕", "人字拖", "指甲里的DNA", "判死刑", "十八年",
    "乔迪法", "本可以被更早拦下",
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
    "end_title": "美国堪萨斯 · 乔迪·桑德霍姆案",
    "end_subtitle": "1987 – 2007 · 她留下的法律，比阴影更早照亮后来的人",
    "cover_text": "9岁被偷窥，10年不知情",
    "publish_title": "9岁被偷窥十年却毫无察觉，19岁那天她再没回家｜2007年美国阿肯色城乔迪案",
    "publish_intro": (
        "1987年出生的乔迪·桑德霍姆，是堪萨斯州阿肯色城最耀眼的少女：国家荣誉协会成员、"
        "毕业致辞代表、考利学院舞蹈队队长。庭证显示，比她大三岁的贾斯汀·瑟伯在十三岁时"
        "就曾隔着玻璃偷看她和姐姐；按出生年份推算，那年乔迪九岁上下。十多年里她毫无察觉，"
        "而瑟伯已多次骚扰、尾随身边的女生。2007年1月5日排练结束后，十九岁的乔迪消失；"
        "母亲发现空邮箱与干燥的浴室后报警。瑟伯谎称车陷泥坑、步行六小时，同行证人却全盘否认；"
        "湖边公厕里陆续找到寄给乔迪父母的信、舞鞋、钱包、绣名夹克与人字拖，鞋印与他吻合。"
        "1月9日，沉车被打捞，遗体在野生动物区的木堆下被发现，指甲内DNA与驾驶座头发均无法排除他。"
        "2009年他因资本谋杀与加重绑架罪被判死刑；2018年堪萨斯州最高法院维持定罪、仅就智力障碍"
        "问题发回复核，2023年地区法院再次驳回，2026年1月最高法院再度开庭辩论，至今未执行。"
        "她的家人推动修订反跟踪法，被称为「乔迪法」。视频为AI动画情景重现、非真实影像，"
        "已按平台要求自主声明；人物为虚构演员式形象，不作任何真相对应。"
    ),
    "publish_question": "十年无人察觉的目光，本可以被更早拦下——如果当年有人报警，结局会不会不同？",
    "hashtags": [
        "#真实案件", "#案件解说", "#乔迪桑德霍姆案", "#反跟踪法", "#悬疑案件", "#迷案解码人",
    ],
    "collection_note": (
        "【可收藏 · 时间线与证据清单】1987-09-26 乔迪出生 → 庭证：瑟伯13岁时隔窗偷看两姐妹"
        "（她约9岁）→ 2001–2007 十名女性出庭陈述被骚扰/跟踪/掳走 → 2007-01-02 好友被浅蓝车尾随至警局 → "
        "2007-01-05 11:50后失联，监控10:18–11:48拍到浅蓝凯迪拉克 → 01-06 21:45 被捕 → "
        "01-07 湖边公厕发现信件、舞鞋、钱包、人字拖与吻合鞋印 → 01-09 打捞沉车、发现遗体 → "
        "指甲Y-STR与驾驶座头发线粒体DNA均无法排除他 → 2008「乔迪法」通过 → "
        "2009-02 定罪、03-20 判死刑＋176个月 → 2018-06-15 最高法院维持定罪并发回复核 → "
        "2023-04 驳回智力障碍主张 → 2026-01-27 最高法院辩论，截至2027-01-02无终局裁决。"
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
            "seed": retry_seeds.get(sid, SEED_OVERRIDES.get(index, 2007010500 + index)),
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
            "explainer": "金色小字，画面中间偏下（MarginV=200），只补充可核实时间线与证据清单",
            "end_title": "只在最后一镜由后期添加标题文字，AI源片禁止自绘文字",
        },
    }

    fact_check = {
        "status": "堪萨斯州最高法院判决书 State v. Thurber (No. 102,605, 2018) 与 AP、KWCH、KSN、CJOnline 等公开报道交叉核实",
        "as_of": "2027-01-02",
        "legal_note": "2009年陪审团裁定资本谋杀与加重绑架罪成，3月20日判死刑并另加176个月；"
                      "2018-06-15 堪萨斯州最高法院维持定罪，仅就智力障碍问题发回重审；"
                      "2023-04 地区法院驳回智力障碍主张；2026-01-27 最高法院口头辩论，"
                      "截至2027-01-02未见公开终局裁决，死刑未执行、无执行排期。"
                      "「从9岁被偷窥十年」为庭证「他13岁时偷看两姐妹」按出生年份推算与媒体叙事口径，"
                      "不写成法院直接认定。",
        "sources": [
            {"publisher": "堪萨斯州最高法院 / Justia", "date": "2018-06-15",
             "url": "https://law.justia.com/cases/kansas/supreme-court/2018/102605.html",
             "supports": "案情时间线、监控10:18–11:48、公厕证物、DNA鉴定、陪审团裁决与176个月、发回重审"},
            {"publisher": "AP / WIBW", "date": "2009",
             "url": "https://www.wibw.com/content/news/witnesses-thurber-stalked-abducted-girls-for-years-15094321.html",
             "supports": "十名女性出庭陈述、一名旧友作证他13岁时偷看乔迪与姐姐"},
            {"publisher": "The Topeka Capital-Journal", "date": "2009-02-18",
             "url": "https://www.cjonline.com/story/news/politics/state/2009/02/18/jury-recommends-death-for-slaying/16490265007/",
             "supports": "陪审团定罪与建议死刑日期、检方量刑陈述"},
            {"publisher": "San Diego Union-Tribune / Winfield Courier", "date": "2009-03-20",
             "url": "https://www.sandiegouniontribune.com/2009/03/20/judge-sentences-kan-man-to-death-in-student-death/",
             "supports": "2009年3月20日判处死刑及176个月、驳回新审与智力障碍动议"},
            {"publisher": "The Topeka Capital-Journal", "date": "2018-06-15",
             "url": "https://www.cjonline.com/news/20180615/court-upholds-justin-thurbers-convictions-in-death-of-jodi-sanderholm-orders-intellectual-capacity-review",
             "supports": "最高法院维持定罪并按2016年修订标准发回智力障碍复核"},
            {"publisher": "KWCH", "date": "2024-05-17",
             "url": "https://www.kwch.com/2024/05/17/report-convicted-murderer-justin-thurber-not-intellectually-disabled/",
             "supports": "2023年4月地区法院裁定无足够理由认定智力障碍"},
            {"publisher": "KWCH", "date": "2026-01-27",
             "url": "https://www.kwch.com/2026/01/27/exhausting-frustrated-family-speaks-out-kansas-supreme-court-hears-arguments-death-row-appeal-justin-thurber",
             "supports": "2026年1月27日最高法院开庭辩论、未宣布裁决、家属采访"},
            {"publisher": "KSN / NewsBreak", "date": "2026",
             "url": "https://www.newsbreak.com/ksn-news-1589928/4463613724113-2007-murder-case-returns-to-kansas-supreme-court-victim-s-family-tired-of-appeals",
             "supports": "2008年「乔迪法」与姐姐关于法律改变的回忆"},
            {"publisher": "Fox News", "date": "2007",
             "url": "https://www.foxnews.com/story/subway-restaurant-worker-charged-with-murder-of-kansas-college-student.amp",
             "supports": "案发初期指控、舞队成员被尾随、前女友限制令线索"},
            {"publisher": "奇闻观察室（主创参考视频）", "date": "2024-06-07",
             "url": "https://www.youtube.com/watch?v=zdvxg2EL60c",
             "supports": "选题与「9岁偷窥/十年」叙事线索；冲突口径已在 FACT_CHECK.md 标注待复核"},
        ],
        "editorial_cautions": [
            "首秒钩子取自庭证「13岁偷看两姐妹」与出生年份推算，金色注释明确标注推算口径，不写成法院直接认定。",
            "纠正中文自媒体「2018年最高法院推翻判刑/无罪」误传：实为维持定罪、仅就智力障碍发回复核。",
            "「20多名女性」与「10名女性出庭」口径冲突：正片只写「多名女性」，金色注释用庭证数字10。",
            "不展示遗体、伤口、血迹、裸露、性侵/扼颈过程、树枝塞入身体等描写画面；不还原凶手真实面部特征。",
            "全部人物为虚构演员式形象，不使用真实照片做再创作；全片常驻「AI动画情景重现 · 非真实影像」。",
            "抖音精选标准：单案深挖、首秒反常事实、每30秒一次转折、金色注释时间线与证据清单作为收藏点；发布页自主声明内容由AI生成。",
            "去AI味：纪实摄影质感、真实皮肤纹理与瑕疵、实用光源、胶片颗粒、非对称构图；不规避AI生成标识。",
            "配乐为原创程序化低音悬疑氛围音乐，无第三方版权；旁白期间自动压低，保证解说清晰与逐字听检通过。",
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
            "三层音频：旁白（shot-locked）＋轻量程序化环境音效＋原创程序化低音悬疑配乐（make_bgm.py）；配乐在解说期间自动闪避，绝不盖住解说，不使用第三方版权音乐。",
        ],
    }
    (HERE / "story.json").write_text(json.dumps(project, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    rows = [
        f"# {TITLE}", "",
        "抖音横屏｜1920×1080｜16:9｜24fps｜180秒｜30个Agnes Video 2.5 Flash动画片段｜原创低音悬疑配乐（自动闪避）。",
        "抖音精选结构：单案深挖｜首秒抛九岁被偷窥十年不知情｜每30秒一次转折｜金色注释时间线与证据清单作为收藏点。",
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
        "## AI 内容自主声明", "", "本视频画面为AI动画情景重现、非真实历史影像；配乐为原创程序化生成。发布时请在「高级设置→发文助手自主声明」勾选「内容由AI生成」。", "",
        "## 话题", "", " ".join(presentation["hashtags"]), "",
        "## 片尾", f"{presentation['end_title']}｜{presentation['end_subtitle']}",
    ]) + "\n"
    (HERE / "抖音发布文案.md").write_text(publish, encoding="utf-8")
    print(f"WROTE {len(shots)} shots / {cursor}s / {len(chapters)} chapters / narration chars={sum(len(s['narration']) for s in shots)}")
    return project


if __name__ == "__main__":
    build()
