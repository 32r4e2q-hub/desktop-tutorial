#!/usr/bin/env python3
"""《闵记旅馆灭门案：他潜逃二十二年成了作家》—— 第五十期 · 唯一内容源。

案情：一九九五年十一月二十九日深夜，浙江湖州织里镇晟舍村闵记饭店旅馆，
老板闵某生、老板娘钱某英、十二岁的孙子闵某与山东籍客商于某峰四人被钝器杀害；
两名安徽南陵同乡汪维明、刘永彪劫得现金一百余元与金戒指一枚后潜逃。
二十二年间，刘永彪回乡写作、出书获奖、二零一三年加入中国作家协会，
汪维明在上海以公司法人身份活动。二零一七年，湖州警方重检当年干燥保存的
二十六枚烟蒂，DNA 未直接比中，加做 Y-STR 家系比对锁定刘氏家系，八月十一日二人落网；
因超过二十年追诉期限，最高检于同年十二月二十九日核准追诉。
二零一八年一审死刑，二零一九年二月二审维持、十月二十二日执行死刑。
二零二六年热播剧《悬案》第二案《卞记旅馆抢劫案》即改编自本案。

事实见 FACT_CHECK.md，凡该文件未列出的细节一律不进脚本；凡口径有出入的一律取稳妥表述。
全部人物为虚构演员式形象，只给背影/侧脸/局部，不还原真实肖像；不展示遗体、施暴与任何武器。
面向抖音精选计划：获得感（26枚烟蒂/Y-STR/核准追诉/剧与史实对照）、
共鸣感（22年守物证与12岁孩子）、惊喜感（热播剧切入＋不猜凶手改看凶手）。

    python3 production/minji1995/build_story.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "闵记旅馆灭门案_他潜逃二十二年成了作家"
BRANCH = "arena/ewha2002-desktop-tutorial"
FILM_NAME = "闵记旅馆灭门案_他潜逃二十二年成了作家_三分钟_带声音.mp4"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


# 风格：九十年代江南水乡小镇的闵记饭店旅馆、皖南农舍旧书桌、上海写字楼、
# 物证室与检验台、湖州中院法庭；另有一九九五年以后的旧档案桌与清晨门廊。
# 冷青灰悬疑纪实调，暖琥珀只留给「旧书桌与家的记忆」和「线索特写」，形成冷暖对撞。
# 黑色电影式高反差：大面积暗部加一束主光，人脸半明半暗；胶片颗粒、暗角与长焦压缩。
# 人物只给背影、侧脸、局部、剪影，不出现清晰正脸；所有文字后期烧录。
STYLE = (
    "【STYLE】电影级写实动画情景复原，明确标注为非真实历史影像；35mm胶片质感、浅景深、长焦压缩，"
    "黑色电影式的冷峻悬疑犯罪纪实氛围；一九九五年中国江南水乡小镇与皖南、上海："
    "青石板路与白墙黛瓦、九十年代小旅馆的木门走廊与登记台、五金铺木柜台、"
    "皖南农舍窗下旧木桌与书架、上海旧写字楼玻璃门、物证室金属架与透明封存盒、"
    "冷光检验台、地方法院木质法庭与长廊、清晨旅馆门廊；"
    "整体压暗（平均亮度约七成以下）、绝不过曝、低饱和，冷青与灰蓝双色打底，"
    "暖琥珀光只留给旧书桌记忆与线索特写；胶片颗粒与暗角；"
    "真实人体比例与自然皮肤纹理，九十年代发型与衣着，人物均为虚构演员式形象、不还原任何真实人物肖像；"
    "每个镜头内部两个动作节拍，真实连续运动（呼吸、眨眼、纸页翻动、浮尘、雨丝、门帘摆动、灯光闪烁），"
    "慢推、慢摇、跟背影、过肩、门缝低视角、压抑的倾斜构图，禁止甩镜与无意义旋转；"
    "16:9横屏宽银幕，主体置于三分线，底部六分之一留作字幕安全区；"
    "场景必须带生活痕迹（旧布鞋、课桌与书包、搪瓷杯、空白登记簿、牛皮纸包、老式挂钟、雨后台阶），"
    "同一场景不重复超过两镜；所有文字一律后期烧录，AI源片禁止自绘文字。"
)

NEGATIVE = (
    "【NEGATIVE】卡通，Q版，动漫，夸张表情，过度饱和，过曝，白色天空空镜，文字，水印，字幕，可读文字，"
    "真实姓名，真实肖像，电视剧剧照，演员面孔，血腥，伤口，遗体，尸体，血液，血迹，绑缚，绳结，"
    "窒息过程，施暴动作，暴力过程，榔头，铁锤，工具特写，武器，刀具，畸形手指，多余肢体，人物面部崩坏，"
    "婴儿或儿童清晰正脸，低清晰度，画面闪烁，风格突变，竖屏构图，黑边，静态图加推拉，幻灯片，拼版，"
    "伪招牌，网红脸，恐怖片海报感，新闻台标。"
)

# 角色锚点（虚构演员式形象）。受害人与关联人均只给背影/侧脸/局部，不出现清晰正脸。
CHARACTERS = {
    "ELDER_HANDS": "【C01锚点】老年男性的手与纸页局部：布满皱纹与老年斑，抚过泛黄卷宗、空白证书封皮与旧照片，只见手与纸边，不出现面部",
    "MAN_HANDS": "【C02锚点】中年男性的手与小臂局部：指节粗大，深蓝夹克袖口磨白，停在空抽屉边缘或旧信封旁，只见手与物件，不出现面部",
    "SUSPECT_SILHOUETTE": "【C03锚点】三十岁上下东亚男性的逆光剪影与背影，九十年代深色夹克，只见轮廓与肩线，不出现清晰正脸；虚构演员式形象，不还原任何真实人物肖像",
    "WRITER_BACK": "【C04锚点】中年东亚男性伏案写作的逆光背影与执笔手部局部，旧毛衣与袖口，只见肩线与手，不出现正脸；虚构演员式形象",
    "BUSINESS_BACK": "【C05锚点】中年东亚男性西装背影，拎素色公文包，站在玻璃门与百叶窗光影之间，面孔不可辨；虚构演员式形象",
    "GLOVE_HANDS": "【C06锚点】白色检验手套的双手与洁净托盘、空白谱系图纸局部，动作克制专注，只见手与物，不出现面部",
    "DETECTIVE_BACK": "【C07锚点】老年东亚男性（刑警）的逆光背影，深蓝旧外套，肩背微挺，站在物证架前，只见肩线与一只抚过架沿的手，不出现正脸",
    "CHILD_BACKPACK": "【C08锚点】九十年代洗旧的小学生帆布书包与一本合上的无字课本静物特写，搁在窗台或门廊木凳上，画面中不出现任何儿童或人脸",
}
CHARACTER_SEEDS = {
    "ELDER_HANDS": 1995112901, "MAN_HANDS": 1995112902,
    "SUSPECT_SILHOUETTE": 1995112903, "WRITER_BACK": 1995112904,
    "BUSINESS_BACK": 1995112905, "GLOVE_HANDS": 1995112906,
    "DETECTIVE_BACK": 1995112907, "CHILD_BACKPACK": 1995112908,
}
CHARACTER_REFERENCE_IDS = {
    "ELDER_HANDS": "C01", "MAN_HANDS": "C02",
    "SUSPECT_SILHOUETTE": "C03", "WRITER_BACK": "C04",
    "BUSINESS_BACK": "C05", "GLOVE_HANDS": "C06",
    "DETECTIVE_BACK": "C07", "CHILD_BACKPACK": "C08",
}

# duration, narration, visual beat, design references, character roles, camera, sound, color
# 30 镜 × 6 秒 = 180 秒。数字一律中文读法，旁白一镜一句。
ROWS = [
    # ---------------- N01 那个夜晚（0–30s）----------------
    (6, "热播剧里的作家凶手，现实里真加入过作协。",
     "旧书桌台灯下，一份空白的会员证封皮与一叠泛黄卷宗并排，"
     "一道苍老的逆光背影停在窗前，面孔不可辨；镜头长焦缓慢前推，微升格",
     "P01", ["ELDER_HANDS"], "长焦缓慢前推，微升格", "纸页轻响，空屋回音，一下心跳", "冷青暗部，一束台灯暖光"),
    (6, "一九九五年十一月，浙江湖州织里镇。",
     "九十年代江南小镇街巷：青石板路与白墙黛瓦，老旅馆木门半掩，"
     "傍晚薄雾里一辆自行车缓缓驶过，窗内透出暖灯；镜头低角度缓慢横移",
     "P02", [], "低角度缓慢横移", "远处人语，自行车铃，风吹檐角", "暮色灰蓝对屋内暖黄"),
    (6, "一夜之间，闵记旅馆里四个人再没醒来。",
     "老旅馆二楼走廊：两扇木门半掩，走廊尽头一盏灯忽明忽暗，"
     "地上散落一只旧布鞋与一页空白登记纸，画面中无人；镜头门缝低视角缓推",
     "P03", [], "门缝低视角缓推", "木门轻响，灯线电流声，极静", "冷青压暗，一束侧光"),
    (6, "老板夫妇、十二岁的孙子，还有一位山东客商。",
     "二楼窗台上的静物特写：一只洗旧的小书包与合上的无字课本，"
     "旁边是半杯冷茶与一件叠好的外套，窗外天光惨白；镜头微距横移",
     "P04", ["CHILD_BACKPACK"], "微距横移", "瓷器轻碰，风推窗缝，留白", "冷白窗光对室内暗"),
    (6, "凶手翻遍房间，只抢到一百多块和一枚戒指。",
     "昏暗桌面与拉开的空抽屉：几枚旧硬币与一枚素圈戒指轮廓静静躺着，"
     "一双粗指节的手停在抽屉边缘没有触碰；镜头俯拍极缓推近",
     "P05", ["MAN_HANDS"], "俯拍极缓推近", "抽屉木轨轻响，纸页摩擦", "一束暖光对全屋暗"),

    # ---------------- N02 那条夜路（30–60s）----------------
    (6, "第二天上午，孩子没去上学，人们才敲门。",
     "清晨小学门口空荡的自行车棚与通向老旅馆的石板路，"
     "晨雾里一个背书包的少年背影渐远，只见背影、不出现正脸；镜头长焦缓摇",
     "P06", [], "长焦缓摇", "远处上课铃，晨风，脚步渐远", "晨雾灰蓝，低饱和"),
    (6, "两名安徽南陵的同乡，案发前住进了旅馆。",
     "旅馆登记台上一页空白登记簿与两支圆珠笔，"
     "台灯下两道模糊的逆光肩线在柜台前停留，面孔不可辨；镜头过肩浅景深",
     "P07", ["SUSPECT_SILHOUETTE"], "过肩浅景深", "笔尖轻叩，纸页翻动，远处街声", "台灯暖黄对暗厅"),
    (6, "动手之前，他们先上街备好了工具。",
     "九十年代小镇五金铺的木柜台：一只牛皮纸包与一卷素绳被推到柜台边，"
     "老板背身转身整理货架，不展示任何金属器具；镜头低角度缓推",
     "P08", [], "低角度缓推", "柜台轻响，街边车铃，压低人语", "冷白日灯对木柜暗影"),
    (6, "当年没有监控，也没有实名入住登记。",
     "空荡的旅馆前厅与老式挂钟，墙上空白无字的告示栏，"
     "玻璃门映出模糊街影，画面中无人；镜头固定长镜后极缓推近",
     "P09", [], "固定长镜极缓推近", "挂钟走针，檐外风声，极静", "冷灰顶光，阴影浓重"),
    (6, "案子悬了整整二十二年，小镇天黑就关门。",
     "入夜后的小镇巷口：一扇扇木门相继合拢，檐下灯泡昏黄，"
     "雨后石板映出微光，行人背影匆匆；镜头手持缓摇后定格",
     "P10", [], "手持缓摇后定格", "木门合拢，雨滴檐下，远去脚步", "冷蓝雨夜对微暖灯丝"),

    # ---------------- N03 双面人生（60–90s）----------------
    (6, "其中一人回了老家，埋头写小说和散文。",
     "皖南农舍窗下的旧木桌：一叠稿纸与一盏老式台灯，"
     "一个中年男性的逆光背影伏案书写，只见肩线与执笔的手；镜头侧光缓推",
     "P11", ["WRITER_BACK"], "侧光缓推", "笔尖划纸，灯丝轻响，夜虫", "台灯暖琥珀对全屋暗"),
    (6, "他出书、获奖，公开资料称写了两百多万字。",
     "旧书架与桌面上一排素色书脊（全部无可读文字），"
     "一双布满老年斑的手把新印的纸页轻轻码齐，窗外日光斜照浮尘；镜头俯拍缓推",
     "P12", ["ELDER_HANDS"], "俯拍缓推", "纸页码齐，木板轻响，浮尘静默", "暖日光对书架暗部"),
    (6, "二零一三年，他加入中国作家协会。",
     "一张空白的证书封皮与淡淡烫金压痕（无可读文字）搁在木桌上，"
     "一束侧光掠过纸面，一双老手停在边缘；镜头微距缓推",
     "P13", ["ELDER_HANDS"], "微距缓推", "纸面轻响，钟摆声被放大", "冷白侧光，暗部极深"),
    (6, "另一人去了上海，以公司法人身份活动。",
     "上海旧写字楼的玻璃门与百叶窗光影：一道西装背影走进电梯间，"
     "手中拎着素色公文包，面孔不可辨；镜头长焦缓慢前推",
     "P14", ["BUSINESS_BACK"], "长焦缓慢前推", "电梯提示音，脚步回音，远处车流", "冷蓝玻璃对暖黄大堂"),
    (6, "白银案告破后，两人彻底断了往来。",
     "两张旧木椅分置长桌两端，窗外的雨把玻璃模糊，"
     "桌上一部老式电话静默，画面中无人；镜头固定长镜缓拉",
     "P15", [], "固定长镜缓拉", "雨打玻璃，电话无声，留白", "冷灰雨光对深暗室内"),

    # ---------------- N04 二十六枚烟蒂（90–120s）----------------
    (6, "可当年现场留下的烟蒂，一直被干燥保存。",
     "物证室的金属架与一排透明物证盒（全部无字标签），"
     "一束冷白顶光落在几只素色纸封袋上，空气浮尘缓动；镜头缓慢前推",
     "P16", [], "缓慢前推", "金属架轻响，空调低鸣，极静", "冷白顶光，暗部压深"),
    (6, "二零一七年，专案组重新检验二十六枚烟蒂。",
     "检验台灯下，戴着白色手套的双手用镊子把几枚烟蒂轮廓放入洁净托盘，"
     "只见手与物，不出现面部；镜头微距横移",
     "P17", ["GLOVE_HANDS"], "微距横移", "镊子轻碰，托盘落桌，呼吸压低", "冷白无影光，金属微反光"),
    (6, "基因库没直接比中，就加做家系比对。",
     "冷光下的检验台与一叠空白谱系图（无可读文字），"
     "一支笔沿虚线缓缓划过，窗玻璃映出模糊人影；镜头俯拍缓推",
     "P18", ["GLOVE_HANDS"], "俯拍缓推", "笔尖划纸，纸页翻动，日光灯嗡鸣", "冷青荧光，阴影浓重"),
    (6, "芜湖比中刘氏家系，八月八日血样比中。",
     "清晨的皖南县城小区楼下：一辆警车停在树荫里，"
     "单元门轻轻合上，斑驳树影掠过墙面，无人正脸；镜头长焦固定",
     "P19", [], "长焦固定", "单元门合拢，远处鸟鸣，脚步压低", "晨光斜切，高反差树影"),
    (6, "八月十一日凌晨，两人分别在上海和南陵落网。",
     "黎明前的住宅楼道：一盏声控灯亮起，一道逆光背影在门边停住，"
     "走廊尽头空无一人，面孔不可辨；镜头门内低视角缓推",
     "P20", ["SUSPECT_SILHOUETTE"], "门内低视角缓推", "声控灯轻响，脚步停顿，极静", "强明暗对比，冷白灯对深暗"),

    # ---------------- N05 核准追诉（120–150s）----------------
    (6, "案子过了二十年，按时效本该不再追诉。",
     "旧法典书脊与摊开的空白法条页（无可读文字），"
     "一束高窗光斜切在纸面，一只手停在页边没有翻动；镜头俯拍缓推",
     "P21", ["ELDER_HANDS"], "俯拍缓推", "纸页微响，钟摆，压低的呼吸", "冷白高窗光对暗桌"),
    (6, "但当年已立案，最高检核准了追诉。",
     "庄重的会议室长桌与一叠装订卷宗（无可读文字），"
     "百叶窗光影缓慢移过桌面，画面中无人；镜头侧面缓慢前推",
     "P22", [], "侧面缓慢前推", "远处低语，纸页翻动，木椅轻响", "冷白侧光，灰调"),
    (6, "二零一八年六月，湖州中院三长同庭开庭。",
     "旧法庭高背椅、长桌与静置的法槌，百叶窗把光切成横条，"
     "两道逆光背影分坐两侧，面孔不可辨；镜头侧面缓推",
     "P23", ["SUSPECT_SILHOUETTE"], "侧面缓推", "木槌轻响回音，压低的私语", "冷白侧光，暗角深"),
    (6, "法庭上，辩护人递上了作协证和获奖证书。",
     "法庭桌面上两只素色证书封皮（无可读文字）与一叠卷宗并排，"
     "一束冷光落在纸缘，一只手停在证书旁；镜头微距横移",
     "P24", ["ELDER_HANDS"], "微距横移", "纸面摩擦，远处脚步", "冷白侧光，暗部极深"),
    (6, "二零一九年十月，两人被执行死刑。",
     "法院走廊尽头厚重的木门缓缓合拢，一束高窗冷光收窄成细线，"
     "长椅上留着一份合拢的卷宗，画面中无人；镜头长焦缓拉",
     "P25", [], "长焦缓拉", "木门合拢，脚步声渐远，留白", "冷灰高窗光，暗角"),

    # ---------------- N06 剧与真（150–180s）----------------
    (6, "今年热播的《悬案》，第二案原型就是这里。",
     "旧放映室里一台老式放映机与空白银幕的轮廓，"
     "光束里浮尘缓缓流动，画面中不出现任何剧照或人物；镜头缓慢后拉",
     "P26", [], "缓慢后拉", "放映机轻响，林风般低鸣", "冷青暗部对银幕微光"),
    (6, "剧里的赌债、灭口和翻供，是戏剧改编。",
     "桌上一份摊开的空白剧本与一叠泛黄卷宗并排，"
     "纸页全部无字，一束侧光把两叠纸分成明暗两半；镜头俯拍缓推",
     "P27", ["ELDER_HANDS"], "俯拍缓推", "纸页翻动，房间极静", "一束侧光，明暗对半"),
    (6, "现实里，刑警把物证守了二十二年。",
     "物证室窗边，一位老刑警的逆光背影望着一排封存完好的纸袋，"
     "窗外暮色渐暗，一只手轻轻抚过架沿；镜头过肩浅景深缓推，微升格",
     "P28", ["DETECTIVE_BACK"], "过肩浅景深缓推，微升格", "指尖抚过金属架，晚风，留白", "暮色暖橙对冷青暗部"),
    (6, "剧本可以改写，可那二十二年改不了。",
     "清晨的老旅馆门廊，一束光穿过半掩木门落在空荡石板地上，"
     "门框边一只旧书包静静靠着，画面渐渐淡出；镜头极缓拉远，微升格",
     "P29", [], "极缓拉远，微升格", "木门吱呀，晨风，一声轻叹", "暖晨光对冷暗门廊"),
    (6, "四条人命，一纸判决。文学成就该不该影响量刑？",
     "一张被抚平的旧照片与一叠泛黄信件被一双布满老年斑的手轻轻合拢，"
     "窗外天光渐暗，画面渐淡出黑屏；只见手与纸边；镜头极缓拉远后淡出",
     "P30", ["ELDER_HANDS"], "极缓拉远后淡出", "纸面轻响，风声，留白", "暖黄旧照褪色转黑"),
]

CHAPTER_BOUNDS = [
    (0, 30, "那个夜晚"),
    (30, 60, "那条夜路"),
    (60, 90, "双面人生"),
    (90, 120, "二十六枚烟蒂"),
    (120, 150, "核准追诉"),
    (150, 180, "剧与真"),
]

SEED_OVERRIDES: dict[int, int] = {}

# 钩子大字：白字黑边、居中偏下（MarginV=275），每条严格 2 秒。
HOOKS = [
    {"id": "H1", "start": 0.0, "end": 2.0, "text": "真凶成了作家", "style": "big_white_black_outline"},
    {"id": "H2", "start": 12.0, "end": 14.0, "text": "四条人命", "style": "big_white_black_outline"},
    {"id": "H3", "start": 24.0, "end": 26.0, "text": "一百多块", "style": "big_white_black_outline"},
    {"id": "H4", "start": 60.0, "end": 62.0, "text": "双面人生", "style": "big_white_black_outline"},
    {"id": "H5", "start": 90.0, "end": 92.0, "text": "二十六枚烟蒂", "style": "big_white_black_outline"},
    {"id": "H6", "start": 120.0, "end": 122.0, "text": "核准追诉", "style": "big_white_black_outline"},
    {"id": "H7", "start": 138.0, "end": 140.0, "text": "作协证上庭", "style": "big_white_black_outline"},
    {"id": "H8", "start": 150.0, "end": 152.0, "text": "《悬案》原型", "style": "big_white_black_outline"},
    {"id": "H9", "start": 162.0, "end": 164.0, "text": "守了二十二年", "style": "big_white_black_outline"},
    {"id": "CTA", "start": 174.0, "end": 176.0, "text": "该不该影响量刑", "style": "big_white_black_outline"},
]

# 金色注释：MarginV=200，只补可核实事实。
EXPLAINERS = [
    {"start": 6.1, "end": 11.9, "text": "1995年11月29日·浙江湖州织里镇", "color": "gold"},
    {"start": 12.1, "end": 17.9, "text": "闵记饭店旅馆·202与203房间", "color": "gold"},
    {"start": 18.1, "end": 23.9, "text": "遇害4人·含12岁孙子与山东客商", "color": "gold"},
    {"start": 24.1, "end": 29.9, "text": "劫得现金100余元＋金戒指1枚", "color": "gold"},
    {"start": 30.1, "end": 35.9, "text": "11月30日上午·被发现", "color": "gold"},
    {"start": 42.1, "end": 47.9, "text": "无监控·无实名入住登记", "color": "gold"},
    {"start": 60.1, "end": 65.9, "text": "刘永彪·安徽南陵人", "color": "gold"},
    {"start": 66.1, "end": 71.9, "text": "据公开报道·发表作品200多万字", "color": "gold"},
    {"start": 72.1, "end": 77.9, "text": "2013年7月·加入中国作家协会", "color": "gold"},
    {"start": 78.1, "end": 83.9, "text": "汪维明·上海某投资咨询公司法人", "color": "gold"},
    {"start": 90.1, "end": 95.9, "text": "现场26枚烟蒂·干燥保存22年", "color": "gold"},
    {"start": 96.1, "end": 101.9, "text": "2017年6月·专案组重新检验", "color": "gold"},
    {"start": 102.1, "end": 107.9, "text": "DNA未直接比中·加做Y-STR", "color": "gold"},
    {"start": 108.1, "end": 113.9, "text": "芜湖比中刘氏家系·8月8日采血", "color": "gold"},
    {"start": 114.1, "end": 119.9, "text": "2017年8月11日·二人落网", "color": "gold"},
    {"start": 120.1, "end": 125.9, "text": "案发已超20年追诉期限", "color": "gold"},
    {"start": 126.1, "end": 131.9, "text": "2017年12月29日·最高检核准追诉", "color": "gold"},
    {"start": 132.1, "end": 137.9, "text": "2018年6月7日·湖州中院开庭", "color": "gold"},
    {"start": 138.1, "end": 143.9, "text": "辩护人提交作协证与获奖证书", "color": "gold"},
    {"start": 144.1, "end": 149.9, "text": "2019年10月22日·执行死刑", "color": "gold"},
    {"start": 150.1, "end": 155.9, "text": "2026年《悬案》·卞记旅馆案", "color": "gold"},
    {"start": 156.1, "end": 161.9, "text": "赌债/灭口/翻供为戏剧改编", "color": "gold"},
    {"start": 162.1, "end": 167.9, "text": "刑警严关炳·保存物证22年", "color": "gold"},
]

HIGHLIGHT_PHRASES = [
    "作协", "一百多块", "十二岁", "二十六枚烟蒂", "家系比对",
    "核准追诉", "作协证", "死刑", "戏剧改编", "二十二年", "量刑",
]

# 38 张参考图：C01–C08 人物、P01–P30 场景。ID 列表须与 build_reference.py 的 ALL 键一致。
REFERENCE_DESIGNS = {
    "characters": [f"C{i:02d}" for i in range(1, 9)],
    "scenes": [f"P{i:02d}" for i in range(1, 31)],
    "props": [],
    "note": "参考图需人工审核后写入 reference/approvals.json（含 sha256/dimensions）。"
            "未批准前 generate.py --validate 会报错，属于设计：先定造型与场景，再烧视频额度。"
            "各图设计说明见 build_reference.py 的 CHARACTER_PROMPTS / SCENE_PROMPTS。",
}

END_FADES = {30: 1.6}

PRESENTATION_TEXTS = {
    "end_title": "浙江湖州 · 闵记旅馆「11·29」",
    "end_subtitle": "1995 – 二十二年追凶",
    "cover_text": "四条人命只抢到一百多块，他却成了作协会员",
    "publish_title": "四条人命只抢到一百多块，他潜逃22年成了作协会员｜《悬案》原型闵记旅馆案",
    "publish_intro": (
        "一九九五年十一月二十九日深夜，浙江湖州织里镇闵记旅馆，老板夫妇、十二岁的孙子和一位山东客商遇害，"
        "凶手翻遍房间只抢到一百余元与一枚金戒指。二十二年间，两名安徽南陵同乡一个成了上海的公司法人，"
        "一个回乡写作、出书获奖、二零一三年加入中国作家协会。"
        "转机来自当年被按规范干燥保存的二十六枚烟蒂：二零一七年，警方重检后加做Y-STR家系比对，"
        "在芜湖比中刘氏家系，八月十一日二人落网。案发已过二十年追诉期限，最高检于同年十二月核准追诉；"
        "二零一八年一审死刑，二零一九年十月执行。"
        "今年热播剧《悬案》第二案《卞记旅馆抢劫案》改编自本案：剧里的赌债、灭口与翻供是戏剧改编，"
        "现实里刑警严关炳把物证守了二十二年。AI动画情景重现，非真实影像；人物为虚构演员式形象，不作真相对应。"
    ),
    "publish_question": "法庭上，辩护人递上了作协证和获奖证书。文学成就，该不该影响量刑？",
    "hashtags": [
        "#真实案件", "#案件解说", "#悬案", "#闵记旅馆案", "#抖音精选", "#迷案解码人",
    ],
}


def build() -> dict:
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
            f"{visual} 真实连续运动贯穿全镜，镜头运镜：{camera}；构图保持16:9横屏，"
            "主体置于三分线，底部字幕安全区保持低干扰；不要任何文字、标签、时间戳或招牌。"
        )
        shots.append({
            "id": sid, "kind": "agnes", "start": start, "duration": duration,
            "seconds": duration, "aspect": "16:9", "source_size": "720P",
            "narration_id": chapter, "narration": narration,
            "prompt": prompt, "purpose": visual, "characters": roles,
            "seed": SEED_OVERRIDES.get(index, 1995112900 + index),
            "camera": camera, "sound_design": sound,
            "color_grade": grade, "reference_ids": refs,
            "transition_in": "按本片冷青悬疑色调执行的短促电影转场，不改变事实内容",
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
            "explainer": "金色小字，画面中间偏下（MarginV=200），只补充可核实事实，帮助读者看懂",
            "end_title": "只在最后一镜由后期添加标题文字，AI源片禁止自绘文字",
        },
    }

    fact_check = {
        "status": "公开资料口径（湖州检方通报、最高检/中国法院网、浙江检察网、法治日报严关炳专访、新京报、中新网、环球时报交叉）+ 未实时复核项如实标注",
        "as_of": "2026-12-27",
        "legal_note": "本案案发时即已立案侦查，二十二年后经最高人民检察院于2017年12月29日核准追诉；"
                      "2018年7月30日一审死刑，2019年2月20日浙江高院二审维持，最高法核准后于2019年10月22日执行死刑。",
        "sources": [
            {"publisher": "湖州市人民检察院执行死刑案情通报", "date": "2019-10", "url": "https://www.toutiao.com/article/6750609665219887623/", "supports": "四人遇害、两名被告作案与判决执行完整认定"},
            {"publisher": "中国法院网", "date": "2018-09", "url": "http://www.chinacourt.cn/article/detail/2018/09/id/3490610.shtml", "supports": "双面人生、26枚烟蒂与核准追诉经过"},
            {"publisher": "最高人民检察院（转引）", "date": "2018-06-11", "url": "https://www.163.com/dy/article/DK1E9KSP05148UCS.html", "supports": "三长同庭、追诉时效与作协证辩护"},
            {"publisher": "浙江检察网", "date": "2018-12-20", "url": "https://www.zjjcy.gov.cn/art/2018/12/20/art_32_66381.html", "supports": "二审开庭与刘永彪部分翻供争议"},
            {"publisher": "法治日报", "date": "2026-08-30", "url": "https://epaper.legaldaily.com.cn/fzrb/content/20260830/Articel05002GN.htm", "supports": "刑警原型严关炳保存物证22年、《悬案》改编口径"},
            {"publisher": "新京报", "date": "2018-06", "url": "https://m.bjnews.com.cn/detail/155152952414660.html", "supports": "案发时间地点、被害人身份、落网经过"},
            {"publisher": "中国新闻网", "date": "2018-06-10", "url": "https://www.chinanews.com/sh/2018/06-10/8534349.shtml", "supports": "庭审细节与下跪悔罪"},
            {"publisher": "环球时报", "date": "2018-08", "url": "https://www.huanqiu.com/article/9CaKrnKbeuI", "supports": "刘永彪创作履历、汪维明真实身份与物证检验"},
        ],
        "editorial_cautions": [
            "剧与史实分栏：剧中赌债、私吞金镶玉戒指、推同乡入水灭口、当庭翻供推责属戏剧改编，不作为史实。",
            "不使用剧照、演员肖像或影视片段；人物为虚构演员式背影/侧脸/局部，不还原真实人物肖像。",
            "不展示遗体、伤口、血迹、锤击、施暴、绑缚、窒息过程或任何武器；12岁被害人只以书包与课本意象呈现。",
            "「知名作家」表述克制为「当地小有名气」「据公开报道200多万字」「2013年加入中国作家协会」。",
            "不用「史上最大」「第一悬案」等绝对化用语；不诱导点赞关注转发；全片常驻AI动画情景重现标识。",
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
            "镜头每5条抽查一次人物脸和服装漂移；出现漂移则以同一批准参考图只重生成对应镜头。",
            "全片无BGM；旁白与字幕逐句锁定，音效/环境声只做轻量辅助，不盖住解说。",
            "符合抖音精选计划优质内容标准：1080P全高清、普通话配音、逐句字幕、开篇点题、AI显著标识、无血腥引人不适、无诱导互动。",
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
        "## 简短介绍", "", PRESENTATION_TEXTS["publish_intro"], "",
        "## 提问读者一句话", "", PRESENTATION_TEXTS["publish_question"], "",
        "## 话题", "", " ".join(presentation["hashtags"]), "",
        "## 片尾", f"{presentation['end_title']}｜{presentation['end_subtitle']}",
    ]) + "\n"
    (HERE / "抖音发布文案.md").write_text(publish, encoding="utf-8")
    print(f"WROTE {len(shots)} shots / {cursor}s / {len(chapters)} chapters / narration chars={sum(len(s['narration']) for s in shots)}")
    return project


if __name__ == "__main__":
    build()
