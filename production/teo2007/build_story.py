#!/usr/bin/env python3
"""《张玮凌失踪案：电梯只进不出，十三年后一台电脑翻案》—— 第五十三期 · 唯一内容源。

按抖音官方数据反馈做三处结构性改版：
1. 首秒抛本案最强反常事实「监控拍到三人进电梯，却没拍到她出来」，不再先铺背景；
2. 只讲张玮凌一起案件，删去任何并列支线，把细节挖深；
3. 每 20–30 秒设一次转折（电梯疑点 → 十三年死胡同 → 平板电脑破案 → 死因不详 →
   伪造行踪 → 无事省释不等于无罪），避免平铺直叙。

事实见 FACT_CHECK.md，凡该文件未列出的细节一律不进脚本；凡口径有出入的一律取稳妥表述。
全部人物为虚构演员式形象，只给背影/侧脸/局部，不还原真实肖像；不展示遗体、纸箱内景、
焚烧过程、血迹、伤口或任何武器。

    python3 production/teo2007/build_story.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "张玮凌失踪案_电梯只进不出十三年后一台电脑翻案"
BRANCH = "arena/ewha2002-desktop-tutorial"
FILM_NAME = "张玮凌失踪案_电梯只进不出十三年后一台电脑翻案_三分钟_带声音.mp4"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


# 风格：二零零七年新加坡组屋电梯、艺术校园夜色、马林台走廊、榜鹅荒地与旧工地、
# 证物室与法庭长廊；另有一零年后的档案桌与调查室。
# 冷青灰悬疑纪实调，暖琥珀只留给校园记忆与「线索特写」，形成冷暖对撞。
# 黑色电影式高反差：大面积暗部加一束主光，人脸半明半暗；胶片颗粒、暗角与长焦压缩。
# 人物只给背影、侧脸、局部、剪影，不出现清晰正脸；所有文字后期烧录。
STYLE = (
    "【STYLE】电影级写实动画情景复原，明确标注为非真实历史影像；35mm胶片质感、浅景深、长焦压缩，"
    "黑色电影式的冷峻悬疑犯罪纪实氛围；二零零七年新加坡：组屋电梯轿厢与楼层指示灯、"
    "马林台组屋走廊与楼梯间、拉萨尔艺术学院夜色中的校园小径、滨海公园长椅与海岸、"
    "榜鹅郊外荒地与旧挖土工地、警方证物室与调查桌、新加坡法庭长廊与旧档案桌；"
    "整体压暗（平均亮度约七成以下）、绝不过曝、低饱和，冷青与灰蓝双色打底，"
    "暖琥珀光只留给校园记忆与线索特写；胶片颗粒与暗角；"
    "真实人体比例与自然皮肤纹理，热带夜晚的潮湿空气与霓虹反光，人物均为虚构演员式形象、不还原任何真实人物肖像；"
    "每个镜头内部两个动作节拍，真实连续运动（呼吸、眨眼、电梯门合拢、楼层数字跳动、纸页翻动、海风与树影），"
    "慢推、慢摇、跟背影、过肩、监控高角度、门缝低视角、压抑的倾斜构图，禁止甩镜与无意义旋转；"
    "16:9横屏宽银幕，主体置于三分线，底部六分之一留作字幕安全区；"
    "场景必须带生活痕迹（学生证夹、帆布包、旧手机、电梯按钮、证物封袋、档案夹、空白无字招牌），"
    "同一场景不重复超过两镜；所有文字一律后期烧录，AI源片禁止自绘文字。"
)

NEGATIVE = (
    "【NEGATIVE】卡通，Q版，动漫，夸张表情，过度饱和，过曝，白色天空空镜，文字，水印，字幕，可读文字，"
    "真实姓名，真实肖像，血腥，伤口，遗体，尸体，血液，血迹，绑缚，绳结，窒息过程，性相关内容，"
    "施暴动作，暴力过程，武器，刀具，枪支，纸箱内物体，焚烧火焰与焦黑人体，畸形手指，多余肢体，人物面部崩坏，"
    "低清晰度，画面闪烁，风格突变，竖屏构图，黑边，静态图加推拉，幻灯片，拼版，伪招牌，网红脸，"
    "恐怖片海报感，新闻台标，投币储物柜，婴儿或幼童形象。"
)

# 角色锚点（虚构演员式形象）。受害人与关联人均只给背影/侧脸/局部，不出现清晰正脸。
CHARACTERS = {
    "GIRL_BACK": "【C01锚点】十九岁东亚女大学生的背影，深色休闲上衣与牛仔裤，肩背帆布包，长发扎起，"
                 "站在组屋走廊或校园小径；只见背影与肩线，不出现正脸",
    "GIRL_SIDE": "【C02锚点】同一名女生的侧脸与肩线，面部处于阴影中（不清晰可辨），"
                 "低头看手机或整理包带的姿态，夜色路灯昏黄",
    "GIRL_HANDS": "【C03锚点】同一名女生的手与小臂局部：握着平板电脑或帆布包带，袖口素净；"
                  "只见手与物件，不出现面部",
    "MOTHER_BACK": "【C04锚点】五十岁上下东亚女性的侧影与背影，素色家居衫，肩背微驼、长期疲惫，"
                   "攥着一张旧照片站在门廊与走廊",
    "MOTHER_HANDS": "【C05锚点】同一名女性的手与小臂局部：指尖微颤，攥着空白信纸或旧照片；"
                    "只见手，不出现面部",
    "MAN_SILHOUETTE": "【C06锚点】二十多岁东亚男性的逆光剪影与背影，简单衬衫与长裤，"
                      "只见轮廓与肩线，不出现清晰正脸；虚构演员式形象，不还原任何真实人物肖像",
    "INVESTIGATOR_HANDS": "【C07锚点】调查员的手与小臂局部：戴着薄手套，翻开透明证物袋与空白档案页；"
                          "只见手与纸，不出现面部",
    "ELDER_HANDS": "【C08锚点】年长男性的手与纸页局部：指节分明，抚过泛黄卷宗与照片边缘；"
                   "只见手与纸边，不出现面部",
}
CHARACTER_SEEDS = {
    "GIRL_BACK": 2007062901, "GIRL_SIDE": 2007062902, "GIRL_HANDS": 2007062902,
    "MOTHER_BACK": 2007062903, "MOTHER_HANDS": 2007062903,
    "MAN_SILHOUETTE": 2007062904, "INVESTIGATOR_HANDS": 2007062905,
    "ELDER_HANDS": 2007062906,
}
CHARACTER_REFERENCE_IDS = {
    "GIRL_BACK": "C01", "GIRL_SIDE": "C02", "GIRL_HANDS": "C03",
    "MOTHER_BACK": "C04", "MOTHER_HANDS": "C05",
    "MAN_SILHOUETTE": "C06", "INVESTIGATOR_HANDS": "C07", "ELDER_HANDS": "C08",
}

# duration, narration, visual beat, design references, character roles, camera, sound, color
# 30 镜 × 6 秒 = 180 秒。数字一律中文读法，旁白一镜一句。
ROWS = [
    # ---------------- N01 只进不出（0–30s）首秒强钩子 ----------------
    (6, "监控拍到三人进电梯，却没拍到她出来。",
     "深夜组屋电梯轿厢与楼层指示灯特写：红色数字停在某一层，监控高角度下三道模糊背影"
     "踏入轿厢，金属门缓缓合拢，之后再无人走出；镜头固定监控视角微推，微升格",
     "P01", ["GIRL_BACK", "MAN_SILHOUETTE"], "固定监控视角微推，微升格", "电梯门合拢，楼层提示轻响，骤静", "冷青暗部，红色楼层光"),
    (6, "二零零七年六月二十九日傍晚，新加坡。",
     "热带黄昏的组屋区与远处校园灯影：湿热的街面映着霓虹，一辆巴士缓缓驶过，"
     "晾衣杆在晚风中轻晃；镜头低角度缓慢横移",
     "P02", [], "低角度缓慢横移", "远处车流，晚风，蝉声", "暮色灰蓝对暖黄窗灯"),
    (6, "十九岁的张玮凌，离家去学校参加派对。",
     "组屋木门与玄关：一双休闲鞋跨过门槛，帆布包搭在肩头，门外一个女学生背影渐远，"
     "只见背影与肩线；镜头门缝低视角缓推",
     "P03", ["GIRL_BACK"], "门缝低视角缓推", "门锁轻响，脚步渐远", "室内暖琥珀对走廊冷青"),
    (6, "她是拉萨尔艺术学院一年级的学生。",
     "艺术校园夜色中的走廊：画架与空画布靠墙，暖色射灯照着几张空白作品纸，"
     "一道年轻女生背影从门廊掠过；镜头过肩浅景深缓摇",
     "P04", ["GIRL_BACK"], "过肩浅景深缓摇", "远处笑语，纸页翻动", "暖射灯对深色走廊"),
    (6, "可最后画面里，同行的是两名男同学。",
     "组屋电梯口监控视角：三道模糊背影并肩站在轿厢内，楼层按钮的冷光照出肩线，"
     "其中两道男性轮廓微微侧身，面孔不可辨；镜头高角度缓推后定格",
     "P05", ["GIRL_BACK", "MAN_SILHOUETTE"], "高角度缓推后定格", "按钮轻响，环境声压低", "强明暗对比，冷白顶光"),

    # ---------------- N02 十三年死胡同（30–60s）转折：当晚已遇害 ----------------
    (6, "母亲三天后报警，案子被列为失踪案。",
     "昏暗的组屋客厅：一盏台灯照着空荡的餐桌与一把空椅，一位中年女性背影站在窗边，"
     "手里攥着旧照片，面孔不可辨；镜头长焦缓慢前推",
     "P06", ["MOTHER_BACK"], "长焦缓慢前推", "钟摆声，压低的呼吸", "台灯暖黄对满屋冷暗"),
    (6, "警方翻遍账户、电邮和出境记录，全无动静。",
     "调查室的桌面：几份空白表格与一台旧显示器屏幕泛着冷光，一只手逐页翻过档案，"
     "纸面无可读文字；镜头俯拍极缓推近",
     "P07", ["INVESTIGATOR_HANDS"], "俯拍极缓推近", "纸页翻动，键盘轻响", "冷白荧光，阴影浓重"),
    (6, "那段电梯录像，成了十三年里唯一硬线索。",
     "证物室的档案架：一格透明封袋里装着空白录像带壳与编号标签（无可读文字），"
     "一束侧光掠过塑料反光；镜头微距横移",
     "P08", ["INVESTIGATOR_HANDS"], "微距横移", "封袋摩擦，极静", "一束侧光，暗部占比大"),
    (6, "但警方后来认定，她离家当晚就已遇害。",
     "深夜组屋楼梯间：空无一人，声控灯一盏接一盏亮起又熄灭，扶手在冷光里泛白；"
     "镜头低视角沿楼梯缓推",
     "P09", [], "低视角沿楼梯缓推", "灯管电流声，脚步回音渐远", "冷青，强明暗对比"),
    (6, "二零一零年，榜鹅工地挖出部分头骨。",
     "荒地挖土现场的高角度空镜：湿润的泥土与半截旧围栏，远处几顶安全帽的模糊背影，"
     "画面不展示任何人体或骸骨；镜头缓慢后拉",
     "P10", [], "高角度缓慢后拉", "风声，远处机械低鸣", "阴天冷灰，低饱和"),

    # ---------------- N03 一台电脑翻案（60–90s）转折：被捕 ----------------
    (6, "当时无法辨认，它只被封存进证物袋。",
     "证物柜前的一只透明空封袋与空白送检单（均无可读文字），薄手套指尖按住袋角，"
     "冷光从铁网后斜切进来；镜头微距缓推",
     "P11", ["INVESTIGATOR_HANDS"], "微距缓推", "手套摩擦，铁柜轻响", "冷白顶光，深暗背景"),
    (6, "二零二零年七月，特别罪案调查组接手。",
     "重新开启的调查室：百叶窗光影落在长桌与一叠旧卷宗上，一只手把最上面一页翻开，"
     "纸面无可读文字；镜头侧面缓推",
     "P12", ["INVESTIGATOR_HANDS"], "侧面缓推", "百叶窗轻响，纸页翻动", "冷白侧光，暗角"),
    (6, "他们盯上她失踪时带着的一台平板电脑。",
     "桌灯下的物证特写：一台屏幕漆黑的旧平板电脑静静搁在空白证物垫上，"
     "一只戴薄手套的手停在旁边没有触碰；镜头俯拍极缓推近",
     "P13", ["INVESTIGATOR_HANDS"], "俯拍极缓推近", "设备轻响，呼吸放轻", "暖琥珀一束光对全屋暗"),
    (6, "顺着它，查到东西落在一名男同学手里。",
     "调查桌上的关系线草图：几张空白卡片与细线被重新排列，一只手把其中一张推到灯下，"
     "卡片上无任何文字；镜头俯拍缓摇",
     "P14", ["INVESTIGATOR_HANDS"], "俯拍缓摇", "纸卡轻擦，钟摆声放大", "台灯暖黄对冷暗桌面"),
    (6, "十二月十五日，哈迈德被捕，随后被控谋杀。",
     "警局门口石阶：一名年轻男性的逆光背影被两名制服剪影夹着缓步走入，"
     "夜灯把影子拉长，面孔不可辨；镜头门内低视角固定缓拉",
     "P15", ["MAN_SILHOUETTE"], "门内低视角固定缓拉", "脚步声，铁门合拢", "强明暗对比，逆光剪影"),

    # ---------------- N04 两个人的谎言（90–120s）转折：死因不详 ----------------
    (6, "另一名印尼籍同伙，至今仍在境外未落网。",
     "边境夜色与机场长廊的空镜：一扇玻璃门映着远去的人影轮廓，地面灯光拉出长线，"
     "画面无人正脸；镜头长焦缓慢横移",
     "P16", [], "长焦缓慢横移", "远处广播模糊，脚步渐远", "冷蓝玻璃光对深暗"),
    (6, "庭上披露：派对后，三人去了组屋单位。",
     "深夜组屋单位门廊：门虚掩着，门缝透出一线冷白灯光，走廊尽头空无一人，"
     "鞋尖与地面水渍可见；镜头门缝低视角缓推",
     "P17", [], "门缝低视角缓推", "门锁轻响，走廊回音", "一线冷光对浓黑走廊"),
    (6, "哈迈德称自己睡着，醒来时她已断气。",
     "昏暗房间的窗边：窗帘被夜风轻轻掀起，桌上两只空玻璃杯与一只倒扣的椅子，"
     "画面不出现任何人体；镜头固定长镜后极缓推近",
     "P18", [], "固定长镜后极缓推近", "窗框轻响，风声，极静", "冷青夜色对微暖灯丝"),
    (6, "真正死因，到今天都没有查明。",
     "档案桌上摊开的空白检验页与一支停摆的笔，纸面无可读文字，"
     "一只手停在纸边没有落笔；镜头俯拍缓慢拉远",
     "P19", ["ELDER_HANDS"], "俯拍缓慢拉远", "纸页轻响，留白", "冷白顶光，深灰调"),
    (6, "但他们怕吸毒被查，选择把真相埋起来。",
     "深夜楼梯间转角：声控灯忽明忽暗，空荡的台阶上只有一道模糊的逆光肩线一闪而过，"
     "面孔不可辨；镜头手持缓摇后定格",
     "P20", ["MAN_SILHOUETTE"], "手持缓摇后定格", "脚步压低，灯管嗡鸣", "冷青暗部，强反差"),

    # ---------------- N05 掩盖与证物（120–150s）转折：电脑成破案钥匙 ----------------
    (6, "遗体被装箱，走楼梯避开电梯监控。",
     "空荡的组屋楼梯间：一只封好的素色纸箱静静靠在墙角（箱外无任何文字，箱内不可见），"
     "楼梯扶手反着冷光；镜头低角度缓推",
     "P21", [], "低角度缓推", "远处电梯门开合声，压低脚步", "冷白顶光对深暗台阶"),
    (6, "他们搭德士到榜鹅偏僻处，焚烧后掩埋。",
     "清晨无人的榜鹅郊外荒地：湿泥与翻动的土痕、几块枯木，远处高压线塔立在薄雾里，"
     "画面不见火焰与任何人体；镜头高角度缓慢横移",
     "P22", [], "高角度缓慢横移", "晨风，远处车声渐远", "阴天冷灰，低饱和"),
    (6, "更刻意的是，把手机丢在东海岸公园。",
     "凌晨的海岸公园：空长椅与湿漉漉的步道，一盏路灯映着海面，一只手把小物件放上椅面后收回，"
     "画面不出现清晰正脸；镜头过肩浅景深缓推",
     "P23", ["MAN_SILHOUETTE"], "过肩浅景深缓推", "海浪轻拍，风声", "钠灯暖橙对浓黑夜色"),
    (6, "再用她的名义发信息，假装她还活着。",
     "夜色中的手机屏幕特写：一只手悬在暗屏上方迟迟未点下，屏幕不显示任何可读文字，"
     "背景是模糊的海岸栏杆；镜头微距缓推",
     "P24", ["MAN_SILHOUETTE"], "微距缓推", "按键轻响，海风", "屏幕冷光对全暗背景"),
    (6, "而那台被送出去的电脑，成了破案钥匙。",
     "旧书桌与台灯：一台合上的旧平板电脑旁放着一只空白证物袋，暖光斜切过桌面浮尘，"
     "一只手停在袋口；镜头侧面缓推，微升格",
     "P25", ["ELDER_HANDS"], "侧面缓推，微升格", "纸袋摩擦，一记轻响", "暖琥珀线索光对冷暗"),

    # ---------------- N06 没定住的罪（150–180s）转折：无事省释≠无罪 ----------------
    (6, "二零二二年，哈迈德认罪，被判监二十六个月。",
     "法庭长廊：深色木椅与百叶窗投下的横条光影，一道男性逆光背影站在门框尽头，"
     "面孔不可辨；镜头长焦缓慢前推",
     "P26", ["MAN_SILHOUETTE"], "长焦缓慢前推", "木门轻响，回音", "冷白高窗光对暗廊"),
    (6, "谋杀控罪却获无事省释，这不等于无罪。",
     "法庭案台特写：一叠装订卷宗与静置的法槌（纸面无可读文字），百叶窗光影缓缓移过，"
     "画面无人；镜头侧面极缓横移",
     "P27", [], "侧面极缓横移", "木槌轻响的回音，极静", "冷白侧光，暗角深"),
    (6, "二零二三年，他求无罪释放，被高庭驳回。",
     "高庭长廊：高窗投下斜长光带，一扇厚重木门缓缓合拢，一份卷宗搁在门边长椅上，"
     "画面无人；镜头沿走廊缓推",
     "P28", [], "沿走廊缓推", "木门合拢，脚步渐远", "冷灰高窗光，暗角"),
    (6, "同伙仍在境外，控方保留重新提控权。",
     "调查室桌前：一张摊开的空白地图与几枚无字标记，一只手停在尚未落下的那枚上，"
     "窗外夜色沉沉；镜头俯拍缓慢拉远",
     "P29", ["ELDER_HANDS"], "俯拍缓慢拉远", "纸面轻响，钟摆声被放大", "台灯暖黄对全屋暗"),
    (6, "一台电脑翻出十三年谎言，真凶到底是谁？",
     "旧照片与一叠泛黄卷宗被年长双手轻轻抚平，照片上只剩模糊背影与窗外渐暗的天光，"
     "画面缓缓淡出黑屏；只见手与纸边；镜头极缓拉远后淡出",
     "P30", ["ELDER_HANDS"], "极缓拉远后淡出", "纸面轻响，风声，留白", "暖黄旧照褪色转黑"),
]

CHAPTER_BOUNDS = [
    (0, 30, "只进不出"),
    (30, 60, "十三年死胡同"),
    (60, 90, "一台电脑翻案"),
    (90, 120, "两个人的谎言"),
    (120, 150, "掩盖与证物"),
    (150, 180, "没定住的罪"),
]

SEED_OVERRIDES: dict[int, int] = {}

# 钩子大字：白字黑边、居中偏下（MarginV=275），每条严格 2 秒。
HOOKS = [
    {"id": "H1", "start": 0.0, "end": 2.0, "text": "电梯只进不出", "style": "big_white_black_outline"},
    {"id": "H2", "start": 6.0, "end": 8.0, "text": "2007年·新加坡", "style": "big_white_black_outline"},
    {"id": "H3", "start": 24.0, "end": 26.0, "text": "两名男同学", "style": "big_white_black_outline"},
    {"id": "H4", "start": 48.0, "end": 50.0, "text": "当晚已遇害", "style": "big_white_black_outline"},
    {"id": "H5", "start": 72.0, "end": 74.0, "text": "一台平板电脑", "style": "big_white_black_outline"},
    {"id": "H6", "start": 84.0, "end": 86.0, "text": "十三后被捕", "style": "big_white_black_outline"},
    {"id": "H7", "start": 108.0, "end": 110.0, "text": "死因至今不详", "style": "big_white_black_outline"},
    {"id": "H8", "start": 138.0, "end": 140.0, "text": "假装她还活着", "style": "big_white_black_outline"},
    {"id": "H9", "start": 156.0, "end": 158.0, "text": "无事省释≠无罪", "style": "big_white_black_outline"},
    {"id": "CTA", "start": 174.0, "end": 176.0, "text": "真凶是谁？", "style": "big_white_black_outline"},
]

# 金色注释：MarginV=200，只补可核实事实。
EXPLAINERS = [
    {"start": 6.1, "end": 11.9, "text": "2007年6月29日傍晚·新加坡", "color": "gold"},
    {"start": 12.1, "end": 17.9, "text": "张玮凌·19岁·拉萨尔艺术学院一年级", "color": "gold"},
    {"start": 18.1, "end": 23.9, "text": "马林台第19座组屋·电梯监控", "color": "gold"},
    {"start": 30.1, "end": 35.9, "text": "2007年7月3日·母亲报案", "color": "gold"},
    {"start": 42.1, "end": 47.9, "text": "账户·电邮·社媒·出境记录均无新活动", "color": "gold"},
    {"start": 48.1, "end": 53.9, "text": "控状称6月30日凌晨1:39–7:20间遇害", "color": "gold"},
    {"start": 54.1, "end": 59.9, "text": "2010年6月·榜鹅24乡道发现部分头骨", "color": "gold"},
    {"start": 66.1, "end": 71.9, "text": "2020年7月·转交刑事侦查局特别罪案调查组", "color": "gold"},
    {"start": 72.1, "end": 77.9, "text": "失踪时携带的平板电脑成突破口", "color": "gold"},
    {"start": 84.1, "end": 89.9, "text": "2020年12月15日逮捕·17日控谋杀", "color": "gold"},
    {"start": 90.1, "end": 95.9, "text": "拉吉尔·印尼籍·至今在逃", "color": "gold"},
    {"start": 108.1, "end": 113.9, "text": "哈迈德称醒来时已断气·死因不详", "color": "gold"},
    {"start": 120.1, "end": 125.9, "text": "据认罪披露·走楼梯避开电梯电眼", "color": "gold"},
    {"start": 126.1, "end": 131.9, "text": "榜鹅24乡道弃尸·手机移至东海岸", "color": "gold"},
    {"start": 144.1, "end": 149.9, "text": "电脑曾送父亲·2020年追查锁定被告", "color": "gold"},
    {"start": 150.1, "end": 155.9, "text": "2022年10月14日·判监26个月", "color": "gold"},
    {"start": 156.1, "end": 161.9, "text": "无事省释≠无罪·控方保留重新提控权", "color": "gold"},
    {"start": 162.1, "end": 167.9, "text": "2023年3月9日·高庭驳回无罪释放上诉", "color": "gold"},
    {"start": 168.1, "end": 173.9, "text": "头骨DNA：很有可能属于张玮凌", "color": "gold"},
]

HIGHLIGHT_PHRASES = [
    "只进不出", "两名男同学", "当晚就已遇害", "平板电脑", "谋杀",
    "死因", "无事省释", "不等于无罪", "高庭驳回", "真凶",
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
    "end_title": "新加坡 · 张玮凌失踪案",
    "end_subtitle": "2007 – 十三年后仍未定案的死因",
    "cover_text": "监控拍到三人进电梯，却没拍到她出来",
    "publish_title": "监控拍到三人进电梯，却没拍到她出来｜十三年前新加坡张玮凌失踪案，被一台电脑翻出真相",
    "publish_intro": (
        "二零零七年六月二十九日傍晚，十九岁的拉萨尔艺术学院学生张玮凌离家去学校参加派对。"
        "组屋监控拍到她和两名男同学一起走进马林台第19座电梯，却再没拍到她出来。母亲三天后报警，"
        "此案悬了十三年；二零一零年榜鹅工地挖出的部分头骨，当时无法确认身份。"
        "转机出现在二零二零年：特别罪案调查组追查她失踪时携带的平板电脑，发现它落在了其中一名男同学手中，"
        "哈迈德随后被捕并被控谋杀。庭上据认罪披露，张玮凌在组屋单位内死亡，真正死因至今不详；"
        "二人因担心吸毒被查而弃尸、伪造她仍活着的假象。二零二二年，哈迈德就弃尸、伪证、挪用财物等控状认罪，"
        "被判监二十六个月；谋杀罪获「无事省释」，这不等于无罪，另一名印尼籍同伙至今在逃，控方保留重新提控权。"
        "AI动画情景重现，非真实影像；人物为虚构演员式形象，不作任何真相对应。"
    ),
    "publish_question": "一台被送出去的平板电脑，翻出了十三年谎言。可她到底是怎么死的？你觉得还缺哪一块证据？",
    "hashtags": [
        "#真实案件", "#案件解说", "#新加坡悬案", "#张玮凌失踪案", "#悬疑", "#迷案解码人",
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
            "seed": SEED_OVERRIDES.get(index, 2007062900 + index),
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
        "status": "公开权威报道交叉核实（联合早报 2020/2022/2023、东方日报 2022）+ 被告认罪陈述标注",
        "as_of": "2026-12-30",
        "legal_note": "2022年6月谋杀罪获无事省释（discharge not amounting to an acquittal），"
                      "不等同无罪或脱罪，控方保留重新提控权；2023年3月9日高庭驳回无罪释放上诉。"
                      "张玮凌真正死因至今未查明；另一名印尼籍嫌疑人拉吉尔仍在逃。",
        "sources": [
            {"publisher": "联合早报", "date": "2020-12-17", "url": "https://www.zaobao.com.sg/znews/singapore/story20201217-1109532", "supports": "失踪经过、电梯监控、13年后逮捕与提控"},
            {"publisher": "联合早报", "date": "2020-12-18", "url": "https://www.zaobao.com.sg/news/singapore/story20201218-1109606", "supports": "母亲7月3日报案、复查账户电邮、控状时间1:39–7:20"},
            {"publisher": "联合早报", "date": "2022-10-15", "url": "https://www.zaobao.com.sg/news/singapore/story20221015-1322928", "supports": "认罪披露、弃尸经过、平板电脑去向、2010头骨DNA、26个月刑期"},
            {"publisher": "联合早报", "date": "2023-03-10", "url": "https://www.zaobao.com/news/singapore/story20230310-1370996", "supports": "无事省释定义、高庭驳回无罪释放上诉、同伙在逃"},
            {"publisher": "东方日报", "date": "2022-06-27", "url": "https://www.orientaldaily.com.my/news/international/2022/06/27/495424", "supports": "2022年6月谋杀控状无事省释与保释"},
        ],
        "editorial_cautions": [
            "首秒钩子取自本案「电梯只进不出」，不挪用上一期日本投币储物柜案的任何情节。",
            "死因不详：哈迈德称醒来时她已断气，本片不写吸毒致死、也不认定谋杀手法。",
            "「无事省释」不等于无罪，片中以金色注释与旁白双重澄清。",
            "不展示遗体、纸箱内部、焚烧火焰、血迹、伤口、绑缚或任何武器；纸箱与荒地仅作空镜侧写。",
            "全部人物均为虚构演员式形象，不使用真实照片做再创作；全片常驻「AI动画情景重现 · 非真实影像」。",
            "抖音优化：单案深挖、首秒反常事实、每 20–30 秒一次转折，无并列支线与背景铺垫。",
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
        ],
    }
    (HERE / "story.json").write_text(json.dumps(project, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    rows = [
        f"# {TITLE}", "",
        "抖音横屏｜1920×1080｜16:9｜24fps｜180秒｜30个Agnes Video 2.5 Flash动画片段｜无BGM。",
        "优化结构：单案深挖｜首秒抛电梯只进不出｜每30秒一次转折。",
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
