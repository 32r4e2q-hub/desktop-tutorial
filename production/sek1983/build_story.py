#!/usr/bin/env python3
"""《新加坡连环杀人案：判死刑，他笑了》—— 第五十一期 · 唯一内容源。

案情：一九八三年六月三十日，十九岁的新加坡国民服役军人薛金华（Sek Kim Wah）
在东海岸公园一带抢劫并杀害四十二岁非法赌博庄家林庚申与三十二岁酒吧女侍应生王亚凤，
弃尸实里达蓄水池土路，取走驾驶执照；此案当时未破，系其被捕后自行供出。
七月二十三日上午，薛与十九岁马来西亚青年 Nyu Kok Meng 见安德鲁路郑宅前门未关，
持从义顺军营窃取的 M16 步枪闯入抢劫，逼十岁女儿打电话叫回六十一岁的父亲郑木丰，
后杀害郑木丰、其妻刘爱仪与菲律宾籍女佣 Jovita Virador 三人；同伙 Nyu 举枪反水，
护住女孩与华文家教，交出手绘地图与身份证后放走两人。
一九八五年八月十四日，薛就安德鲁路三项谋杀被判绞刑，当庭微笑用粤语谢法官，
称「一直想死在绞刑架上，一定很刺激」；一九八八年十二月九日于樟宜监狱执行，年二十四岁。
薛金华被视为新加坡至今唯一被认定的连环杀手。

事实见 FACT_CHECK.md：网传「还准备杀二十个」无权威出处，可核实原话为庭上称「想杀至少十五个警察」；
「法庭大笑」精准化为证人问「怕不怕杀人」时笑着说「已经杀了五个」及宣判后微笑道谢。
全部人物为虚构演员式形象，只给背影/侧脸/局部，不还原真实肖像；不展示遗体、施暴与任何武器。

抖音官方诊断与主创复盘落地：0–2 秒直抛「判死刑，他笑了」最强反常，不铺垫背景；
随后改为顺叙因果链（种兰花熟悉宅院 → 偷枪 → 东海岸双尸 → 7·23 五名人质 → 同伙反水 → 落网庭审），
6 章 × 30 秒硬卡，每 30 秒一个信息点或反转；仅重制 19 个空镜/静物/关键情节镜头，
11 个氛围镜沿用原视频；画面提升为多人物背影/侧影同框与具体生活细节，标题主打「判死刑 / 他笑了」冲突反差。

    python3 production/sek1983/build_story.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "新加坡连环杀人案_判死刑他笑了"
BRANCH = "arena/ewha2002-desktop-tutorial"
FILM_NAME = "新加坡连环杀人案_判死刑他笑了_三分钟_带声音.mp4"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


# 风格：一九八三年新加坡——殖民式带廊洋房与兰花苗圃、组屋走廊、义顺军营营房、
# 东海岸公园黄昏海岸、实里达蓄水池土路、八十年代柚木法庭与樟宜监狱铁门。
# 冷青灰悬疑纪实调，暖琥珀只留给「兰花苗圃」与「线索特写」，形成冷热对撞。
# 黑色电影式高反差：大面积暗部加一束主光，人脸半明半暗；热带雨气、胶片颗粒、暗角与长焦压缩。
# 人物只给背影、侧脸、局部、剪影，不出现清晰正脸；所有文字后期烧录。
STYLE = (
    "【STYLE】电影级写实动画情景复原，明确标注为非真实历史影像；35mm胶片质感、浅景深、长焦压缩，"
    "黑色电影式的冷峻悬疑犯罪纪实氛围；一九八三年新加坡：殖民式带廊洋房与半掩铁门、"
    "后院兰花苗圃与木架、老工厂车间木工作台、少年感化院高墙与铁栅、军营营房铁柜与登记簿、"
    "东海岸公园黄昏椰影与木栈道、实里达蓄水池雨后土路与热带灌木、组屋走廊声控灯、"
    "八十年代柚木法庭与百叶窗长廊、樟宜监狱厚重铁门；"
    "热带湿润空气、薄雾、骤雨玻璃、吊扇缓转、浮尘与树影；"
    "整体压暗（平均亮度约七成以下）、绝不过曝、低饱和，冷青与灰蓝双色打底，"
    "暖琥珀光只留给兰花苗圃记忆与线索特写；胶片颗粒与暗角；"
    "真实人体比例与自然皮肤纹理，八十年代发型与衣着，人物均为虚构演员式形象、不还原任何真实人物肖像；"
    "每个镜头内部两个动作节拍，真实连续运动（呼吸、眨眼、纸页翻动、浮尘、雨丝、百叶窗光影缓移、吊扇转动），"
    "慢推、慢摇、跟背影、过肩、门缝低视角、压抑的倾斜构图，禁止甩镜与无意义旋转；"
    "16:9横屏宽银幕，主体置于三分线，底部六分之一留作字幕安全区；"
    "场景必须带生活痕迹（旱冰鞋、无字练习簿、素色封皮、老式电话、车钥匙、吊扇、雨后台阶），"
    "同一场景不重复超过两镜；所有文字一律后期烧录，AI源片禁止自绘文字。"
)

NEGATIVE = (
    "【NEGATIVE】卡通，Q版，动漫，夸张表情，过度饱和，过曝，白色天空空镜，文字，水印，字幕，可读文字，"
    "真实姓名，真实肖像，新闻台标，电视剧剧照，演员面孔，血腥，伤口，遗体，尸体，血液，血迹，绑缚，绳结，"
    "窒息过程，施暴动作，击打过程，绞刑架，绞索，步枪，枪械，弹药，刀具，木凳击打，任何武器，工具特写，"
    "畸形手指，多余肢体，人物面部崩坏，婴儿或儿童清晰正脸，低清晰度，画面闪烁，风格突变，竖屏构图，黑边，"
    "静态图加推拉，幻灯片，拼版，伪招牌，网红脸，恐怖片海报感。"
)

# 角色锚点（虚构演员式形象）。受害人与关联人均只给背影/侧脸/局部，不出现清晰正脸。
CHARACTERS = {
    "YOUNG_SILHOUETTE": "【C01锚点】十九岁上下东亚男性的逆光剪影与单薄背影，八十年代深色短袖上衣或深色夹克，只见轮廓与肩线，不出现清晰正脸；虚构演员式形象，不还原任何真实人物肖像",
    "UNIFORM_HANDS": "【C02锚点】年轻男性的手与小臂局部，军绿色或深蓝袖口磨白，指尖停在铁柜门把、驾照封皮或旧木台边缘，只见手与物件，不出现面部",
    "PARTNER_BACK": "【C03锚点】十九岁上下东亚青年的侧影与背影，八十年代浅色衬衫，肩线紧绷，只见轮廓与半侧肩，不出现正脸；虚构演员式形象，不还原任何真实人物肖像",
    "DETECTIVE_BACK": "【C04锚点】中年东亚男性（刑警）的逆光背影，八十年代深蓝旧外套，肩背微挺，站在卷宗架或审讯桌前，只见肩线与一只抚过架沿的手，不出现正脸",
    "MERCHANT_BACK": "【C05锚点】六十岁东亚男性银灰发际的西装背影，站在百叶窗与庭院光之间，手中拎素色公文包，面孔不可辨；虚构演员式形象",
    "GIRL_OBJECTS": "【C06锚点】八十年代一双儿童旱冰鞋与一本合上的无字练习簿静物特写，搁在门廊木凳或窗台，画面中不出现任何儿童或人脸",
    "COURT_HANDS": "【C07锚点】法庭木栏与一叠卷宗局部：一双年轻的手停在木栏边缘、指节收紧，只见手与纸边，不出现面部",
    "JUDGE_SILHOUETTE": "【C08锚点】柚木法庭高背椅与一道逆光肩线轮廓，百叶窗光影横切，只见轮廓，不出现正脸",
}
CHARACTER_SEEDS = {
    "YOUNG_SILHOUETTE": 1983072301, "UNIFORM_HANDS": 1983072302,
    "PARTNER_BACK": 1983072303, "DETECTIVE_BACK": 1983072304,
    "MERCHANT_BACK": 1983072305, "GIRL_OBJECTS": 1983072306,
    "COURT_HANDS": 1983072307, "JUDGE_SILHOUETTE": 1983072308,
}
CHARACTER_REFERENCE_IDS = {
    "YOUNG_SILHOUETTE": "C01", "UNIFORM_HANDS": "C02",
    "PARTNER_BACK": "C03", "DETECTIVE_BACK": "C04",
    "MERCHANT_BACK": "C05", "GIRL_OBJECTS": "C06",
    "COURT_HANDS": "C07", "JUDGE_SILHOUETTE": "C08",
}

# duration, narration, visual beat, design references, character roles, camera, sound, color
# 30 镜 × 6 秒 = 180 秒。数字一律中文读法，旁白一镜一句。
ROWS = [
    # ---------------- N01 判死刑，他笑了（0–30s）｜0–2 秒直抛最强反常，随后顺叙总纲 ----------------
    (6, "判死刑，他笑了。十九岁，五条人命。",
     "柚木法庭被告席，十九岁少年逆光半侧背影立在木栏后微微扬起下巴，旁听席两三排观众虚化剪影，高台上两道深色袍服法官轮廓与低头执笔的书记员，门缝强光切过少年肩线，浮尘缓动；镜头门缝低视角缓推",
     "P01", ["YOUNG_SILHOUETTE"], "门缝低视角缓推", "木门吱呀，判词回音，一下心跳", "冷青暗部对一束门缝强光"),
    (6, "宣判那天，他微笑用粤语谢法官，说一直想死在绞刑架上。",
     "法庭木栏前少年半侧背影面向高台，两道法官高背椅轮廓与书记员执笔侧影可见，长桌摆着一叠卷宗与木槌，百叶窗光条横切桌面，少年轻扶木栏、纸缘微颤；镜头过肩缓推",
     "P02", ["YOUNG_SILHOUETTE", "COURT_HANDS", "JUDGE_SILHOUETTE"], "过肩缓推", "纸页轻响，压低的私语，极静", "冷白侧光，暗角深"),
    (6, "还说，绞刑一定很刺激。要弄懂这个笑，得从头说起。",
     "空荡旁听席与高背木椅，那道单薄背影停在栏杆前，窗外热带骤雨把玻璃模糊，雨痕缓流；镜头长焦缓慢前推，微升格",
     "P03", ["YOUNG_SILHOUETTE"], "长焦缓慢前推，微升格", "雨打玻璃，远处木槌余响，留白", "冷灰雨光对深暗木色"),
    (6, "两起命案，五个死者。新加坡至今唯一被认定的连环杀手。",
     "安德鲁路洋房铁门与石阶，少年捧一盆兰花沿石阶走向半掩木门，廊下银发西装主人背影微微转身，吊扇缓转、花盆与水壶散落廊边，热带树影摇动；镜头低角度缓慢横移",
     "P04", ["YOUNG_SILHOUETTE", "MERCHANT_BACK"], "低角度缓慢横移", "檐下滴水，花盆轻碰，远处车声渐远", "暮色灰蓝对廊灯微暖"),
    (6, "警方后来才发现，案发两年前，他就进过被害人的家。",
     "旧档案卷宗架与几只素色牛皮纸封袋，一道中年刑警逆光背影停在架前，一只手抚过架沿，只见肩线与手；镜头过肩浅景深缓推",
     "P05", ["DETECTIVE_BACK"], "过肩浅景深缓推", "指尖擦过纸袋，空调低鸣，极静", "冷白顶光，暗部压深"),

    # ---------------- N02 兰花与步枪（30–60s）｜因果：熟悉宅院＋有枪 ----------------
    (6, "一九八一年，他被感化院派去给退休商人郑木丰种兰花。",
     "八十年代宅院后院兰花苗圃与木架，一双手小心扶正一盆兰花，热带午后光斑掠过叶片，浮尘缓动；镜头侧光缓推",
     "P06", ["UNIFORM_HANDS"], "侧光缓推", "叶片轻擦，远处鸟鸣，风过院墙", "暖琥珀光对暗绿阴影"),
    (6, "还在郑家工厂打过工，洋房布局他摸得清清楚楚。",
     "老工厂车间的木工作台与一排空工具挂钩，同一双年轻手停在台边没有触碰，窗外白花花日光照进浮尘；镜头俯拍缓推",
     "P07", ["UNIFORM_HANDS"], "俯拍缓推", "远处机器停转，木板轻响", "冷白高窗光对暗车间"),
    (6, "郑木丰家境富裕、为人慷慨，就这样成了他的目标。",
     "洋房外廊与百叶窗长廊，银发西装主人背影与一名管事侧影在廊下低声交谈，廊柱旁堆着兰花盆与木箱，光条切过地砖，少年在庭院边缘搬花盆经过；镜头长焦压缩缓摇",
     "P08", ["MERCHANT_BACK", "YOUNG_SILHOUETTE"], "长焦压缩缓摇", "皮鞋踩石阶，吊扇轻转，压低交谈", "暖廊光对冷青树影"),
    (6, "十三岁入帮、偷窃，一九七九年被送进感化院四年。",
     "少年感化院高墙与铁栅门，灰白墙面雨痕斑驳，一道单薄少年背影走向大门，只见背影、不出现正脸；镜头固定长镜缓拉",
     "P09", ["YOUNG_SILHOUETTE"], "固定长镜缓拉", "铁门轻响，远处口令，风声", "冷灰阴云，高反差"),
    (6, "一九八二年入伍，他从义顺军营偷走一支 M16 步枪。",
     "军营营房外的铁柜与一本合上的无字登记簿，年轻手停在柜门边没有拉开，晨雾与热带树影掠过墙面；镜头门缝低视角缓推",
     "P10", ["UNIFORM_HANDS"], "门缝低视角缓推", "铁柜轻震，晨风，压低的呼吸", "冷白晨雾对深暗柜影"),

    # ---------------- N03 第一起：东海岸双尸案（60–90s）｜当年未破 ----------------
    (6, "一九八三年六月三十日，东海岸公园，他先杀了两个人。",
     "东海岸公园黄昏海岸线：椰影、空木长椅与木栈道，海面灰蓝，潮水缓退，画面中无人；镜头低角度缓慢横移",
     "P11", [], "低角度缓慢横移", "海浪轻拍，远处人声渐消", "暮色灰蓝，低饱和"),
    (6, "四十二岁的庄家林庚申，和三十二岁的女友王亚凤。",
     "东海岸公园黄昏木长椅，两名成年人的并肩背影静坐望海，一旁木栈道上少年单薄剪影缓步靠近、手里拎着旧皮包，海风掀起衣角、椰影斜落；镜头长焦侧面缓推",
     "P12", ["YOUNG_SILHOUETTE"], "长焦侧面缓推", "海浪轻拍，皮包扣轻响，压低脚步", "暮色灰蓝对一束余晖"),
    (6, "两人遇害后，尸体被丢到实里达蓄水池的土路。",
     "实里达蓄水池雨后土路：泥径与浓密热带灌木，远处水面泛冷光，昏黄路灯映出湿泥，画面中无人；镜头长焦缓推",
     "P13", [], "长焦缓推", "泥水轻响，虫鸣骤停，极静", "冷青暗部对水面微光"),
    (6, "他还拿走了林庚申的驾驶执照，随后悄然离开。",
     "旧木桌上一张空白的驾驶执照封皮（无可读文字），年轻手指轻触又收回，台灯暖黄只照亮纸缘；镜头俯拍极缓推近",
     "P14", ["UNIFORM_HANDS"], "俯拍极缓推近", "封皮摩擦，心跳一下，留白", "暖琥珀对深暗桌面"),
    (6, "这起双尸案当年没破，直到他被捕后才自己供出来。",
     "审讯室长桌与一叠空白笔录纸，中年刑警逆光背影坐在桌侧，百叶窗把光切成横条，画面中无人正脸；镜头侧面缓推",
     "P15", ["DETECTIVE_BACK"], "侧面缓推", "笔尖轻叩，椅脚擦地，压低低语", "强明暗对比，冷白侧光"),

    # ---------------- N04 一扇没关的门（90–120s）｜7·23 五名人质 ----------------
    (6, "七月二十三日上午，安德鲁路郑宅的前门，竟然没关。",
     "安德鲁路洋房前院，半掩铁门与敞开的木门，两道年轻男性逆光背影一前一后踏上湿石阶，廊下吊扇缓转、门内一盏暖灯亮着，热带阳光斜切台阶；镜头门缝低视角缓推",
     "P16", ["YOUNG_SILHOUETTE", "PARTNER_BACK"], "门缝低视角缓推", "吊扇轻转，蝉鸣，门轴吱呀", "暖日光斜切对廊下深暗"),
    (6, "他和十九岁的同伙持枪闯入，先扣住菲律宾女佣。",
     "洋房客厅门廊，少年与同伙两道剪影分立门框两侧，藤椅旁女佣侧身背影僵立、双手攥着围裙，百叶窗光条横切地砖，吊扇影子扫过墙面；镜头过肩浅景深缓推",
     "P17", ["YOUNG_SILHOUETTE", "PARTNER_BACK"], "过肩浅景深缓推", "脚步顿住，藤椅轻响，压低呼吸", "强逆光，暗部极深"),
    (6, "接着逼十岁的女儿郑爱姗，打电话把爸爸叫回家。",
     "门廊木凳，十岁女孩只给后背与侧肩轮廓、握着老式拨号电话话筒轻声说话，少年侧影站在她身后半步、手指压在话机旁，凳上旱冰鞋与无字练习簿，话筒线微晃；镜头微距横移转过肩缓推",
     "P18", ["YOUNG_SILHOUETTE", "GIRL_OBJECTS"], "微距横移转过肩缓推", "拨号盘轻响，远处风声，留白", "冷白窗光对暗木凳"),
    (6, "六十一岁的父亲郑木丰赶回，也落进他们手里。",
     "洋房后院石阶，银发西装父亲背影拎公文包走向敞开大门，门内两道年轻剪影分立两侧，院墙花叶与石阶湿痕清晰；镜头长焦缓慢前推",
     "P19", ["MERCHANT_BACK", "YOUNG_SILHOUETTE", "PARTNER_BACK"], "长焦缓慢前推", "石阶脚步，院门合拢，极静", "暖日光对室内冷暗"),
    (6, "屋里一共五名人质。母亲被逼说出首饰位置，写下支票。",
     "客厅长桌，五道人影的背影与侧影围聚，银发父亲与母亲侧身站在桌旁，母亲握笔在空白支票上写字，少年立在桌对岸翻看首饰盒，家教与女佣靠墙而立，吊扇影扫过椅背；镜头缓慢后拉",
     "P20", ["YOUNG_SILHOUETTE", "MERCHANT_BACK", "PARTNER_BACK"], "缓慢后拉", "笔尖划纸，首饰盒轻响，吊扇低鸣", "冷青压暗，一束高窗光"),

    # ---------------- N05 同伙反水（120–150s）｜三人遇害、两人获救、落网 ----------------
    (6, "他嫌少，又押着郑木丰去银行取钱，最后拿走约七千块。",
     "八十年代银行柜台窗口，银发父亲背影俯身填单，柜员手部从窗内递出一叠素色纸币，少年侧影紧贴其身后盯着柜台，绿色玻璃隔断与老式计算器，窗外街影掠过；镜头侧面缓推",
     "P21", ["YOUNG_SILHOUETTE", "MERCHANT_BACK"], "侧面缓推", "玻璃轻叩，点钞声，压低催促", "冷白窗光对柜台深影"),
    (6, "随后，他把父亲、母亲和女佣分别关进三间房，下手杀害。",
     "洋房走廊三扇半掩木门，少年单薄背影沿走廊缓步走过，门缝里透出微光与家具轮廓、门把轻轻晃动，地上散落一只旧首饰盒，墙面挂钟指针缓动；镜头跟背影慢推，压抑的倾斜构图",
     "P22", ["YOUNG_SILHOUETTE"], "跟背影慢推，压抑的倾斜构图", "门把轻响，挂钟走针，虫鸣骤停", "冷青压暗，门缝微光"),
    (6, "同伙听见动静，把房门反锁，护住女孩和华文家教。",
     "走廊尽头反锁木门，同伙侧影背抵门板挡住门缝光，门内女孩与家教两道模糊背影缩在墙边，门锁落扣、他抬手示意安静，浮尘在门缝光里缓动；镜头门缝低视角缓推",
     "P23", ["PARTNER_BACK"], "门缝低视角缓推", "门锁落扣，呼吸压低，极静", "强明暗对比，冷白门缝光"),
    (6, "薛金华喝他开门，甚至威胁连他一起杀，同伙当场拒绝。",
     "门缝两侧两道年轻肩线对峙，中间一道强烈明暗分界，少年单薄剪影在门外抬手推门、同伙侧影抵门不退，门内两道人影紧贴墙面，木门轻震；镜头侧面缓推",
     "P24", ["YOUNG_SILHOUETTE", "PARTNER_BACK"], "侧面缓推", "争辩压低成气声，木门轻震", "高反差，冷青对暖廊光"),
    (6, "薛金华开车逃走。同伙把地图和证件交给家教，让她报警。",
     "固定俯拍玄关木桌特写，一双年轻的手把一张手绘路线草图与一张空白证件封皮推过桌面，纸页滑向桌沿空位，桌角放着一串车钥匙与几张素色纸币，画面中只出现这一双手，无其他人影；镜头俯拍特写微推",
     "P25", ["PARTNER_BACK"], "俯拍特写微推", "纸页推过木面，脚步急促，引擎远去", "冷白侧光，暗角深"),

    # ---------------- N06 庭上那句笑（150–180s）｜落网、证词、判决与收束 ----------------
    (6, "凭地图和身份证，警方七月二十九日在姐姐家抓到他。",
     "组屋走廊尽头，中年刑警逆光背影抬手叩门，两名警员侧影分立门两侧，走廊灯忽明忽暗，斑驳墙皮与铁门铁栅，门内一道少年剪影僵在玄关；镜头长焦缓推",
     "P26", ["DETECTIVE_BACK", "YOUNG_SILHOUETTE"], "长焦缓推", "叩门三声，走廊回音，极静", "冷白灯对深暗楼道"),
    (6, "证人问他怕不怕，他笑着说：不怕，我已经杀了五个。",
     "柚木法庭，证人席一道女性侧影隔着木栏面对被告席少年半侧背影，高台上两名法官深色袍服轮廓，旁听席数排虚化人影，百叶窗雨光落在少年肩上；镜头长焦缓慢前推，微升格",
     "P27", ["YOUNG_SILHOUETTE", "COURT_HANDS", "JUDGE_SILHOUETTE"], "长焦缓慢前推，微升格", "法庭低语骤停，一声轻笑回音", "冷青暗部对一束雨光"),
    (6, "他还说恨警察，想杀至少十五个警察；网传二十人无实据。",
     "法庭俯拍，被告席一双年轻的手攥紧木栏、指节发白，长桌上一叠装订卷宗与木槌，高台两名法官高背椅轮廓与低头记录的书记员，旁听席虚化；镜头俯拍缓推",
     "P28", ["COURT_HANDS", "JUDGE_SILHOUETTE"], "俯拍缓推", "纸页翻动，木槌轻响，留白", "高反差，冷白对深暗"),
    (6, "一九八八年十二月九日，二十四岁的他被绞决于樟宜监狱。",
     "樟宜监狱厚重的铁门缓缓合拢，一束高窗冷光收窄成细线，门前石阶空无一人，雨气渐起；镜头极缓拉远，淡出",
     "P29", [], "极缓拉远，淡出", "铁门合拢，脚步声渐远，极静", "冷灰高窗光，暗角收窄"),
    (6, "三项谋杀判绞刑，另两起供认。十九岁五条命，这算什么？",
     "固定俯拍柚木桌面特写，一双手把一叠泛黄卷宗缓缓对齐合拢，指腹抚平纸页边角，桌上只剩这叠卷宗与一张被抚平的空白旧纸，画面中只出现这一双手，无其他人影；镜头极缓拉远后淡出",
     "P30", ["COURT_HANDS"], "极缓拉远后淡出", "纸面轻响，风声，留白", "暖黄旧纸褪色转黑"),
]

CHAPTER_BOUNDS = [
    (0, 30, "判死刑他笑了"),
    (30, 60, "兰花与步枪"),
    (60, 90, "第一起双尸案"),
    (90, 120, "一扇没关的门"),
    (120, 150, "同伙反水"),
    (150, 180, "庭上那句笑"),
]

SEED_OVERRIDES: dict[int, int] = {}

# 钩子大字：白字黑边、居中偏下（MarginV=275），每条严格 2 秒。
# 前 3 秒直抛最强反常，之后每 12–30 秒一次视觉重击，对抗中途流失。
HOOKS = [
    {"id": "H1", "start": 0.0, "end": 2.0, "text": "判死刑 他笑了", "style": "big_white_black_outline"},
    {"id": "H2", "start": 6.0, "end": 8.0, "text": "粤语谢法官", "style": "big_white_black_outline"},
    {"id": "H3", "start": 18.0, "end": 20.0, "text": "唯一连环杀手", "style": "big_white_black_outline"},
    {"id": "H4", "start": 30.0, "end": 32.0, "text": "他种过兰花", "style": "big_white_black_outline"},
    {"id": "H5", "start": 54.0, "end": 56.0, "text": "偷走步枪", "style": "big_white_black_outline"},
    {"id": "H6", "start": 60.0, "end": 62.0, "text": "先杀两人", "style": "big_white_black_outline"},
    {"id": "H7", "start": 84.0, "end": 86.0, "text": "当年没破", "style": "big_white_black_outline"},
    {"id": "H8", "start": 90.0, "end": 92.0, "text": "前门没关", "style": "big_white_black_outline"},
    {"id": "H9", "start": 102.0, "end": 104.0, "text": "逼女儿叫爸爸", "style": "big_white_black_outline"},
    {"id": "H10", "start": 120.0, "end": 122.0, "text": "押父取现", "style": "big_white_black_outline"},
    {"id": "H11", "start": 132.0, "end": 134.0, "text": "同伙反锁门", "style": "big_white_black_outline"},
    {"id": "H12", "start": 150.0, "end": 152.0, "text": "凭地图落网", "style": "big_white_black_outline"},
    {"id": "H13", "start": 156.0, "end": 158.0, "text": "我杀了五个", "style": "big_white_black_outline"},
    {"id": "H14", "start": 162.0, "end": 164.0, "text": "还想杀15个警察", "style": "big_white_black_outline"},
    {"id": "CTA", "start": 174.0, "end": 176.0, "text": "他到死都在笑", "style": "big_white_black_outline"},
]

# 金色注释：MarginV=200，只补可核实事实。
EXPLAINERS = [
    {"start": 6.1, "end": 11.9, "text": "1985年8月14日·新加坡高等法院", "color": "gold"},
    {"start": 12.1, "end": 17.9, "text": "宣判时无家属到庭", "color": "gold"},
    {"start": 18.1, "end": 23.9, "text": "1983年6月30日—7月23日·五人遇害", "color": "gold"},
    {"start": 24.1, "end": 29.9, "text": "三项谋杀定罪＋两起供认", "color": "gold"},
    {"start": 30.1, "end": 35.9, "text": "1981年·感化院派往郑宅种兰花", "color": "gold"},
    {"start": 36.1, "end": 41.9, "text": "郑木丰·61岁退休商人", "color": "gold"},
    {"start": 42.1, "end": 47.9, "text": "Andrew Road·熟悉宅院布局", "color": "gold"},
    {"start": 48.1, "end": 53.9, "text": "1979年·因偷窃入感化院四年", "color": "gold"},
    {"start": 54.1, "end": 59.9, "text": "1982年入伍·义顺军营", "color": "gold"},
    {"start": 60.1, "end": 65.9, "text": "1983年6月30日·东海岸公园", "color": "gold"},
    {"start": 66.1, "end": 71.9, "text": "林庚申42岁·王亚凤32岁", "color": "gold"},
    {"start": 72.1, "end": 77.9, "text": "弃尸实里达蓄水池土路", "color": "gold"},
    {"start": 78.1, "end": 83.9, "text": "取走林的驾驶执照", "color": "gold"},
    {"start": 84.1, "end": 89.9, "text": "被捕后供出·当年未破", "color": "gold"},
    {"start": 90.1, "end": 95.9, "text": "1983年7月23日约8时·Andrew Road", "color": "gold"},
    {"start": 96.1, "end": 101.9, "text": "同伙Nyu Kok Meng·19岁马来西亚籍", "color": "gold"},
    {"start": 102.1, "end": 107.9, "text": "郑爱姗·当时10岁", "color": "gold"},
    {"start": 108.1, "end": 113.9, "text": "母亲刘爱仪·家教邓淑霞·女佣Jovita", "color": "gold"},
    {"start": 114.1, "end": 119.9, "text": "五名人质·三人遇害", "color": "gold"},
    {"start": 120.1, "end": 125.9, "text": "得手约7000新元·开走奔驰", "color": "gold"},
    {"start": 126.1, "end": 131.9, "text": "三名成人被分置三室遇害", "color": "gold"},
    {"start": 132.1, "end": 137.9, "text": "Nyu Kok Meng 护住幸存者", "color": "gold"},
    {"start": 138.1, "end": 143.9, "text": "拒绝开门继续行凶", "color": "gold"},
    {"start": 144.1, "end": 149.9, "text": "手绘地图＋马来西亚身份证", "color": "gold"},
    {"start": 150.1, "end": 155.9, "text": "1983年7月29日·姐姐住处被捕", "color": "gold"},
    {"start": 156.1, "end": 161.9, "text": "1985年7月22日开庭·证人Lily Tay", "color": "gold"},
    {"start": 162.1, "end": 167.9, "text": "庭上自述·网传杀20人无据", "color": "gold"},
    {"start": 168.1, "end": 173.9, "text": "1988年12月9日·樟宜监狱·24岁", "color": "gold"},
    {"start": 174.1, "end": 179.9, "text": "1985年8月14日·三项谋杀判强制绞刑", "color": "gold"},
]

HIGHLIGHT_PHRASES = [
    "判死刑", "笑了", "五条人命", "绞刑架", "种兰花", "少年感化院",
    "驾驶执照", "大门", "十岁", "同伙", "七千新元", "十五个警察", "二十四岁",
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
    "end_title": "新加坡 · 安德鲁路「7·23」",
    "end_subtitle": "1983 – 判死刑时他笑了",
    "cover_text": "十九岁五条命，判死刑他笑了",
    "publish_title": "判死刑，他笑了：19岁连杀5人，还用粤语谢法官｜新加坡唯一连环杀手薛金华案",
    "publish_intro": (
        "一九八五年八月十四日，新加坡高等法院宣判死刑，十九岁的薛金华笑了，还用粤语向法官道谢，"
        "说「一直想死在绞刑架上，一定很刺激」。他身上背着五条人命，是新加坡至今唯一被认定的连环杀手。"
        "故事要从两年前说起：一九八一年，他被少年感化院派到安德鲁路，给退休商人郑木丰种兰花，"
        "又在郑家工厂打过工，摸熟了这栋带院子的洋房；十三岁入帮、偷窃，一九七九年进感化院四年，"
        "一九八二年入伍后从义顺军营偷走一支 M16 步枪。一九八三年六月三十日，他先在东海岸公园"
        "杀害四十二岁的庄家林庚申与三十二岁的女友王亚凤，取走驾照、弃尸实里达蓄水池，"
        "这起双尸案当年未破，直到他被捕后才自行供出。七月二十三日上午，郑宅前门没关，"
        "他与十九岁的马来西亚同伙持枪闯入，先扣住菲律宾女佣，再逼十岁的女儿郑爱姗打电话叫回父亲；"
        "六十一岁的郑木丰赶回家后，母亲被逼说出首饰位置并写下支票，他嫌钱少又押郑木丰去银行取现，"
        "得手约七千新元，随后将父亲、母亲和女佣分置三室杀害。同伙听见异响反锁房门，"
        "护住女孩与华文家教，拒绝开门继续行凶，并把地图和身份证交给家教报警；"
        "薛开走郑家的奔驰逃走，警方凭地图和身份证于七月二十九日在姐姐住处将其逮捕，同伙三天后自首。"
        "庭上证人问他怕不怕杀人，他笑着说「不怕，我已经杀了五个」；他还说恨警察、想杀至少十五个警察——"
        "网传「还准备杀二十个」并无权威出处。三项谋杀判强制绞刑，另两起为被捕后供认；"
        "一九八八年十二月九日，他在樟宜监狱被绞决，年二十四岁。"
        "AI动画情景重现，非真实影像；人物为虚构演员式形象，不作真相对应。"
    ),
    "publish_question": "听到死刑判决时他笑着道谢，说想上绞刑架。十九岁、五条人命，这个笑，是狂妄还是装出来的？",
    "hashtags": [
        "#真实案件", "#案件解说", "#新加坡连环杀人案", "#悬案", "#抖音精选", "#迷案解码人",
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
            "seed": SEED_OVERRIDES.get(index, 1983072300 + index),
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
        "status": "公开资料口径（《海峡时报》1983–1985庭审报道、维基百科 Andrew Road triple murder、凤凰网附剪报转载交叉）+ 未实时复核项如实标注",
        "as_of": "2026-12-28",
        "legal_note": "1985年8月14日就安德鲁路三项谋杀被判强制绞刑；六月三十日东海岸公园双尸案系被捕后供认，未另行起诉；1988年12月9日于樟宜监狱执行，年24岁。",
        "sources": [
            {"publisher": "Wikipedia · Andrew Road triple murder（引《海峡时报》1983–1985报道）", "date": "2026", "url": "https://en.wikipedia.org/wiki/Andrew_Road_triple_murder", "supports": "五名被害人、作案经过、同伙反水、庭审证词与判决执行"},
            {"publisher": "凤凰网《少年谋杀案，手法凶残动机怪异，新加坡曾经的大案》（附《海峡时报》剪报）", "date": "2017", "url": "https://ishare.ifeng.com/c/8wdltmVd8gW", "supports": "十九岁国民服役军人、五起命案、感化院与种兰花经历、庭上原话"},
            {"publisher": "今日头条同题转载", "date": "2017", "url": "https://www.toutiao.com/article/6245063695701901826", "supports": "交叉印证上述口径"},
            {"publisher": "主创提供 YouTube 视频", "date": "2026", "url": "https://m.youtube.com/watch?v=HXM-p71-nJI", "supports": "选题来源；标题中「准备杀20个」经核查无权威出处，已更正为庭上「至少15个警察」"},
        ],
        "editorial_cautions": [
            "「还准备杀20个」无权威出处，不进旁白；可核实原话为「想杀至少15个警察」，并在金色注释标注网传无据。",
            "「法庭大笑」精准化为证人问「怕不怕杀人」时笑着说「已经杀了五个」及宣判死刑后微笑用粤语道谢，不写全程大笑。",
            "抖音建议中的「约见 / 电锯」属标题风格示例，非本案元素；本案冲突感用「种兰花 / 连杀五人」「判死刑 / 笑着道谢」呈现。",
            "不展示遗体、伤口、血迹、勒颈、击打、绞刑架、绞索或任何武器；10岁被害人只以旱冰鞋与无字练习簿意象呈现。",
            "全部人物为虚构演员式背影/侧脸/局部，不还原真实人物肖像，不使用真实照片与新闻影像。",
            "不用「史上最」「第一凶残」等绝对化用语；不诱导点赞关注转发；全片常驻AI动画情景重现标识。",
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
            "针对抖音留存诊断：0–2秒直抛最强反常、顺叙因果链讲透全案、每30秒一个信息点或反转、标题突出判死刑与笑着道谢的冲突反差；重点镜头采用多人物同框背影/侧影与具体动作细节，杜绝空镜堆叠。",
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
