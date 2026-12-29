#!/usr/bin/env python3
"""《出租车司机的最后三位乘客：一把钥匙破案》—— 第五十一期 · 唯一内容源。

案情（以新加坡高等法院判决书 [2001] SGHC 357 为基准）：
二零零零年八月八日清晨，四十二岁的 TIBS 出租车司机许业荣（Koh Ngiap Yong）
送女儿上学后开工；上午十一点四十五分，三名男子在武吉巴督拦下他的车，
要求开往栗树道僻静处。次日清晨，三名骑车学童在灌木中发现遗体，
现场只留下一把带金属环的手铐钥匙。出租车于八月十日在武吉巴督多层停车场被找到。
八月二十六日，另一名钱币兑换商在天桥被枪杀，警方由赃物手机追查，
十月十五日抓获三人。主谋住处起获枪械与八副手铐，现场钥匙与住处钥匙完全吻合。
三人并非与司机有仇，而是为抢劫预谋劫车；二零零一年被判谋杀罪成，
二零零二年十月二十五日于樟宜监狱执行绞刑。

事实见 FACT_CHECK.md，凡该文件未列出的细节一律不进脚本；口径冲突一律取稳妥表述。
「裕廊狂斩案」为自媒体失实命名，片中不采用；不展示遗体、伤口、血迹、
刺击/施暴过程、手铐约束过程、枪械或任何武器；全部人物为虚构演员式背影/侧脸/局部。

抖音优化（针对官方诊断：2s 跳出率 48.63%、平均播放 15.08s、完播率 2.31%、互动偏少）：
首帧即给「三个乘客上车，现场只留下一把钥匙」反常事实＋钥匙微距强反差画面；
每 6 秒一个信息推进，每 12 秒一次大字钩子，每镜配金色事实注释；
结尾开放式提问引导理性讨论，不诱导点赞关注；对齐抖音精选「获得感/共鸣感/惊喜感/表达力/感染力」。

    python3 production/koh2000/build_story.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "出租车司机的最后三位乘客_一把钥匙破案"
BRANCH = "arena/ewha2002-desktop-tutorial"
FILM_NAME = "出租车司机的最后三位乘客_一把钥匙破案_三分钟_带声音.mp4"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


# 风格：二零零零年新加坡热带城市：武吉巴督组屋区与多层停车场、栗树道林荫灌木、
# TIBS 风格出租车（车身无可读文字）、法医检验台、Jalan Kukoh 天桥、高等法院长廊、
# 樟宜监狱外景；冷青灰悬疑纪实调，暖琥珀只留给「送女儿上学的清晨」与「钥匙线索特写」。
# 黑色电影式高反差：大面积暗部加一束主光，人脸半明半暗；胶片颗粒、暗角与长焦压缩。
# 人物只给背影、侧脸、局部、剪影，不出现清晰正脸；所有文字后期烧录。
STYLE = (
    "【STYLE】电影级写实动画情景复原，明确标注为非真实历史影像；35mm胶片质感、浅景深、长焦压缩，"
    "黑色电影式的冷峻悬疑犯罪纪实氛围；二零零零年新加坡热带城市：武吉巴督组屋区与多层停车场、"
    "栗树道两侧浓密树林与灌木、出租车车厢与无字车身、法医检验台与物证室、天桥与旧街巷、"
    "高等法院木质长廊、清晨住宅楼下与樟宜监狱外墙；"
    "整体压暗（平均亮度约七成以下）、绝不过曝、低饱和，冷青与灰蓝双色打底，"
    "暖琥珀光只留给清晨送女儿上学的记忆与钥匙线索特写；胶片颗粒与暗角；"
    "真实人体比例与自然皮肤纹理，二零零零年东南亚发型与衣着，人物均为虚构演员式形象、不还原任何真实人物肖像；"
    "每个镜头内部两个动作节拍，真实连续运动（呼吸、眨眼、纸页翻动、浮尘、热带雨丝、树叶摇动、车灯闪烁），"
    "慢推、慢摇、跟背影、过肩、门缝低视角、压抑的倾斜构图，禁止甩镜与无意义旋转；"
    "16:9横屏宽银幕，主体置于三分线，底部六分之一留作字幕安全区；"
    "场景必须带生活痕迹（湿落叶、空纸杯、带金属环的旧钥匙、空白记录纸、雨后台阶、老式计价器轮廓），"
    "同一场景不重复超过两镜；所有文字一律后期烧录，AI源片禁止自绘文字。"
)

NEGATIVE = (
    "【NEGATIVE】卡通，Q版，动漫，夸张表情，过度饱和，过曝，白色天空空镜，文字，水印，字幕，可读文字，"
    "真实姓名，车牌号码，真实肖像，新闻台标，电视剧剧照，演员面孔，血腥，伤口，遗体，尸体，血液，血迹，"
    "绑缚，手铐，绳结，窒息过程，施暴动作，暴力过程，刺刀，刀具，枪械，武器，工具特写，畸形手指，多余肢体，"
    "人物面部崩坏，婴儿或儿童清晰正脸，低清晰度，画面闪烁，风格突变，竖屏构图，黑边，静态图加推拉，幻灯片，拼版，"
    "伪招牌，网红脸，恐怖片海报感。"
)

# 角色锚点（虚构演员式形象）。受害人与关联人均只给背影/侧脸/局部，不出现清晰正脸。
CHARACTERS = {
    "KEY_RING": "【C01锚点】一把带金属环的旧钥匙静物特写，静静躺在深绿湿落叶与泥土边缘，冷白侧光勾出金属轮廓，只见钥匙与叶边，不出现任何文字、手铐或人物",
    "DRIVER_BACK": "【C02锚点】中年东亚男性出租车司机的逆光背影与握方向盘的双手局部，浅色衬衫深色长裤，只见肩线与手，不出现正脸；虚构演员式形象",
    "PASSENGERS_SILHOUETTE": "【C03锚点】三名成年男性乘客的模糊逆光剪影与肩线，站在出租车旁或车厢后座，只见轮廓、不出现清晰正脸；虚构演员式形象，不还原任何真实人物肖像",
    "SCHOOLBOYS_BICYCLE": "【C04锚点】两名骑自行车的少年远去背影与车轮局部，只见背影与林荫道路，不出现儿童清晰正脸",
    "FORENSIC_GLOVES": "【C05锚点】白色检验手套的双手与洁净金属托盘、空白记录纸局部，动作克制专注，只见手与物，不出现面部",
    "INVESTIGATOR_BACK": "【C06锚点】东亚男性警探的逆光背影与翻动卷宗的手部局部，深蓝衬衫，只见肩线与手，不出现正脸；虚构演员式形象",
    "CAB_INTERIOR": "【C07锚点】出租车后排与仪表台局部空镜（全部无可读文字、无车牌），方向盘与前座靠背，顶灯微光，画面中无人",
    "SCHOOL_UNIFORM": "【C08锚点】一件叠好的小学生校服与一张无字旧照片背面静物特写，搁在木质桌角，画面中不出现任何人物面孔与可读文字",
}
CHARACTER_SEEDS = {
    "KEY_RING": 2000080801, "DRIVER_BACK": 2000080802,
    "PASSENGERS_SILHOUETTE": 2000080803, "SCHOOLBOYS_BICYCLE": 2000080804,
    "FORENSIC_GLOVES": 2000080805, "INVESTIGATOR_BACK": 2000080806,
    "CAB_INTERIOR": 2000080807, "SCHOOL_UNIFORM": 2000080808,
}
CHARACTER_REFERENCE_IDS = {
    "KEY_RING": "C01", "DRIVER_BACK": "C02",
    "PASSENGERS_SILHOUETTE": "C03", "SCHOOLBOYS_BICYCLE": "C04",
    "FORENSIC_GLOVES": "C05", "INVESTIGATOR_BACK": "C06",
    "CAB_INTERIOR": "C07", "SCHOOL_UNIFORM": "C08",
}

# duration, narration, visual beat, design references, character roles, camera, sound, color
# 30 镜 × 6 秒 = 180 秒。数字一律中文读法，旁白一镜一句。
ROWS = [
    # ---------------- N01 三个乘客（0–30s）----------------
    (6, "三个乘客上了他的出租车，现场只留下一把钥匙。",
     "湿落叶与泥土边缘，一把带金属环的旧钥匙静卧在冷白侧光里，"
     "金属边缘反出一缕微光，远处出租车尾灯在雨雾中虚化；镜头微距极缓前推，微升格",
     "P01", ["KEY_RING"], "微距极缓前推，微升格", "细雨落叶，金属轻响，一下低沉心跳", "强明暗对比，冷青暗部对一束冷白光"),
    (6, "二零零零年八月八日，新加坡国庆日前一天。",
     "清晨的武吉巴督组屋区连廊与热带树影，旧出租车缓缓驶出楼下，"
     "一束晨光斜切过湿润路面，画面中无清晰人脸；镜头长焦缓慢横移",
     "P02", [], "长焦缓慢横移", "远处鸟鸣，引擎低鸣，晨风", "暖晨光对冷灰楼影"),
    (6, "早上六点十分，他先送女儿上学，再开上出租车。",
     "住宅楼下门廊，一件叠好的小学生校服与无字旧照片背面搁在木凳上，"
     "一道中年男性的逆光背影正要转身离开，只见肩线；镜头浅景深缓推，微升格",
     "P03", ["SCHOOL_UNIFORM", "DRIVER_BACK"], "浅景深缓推，微升格", "书包拉链轻响，脚步下楼，晨风", "暖琥珀晨光对室内冷暗"),
    (6, "上午十一点四十五分，三名男子在武吉巴督拦下他的车。",
     "午后组屋区路边，出租车靠边停住，三道模糊逆光剪影在车旁停留，"
     "只见轮廓与肩线，不出现清晰正脸；镜头过肩浅景深缓推",
     "P04", ["PASSENGERS_SILHOUETTE"], "过肩浅景深缓推", "车门轻响，压低人语，远处车流", "冷白日光对车厢暗部"),
    (6, "他们说去找朋友家，车开进了栗树道的僻静树林。",
     "栗树道两侧浓密热带树林，路面潮湿空旷，出租车尾灯渐远消失在树影间，"
     "枝叶在风中轻晃；镜头长焦缓慢后拉",
     "P05", [], "长焦缓慢后拉", "轮胎碾过湿叶，鸟群惊起，风声渐密", "冷青压暗，高反差树影"),

    # ---------------- N02 灌木丛（30–60s）----------------
    (6, "第二天清晨，三个骑车路过的孩子，在灌木丛里发现他。",
     "林荫道旁灌木边缘，两辆旧自行车斜停在路边，两名少年远去的背影与车轮渐渐清晰，"
     "只见背影不出现正脸；镜头低角度缓慢横移",
     "P06", ["SCHOOLBOYS_BICYCLE"], "低角度缓慢横移", "车铃轻响，晨雾鸟鸣，枝叶摩擦", "晨雾灰蓝，低饱和"),
    (6, "法医记录：胸部四处致命伤，每一处都足以致死。",
     "冷光检验台与一只洁净金属托盘，空白记录纸摊在台面，"
     "一双白色手套的手把笔轻轻放下，只见手与纸，画面干净无血；镜头俯拍极缓推近",
     "P07", ["FORENSIC_GLOVES"], "俯拍极缓推近", "纸张落台，笔帽轻扣，极静", "冷白无影光，暗部压深"),
    (6, "更反常的是，他身上没有一道防卫伤。",
     "检验室高窗光斜切在空白记录纸与一支静置的笔上，"
     "窗玻璃映出模糊人影，室内浮尘缓动，画面中无遗体与血迹；镜头侧光微距横移",
     "P08", [], "侧光微距横移", "空调低鸣，纸页微响，留白", "强明暗对比，冷白高窗光"),
    (6, "法医推断，遇袭时他已经被控制，或失去知觉。",
     "物证室金属架与一排无字透明封存盒，一束冷光落在空白标签上，"
     "一道警探逆光背影停在架前，只见肩线与一只抚过架沿的手；镜头过肩缓推",
     "P09", ["INVESTIGATOR_BACK"], "过肩缓推", "金属架轻响，压低呼吸，极静", "冷青暗部，一束顶光"),
    (6, "而现场留下的，只有一把带金属环的钥匙。",
     "同一把带金属环钥匙的冷光微距特写，落叶与湿土在浅景深里虚化，"
     "水珠沿金属环缓缓滑落；镜头极缓推近，微升格",
     "P10", ["KEY_RING"], "极缓推近，微升格", "雨滴轻落，金属微响，心跳渐沉", "冷白主光对深暗，暖琥珀一闪"),

    # ---------------- N03 消失的出租车（60–90s）----------------
    (6, "他的出租车也不见了，牌照只剩一串编号。",
     "出租车后排与仪表台空镜，计价器轮廓与后视镜在雨光里静默，"
     "所有面板均无可读文字，画面中无人；镜头固定长镜后极缓推近",
     "P11", ["CAB_INTERIOR"], "固定长镜极缓推近", "雨打车顶，仪表轻响，留白", "冷灰雨光对车厢暗部"),
    (6, "八月十日傍晚，车被遗弃在武吉巴督多层停车场。",
     "多层停车场 D 层空荡车位与水泥柱，远处一盏灯忽明忽暗，"
     "一辆无字出租车轮廓停在阴影里，画面中无人；镜头低角度缓慢横移",
     "P12", [], "低角度缓慢横移", "远处车流回音，灯线电流声，风声", "强明暗对比，冷白灯对浓重阴影"),
    (6, "车内被清理过，没有目击者，线索几乎断了。",
     "停车场出口空荡的坡道与湿地面，一束车灯扫过又熄灭，"
     "栏杆缓缓落回，画面中无人；镜头长焦缓摇后定格",
     "P13", [], "长焦缓摇后定格", "栏杆轻响，雨滴地面，远处车声渐远", "冷蓝暮色，低饱和"),
    (6, "案子悬了十八天，近乎陷入僵局。",
     "警探办公桌上一叠装订卷宗与空白案卷袋，百叶窗光影缓慢移过纸面，"
     "一道逆光背影停在窗前，只见肩线；镜头侧面缓推",
     "P14", ["INVESTIGATOR_BACK"], "侧面缓推", "纸页翻动，挂钟走针，压低呼吸", "冷白侧光，暗角深"),
    (6, "直到八月二十六日，另一声枪响，撕开了口子。",
     "夜色中的天桥轮廓与湿滑台阶，一盏路灯在雨雾里晕开，"
     "桥下街灯拉出长影，画面中无人；镜头低角度急缓交替后定格",
     "P15", [], "低角度缓推后定格", "远处警笛若隐若现，雨声，一下闷响回音", "冷青雨夜，强明暗对比"),

    # ---------------- N04 第八把钥匙（90–120s）----------------
    (6, "一座天桥上，三十九岁的钱币兑换商被枪杀。",
     "天桥栏杆与湿地面上的一只素色旧公文包静物，路灯把影子拉长，"
     "画面中不出现遗体、血迹与人物面孔；镜头微距横移",
     "P16", [], "微距横移", "雨落栏杆，远处人声，极静", "冷白路灯光对深暗桥面"),
    (6, "警方从被抢走的手机，追到了其中两名嫌疑人。",
     "检验台上一部屏幕熄灭的旧手机轮廓被置于洁净托盘中，"
     "一双白色手套的手停在托盘边缘没有触碰，只见手与物；镜头俯拍极缓推近",
     "P17", ["FORENSIC_GLOVES"], "俯拍极缓推近", "托盘轻落，设备低鸣，压低呼吸", "冷白无影光，金属微反光"),
    (6, "两个多月后的十月十五日，三人先后在三处落网。",
     "黎明前的组屋楼道，一盏声控灯亮起，三道模糊逆光背影分别出现在不同门边，"
     "只见轮廓不出现正脸；镜头门内低视角缓推",
     "P18", ["PASSENGERS_SILHOUETTE"], "门内低视角缓推", "声控灯轻响，脚步停顿，极静", "强明暗对比，冷白灯对深暗"),
    (6, "据公开资料，主谋住处搜出八副手铐，钥匙只有七把。",
     "物证桌上分两列排开的空白封存盒轮廓与一串素色金属环静物，"
     "无可读标签、无约束器具；警探的手停在桌边逐一比对；镜头俯拍缓推",
     "P19", ["INVESTIGATOR_BACK"], "俯拍缓推", "封存盒轻碰，纸页翻动，钟摆", "冷白顶光，暗部极深"),
    (6, "现场遗落的那把，正好补上第八把。",
     "两只洁净托盘并排，一只盛着与首镜相同的带金属环钥匙，"
     "另一只盛着空白比对卡，冷白侧光把两盘分成明暗两半；镜头微距缓推，微升格",
     "P20", ["KEY_RING"], "微距缓推，微升格", "金属轻碰，一声极轻的吐气，留白", "冷白高反差，一线暖琥珀"),

    # ---------------- N05 不是仇杀（120–150s）----------------
    (6, "他们根本不认识这位司机，也不是为仇杀人。",
     "两张素色卷宗并排摊在暗桌上，一张是空白人物轮廓页，一张是空白地点图，"
     "一束高窗光斜切过两页纸，画面中无人；镜头俯拍缓推",
     "P21", [], "俯拍缓推", "纸页微响，钟摆，压低的呼吸", "冷白高窗光对暗桌"),
    (6, "三人原本想抢钱币兑换商，却缺一辆逃乘车。",
     "夜间街角旧地图与一只空钱包轮廓搁在木桌上，地图无可读文字，"
     "一道逆光背影俯身指向空白处，只见肩线与手；镜头过肩浅景深缓推",
     "P22", ["PASSENGERS_SILHOUETTE"], "过肩浅景深缓推", "地图纸摩擦，远处车流，压低人语", "台灯暖黄对冷青街影"),
    (6, "于是出租车成了工具，司机成了代价。",
     "雨夜车窗内景，方向盘与前座靠背在路灯下明暗分明，"
     "车窗外流动的树影掠过玻璃，画面中无人；镜头缓慢横移，微升格",
     "P23", ["CAB_INTERIOR"], "缓慢横移，微升格", "雨刮轻摆，引擎怠速，一声轻叹", "冷青雨光对暖黄路灯"),
    (6, "二零零一年，新加坡高等法院裁定三人谋杀罪成。",
     "高等法院木质长廊与高背椅，百叶窗把光切成横条，"
     "三道模糊逆光背影分坐长桌两侧，只见轮廓不出现正脸；镜头侧面缓推",
     "P24", ["PASSENGERS_SILHOUETTE"], "侧面缓推", "木槌轻响回音，压低的私语", "冷白侧光，暗角深"),
    (6, "按当时法律，谋杀罪唯一的刑罚是死刑。",
     "法院走廊尽头厚重的木门缓缓合拢，一束高窗冷光收窄成细线，"
     "长椅上留着一份合拢的卷宗，画面中无人；镜头长焦缓拉",
     "P25", [], "长焦缓拉", "木门合拢，脚步声渐远，留白", "冷灰高窗光，强明暗对比"),

    # ---------------- N06 留给父亲（150–180s）----------------
    (6, "二零零二年十月，三人在樟宜监狱被执行绞刑。",
     "黎明前樟宜监狱高墙与铁门轮廓，冷白路灯下湿地面映出细长光影，"
     "画面中无人；镜头长焦固定后极缓拉远",
     "P26", [], "长焦固定后极缓拉远", "远处鸟鸣，铁门轻响，极静", "冷灰黎明对深暗墙面"),
    (6, "而那个送女儿上学的早晨，再没能等来他回家。",
     "清晨住宅楼下门廊，叠好的小学生校服与无字旧照片背面静静搁在木凳上，"
     "一束暖晨光落在衣角，画面中无人；镜头浅景深缓推，微升格",
     "P27", ["SCHOOL_UNIFORM"], "浅景深缓推，微升格", "晨风，远处上课铃，留白", "暖琥珀晨光对冷暗门廊"),
    (6, "一把遗落的钥匙，让两个多月的悬案有了答案。",
     "物证室窗边，带金属环的钥匙静静躺在洁净托盘里，"
     "暮色渐暗，一道警探逆光背影在窗前转身，只见肩线；镜头过肩缓推，微升格",
     "P28", ["KEY_RING", "INVESTIGATOR_BACK"], "过肩缓推，微升格", "指尖轻触托盘边缘，晚风，留白", "暮色暖橙对冷青暗部"),
    (6, "三个人奔着一辆车去，却留下一名父亲。",
     "清晨空荡的出租车停靠在湿路边，前座靠背上留着一件叠好的浅色衬衫，"
     "车窗映出树影与天光，画面中无人；镜头极缓拉远，微升格",
     "P29", ["CAB_INTERIOR"], "极缓拉远，微升格", "晨风，车门未关的轻响，极静", "暖晨光对冷青车厢"),
    (6, "如果当时没有那把落下的钥匙，这案子还会破吗？",
     "带金属环的钥匙特写被一双布满细纹的手轻轻合拢在掌心，"
     "窗外天光渐暗，画面渐淡出黑屏；只见手与钥匙，不出现面部；镜头极缓拉远后淡出",
     "P30", ["KEY_RING"], "极缓拉远后淡出", "纸面轻响，风声，留白", "暖黄金属反光渐褪转黑"),
]

CHAPTER_BOUNDS = [
    (0, 30, "三个乘客"),
    (30, 60, "灌木丛"),
    (60, 90, "消失的出租车"),
    (90, 120, "第八把钥匙"),
    (120, 150, "不是仇杀"),
    (150, 180, "留给父亲"),
]

SEED_OVERRIDES: dict[int, int] = {}

# 钩子大字：白字黑边、居中偏下（MarginV=275），每条严格 2 秒，每 6–12 秒一次信息重击。
HOOKS = [
    {"id": "H1", "start": 0.0, "end": 2.0, "text": "只留下一把钥匙", "style": "big_white_black_outline"},
    {"id": "H2", "start": 12.0, "end": 14.0, "text": "送女儿上学", "style": "big_white_black_outline"},
    {"id": "H3", "start": 24.0, "end": 26.0, "text": "去朋友家", "style": "big_white_black_outline"},
    {"id": "H4", "start": 30.0, "end": 32.0, "text": "三个骑车孩子", "style": "big_white_black_outline"},
    {"id": "H5", "start": 42.0, "end": 44.0, "text": "没有防卫伤", "style": "big_white_black_outline"},
    {"id": "H6", "start": 54.0, "end": 56.0, "text": "现场一把钥匙", "style": "big_white_black_outline"},
    {"id": "H7", "start": 66.0, "end": 68.0, "text": "车被丢在停车场", "style": "big_white_black_outline"},
    {"id": "H8", "start": 84.0, "end": 86.0, "text": "十八天后的枪声", "style": "big_white_black_outline"},
    {"id": "H9", "start": 96.0, "end": 98.0, "text": "一部被抢手机", "style": "big_white_black_outline"},
    {"id": "H10", "start": 108.0, "end": 110.0, "text": "八副手铐七把钥匙", "style": "big_white_black_outline"},
    {"id": "H11", "start": 120.0, "end": 122.0, "text": "不是仇杀", "style": "big_white_black_outline"},
    {"id": "H12", "start": 132.0, "end": 134.0, "text": "出租车只是工具", "style": "big_white_black_outline"},
    {"id": "H13", "start": 144.0, "end": 146.0, "text": "唯一刑罚", "style": "big_white_black_outline"},
    {"id": "H14", "start": 150.0, "end": 152.0, "text": "樟宜监狱", "style": "big_white_black_outline"},
    {"id": "H15", "start": 162.0, "end": 164.0, "text": "一把钥匙", "style": "big_white_black_outline"},
    {"id": "CTA", "start": 174.0, "end": 176.0, "text": "还会破吗", "style": "big_white_black_outline"},
]

# 金色注释：MarginV=200，只补可核实事实；与钩子时段严格错开，避免叠字。
EXPLAINERS = [
    {"start": 2.1, "end": 5.9, "text": "现场唯一物证·带金属环钥匙", "color": "gold"},
    {"start": 6.1, "end": 11.9, "text": "2000年8月8日·国庆日前一天", "color": "gold"},
    {"start": 14.1, "end": 17.9, "text": "06:10离家·TIBS出租车", "color": "gold"},
    {"start": 18.1, "end": 23.9, "text": "11:45·武吉巴督第六大道", "color": "gold"},
    {"start": 26.1, "end": 29.9, "text": "Chestnut Avenue·路边灌木", "color": "gold"},
    {"start": 32.1, "end": 35.9, "text": "8月9日上午·家属前夜报案", "color": "gold"},
    {"start": 36.1, "end": 41.9, "text": "法医证词·胸部四处致命刺伤", "color": "gold"},
    {"start": 44.1, "end": 47.9, "text": "法医：无防卫伤", "color": "gold"},
    {"start": 48.1, "end": 53.9, "text": "死亡时间：发现前12至24小时", "color": "gold"},
    {"start": 56.1, "end": 59.9, "text": "带金属环·唯一现场物证", "color": "gold"},
    {"start": 60.1, "end": 65.9, "text": "车牌 SHB 540C·去向不明", "color": "gold"},
    {"start": 68.1, "end": 71.9, "text": "8月10日16:55·628A座D层", "color": "gold"},
    {"start": 72.1, "end": 77.9, "text": "车内被清理·无目击者", "color": "gold"},
    {"start": 78.1, "end": 83.9, "text": "悬案十八天·线索中断", "color": "gold"},
    {"start": 86.1, "end": 89.9, "text": "8月26日·另一起命案", "color": "gold"},
    {"start": 90.1, "end": 95.9, "text": "Jalan Kukoh天桥·死者39岁", "color": "gold"},
    {"start": 98.1, "end": 101.9, "text": "赃物手机锁定两名嫌疑人", "color": "gold"},
    {"start": 102.1, "end": 107.9, "text": "10月15日·STAR行动队三处抓捕", "color": "gold"},
    {"start": 110.1, "end": 113.9, "text": "判决书：起获3副＋5副手铐", "color": "gold"},
    {"start": 114.1, "end": 119.9, "text": "判决书：成分/结构/尺寸一致", "color": "gold"},
    {"start": 122.1, "end": 125.9, "text": "无私人恩怨·预谋抢劫", "color": "gold"},
    {"start": 126.1, "end": 131.9, "text": "原目标：钱币兑换商／银行取款人", "color": "gold"},
    {"start": 134.1, "end": 137.9, "text": "判决书第34条·共同意图", "color": "gold"},
    {"start": 138.1, "end": 143.9, "text": "刑法第302条＋第34条", "color": "gold"},
    {"start": 146.1, "end": 149.9, "text": "当时谋杀罪唯一法定刑罚", "color": "gold"},
    {"start": 152.1, "end": 155.9, "text": "2002年10月25日", "color": "gold"},
    {"start": 156.1, "end": 161.9, "text": "06:10出门·三个孩子的父亲", "color": "gold"},
    {"start": 164.1, "end": 167.9, "text": "证据闭环·首尾相扣", "color": "gold"},
    {"start": 168.1, "end": 173.9, "text": "42岁·出租车司机许业荣", "color": "gold"},
]

HIGHLIGHT_PHRASES = [
    "一把钥匙", "三个乘客", "女儿", "四处致命伤", "没有防卫伤",
    "八副手铐", "七把钥匙", "不是仇杀", "逃乘车", "共同意图",
    "死刑", "樟宜监狱", "一名父亲",
]

# 38 张参考图：C01–C08 人物/意象、P01–P30 场景。ID 列表须与 build_reference.py 的 ALL 键一致。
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
    "end_title": "新加坡 · 栗树道出租车司机案",
    "end_subtitle": "2000 – 一把钥匙的闭环",
    "cover_text": "三个乘客上车，只留下一把钥匙",
    "publish_title": "送女儿上学后，三个乘客上了他的车｜一把钥匙破了新加坡悬案",
    "publish_intro": (
        "二零零零年八月八日清晨，四十二岁的新加坡出租车司机许业荣送女儿上学后开工，"
        "上午十一点四十五分在武吉巴督载上三名男子，被要求开往栗树道僻静处。"
        "第二天清晨，三名骑车路过的孩子在灌木丛里发现了他，现场只留下一把带金属环的钥匙。"
        "出租车随后在武吉巴督多层停车场被找到；十八天后另一名钱币兑换商在天桥遇害，"
        "警方由赃物手机顺藤摸瓜，于十月十五日抓获三人。"
        "主谋住处起获枪械与八副手铐，现场那把钥匙与住处钥匙完全吻合。"
        "判决书认定三人是为抢劫预谋劫车，并非与司机有仇；二零零一年谋杀罪成，"
        "二零零二年十月二十五日于樟宜监狱执行绞刑。"
        "AI动画情景重现，非真实影像；人物为虚构演员式形象，不作真相对应。"
    ),
    "publish_question": "如果现场没有那把落下的钥匙，这起案子还会破吗？",
    "hashtags": [
        "#真实案件", "#案件解说", "#新加坡", "#出租车司机", "#抖音精选", "#迷案解码人",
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
            "seed": SEED_OVERRIDES.get(index, 2000080800 + index),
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
        "title_start": 176.2,
        "title_end": 179.6,
        "cover_text": PRESENTATION_TEXTS["cover_text"],
        "cover_concept": "封面只用本片已生成视频截图；禁止用参考图或另造图冒充本期视频帧。",
        "publish_title": PRESENTATION_TEXTS["publish_title"],
        "hashtags": PRESENTATION_TEXTS["hashtags"],
        "caption_policy": {
            "regular": "白字黑边，底部居中安全区（MarginV=62），逐镜与旁白逐句同步；关键词金色高亮并放大",
            "hook": "白字黑边，大号字幕，居中偏下（MarginV=275），每条停留2秒，不挡主体；每6–12秒一次信息重击",
            "explainer": "金色小字，画面中间偏下（MarginV=200），只补充可核实事实，帮助读者看懂",
            "end_title": "只在最后一镜由后期添加标题文字，AI源片禁止自绘文字",
        },
    }

    fact_check = {
        "status": "一手基准：新加坡高等法院判决书 [2001] SGHC 357；英文/中文维基与中文自媒体交叉；失实命名与口径差异已在 FACT_CHECK.md 逐条标注",
        "as_of": "2026-12-29",
        "legal_note": "三人依新加坡《刑事法典》第302条连同第34条（共同意图）被判谋杀罪成；"
                      "当时谋杀罪唯一法定刑罚为死刑，2002年10月25日于樟宜监狱执行绞刑。",
        "sources": [
            {"publisher": "新加坡高等法院判决书 [2001] SGHC 357", "date": "2001-11-28", "url": "https://www.elitigation.sg/gd/gd/2001_SGHC_357", "supports": "日期、地点、被害人、三名被告、法医结论、现场钥匙、起获证物、定罪与法条"},
            {"publisher": "英文维基百科 Murder of Koh Ngiap Yong", "date": "2026", "url": "https://en.wikipedia.org/wiki/Murder_of_Koh_Ngiap_Yong", "supports": "案情脉络、八副手铐七把钥匙、关联命案、执行日期"},
            {"publisher": "中文维基百科 新加坡死刑制度", "date": "2026", "url": "https://zh.wikipedia.org/wiki/新加坡死刑制度", "supports": "三人于2002年10月25日正法、两起命案合案口径"},
            {"publisher": "奇闻观察室（今日头条转载）", "date": "2025-03-12", "url": "https://www.toutiao.com/article/7480869517615170060/", "supports": "中文叙事线索；其「裕廊狂斩案」名称与「2001年9月5日宣判」口径不采纳为权威"},
        ],
        "editorial_cautions": [
            "「裕廊狂斩案」为失实自媒体命名，案发地不在裕廊、凶器非砍刀；片中不用该名称。",
            "不展示遗体、伤口、血迹、刺击/施暴过程、手铐约束过程、枪械、刺刀或任何武器。",
            "「八副手铐七把钥匙」加「据公开资料」限定；判决书仅明确三副＋五副手铐与现场钥匙吻合。",
            "判决日期口径差异（2001-09-05 宣判 vs 2001-11-28 判决理由书）只写年份。",
            "不用绝对化用语；不诱导点赞关注转发；全片常驻AI动画情景重现标识。",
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
            "针对抖音2s跳出与完播偏低：首帧反常事实＋钥匙强反差微距，每6秒一个信息点、每12秒一次大字钩子、每镜事实注释。",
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
