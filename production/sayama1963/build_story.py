#!/usr/bin/env python3
"""《狭山事件：他到死都没等来无罪判决》—— 第四十九期 · 唯一内容源。

案情：一九六三年五月一日，埼玉县狭山市，十六岁的中田善枝在生日当天放学途中失踪；
当晚家中收到索要二十万日元的勒索信，交赎金时来人察觉警察逃走；三天后遗体在茶田与麦田
之间的田埂被发现。警方沿被差别部落做「见込み捜査」，以另案逮捕二十四岁的石川一雄，
一审死刑、二审无期、一九七七年确定。自白与物证争议持续六十年，并与《龙猫》都市传说纠缠。
网上流传「二零一八年三审无罪」属误传：石川从未获得无罪判决，于二零二五年三月病逝，
妻子同年四月提出第四次再审请求，至今待东京高裁审查。

事实见 FACT_CHECK.md，凡该文件未列出的细节一律不进脚本；凡口径有出入的一律取稳妥表述。
全部人物为虚构演员式形象，只给背影/侧脸/局部，不还原真实肖像；不展示遗体、侵害与作案过程。

    python3 production/sayama1963/build_story.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "狭山事件_他到死都没等来无罪判决"
BRANCH = "arena/ewha2002-desktop-tutorial"
FILM_NAME = "狭山事件_他到死都没等来无罪判决_三分钟_带声音.mp4"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


# 风格：一九六三年昭和埼玉县狭山市的农家玄关、茶田与麦田、乡村警局、留置室、养猪场、
# 浦和地裁与监狱长廊；另有一九六三年以后的旧档案桌与树林。
# 冷青灰悬疑纪实调，暖琥珀只留给「生日与家的记忆」和「线索特写」，形成冷暖对撞。
# 黑色电影式高反差：大面积暗部加一束主光，人脸半明半暗；胶片颗粒、暗角与长焦压缩。
# 人物只给背影、侧脸、局部、剪影，不出现清晰正脸；所有文字后期烧录。
STYLE = (
    "【STYLE】电影级写实动画情景复原，明确标注为非真实历史影像；35mm胶片质感、浅景深、长焦压缩，"
    "黑色电影式的冷峻悬疑犯罪纪实氛围；一九六三年日本昭和埼玉县狭山市：农家木造玄关与纸拉门、"
    "放学土路与稻田、茶田与麦田之间的田埂、乡村警察局与留置室、养猪场木栅、"
    "地裁法庭与木制长椅、监狱走廊与旧档案桌、阴翳的杂木林；"
    "整体压暗（平均亮度约七成以下）、绝不过曝、低饱和，冷青与灰蓝双色打底，"
    "暖琥珀光只留给生日记忆与线索特写；胶片颗粒与暗角；"
    "真实人体比例与自然皮肤纹理，昭和三十年代的发型与衣着，人物均为虚构演员式形象、不还原任何真实人物肖像；"
    "每个镜头内部两个动作节拍，真实连续运动（呼吸、眨眼、纸页翻动、风摇稻穗、灯光闪烁、帘布摆动），"
    "慢推、慢摇、跟背影、过肩、门缝低视角、压抑的倾斜构图，禁止甩镜与无意义旋转；"
    "16:9横屏宽银幕，主体置于三分线，底部六分之一留作字幕安全区；"
    "场景必须带生活痕迹（木屐、旧信封、煤油灯、晾衣、稻草绳、搪瓷杯、空白无字站牌），"
    "同一场景不重复超过两镜；所有文字一律后期烧录，AI源片禁止自绘文字。"
)

NEGATIVE = (
    "【NEGATIVE】卡通，Q版，动漫，夸张表情，过度饱和，过曝，白色天空空镜，文字，水印，字幕，可读文字，"
    "真实姓名，真实肖像，血腥，伤口，遗体，尸体，血液，血迹，绑缚，绳结，窒息过程，性相关内容，"
    "施暴动作，暴力过程，武器，刀具，枪支，畸形手指，多余肢体，人物面部崩坏，"
    "低清晰度，画面闪烁，风格突变，竖屏构图，黑边，静态图加推拉，幻灯片，拼版，伪招牌，网红脸，"
    "恐怖片海报感，新闻台标，龙猫或任何动画角色形象。"
)

# 角色锚点（虚构演员式形象）。受害人与关联人均只给背影/侧脸/局部，不出现清晰正脸。
CHARACTERS = {
    "GIRL_BACK": "【C01锚点】十六岁东亚女学生的背影，昭和年代深色水手服与百褶裙，"
                 "低马尾，背着洗旧的帆布书包，身形清瘦，站在土路或木造玄关；只见背影与肩线，不出现正脸",
    "GIRL_SIDE": "【C02锚点】同一名女生的侧脸与肩线，细框眼镜，面部处于阴影中（不清晰可辨），"
                 "低头翻书的姿态，纸拉门透出暖光",
    "GIRL_HANDS": "【C03锚点】同一名女生的手与小臂局部：握着钢笔或书包背带，袖口素净磨白；"
                  "只见手与物件，不出现面部",
    "FATHER": "【C04锚点】五十岁上下东亚男性（父亲）的侧影与背影，深蓝劳动夹克，"
              "肩背微驼、长期疲惫，攥着旧信封或照片站在门廊与走廊",
    "FATHER_HANDS": "【C05锚点】同一名男性的手与小臂局部：指节粗大，攥着白色信封、车票或泛黄照片，"
                    "深蓝夹克袖口；只见手，不出现面部",
    "SUSPECT_SILHOUETTE": "【C06锚点】二十四岁东亚男性的逆光剪影与背影，旧工装与农场帽，"
                          "只见轮廓与肩线，不出现清晰正脸；虚构演员式形象，不还原任何真实人物肖像",
    "SISTER_BACK": "【C07锚点】二十岁上下东亚女性（姐姐）的背影与侧影，素色家居外褂，"
                   "站在夜色中的门廊或街角，不出现清晰正脸",
    "ELDER_HANDS": "【C08锚点】老年男性的手与纸页局部：布满皱纹与老年斑，"
                   "抚过泛黄旧照片与一叠信件，只见手与纸边，不出现面部",
}
CHARACTER_SEEDS = {
    "GIRL_BACK": 1963050101, "GIRL_SIDE": 1963050102, "GIRL_HANDS": 1963050102,
    "FATHER": 1963050103, "FATHER_HANDS": 1963050103,
    "SUSPECT_SILHOUETTE": 1963050104, "SISTER_BACK": 1963050105,
    "ELDER_HANDS": 1963050106,
}
CHARACTER_REFERENCE_IDS = {
    "GIRL_BACK": "C01", "GIRL_SIDE": "C02", "GIRL_HANDS": "C03",
    "FATHER": "C04", "FATHER_HANDS": "C05",
    "SUSPECT_SILHOUETTE": "C06", "SISTER_BACK": "C07", "ELDER_HANDS": "C08",
}

# duration, narration, visual beat, design references, character roles, camera, sound, color
# 30 镜 × 6 秒 = 180 秒。数字一律中文读法，旁白一镜一句。
ROWS = [
    # ---------------- N01 十六岁生日（0–30s）----------------
    (6, "全网说他无罪了，可他到死没等到判决。",
     "空荡的旧法庭走廊：一束高窗冷光切在长椅与木门上，一份空白卷宗被轻轻合拢，"
     "一道苍老的逆光背影停在门框尽头，面孔不可辨；镜头长焦缓慢前推，微升格",
     "P01", ["ELDER_HANDS"], "长焦缓慢前推，微升格", "木门轻响，空廊回音，一下心跳", "冷青暗部，一束高窗光"),
    (6, "一九六三年五月一日，日本埼玉县狭山市。",
     "昭和三十年代的狭山市郊：低矮木屋、稻田与远处的茶山，傍晚薄雾里"
     "一辆自行车缓缓驶过土路，纸拉门透出暖灯；镜头低角度缓慢横移",
     "P02", [], "低角度缓慢横移", "远处蝉鸣，自行车铃，风吹稻叶", "暮色灰蓝对屋内暖黄"),
    (6, "十六岁的中田善枝，生日当天放学后失踪。",
     "木造玄关：一双布鞋跨过门槛，洗旧的帆布书包搭在肩头，"
     "门外土路上一个女学生背影渐远，只见背影与肩线；镜头门缝低视角缓推",
     "P03", ["GIRL_BACK"], "门缝低视角缓推", "木门轻响，布鞋踩土声", "室内暖琥珀对门外冷青"),
    (6, "当晚，家门口塞进一封勒索信，要二十万日元。",
     "玄关地板上放着一只白色信封与一张学生证（纸面无可读文字），"
     "一双粗指节的手停在信封旁，纸角被穿堂风微微掀起；镜头俯拍极缓推近",
     "P04", ["FATHER_HANDS"], "俯拍极缓推近", "纸角颤动，檐下风声，呼吸变重", "煤油灯暖光对全屋暗"),
    (6, "约定夜里交钱，来人发现警察，转身逃进黑暗。",
     "深夜屋外的路灯下：一名年轻女性的背影攥着素色纸包站在门廊，"
     "不远处灌木丛里有模糊人影一闪，随即没入黑暗，面孔不可辨；镜头手持缓摇后定格",
     "P05", ["SISTER_BACK"], "手持缓摇后定格", "压低的脚步，草丛窸窣，骤静", "钠灯暖橙对浓黑夜色"),

    # ---------------- N02 三天后的田埂（30–60s）----------------
    (6, "警察埋伏失手，两天后，遗体在田埂被发现。",
     "清晨的茶田与麦田之间：一条窄窄的土埂，枯草被露水压弯，"
     "远处几名警察的模糊背影守住田口，画面不展示田埂尽头与任何人体；镜头高角度缓下摇",
     "P06", [], "高角度缓下摇", "晨风，远处的对讲机杂音，鸟鸣骤停", "阴天冷灰，低饱和"),
    (6, "茶田与麦田之间，她双手被反绑，死因是窒息。",
     "田埂旁的物证特写：一只洗旧的帆布书包带与一块素色手帕被放进纸袋，"
     "纸袋口无可读文字，周围是湿泥与茶树叶；只见物件与一只手；镜头微距横移",
     "P07", ["FATHER_HANDS"], "微距横移", "纸袋摩擦，湿泥踩踏声", "冷白晨光，暗部压深"),
    (6, "检出B型血型，那个年代还没有基因鉴定。",
     "乡村警局的桌灯下：几张空白检验表格与物证封袋（均无可读文字）摊开，"
     "一支钢笔搁在纸边，一只手按住页角；只见手与纸；镜头俯拍缓推",
     "P08", ["FATHER_HANDS"], "俯拍缓推", "纸页翻动，日光灯嗡鸣", "冷白顶光，阴影浓重"),
    (6, "警犬一路追到养猪场，线索却断了。",
     "清晨雾气里的养猪场木栅：泥地上一串模糊足迹通向栅门，"
     "木栏后空无一人，一只警犬的侧影停在足迹尽头；镜头低角度缓推",
     "P09", [], "低角度缓推", "木栅吱呀，远处犬吠，雾中低鸣", "晨雾灰蓝，逆光剪影"),
    (6, "接下来几天，两名关联者先后自杀，案子更乱了。",
     "昏暗的农家檐下：一盏晃动的灯泡与空荡的木凳，雨丝斜落，"
     "门帘被风掀起又落下，画面中无人；镜头固定长镜后极缓推近",
     "P10", [], "固定长镜后极缓推近", "雨打屋檐，灯泡轻微电流声", "冷蓝雨夜对微暖灯丝"),

    # ---------------- N03 别件逮捕（60–90s）----------------
    (6, "养猪场雇员多出身被差别部落，警方锁定这里。",
     "养猪场外的小路：两排低矮木屋与猪圈围墙，几名工人的逆光背影"
     "扛着饲料袋走过，面孔不可辨；镜头长焦固定，缓慢横移",
     "P11", ["SUSPECT_SILHOUETTE"], "长焦固定缓横移", "木桶碰撞，远处人语模糊", "冷灰压暗，逆光剪影"),
    (6, "附近两个部落，约一百二十名青年被查笔迹。",
     "乡村警局的一张长桌：厚厚一叠空白纸页与几支铅笔（纸面无可读文字），"
     "一双粗指节的手把纸页一张张翻过；只见手与纸；镜头俯拍连续缓推",
     "P12", ["FATHER_HANDS"], "俯拍连续缓推", "纸页快速翻动，铅笔轻敲桌面", "冷白荧光，阴影极深"),
    (6, "五月二十三日，二十四岁的石川一雄因盗窃被捕。",
     "警局门口的石阶：一名年轻男性的逆光背影被夹在两名制服剪影之间缓步走入，"
     "戴着旧农场帽，面孔不可辨；镜头门内低视角固定后缓拉",
     "P13", ["SUSPECT_SILHOUETTE"], "门内低视角固定缓拉", "脚步声，铁门合拢", "强明暗对比，逆光剪影"),
    (6, "走出警局前，他因命案被再次逮捕，这叫别件逮捕。",
     "狭窄的审讯室：一张木桌、两把椅子、头顶一盏摇晃的裸灯，"
     "墙角一道模糊的逆光肩线，画面不出现清晰正脸；镜头门口缓推",
     "P14", ["SUSPECT_SILHOUETTE"], "门口缓推", "椅子挪动，灯线轻响，极静", "裸灯冷白对深暗墙面"),
    (6, "近一个月的留置讯问后，六月下旬，他认罪了。",
     "深夜的留置室走廊：一格格铁门投下长条阴影，一盏灯忽明忽暗，"
     "一张纸被从门缝推到桌沿（纸面无可读文字），画面中无人；镜头沿走廊缓推",
     "P15", [], "沿走廊缓推", "铁门锁扣，纸页落地，回声", "冷青，暗部占比大"),

    # ---------------- N04 一审判死刑（90–120s）----------------
    (6, "一九六四年三月，浦和地裁一审判他死刑。",
     "旧法庭空镜：深色木质高背椅、长桌与静置的法槌，百叶窗把光切成横条，"
     "一道年轻男性的逆光背影坐在被告席，面孔不可辨；镜头侧面缓推",
     "P16", ["SUSPECT_SILHOUETTE"], "侧面缓推", "木槌轻响的回音，压低的私语", "冷白侧光，暗角深"),
    (6, "宣判后他立刻翻供，说认罪是被逼被诱。",
     "法庭走廊拐角：一只手紧紧攥着卷宗袋边缘，纸袋微微褶皱，"
     "窗外天光惨白，走廊尽头空无一人；只见手与纸袋；镜头过肩浅景深",
     "P17", ["FATHER_HANDS"], "过肩浅景深", "纸张攥紧声，远去脚步", "冷白高窗光对暗廊"),
    (6, "辩方第一处疑点：勒索信满是汉字，他小学没毕业。",
     "桌面上的一页空白稿纸与一支铅笔（纸面无可读文字），"
     "笔尖悬在纸上迟迟未落，旁边是半杯冷掉的茶；只见手与纸；镜头微距缓推",
     "P18", ["FATHER_HANDS"], "微距缓推", "铅笔轻叩桌面，一声轻叹", "台灯暖黄对全屋暗"),
    (6, "第二处：信上有工作手套痕，和自白对不上。",
     "证物桌的玻璃罩下：一只旧工作手套的轮廓与素色信封并排（均无可读文字），"
     "一束侧光掠过纸面压痕；只见物件；镜头低角度极缓横移",
     "P19", [], "低角度极缓横移", "玻璃轻响，极静", "冷白侧光，暗部极深"),
    (6, "第三处：万年钢笔前两次搜查没有，第三次却找到。",
     "昏暗厨房的门框特写：木框缝隙里搁着一支旧钢笔，"
     "光线从门缝斜切进来照出浮尘，周围是旧碗橱与抹布；只见物件；镜头门缝低视角缓推",
     "P20", [], "门缝低视角缓推", "木门吱呀，浮尘静默", "一束暖光对冷暗厨房"),

    # ---------------- N05 三十年申诉（120–150s）----------------
    (6, "那支笔没检出他的指纹；手表，竟是姐姐的。",
     "档案桌上的物证托盘：一只停摆的旧腕表与一支钢笔静静并排，"
     "一只手停在托盘边缘没有触碰；只见手与物；镜头俯拍缓慢拉远",
     "P21", ["FATHER_HANDS"], "俯拍缓慢拉远", "秒针轻颤后停住，纸页翻动", "冷白顶光，金属微反光"),
    (6, "法院仍认定自白与客观证据，判他有罪。",
     "法庭长桌：一叠装订的卷宗与木槌（纸面无可读文字），"
     "百叶窗光影缓缓移过桌面，画面中无人；镜头侧面缓慢前推",
     "P22", [], "侧面缓慢前推", "远处的低语，木槌轻响回音", "冷白侧光，灰调"),
    (6, "一九七四年二审改判无期，一九七七年终审确定。",
     "高级法院的长廊：高窗投下斜长的光带，一扇厚重的木门缓缓合上，"
     "一份卷宗被搁在门边长椅上；画面中无人；镜头沿走廊长焦缓推",
     "P23", [], "沿走廊长焦缓推", "木门合拢，脚步声渐远", "冷灰高窗光，暗角"),
    (6, "因为部落出身，这案子成了日本人权运动的焦点。",
     "昭和街巷的黄昏：一叠传单与标语板靠在墙角（纸面全部空白无字），"
     "一群人的逆光背影缓慢走过，面孔不可辨；镜头手持跟拍缓摇",
     "P24", [], "手持跟拍缓摇", "人群低语，远处广播模糊", "暮色暖橙对街巷冷影"),
    (6, "一九九四年，服刑三十一年七个月后，他假释出狱。",
     "监狱铁门缓缓打开：门口逆光里一道清瘦的老年的背影停住，"
     "手里拎着一只旧布包，面孔不可辨；镜头门内固定后缓慢拉远，微升格",
     "P25", ["ELDER_HANDS"], "门内固定缓拉远，微升格", "铁门开启，风声，一声深呼吸", "门外冷白日光对门内深暗"),

    # ---------------- N06 未完的等待（150–180s）----------------
    (6, "网上还传它是《龙猫》原型，吉卜力已经公开否认。",
     "阴翳的杂木林边缘：树影间一只老式放映机与空白银幕的轮廓，"
     "林间雾气缓缓流动，画面中不出现任何动画角色形象；镜头缓慢后拉",
     "P26", [], "缓慢后拉", "林风，远处放映机轻响", "冷青树影对银幕微光"),
    (6, "三次再审请求，都没有等来重审开始。",
     "旧书桌与档案柜：一叠泛黄申请书与回执（均无可读文字）摞在台灯下，"
     "一双布满老年斑的手按住最上面一页；只见手与纸；镜头俯拍极缓推近",
     "P27", ["ELDER_HANDS"], "俯拍极缓推近", "纸页轻响，钟摆声被放大", "台灯暖黄对全屋暗"),
    (6, "二零二五年三月，八十六岁的他病逝，仍背着罪名。",
     "医院走廊尽头的窗边：一床叠得整齐的旧被褥与窗台上一只空水杯，"
     "窗外天光由灰转暗，画面中无人；镜头长焦固定后极缓拉远，微升格",
     "P28", [], "长焦固定缓拉远，微升格", "走廊轻响，风声，留白", "冷白窗光对深暗病房"),
    (6, "四月，妻子提出第四次再审，至今仍待审查。",
     "室内桌前：一位老年女性的逆光背影俯身把一叠新文件放到旧卷宗上，"
     "纸页边角被指尖抚平，面孔不可辨；镜头过肩浅景深缓推",
     "P29", [], "过肩浅景深缓推", "纸页抚平声，一声轻吸", "一束侧光，四周压暗"),
    (6, "判决定了罪，却没定住疑问。真凶到底是谁？",
     "旧照片与一叠泛黄信件被一双布满老年斑的手轻轻抚平，"
     "照片上只剩模糊的背影与窗外的天光，画面渐渐淡出黑屏；只见手与纸边；镜头极缓拉远后淡出",
     "P30", ["ELDER_HANDS"], "极缓拉远后淡出", "纸面轻响，风声，留白", "暖黄旧照褪色转黑"),
]

CHAPTER_BOUNDS = [
    (0, 30, "十六岁生日"),
    (30, 60, "三天后的田埂"),
    (60, 90, "别件逮捕"),
    (90, 120, "一审判死刑"),
    (120, 150, "三十年申诉"),
    (150, 180, "未完的等待"),
]

SEED_OVERRIDES: dict[int, int] = {}

# 钩子大字：白字黑边、居中偏下（MarginV=275），每条严格 2 秒。
HOOKS = [
    {"id": "H1", "start": 0.0, "end": 2.0, "text": "他到死没等来无罪", "style": "big_white_black_outline"},
    {"id": "H2", "start": 6.0, "end": 8.0, "text": "一九六三年", "style": "big_white_black_outline"},
    {"id": "H3", "start": 18.0, "end": 20.0, "text": "二十万日元", "style": "big_white_black_outline"},
    {"id": "H4", "start": 30.0, "end": 32.0, "text": "两天后", "style": "big_white_black_outline"},
    {"id": "H5", "start": 60.0, "end": 62.0, "text": "一百二十人", "style": "big_white_black_outline"},
    {"id": "H6", "start": 90.0, "end": 92.0, "text": "一审判死刑", "style": "big_white_black_outline"},
    {"id": "H7", "start": 102.0, "end": 104.0, "text": "三大疑点", "style": "big_white_black_outline"},
    {"id": "H8", "start": 150.0, "end": 152.0, "text": "龙猫原型？", "style": "big_white_black_outline"},
    {"id": "H9", "start": 162.0, "end": 164.0, "text": "至死有罪", "style": "big_white_black_outline"},
    {"id": "CTA", "start": 174.0, "end": 176.0, "text": "真凶是谁？", "style": "big_white_black_outline"},
]

# 金色注释：MarginV=200，只补可核实事实。
EXPLAINERS = [
    {"start": 6.1, "end": 11.9, "text": "1963年5月1日·埼玉县狭山市", "color": "gold"},
    {"start": 12.1, "end": 17.9, "text": "中田善枝·16岁生日当天", "color": "gold"},
    {"start": 18.1, "end": 23.9, "text": "勒索信：20万日元·佐野屋门前", "color": "gold"},
    {"start": 30.1, "end": 35.9, "text": "5月4日·茶田与麦田之间", "color": "gold"},
    {"start": 36.1, "end": 41.9, "text": "机械性窒息·B型血型", "color": "gold"},
    {"start": 48.1, "end": 53.9, "text": "两名关联者先后自杀", "color": "gold"},
    {"start": 60.1, "end": 65.9, "text": "被差别部落·约120名青年", "color": "gold"},
    {"start": 72.1, "end": 77.9, "text": "别件逮捕·留置讯问", "color": "gold"},
    {"start": 90.1, "end": 95.9, "text": "1964年3月·浦和地裁死刑", "color": "gold"},
    {"start": 102.1, "end": 107.9, "text": "辩方：识字能力·工作手套痕", "color": "gold"},
    {"start": 108.1, "end": 113.9, "text": "万年钢笔·前两次搜查未获", "color": "gold"},
    {"start": 120.1, "end": 125.9, "text": "手表属姐姐中田美惠", "color": "gold"},
    {"start": 126.1, "end": 131.9, "text": "1974年改判无期·1977年确定", "color": "gold"},
    {"start": 132.1, "end": 137.9, "text": "部落歧视引发全国争议", "color": "gold"},
    {"start": 138.1, "end": 143.9, "text": "1994年12月·假释出狱", "color": "gold"},
    {"start": 150.1, "end": 155.9, "text": "2007年5月·吉卜力否认传说", "color": "gold"},
    {"start": 156.1, "end": 161.9, "text": "三次再审请求未获开始决定", "color": "gold"},
    {"start": 162.1, "end": 167.9, "text": "2025年3月11日·病逝，86岁", "color": "gold"},
    {"start": 168.1, "end": 173.9, "text": "2025年4月·第四次再审请求", "color": "gold"},
]

HIGHLIGHT_PHRASES = [
    "无罪", "二十万日元", "一百二十名", "别件逮捕", "死刑",
    "三大疑点", "万年钢笔", "无期", "假释", "吉卜力",
    "第四次再审", "真凶",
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
    "end_title": "日本埼玉 · 狭山事件",
    "end_subtitle": "1963 – 六十年没有答案",
    "cover_text": "全网说他无罪了，可他到死没等到判决",
    "publish_title": "全网都在传他无罪了，可他到死都没等来那张判决｜1963年日本狭山事件",
    "publish_intro": (
        "一九六三年五月一日，日本埼玉县狭山市，十六岁的中田善枝在生日当天放学途中失踪。"
        "当晚家中收到索要二十万日元的勒索信，交赎金时来人察觉警察逃走；三天后，遗体在茶田与麦田之间的田埂被发现。"
        "警方沿被差别部落做排查，以另案逮捕二十四岁的石川一雄：一审死刑、二审无期、一九七七年确定。"
        "勒索信的汉字、工作手套痕、两次搜查都没找到却第三次出现的万年钢笔、属于姐姐的手表……争议持续了六十年。"
        "网上还把它和《龙猫》扯上关系，吉卜力已公开否认；更流传着「二零一八年三审无罪」的说法，"
        "但那不是事实——石川一雄于二零二五年三月病逝，无期判决始终有效，妻子四月提出第四次再审请求，至今待审。"
        "AI动画情景重现，非真实影像；人物为虚构演员式形象，不作任何真相对应。"
    ),
    "publish_question": "一纸判决定了他的罪，却没定住六十年的疑问。你看完这三条疑点，觉得真凶是谁？",
    "hashtags": [
        "#真实案件", "#案件解说", "#日本悬案", "#狭山事件", "#悬疑", "#迷案解码人",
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
            "seed": SEED_OVERRIDES.get(index, 1963050100 + index),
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
        "status": "公开资料口径（最高裁判例页、Mainichi、Kyodo、jiken-db、Wikipedia 交叉）+ 未实时复核项如实标注",
        "as_of": "2026-12-26",
        "legal_note": "石川一雄从未获判无罪：1977年无期惩役确定，2025年3月11日病逝，"
                      "第四次再审请求由妻子于2025年4月4日提出，至2026年10月底仍待东京高裁审查，"
                      "有罪判决依然有效。网传「2018年三审无罪」不采信。",
        "sources": [
            {"publisher": "日本最高裁判所", "date": "2005-03-16", "url": "https://www.courts.go.jp/hanrei/57849/detail2/index.html", "supports": "第二次再审请求特别抗告弃却"},
            {"publisher": "Mainichi Shimbun", "date": "2025-03-12", "url": "https://mainichi.jp/english/articles/20250312/p2a/00m/0na/013000c", "supports": "石川一雄2025年3月11日86岁病逝、1977年无期确定"},
            {"publisher": "Kyodo / The Free Library", "date": "1999 / 2005", "url": "https://www.thefreelibrary.com/_/print/PrintArticle.aspx?cs=52544268&id=55157942", "supports": "再审请求、笔迹鉴定与万年钢笔争议、31年服刑"},
            {"publisher": "jiken-db", "date": "2026-10-28", "url": "https://jiken-db.com/en/cases/sayama-kidnapping-murder-and-fourth-retrial", "supports": "第三次请求因死亡终结、第四次请求待审、有罪仍有效"},
            {"publisher": "Wikipedia / 百度百科", "date": "公开", "url": "https://en.wikipedia.org/wiki/Sayama_incident", "supports": "失踪、勒索信、遗体发现、一审死刑与二审无期时间线"},
            {"publisher": "livedoor news（引述吉卜力 2007-05-01 官网声明）", "date": "2012-07", "url": "https://news.livedoor.com/article/detail/6760018/", "supports": "吉卜力否认「龙猫是死神／梅已死去」都市传说"},
        ],
        "editorial_cautions": [
            "口径冲突：网传「2018年三审宣布无罪」与裁判记录不符，本片明确不采信并作为开场反差钩子。",
            "自白日期：6月20日与6月23日两说，片中统一写「六月下旬」。",
            "「约一百二十名青年」取公开报道约数；物证争议均以「辩方指出／法院仍认定」平衡表述。",
            "不展示遗体、伤口、血迹、绑缚、窒息过程或任何武器；田埂镜头只给枯草与纸袋，不见人体。",
            "不展示《龙猫》角色形象；「原型说」仅作为网络都市传说与官方否认客观陈述。",
            "全部人物均为虚构演员式形象，不使用真实照片做再创作；全片常驻「AI动画情景重现 · 非真实影像」。",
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
