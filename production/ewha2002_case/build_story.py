#!/usr/bin/env python3
"""《荒唐的妄想》—— 第三十九期（暂定）· 梨花女大学生案 · 唯一内容源。

案情：二零零二年三月六日凌晨五点，梨花女子大学法学院四年级学生河智惠
出门去游泳后再没回来；十天后，遗体在京畿道河南市黔丹山的一只米袋里被发现，
身中气枪六弹。父亲循着一张假名片追到越南与中国，两名执行者在中国落网。
幕后主使是女婿的岳母尹吉子：一通「你女婿出轨」的电话，让她在毫无证据的情况下
雇人监视表兄妹近两年，最终买凶杀人。二零零四年大法院终审三人无期徒刑；
此后她凭伪造病历多次保外就医，被媒体暗访揭穿才重新收监。

事实见 FACT_CHECK.md，凡该文件未列出的细节一律不进脚本；凡口径有出入的一律取稳妥表述。
一切人物均为虚构演员式形象，不还原真实肖像；不展示作案、枪械与遗体。

    python3 production/ewha2002_case/build_story.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "荒唐的妄想"
BRANCH = "arena/ewha2002-desktop-tutorial"
FILM_NAME = "荒唐的妄想_三分钟_带声音.mp4"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


# 风格：二零零二年首尔与京畿道的考试院、法学院图书馆、清晨游泳馆、山林与被窝般的旧办公室；
# 全片冷青灰悬疑调，暖琥珀只留给「家的记忆」与「线索特写」，形成冷暖对撞。
# 黑色电影式高反差：大面积暗部加一束主光，人脸半明半暗；胶片颗粒与暗角。
# 人物只给背影、侧脸、局部、剪影，不出现正脸清晰肖像；所有文字后期烧录。
STYLE = (
    "【STYLE】电影级写实动画情景复原，明确标注为非真实历史影像；35mm胶片质感、浅景深、长焦压缩，"
    "黑色电影式的冷峻悬疑犯罪纪实氛围；二零零二年韩国首尔与京畿道：梨花女子大学法学院的老楼走廊与"
    "深夜自习室、清晨下雨的住宅街、空荡的游泳馆、送奶车与面包车、林间落叶与米袋、"
    "借据与名片的桌面特写、越南与中国的异国街巷、法庭与病房长廊；"
    "整体压暗（平均亮度约七成以下）、绝不过曝、低饱和，冷青与灰蓝双色打底，"
    "暖琥珀光只留给家的记忆与线索特写；胶片颗粒与暗角；"
    "真实人体比例与自然皮肤纹理，二零零二年的发型与衣着，人物均为虚构演员式形象、不还原任何真实人物肖像；"
    "每个镜头内部两个动作节拍，真实连续运动（呼吸、眨眼、翻页、雨落、灯光闪烁、窗帘摆动），"
    "慢推、慢摇、跟背影、过肩、门缝低视角、压抑的倾斜构图，禁止甩镜与无意义旋转；"
    "16:9横屏宽银幕，主体置于三分线，底部六分之一留作字幕安全区；"
    "场景必须带生活痕迹（晾衣、旧书堆、雨伞、搪瓷杯、公交站牌空白无字、积水），"
    "同一场景不重复超过两镜；所有文字一律后期烧录，AI源片禁止自绘文字。"
)

NEGATIVE = (
    "【NEGATIVE】卡通，Q版，动漫，夸张表情，过度饱和，过曝，白色天空空镜，文字，水印，字幕，可读文字，"
    "真实姓名，真实肖像，血腥，伤口，遗体，尸体，血液，血迹，枪支，枪口，刀刃，切割，施暴动作，"
    "绳缚，酷刑，窒息，性相关内容，暴力过程，婴儿，幼童，畸形手指，多余肢体，人物面部崩坏，"
    "低清晰度，画面闪烁，风格突变，竖屏构图，黑边，静态图加推拉，幻灯片，拼版，伪招牌，网红脸，"
    "恐怖片海报感，新闻台标。"
)

# 角色锚点（虚构演员式形象）。女学生全片只给背影/侧脸/局部，不出现清晰正脸。
CHARACTERS = {
    "STUDENT_BACK": "【C01锚点】二十二岁东亚女性的背影，长直发低束，深色针织衫与浅色长裤，"
                    "背着洗旧的帆布书包，身形清瘦，站在清晨的住宅门口；只见背影与肩线，不出现正脸",
    "STUDENT_SIDE": "【C02锚点】同一名女性的侧脸与肩线，细框眼镜，面部处于阴影中（不清晰可辨），"
                    "低头翻书的姿态，法学院自习室暖光背景",
    "STUDENT_HANDS": "【C03锚点】同一名女性的手与小臂局部：握着钢笔或透明泳镜，指尖有淡淡墨痕，"
                     "袖口磨白；只见手与物件，不出现面部",
    "FATHER": "【C04锚点】五十岁上下东亚男性，深色夹克，面容疲惫、眉头紧锁，"
              "攥着旧照片或名片的侧影与背影，长期焦虑的神情",
    "FATHER_HANDS": "【C05锚点】同一名男性的手与小臂局部：指节粗、指节发白地攥着车票、传单或照片，"
                    "深色夹克袖口；只见手，不出现面部",
    "MOTHER": "【C06锚点】五十岁上下东亚女性，素色家居上衣，眼窝微红，"
              "站在门廊或窗边的侧影与背影，不出现清晰正脸",
    "AUNT_SILHOUETTE": "【C07锚点】五十多岁东亚女性的逆光背影或半张脸，深色套装，"
                       "站在窗边或长廊尽头，神情难辨；仅作公开报道与终审判决中的关联人客观呈现，"
                       "不作漫画化反派或真实肖像",
    "ELDER_HAND": "【C08锚点】老年男性的手：布满皱纹与老年斑，抚过一张泛黄旧照片与一叠传单，"
                  "只见手与纸页边缘，不出现面部",
}
CHARACTER_SEEDS = {
    "STUDENT_BACK": 2002030601, "STUDENT_SIDE": 2002030602, "STUDENT_HANDS": 2002030602,
    "FATHER": 2002030603, "FATHER_HANDS": 2002030603, "MOTHER": 2002030604,
    "AUNT_SILHOUETTE": 2002030605, "ELDER_HAND": 2002030606,
}
CHARACTER_REFERENCE_IDS = {
    "STUDENT_BACK": "C01", "STUDENT_SIDE": "C02", "STUDENT_HANDS": "C03",
    "FATHER": "C04", "FATHER_HANDS": "C05", "MOTHER": "C06",
    "AUNT_SILHOUETTE": "C07", "ELDER_HAND": "C08",
}

# duration, narration, visual beat, design references, character roles, camera, sound, color
# 30 镜 × 6 秒 = 180 秒。数字一律中文读法，旁白一镜一句。
ROWS = [
    # ---------------- N01 凌晨五点（0–30s）----------------
    (6, "凌晨五点，她推开家门，再也没能回来。",
     "黎明前昏暗的公寓玄关：一双运动鞋跨过门槛，门在身后缓缓合拢，"
     "门缝里只露出帆布书包的背带与一截伞尖；画面中不见面孔；"
     "镜头门缝低视角，关门后静止定格",
     "P01", ["STUDENT_BACK"], "门缝低视角，关门后静止", "门轴轻响，雨声，一下心跳", "冷青暗部，一束走廊顶光"),
    (6, "二零零二年三月六日清晨，首尔下着雨。她二十二岁，读法学院。",
     "首尔清晨的住宅街：雨丝斜落，旧公寓外墙与亮着的路灯，"
     "一个深色针织衫的背影撑伞快步走过，地面倒映灯影；只见背影；"
     "镜头低角度跟拍，缓慢前推",
     "P02", ["STUDENT_BACK"], "低角度跟拍缓推", "细雨，远处早班公交，脚步声", "冷青对钠灯暖橙"),
    (6, "父亲半睡半醒劝她晚点去，她折回拿了伞，又出了门。",
     "玄关的暖黄灯光：一位中年男性的侧影扶着门框，一只手把伞递过去，"
     "另一只手拎着帆布书包；只见侧影与手；镜头过肩，浅景深",
     "P03", ["FATHER", "STUDENT_HANDS"], "过肩浅景深", "低语，伞骨撑开的一声轻响", "室内暖光对门外雨夜蓝"),
    (6, "那是父亲最后一次听见女儿的声音。",
     "楼道里渐远的脚步与伞尖点地的水痕，空荡的楼梯拐角只剩一盏晃动的灯，"
     "画面中无人；镜头固定长镜，楼梯灯光轻微摇曳",
     "P04", [], "固定长镜", "脚步声渐远，雨声放大，随后骤静", "冷白灯对深暗楼道"),
    (6, "她说过，只有游泳，才能让她从法考的压力里喘口气。",
     "空荡的清晨游泳馆门口：玻璃门内水面泛着微光，一排拖鞋整齐摆放，"
     "馆外雨中的伞沿滴水；画面中无人；镜头隔着雨玻璃缓慢横移",
     "P05", [], "隔雨玻璃缓横移", "室内水波回响，雨滴打在玻璃上", "室内冷蓝对室外灰青"),

    # ---------------- N02 十天之后（30–60s）----------------
    (6, "可那天早上，游泳馆的人说：她根本没来过。",
     "游泳馆前台的空镜：登记簿摊开（纸面无可读文字）、一支笔搁在玻璃台面上，"
     "窗外雨停天亮；画面中无人；镜头从登记簿缓慢抬起到空走廊",
     "P06", [], "俯拍缓抬起", "纸页轻响，空馆回声", "冷白荧光，灰调"),
    (6, "父亲报了警。警方起初只当是备考压力下的离家出走。",
     "警局柜台：玻璃隔断、等候椅、值班桌上一摞空白表格，"
     "一位中年男性的背影站在柜台前；只见背影；镜头从侧后方固定缓推",
     "P07", ["FATHER"], "侧后方固定缓推", "低语，远处的电话铃，键盘轻响", "冷白平光，暗角"),
    (6, "送奶工提供一个细节：清晨的楼前，停过一辆陌生面包车。",
     "清晨楼前的空地：送奶车旁箱瓶碰撞，雾气里一辆旧面包车的轮廓"
     "停在路灯下，车窗漆黑；画面中无人；镜头低角度缓慢推近车影",
     "P08", [], "低角度缓推近", "玻璃瓶轻碰，雾中引擎低鸣", "晨雾灰蓝，车灯微亮"),
    (6, "父亲一遍遍翻看模糊监控，看见一个身影被推上车。",
     "昏暗房间里的监视器屏幕：只见灰黑机身与模糊的黑白光影，"
     "一个看不清面孔的剪影贴近面包车门；一只手停在桌沿；镜头过肩缓推",
     "P09", ["FATHER_HANDS"], "过肩缓推", "磁带转动声，呼吸变重", "屏幕冷光对全屋暗"),
    (6, "十天后，京畿道黔丹山，一只米袋在落叶下被发现。",
     "山林坡面：枯叶与泥土间露出一只旧米袋的一角，四周拉起警戒线，"
     "画面不展示袋内任何内容；镜头高角度缓慢下摇后定格",
     "P10", [], "高角度缓下摇定格", "山风，远处对讲机杂音，鸟鸣骤停", "阴天冷灰，低饱和"),

    # ---------------- N03 一张名片（60–90s）----------------
    (6, "父亲突然想起，几个月前有个自称富翁的人来谈投资。",
     "旧办公室的桌面：台灯下摊开一张泛黄名片（纸面无任何可读文字），"
     "旁边是一只粗指节的手停在名片边缘；只见手与纸；镜头俯拍极缓推近",
     "P11", ["FATHER_HANDS"], "俯拍极缓推近", "纸面摩擦，钟摆声", "台灯暖黄对全屋暗"),
    (6, "那人留了名片，化名金基俊；真名金万锡，欠租的失业者。",
     "同一张名片被翻面的特写：背面空白粗糙，手指压住纸角，"
     "旁边是半杯冷掉的咖啡；只见手与名片；镜头微距横移",
     "P12", ["FATHER_HANDS"], "微距横移", "翻纸声，一声深呼吸", "冷白台灯，暗部极深"),
    (6, "案发前一个月，他买过一把气枪，交给了同伙。",
     "阴暗的储物柜前：一只手把一只细长纸盒推进柜底，盒面空白无字，"
     "画面不出现任何武器本体；只见手与纸盒；镜头柜门缝低视角",
     "P13", ["FATHER_HANDS"], "柜门缝低视角", "柜门咔哒，金属轻碰", "冷青，暗部占比大"),
    (6, "弹痕对上了。两人在案发当天，都出现在那段路上。",
     "警方案卷桌：几张模糊的路线图与纸页（均无可读文字），"
     "两支笔迹线在纸面交汇，一只手按住页角；只见手与纸；镜头俯拍缓推",
     "P14", ["FATHER_HANDS"], "俯拍缓推", "纸页翻动，远处低语", "冷白顶光，灰调"),
    (6, "可案发后两天，他们就分别逃去了越南和中国。",
     "凌晨的机场出发厅：空荡的玻璃幕墙与行李传送带，"
     "两个逆光拖箱背影朝登机口走去，面孔不可辨；镜头长焦固定后缓慢拉远",
     "P15", [], "长焦固定缓拉远", "滚轮声，广播底噪模糊", "夜蓝，玻璃反光"),

    # ---------------- N04 荒唐的妄想（90–120s）----------------
    (6, "线索往回追，追到一九九九年一通电话：你女婿出轨了。",
     "昏暗客厅：一部黑色电话机搁在矮柜上，旁边一盏台灯，"
     "听筒被轻轻放下，画面中无人；镜头电话机特写后急摇向阴影",
     "P16", [], "电话机特写急摇", "听筒落回的咔哒声，低频嗡鸣", "台灯暖光对全屋暗"),
    (6, "女婿解释，电话里是准备法考的表妹，在问他法律题。",
     "书架与书桌之间：一位男性侧影握着听筒，另一只手按在摊开的法学书上"
     "（书页无可读文字），神情无奈；只见侧影与手；镜头过肩浅景深",
     "P17", [], "过肩浅景深", "低声解释，纸页翻动", "暖光打在书页，背景冷"),
    (6, "岳母不信。她先后雇了二十五个人，日夜跟踪这对表兄妹。",
     "窗边的逆光背影：深色套装的女性站在落地窗后，楼下街灯下"
     "一个模糊的跟踪者身影缓缓移动；只见背影与窗影；镜头缓慢后拉",
     "P18", ["AUNT_SILHOUETTE"], "缓慢后拉", "街道车流，钟表滴答被放大", "逆光剪影，冷青压暗"),
    (6, "可女孩每天只有家、图书馆、游泳馆三点一线，什么也查不到。",
     "深夜法学院自习室：一排排空书架与长桌，台灯一盏盏亮着，"
     "女学生的侧脸在阴影里低头翻书，细框眼镜反光；只见侧脸；镜头长焦缓推",
     "P19", ["STUDENT_SIDE"], "长焦缓推", "翻页声，笔尖划纸，极静", "台灯暖琥珀，四周冷暗"),
    (6, "查不到，她反倒认定：图书馆地下，藏着一条秘密通道。",
     "空荡图书馆的地下楼梯口：水泥台阶向下没入黑暗，一束冷光斜切墙面，"
     "画面中无人；镜头门缝低视角极缓下推",
     "P20", [], "门缝低视角缓下推", "脚步回响，低频闷鸣", "冷灰，暗部深不可测"),

    # ---------------- N05 孤身追凶（120–150s）----------------
    (6, "父亲忍无可忍，向法院申请了禁止接近令，却没能拦住她。",
     "法院走廊：木质长椅、一扇半开的门、卷宗袋搁在椅边（无可读文字），"
     "一位中年男性的背影站在窗前；只见背影；镜头沿走廊平缓前推",
     "P21", ["FATHER"], "沿走廊平缓前推", "远处脚步，门轴轻响", "冷白高窗光，灰调"),
    (6, "她又以一亿七千五百万韩元，雇侄子和放贷人除掉这个女孩。",
     "昏暗桌面：几只素色信封叠在一起，一只手把其中一只推向对面，"
     "对面只有一道模糊的逆光肩线；只见手与信封；镜头桌面低视角横移",
     "P22", ["FATHER_HANDS", "AUNT_SILHOUETTE"], "桌面低视角横移", "信封摩擦，压低的低语", "一束侧光，四周全暗"),
    (6, "父亲把公司交给儿子，只身飞往越南，沿街发传单、找侨胞。",
     "异国街巷：潮湿的招牌灯箱（空白无字）、摩托车流水般驶过，"
     "一个中年男性的背影把一叠传单递给路人；只见背影与手；镜头手持跟拍",
     "P23", ["FATHER"], "手持跟拍", "摩托车声，街市嘈杂，雨滴", "闷热灰蓝对霓虹暖色"),
    (6, "线索转到中国，他带着线索求助中国警方，等在边境城市。",
     "边境城市的夜色：车站广场的灯影、长椅上摊开的照片与车票"
     "（纸面无可读文字），一双粗指节的手按在照片边；只见手与照片；镜头俯拍缓推",
     "P24", ["FATHER_HANDS"], "俯拍缓推", "车站广播底噪，风声", "钠灯橙对夜蓝"),
    (6, "二零零三年四月，两名凶手在中国落网，被押解回韩国。",
     "机场廊桥与停机坪：晨光穿过玻璃，两个被夹在中间的逆光剪影"
     "缓步前行，面孔不可辨；镜头长焦固定，缓慢横移",
     "P25", [], "长焦固定缓横移", "脚步声，廊桥回响，引擎低鸣", "晨光冷白，剪影压暗"),

    # ---------------- N06 迟到的判决（150–180s）----------------
    (6, "审讯里，他们终于说出那句话：是姑姑让我们除掉她。",
     "空荡的审讯室：一张金属桌、两把椅子、一支话筒与摊开的卷宗"
     "（纸面无可读文字），画面中无人；镜头从门口缓慢推入",
     "P26", [], "门口缓慢推入", "日光灯嗡鸣，一声吸气", "冷白荧光，灰调"),
    (6, "二零零四年六月，大法院终审，主谋与两名凶手均判无期。",
     "法庭空镜：深色木质长桌、高背椅、法槌静置在桌面上，"
     "百叶窗把光切成一道道横条；画面中无人；镜头侧面缓慢前推",
     "P27", [], "侧面缓慢前推", "木槌轻响的回音，极静", "冷白侧光，暗角深"),
    (6, "可几年后，媒体拍到本该服刑的主谋，住在高级病房里。",
     "医院VIP长廊：厚重的门、拉拢的窗帘、走廊尽头推车的轮廓，"
     "一个深色套装的逆光背影缓缓消失在转角；只见背影；镜头长焦缓推",
     "P28", ["AUNT_SILHOUETTE"], "长焦缓推", "推车轮声，走廊轻响", "冷白走廊对暖色病房门缝"),
    (6, "十二种病的假病历被揭穿，舆论沸腾，她才被重新收监。",
     "空病房的桌面：几张折叠的纸页（无可读文字）、一只手按住纸边，"
     "窗外光线由亮转暗；只见手与纸；镜头俯拍极缓拉远",
     "P29", ["FATHER_HANDS"], "俯拍极缓拉远", "纸页抖动，远处人声渐起又静", "冷白对窗外暮色"),
    (6, "女孩没能成为律师，母亲二零一六年离世。一段妄想，究竟毁掉了谁？",
     "旧照片与一叠寻人传单被一双布满老年斑的手轻轻抚平，"
     "照片上只剩模糊的背影与窗外的天光，画面渐渐淡出黑屏；只见手与纸边；镜头极缓拉远后淡出",
     "P30", ["ELDER_HAND"], "极缓拉远后淡出", "纸面轻响，风声，留白", "暖黄旧照褪色转黑"),
]

CHAPTER_BOUNDS = [
    (0, 30, "凌晨五点"),
    (30, 60, "十天之后"),
    (60, 90, "一张名片"),
    (90, 120, "荒唐的妄想"),
    (120, 150, "孤身追凶"),
    (150, 180, "迟到的判决"),
]

SEED_OVERRIDES: dict[int, int] = {}

# 钩子大字：白字黑边、居中偏下（MarginV=275），每条严格 2 秒。
HOOKS = [
    {"id": "H1", "start": 0.0, "end": 2.0, "text": "凌晨五点", "style": "big_white_black_outline"},
    {"id": "H2", "start": 6.0, "end": 8.0, "text": "二零零二年", "style": "big_white_black_outline"},
    {"id": "H3", "start": 30.0, "end": 32.0, "text": "她根本没来", "style": "big_white_black_outline"},
    {"id": "H4", "start": 42.0, "end": 44.0, "text": "十天后", "style": "big_white_black_outline"},
    {"id": "H5", "start": 60.0, "end": 62.0, "text": "一张名片", "style": "big_white_black_outline"},
    {"id": "H6", "start": 90.0, "end": 92.0, "text": "你女婿出轨了", "style": "big_white_black_outline"},
    {"id": "H7", "start": 102.0, "end": 104.0, "text": "二十五个人", "style": "big_white_black_outline"},
    {"id": "H8", "start": 150.0, "end": 152.0, "text": "无期徒刑", "style": "big_white_black_outline"},
    {"id": "H9", "start": 162.0, "end": 164.0, "text": "高级病房", "style": "big_white_black_outline"},
    {"id": "CTA", "start": 174.0, "end": 176.0, "text": "一段妄想，毁掉谁？", "style": "big_white_black_outline"},
]

# 金色注释：MarginV=200，只补可核实事实。
EXPLAINERS = [
    {"start": 6.1, "end": 11.9, "text": "2002年3月6日·首尔", "color": "gold"},
    {"start": 12.1, "end": 17.9, "text": "梨花女子大学法学院四年级", "color": "gold"},
    {"start": 18.1, "end": 23.9, "text": "凌晨5点·出门去游泳", "color": "gold"},
    {"start": 30.1, "end": 35.9, "text": "游泳馆：她当天没出现", "color": "gold"},
    {"start": 42.1, "end": 47.9, "text": "送奶工目击陌生面包车", "color": "gold"},
    {"start": 48.1, "end": 53.9, "text": "失踪10天后·黔丹山发现米袋", "color": "gold"},
    {"start": 60.1, "end": 65.9, "text": "假名金基俊＝金万锡", "color": "gold"},
    {"start": 72.1, "end": 77.9, "text": "案发前购买气枪", "color": "gold"},
    {"start": 90.1, "end": 95.9, "text": "1999年·一通电话引爆猜忌", "color": "gold"},
    {"start": 102.1, "end": 107.9, "text": "最多雇25人跟踪监视", "color": "gold"},
    {"start": 108.1, "end": 113.9, "text": "无证据却怀疑秘密通道", "color": "gold"},
    {"start": 120.1, "end": 125.9, "text": "法院曾签发禁止接近令", "color": "gold"},
    {"start": 126.1, "end": 131.9, "text": "买凶价约1.75亿韩元", "color": "gold"},
    {"start": 132.1, "end": 137.9, "text": "父亲独自赴越南·中国追凶", "color": "gold"},
    {"start": 144.1, "end": 149.9, "text": "2003年4月·中国落网押回", "color": "gold"},
    {"start": 150.1, "end": 155.9, "text": "2004年6月·大法院终审无期", "color": "gold"},
    {"start": 162.1, "end": 167.9, "text": "2007–2013年·假病历保外就医", "color": "gold"},
    {"start": 168.1, "end": 173.9, "text": "2016年·母亲离世", "color": "gold"},
]

HIGHLIGHT_PHRASES = [
    "凌晨五点", "二零零二年", "十天后", "一张名片", "一通电话",
    "二十五个人", "气枪", "一亿七千五百万", "越南", "中国",
    "无期徒刑", "高级病房", "假病历", "一段妄想",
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
    "end_title": "韩国首尔 · 梨花女大学生案",
    "end_subtitle": "2002 – 一场没有证据的妄想",
    "cover_text": "一句没有证据的怀疑，要了一个女孩的命",
    "publish_title": "名校女生凌晨五点出门游泳，父亲追凶海外，真凶却是一段没有证据的妄想",
    "publish_intro": (
        "二零零二年三月六日凌晨五点，梨花女子大学法学院四年级学生河智惠出门去游泳，"
        "从此再没回来。十天后，她在京畿道黔丹山的米袋里被发现，身中气枪六弹。"
        "父亲循着一张假名片，独自追到越南和中国，两名执行者最终在中国落网。"
        "而幕后主使，竟是女婿的岳母：一通「你女婿出轨」的电话，让她在毫无证据的情况下"
        "雇人监视表兄妹近两年，甚至相信图书馆地下有秘密通道，最后买凶杀人。"
        "二零零四年大法院终审三人无期徒刑；此后主谋凭伪造病历多次保外就医，"
        "被媒体暗访揭穿才重新收监。女孩没能成为她梦想的公设辩护人，母亲于二零一六年离世。"
        "AI动画情景重现，非真实影像；人物为虚构演员式形象，不作任何真相对应。"
    ),
    "publish_question": "她本该站上法庭维护正义，却死在一段毫无证据的妄想里。最该被追问的，是谁的沉默？",
    "hashtags": [
        "#真实案件", "#案件解说", "#韩国悬案", "#悬疑", "#梨花女大学生案", "#迷案解码人",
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
            "seed": SEED_OVERRIDES.get(index, 2002030600 + index),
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
    voice_id = voice.get("voice_id") or "pending_voice_selection"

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
        "status": "公开资料口径（含韩国主流英文媒体 Korea JoongAng Daily / Asia Economy 交叉）+ 未实时联网复核项如实标注",
        "as_of": "2026-12-25",
        "legal_note": "案件已终审：二零零四年六月韩国大法院维持主谋尹吉子与两名执行者无期徒刑；"
                      "片中只按判决与公开报道表述，不补充未经核实的作案细节，不对任何在世亲属作推测性指控。",
        "sources": [
            {"publisher": "Korea JoongAng Daily（Korean Crime Files #6）", "date": "公开", "url": "https://www.koreajoongangdaily.com/korea/a-contract-to-kill-how-a-law-student-was-accused-of-an-affair-stalked-and-murdered/12079373", "supports": "失踪与发现经过、气枪六弹、25人跟踪、买凶金额、父亲赴越南与中国追凶、终审无期、假病历"},
            {"publisher": "Asia Economy（SBS 节目回顾）", "date": "2021-04-02", "url": "https://view.asiae.co.kr/en/article/2021040208525216939", "supports": "凌晨游泳、十天后发现、两年跟踪、三人无期、保外就医与假病历"},
            {"publisher": "中文媒体综合报道（今日头条/网易/搜狐等，含 X调查 同题简介）", "date": "多源", "url": "见 FACT_CHECK.md", "supports": "人物关系、禁止接近令、赴中国抓捕、母亲二零一六年离世"},
        ],
        "editorial_cautions": [
            "年龄口径：Korea JoongAng Daily 记 22 岁，部分中文报道记 21/23 岁；片中统一「二十二岁」并标注待复核。",
            "「父亲孤身追凶十一年」为 X调查 视频标题口径；实际父亲追凶与追责持续至二零一三年假病历曝光之后，片中不写死年数，只写关键年份。",
            "买凶金额：一亿七千五百万韩元为多源合计口径，预付五千万韩元；片中取「一亿七千五百万韩元」一条主线。",
            "不展示枪械、伤口、遗体、施暴过程；米袋镜头只给外景与落叶，不作任何血腥呈现。",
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
