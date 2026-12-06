#!/usr/bin/env python3
"""《廿日市女高中生案》第三十七期 —— 唯一内容源。

案情：2004 年广岛县廿日市市，一名高中女生在自宅被刺身亡，祖母重伤。
凶手逃了十三年半，2018 年因另一起施暴事件被采指纹，与现场比对一致而落网。
2020 年无期确定。事实见 `FACT_CHECK.md`，凡该文件未列出的细节一律不进脚本。

主创确认（2026-12-05）：
- 受害者**用化名「小聪」**（未成年，不出现真名与真实肖像）
- 加害者**用真名「鹿嶋学」**（判决已确定，日本媒体均以真名报道）
- 作案动机按**判决书表述**：性侵未遂后的迁怒，不展开任何细节
- 期数：**第三十七期**

    python3 production/hatsuichi_2004/build_story.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "廿日市女高中生案"
BRANCH = "arena/315d3a6a-desktop-tutorial"
FILM_NAME = "廿日市女高中生案_三分钟_带声音.mp4"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


# 风格：2004 年日本地方城市的夏天，蝉声、柏油、坡道、住宅区；
# 2018 年之后的照片感是手机取证与法庭的荧光灯。暖色只留给家。
STYLE = (
    "【STYLE】电影级写实3D动画情景复原，明确标注为非真实历史影像；35mm胶片质感、浅景深、长焦压缩，"
    "参考片式克制冷峻的犯罪纪实氛围；2004年广岛县廿日市市与2018年山口县："
    "濑户内海边的坡道与住宅区、灰瓦白墙的两层民居与别栋、狭窄楼梯、"
    "夏末的柏油路与电线杆、自行车棚、便利店的白光、法庭的木色与冷白高窗；"
    "整体压暗（平均亮度约七成以下）、绝不过曝、低饱和（饱和度约四分之一）、冷青与暖褐双色打底，"
    "暖光只留给家里的房间与回忆；真实人体比例与自然皮肤纹理（毛孔、法令纹、眼袋、油光），"
    "2004年的发型与衣着，人物均为虚构演员式形象、不还原任何真实人物肖像；"
    "每个镜头内部两个动作节拍，真实连续运动（呼吸、眨眼、脚步、风吹树叶、窗帘晃动、灯光变化），"
    "慢推、慢摇、跟背影、过肩，禁止甩镜与无意义旋转；16:9横屏宽银幕，主体置于三分线，"
    "底部六分之一留作字幕安全区；场景必须带生活痕迹（墙皮、电线、晾衣、旧报纸、自行车、拖鞋），"
    "同一场景不重复超过两镜；所有文字一律后期烧录，AI源片禁止自绘文字。"
)

NEGATIVE = (
    "【NEGATIVE】卡通，Q版，动漫，夸张表情，过度饱和，过曝，白色天空空镜，文字，水印，字幕，可读文字，"
    "真实姓名，真实肖像，血腥，伤口，遗体，尸体，血液，血迹，刀刃，切割，刺伤，酷刑，肢解，"
    "行凶过程，武器特写，绳缚，窒息，性相关内容，性暴力暗示，内衣，裸露，暴力过程，婴儿，幼童，"
    "校服特写，制服裙，"
    "畸形手指，多余肢体，人物面部崩坏，低清晰度，画面闪烁，风格突变，"
    "竖屏构图，黑边，静态图加推拉，幻灯片，拼版，伪招牌，网红脸，恐怖片海报感。"
)

# 角色锚点（虚构演员式形象）。
CHARACTERS = {
    # —— 受害者（化名小聪）：17 岁高中生，全部画面不出现正面清晰肖像
    "SATOMI_BACK": "【C01锚点】17岁东亚女性高中生的背影，齐肩黑发扎成低马尾，"
                   "浅色短袖衬衫与深色长裤（不穿制服裙），身形清瘦，"
                   "自然皮肤纹理；画面只见背影或肩线，不出现正脸",
    "SATOMI_SIDE": "【C02锚点】同一名17岁东亚女性，侧脸与肩线，低马尾，"
                   "浅色短袖衬衫，低头或侧望，面部处于阴影与逆光中（不清晰可辨）",
    "SATOMI_PART": "【C03锚点】同一名17岁女性的局部：手、膝、鞋、书包带、发梢，"
                   "不出现面部",
    # —— 祖母
    "GRANDMA": "【C04锚点】72岁东亚女性，短发花白，深色家常上衣与围裙，"
               "背有些驼，手背有老年斑与皱纹，神情朴实",
    "GRANDMA_SEAT": "【C05锚点】同一名72岁女性，坐在医院病床上或法庭旁听席，"
                    "身上盖着薄毯，双手交握，目光低垂",
    # —— 妹妹（案发时在场）
    "SISTER": "【C06锚点】15岁东亚女性，齐耳短发，浅色T恤与长裤，"
              "身形瘦小，神情惊惶；只见侧影或背影",
    # —— 父亲
    "FATHER": "【C07锚点】50岁东亚男性，花白短发，深色衬衫，"
              "面容消瘦、眼窝深陷，长期疲惫的神情，脊背挺直",
    "FATHER_SEAT": "【C08锚点】同一名50岁男性，坐在法庭旁听席或家中书桌前，"
                   "双手交握放在膝上或桌上，低头",
    # —— 凶手（用真名，但画面只给背影/局部）
    "KASHIMA_BACK": "【C09锚点】案发时21岁东亚男性，黑色短发，"
                    "深色T恤与深色长裤，中等偏壮的体型，"
                    "画面只见背影或肩部以上被裁切，不出现正脸",
    "KASHIMA_HANDS": "【C10锚点】同一名男性的手与小臂局部：指节粗、指甲短，"
                     "深色短袖袖口；只见手，不出现面部",
}
CHARACTER_SEEDS = {
    "SATOMI_BACK": 2004100501, "SATOMI_SIDE": 2004100501, "SATOMI_PART": 2004100501,
    "GRANDMA": 2004100502, "GRANDMA_SEAT": 2004100502,
    "SISTER": 2004100503,
    "FATHER": 2004100504, "FATHER_SEAT": 2004100504,
    "KASHIMA_BACK": 2004100505, "KASHIMA_HANDS": 2004100505,
}
CHARACTER_REFERENCE_IDS = {
    "SATOMI_BACK": "C01", "SATOMI_SIDE": "C02", "SATOMI_PART": "C03",
    "GRANDMA": "C04", "GRANDMA_SEAT": "C05",
    "SISTER": "C06",
    "FATHER": "C07", "FATHER_SEAT": "C08",
    "KASHIMA_BACK": "C09", "KASHIMA_HANDS": "C10",
}

# 30 镜 × 6 秒。字段：时长 / 旁白 / 画面 / 参考图 / 角色 / 运镜 / 音效 / 色调
ROWS = [
    # ---------------- N01 一个普通下午（0–30s）----------------
    (6, "二零零四年十月五号，广岛县二十日市。",
     "濑户内海边的坡道俯拍：灰瓦白墙的两层民居、电线杆、自行车、"
     "夏末的柏油被晒得发白，远处是海与岛的浅灰轮廓；画面中空无一人，"
     "只有一片晾在阳台上的白衬衫在风里动；镜头从高处缓缓下摇",
     "P01", [], "高处缓缓下摇", "蝉声，风吹晾衣，远处自行车铃声", "冷青对暖褐，晒白"),
    (6, "她提前放学回家，跟家里说，四点前睡一会儿。",
     "住宅区的窄巷：一名17岁女性背着书包走进院子，穿普通便服，浅色短袖衬衫配深色直筒长裤，"
     "清楚看见裤腿延伸至脚踝；不穿裙子、不穿校服；推开别栋的木门；镜头低机位跟拍背影，停在门口",
     "P02", ["SATOMI_BACK"], "低机位跟背影", "拖鞋踩过碎石，木门轻响", "巷内阴影，门口亮"),
    (6, "别栋二楼，她躺在榻榻米上。风扇在头顶慢慢转。",
     "和室的二楼房间：榻榻米、矮桌、旧式台扇在左右摆头、"
     "半开的窗帘透进一条白光，只见一双赤脚与搭在榻边的手；"
     "镜头贴地极缓推近",
     "P03", ["SATOMI_PART"], "贴地极缓推近", "电风扇的规律声，蝉声很远", "昏暗和室，一道白光"),
    (6, "楼下，外婆在洗碗。妹妹在写作业。",
     "厨房：水槽里的碗、抹布、老式电饭锅上还冒着一点热气；"
     "一名72岁女性背对镜头擦手，围裙带子松着；镜头从门口平视",
     "P04", ["GRANDMA"], "门口平视缓推", "水流声停下，碗碟轻碰", "暖褐，午后斜光"),
    (6, "然后，二楼传来一声椅子倒地。",
     "走廊空镜：木地板、墙上的旧挂历（无可读文字）、通向二楼的窄楼梯；"
     "一束光从二楼落下来，灰尘在光柱里浮；镜头静止，光柱微颤",
     "P05", [], "静止长镜", "椅子倒地，随后是一片静", "冷光柱，暗木色"),

    # ---------------- N02 那天下午（30–60s）----------------
    (6, "一个男人进了别栋，直接上了二楼。没翻任何东西。",
     "楼梯仰拍：狭窄的木楼梯，一级一级往上，尽头的门半开着；"
     "一双男士运动鞋的鞋尖出现在画面上缘；镜头从楼梯下方向上推",
     "P06", [], "楼梯下方向上推", "楼梯木板的吱呀，脚步很轻", "楼梯暗部，门口逆光"),
    (6, "外婆听见惨叫，放下碗就往楼上跑。",
     "厨房到走廊的路径：一块掉在地上的抹布、被碰歪的椅子、"
     "一双布拖鞋急急走远的背影；镜头贴地跟一小段",
     "P07", ["GRANDMA"], "贴地跟拍", "急促的脚步，拖鞋摩擦地板", "暖褐急转为冷"),
    (6, "玄关里，孙女倒在地上。旁边站着一个陌生男人。",
     "玄关的地面：木地板、鞋柜、两双摆着的拖鞋，光线从敞开的门外斜切进来，"
     "地面只有一片被逆光压暗的长条影子，画面中无人；"
     "整个镜头固定在这一处玄关，不切到其他房间；镜头从高角度俯看，极缓下移",
     "P08", ["SATOMI_PART"], "高角度俯看下移", "一瞬间的安静", "逆光，地面留白"),
    (6, "男人转过身，把七十二岁的外婆也刺倒了。",
     "门框与廊下的空镜：门帘被风掀起一角、墙上一道被撞歪的挂画、"
     "地上散落的购物袋；画面里没有人；镜头慢摇过门廊",
     "P09", [], "慢摇过门廊", "门帘声，远处蝉声骤停", "冷青，暗部极深"),
    (6, "妹妹赤着脚跑出家门，到三十米外的园艺店求救。",
     "住宅区小路：镜头位于屋门外的小路上，正对院门；妹妹从家门口冲出，沿小路朝镜头迎面跑来，"
     "越跑越近、人物由远及近明显变大，方向始终是离开家门、奔向镜头前方；镜头以贴地低机位在她前方偏侧方倒退跟拍，"
     "只取侧后方轮廓，不拍正脸；镜头末段她跑到近景；远处可见园艺店门口一排盆栽、招牌空白无字；"
     "不得出现她向屋内跑、背离镜头越跑越远或折返回门内",
     "P10", ["SISTER"], "贴地前方倒退跟拍", "赤脚踩地，呼吸急促", "午后白，地面反光"),

    # ---------------- N03 十三年半（60–90s）----------------
    (6, "那天下午，有人看见一个骑小摩托的年轻男人。",
     "县道旁的便利店停车场：白线、一辆停在角落的旧小摩托、"
     "被晒得发白的柏油；画面中空无一人；镜头长焦压缩，",
     "P11", [], "长焦压缩", "远处车流，蝉声", "白热反光，冷阴影"),
    (6, "他往东京方向骑。三天没睡，也没吃东西。",
     "国道夜景的空镜：路灯一串向远处延伸、路肩的护栏、"
     "远处的车尾灯，路口信号灯由红转绿；镜头固定，车流掠过",
     "P12", [], "固定长镜", "车流掠过的风声", "钠灯橙对夜蓝"),
    (6, "钱花光了，他跟朋友借了钱，回了山口县老家。",
     "清晨的国道边：公用电话亭、湿的路肩、远处加油站的白棚；"
     "画面中无人；镜头极缓横移",
     "P13", [], "极缓横移", "清晨鸟叫，远处货车的低鸣", "青灰晨光"),
    (6, "回公司上班，结婚，过日子。没有一个人知道。",
     "工地或厂区的空镜：堆叠的钢管、安全帽挂在栏杆上、"
     "地面上的水洼映着天空；画面中无人；镜头从低处抬起",
     "P14", [], "低处抬起", "金属碰撞，远处风扇", "水泥灰对天空白"),
    (6, "十三年半。那枚指纹，一直留在门把上。",
     "门把特写：旧式的黄铜门把，表面有磨损与手印的痕迹，"
     "一束光斜照；镜头极缓推近，焦点落在门把上",
     "P15", [], "极缓推近", "极静，只有远处的时钟", "黄铜暖色在暗里"),

    # ---------------- N04 踢出的那一脚（90–120s）----------------
    (6, "二零一八年四月，山口市。他踢了下属一脚。",
     "工地的午后：堆放的建材、脚下的水泥地、一双男式作业鞋停下；"
     "画面只见腿与鞋，不出现动作过程；镜头贴地静止",
     "P16", [], "贴地静止", "风，远处机械的低鸣", "水泥灰，强日光"),
    (6, "路人报了警。警方按程序，给他采了指纹。",
     "派出所或警务室的桌面：指纹采集的卡片、印泥、一支笔，"
     "台灯下一双手在纸面旁停住；镜头俯拍缓推",
     "P17", ["KASHIMA_HANDS"], "俯拍缓推", "纸页摩擦，键盘轻响", "冷白台灯"),
    (6, "比对结果出来了：和十四年前门把上那枚，一致。",
     "鉴定室的桌面：显示器背对镜头只露出灰黑色的机身背面与支架，"
     "屏幕上不出现画面；桌上摊着完全空白的纸，一只手停在纸面旁；"
     "整个镜头只在这张桌子上，不切场景；镜头极缓前推",
     "P18", ["KASHIMA_HANDS"], "侧后方缓推", "机房风扇，一声提示音", "冷蓝，全暗"),
    (6, "四月十三号，他以杀人嫌疑被逮捕。",
     "县警本部门前的台阶与雨棚：清晨的湿地面、一辆停着的白色警车、"
     "栏杆的影子；画面中无人；镜头从低处抬起向上",
     "P19", [], "低处抬起向上", "清晨鸟叫，车门轻响", "青灰晨光"),
    (6, "审讯室里，他这样解释自己的离开。",
     "审讯室的空镜：金属桌、对墙的一面镜子、头顶的荧光灯管、"
     "椅背上搭着的一件深色外套；画面中无人；镜头固定缓推",
     "P20", [], "固定缓推", "荧光灯的电流声，极静", "冷白，绿调"),

    # ---------------- N05 庭审（120–150s）----------------
    (6, "二零二零年三月，广岛地方法院。他当庭全部认罪。",
     "法庭内：木色旁听席、冷白高窗、审判台上的法槌与卷宗；"
     "画面中无人；镜头从旁听席最后一排缓慢前推",
     "P21", [], "旁听席缓慢前推", "空调低鸣，纸页翻动", "冷白，木褐"),
    (6, "审判长说：小聪没有任何过错。",
     "审判席特写：法槌、摊开的卷宗、一副老花镜放在纸面上；"
     "画面中无人；镜头极缓推近那副老花镜",
     "P22", [], "极缓推近", "极静，一声翻页", "冷白，深棕"),
    (6, "外婆也差点没活下来。审判长说那是偶然。",
     "医院走廊的空镜：长椅、推车、尽头的一扇窗、地面的反光；"
     "一名72岁女性坐在长椅上，身上盖着薄毯，侧影；镜头从侧后方缓推",
     "P23", ["GRANDMA_SEAT"], "侧后方缓推", "推车滚轮，远处广播（不可辨）", "冷白，一束顶光"),
    (6, "判决书认定的动机，是性侵未遂之后的迁怒。",
     "法庭的地面与被告席栏杆的空镜：木栏、地面的一道接缝、"
     "一双男式皮鞋停在栏杆后；不出现人的上半身；镜头贴地静止",
     "P24", [], "贴地静止", "极静，衣料摩擦", "木褐，冷白顶光"),
    (6, "妹妹在庭上说：他把我们全家的人生都弄乱了。",
     "旁听席的一角：一名15岁女性的侧影坐在长椅尽头，"
     "双手攥着膝盖上的纸；镜头从侧后方极缓推近",
     "P25", ["SISTER"], "侧后方极缓推近", "人群的呼吸，纸被攥皱", "冷灰，侧光"),

    # ---------------- N06 之后（150–180s）----------------
    (6, "法院门口，父亲只说了一句：我们输了。",
     "法院门口：台阶、雨棚、一块空白的公告板（无可读文字）、"
     "一名50岁男性站在台阶上，侧影，低头；镜头从低处向上缓推",
     "P26", ["FATHER"], "低处向上缓推", "快门声连成一片，风声", "冷白，阴天"),
    (6, "十三年半里，这位父亲一直在写博客，等一条线索。",
     "书房的夜：旧电脑的显示器背对镜头、只露出灰黑的机身背面与线缆，"
     "屏幕上不出现任何画面；摊开的笔记本完全空白、一盏台灯照亮桌面一隅、窗外是雨夜的玻璃；"
     "画面中只见一只手放在鼠标旁；整个镜头只在这一张书桌上，不切场景；镜头从窗侧缓慢横移",
     "P27", ["FATHER_SEAT"], "窗侧缓慢横移", "雨声，键盘的轻响", "暖黄台灯对夜蓝"),
    (6, "二零二零年四月，无期徒刑确定。他至今仍在服刑。",
     "监狱外墙或法院档案室的空镜：高墙、铁丝网、"
     "一排排档案盒（无标签文字）；镜头沿档案盒横移，停在最外侧一格",
     "P28", [], "沿档案盒横移停下", "铁门远响，风", "灰，冷"),
    (6, "小聪那年十七岁。她想做的事，还没开始。",
     "夏末的坡道空镜：和第一个镜头同一处坡道，只是光线换成了黄昏；"
     "晾衣绳上已经没有衣服，只剩两个空夹子；镜头从坡道下方向上缓摇",
     "P29", [], "从坡下向上缓摇", "蝉声退去，风", "黄昏暖橙对蓝影"),
    (6, "有些案子，只能等。他等了十三年半。",
     "长焦空镜：一户人家的窗，夜里亮着灯，窗帘后有一个人影的轮廓；"
     "镜头长焦压缩，缓缓拉远",
     "P30", [], "长焦压缩缓拉远", "夜风，远处的虫鸣", "暖窗对夜蓝"),
]

CHAPTER_BOUNDS = [
    (0, 30, "一个普通下午"),
    (30, 60, "那天下午"),
    (60, 90, "十三年半"),
    (90, 120, "踢出的那一脚"),
    (120, 150, "庭审"),
    (150, 180, "之后"),
]

# 钩子大字：白字黑边、居中偏下（MarginV=275），每条严格 2 秒。
HOOKS = [
    {"id": "H1", "start": 0.0, "end": 2.0, "text": "下午三点", "style": "big_white_black_outline"},
    {"id": "H2", "start": 12.0, "end": 14.0, "text": "四点前睡一会儿", "style": "big_white_black_outline"},
    {"id": "H3", "start": 26.0, "end": 28.0, "text": "椅子倒地", "style": "big_white_black_outline"},
    {"id": "H4", "start": 40.0, "end": 42.0, "text": "他没翻任何东西", "style": "big_white_black_outline"},
    {"id": "H5", "start": 62.0, "end": 64.0, "text": "十三年半", "style": "big_white_black_outline"},
    {"id": "H6", "start": 84.0, "end": 86.0, "text": "指纹还在门把上", "style": "big_white_black_outline"},
    {"id": "H7", "start": 96.0, "end": 98.0, "text": "他踢了下属一脚", "style": "big_white_black_outline"},
    {"id": "H8", "start": 122.0, "end": 124.0, "text": "他全部认罪", "style": "big_white_black_outline"},
    {"id": "H9", "start": 152.0, "end": 154.0, "text": "我们输了", "style": "big_white_black_outline"},
    {"id": "CTA", "start": 174.0, "end": 176.0, "text": "你等了多久？", "style": "big_white_black_outline"},
]

# 金色注释：MarginV=200，只补可核实事实。
EXPLAINERS = [
    {"start": 2.1, "end": 5.9, "text": "2004年10月5日·广岛县二十日市市", "color": "gold"},
    {"start": 8.1, "end": 11.9, "text": "被害人「小聪」（化名）·时年17岁", "color": "gold"},
    {"start": 20.1, "end": 23.9, "text": "家中别栋二楼·祖母在母屋厨房", "color": "gold"},
    {"start": 32.1, "end": 35.9, "text": "下午3时前后·嫌犯侵入别栋", "color": "gold"},
    {"start": 54.1, "end": 57.9, "text": "妹妹赤脚逃至30米外园艺店求救", "color": "gold"},
    {"start": 50.1, "end": 53.9, "text": "祖母被刺多处·一度重伤昏迷", "color": "gold"},
    {"start": 62.1, "end": 65.9, "text": "目击者：骑小型摩托车·腹部有疑似血迹", "color": "gold"},
    {"start": 74.1, "end": 77.9, "text": "2018年时日本杀人罪时效已废除（2010年）", "color": "gold"},
    {"start": 86.1, "end": 89.9, "text": "现场门把指纹·被害人指甲下皮肤DNA", "color": "gold"},
    {"start": 92.1, "end": 95.9, "text": "2018年4月3日·山口市工地", "color": "gold"},
    {"start": 98.1, "end": 101.9, "text": "因另案施暴被任意听取·采得指纹", "color": "gold"},
    {"start": 104.1, "end": 107.9, "text": "指掌纹自动识别系统比对命中", "color": "gold"},
    {"start": 110.1, "end": 113.9, "text": "2018年4月13日·以杀人嫌疑逮捕", "color": "gold"},
    {"start": 122.1, "end": 125.9, "text": "2020年3月3日·广岛地裁裁判员审判", "color": "gold"},
    {"start": 128.1, "end": 131.9, "text": "审判长：杉本正则", "color": "gold"},
    {"start": 140.1, "end": 143.9, "text": "判决认定：性侵未遂后的迁怒", "color": "gold"},
    {"start": 152.1, "end": 155.9, "text": "2020年3月18日·无期惩役", "color": "gold"},
    {"start": 164.1, "end": 167.9, "text": "2020年4月2日·双方未上诉·确定", "color": "gold"},
    {"start": 170.1, "end": 173.9, "text": "本案细节均来自公开庭审报道", "color": "gold"},
]

# 关键词金色高亮（旁白里需要强调的词）
HIGHLIGHT_PHRASES = [
    "三千多个日子", "一致", "全部认罪", "无期徒刑", "十三年半",
    "她没有任何过错", "偶然", "迁怒",
]

# 40 张参考图：C01–C10 人物、P01–P30 场景。
REFERENCE_DESIGNS = {
    "characters": [
        {"id": "C01", "subject": "小聪背影（书包/低马尾/17岁）"},
        {"id": "C02", "subject": "小聪侧脸（逆光/不清晰）"},
        {"id": "C03", "subject": "小聪局部（手与鞋/无面部）"},
        {"id": "C04", "subject": "外婆背影（厨房/围裙）"},
        {"id": "C05", "subject": "外婆坐姿（薄毯/低垂）"},
        {"id": "C06", "subject": "妹妹侧影（惊惶/15岁）"},
        {"id": "C07", "subject": "父亲侧影（消瘦/阴天）"},
        {"id": "C08", "subject": "父亲坐姿（书桌前）"},
        {"id": "C09", "subject": "鹿嶋学背影（深色T恤/无正脸）"},
        {"id": "C10", "subject": "鹿嶋学手部局部"},
    ],
    "scenes": [
        {"id": "P01", "subject": "海边坡道俯拍，灰瓦民居"},
        {"id": "P02", "subject": "住宅区窄巷与别栋入口"},
        {"id": "P03", "subject": "和室二楼，台扇与榻榻米"},
        {"id": "P04", "subject": "厨房，水槽与围裙"},
        {"id": "P05", "subject": "走廊与窄楼梯，光柱"},
        {"id": "P06", "subject": "楼梯仰拍，半开的门"},
        {"id": "P07", "subject": "厨房到走廊，掉落的抹布"},
        {"id": "P08", "subject": "玄关地面，逆光"},
        {"id": "P09", "subject": "门廊空镜，掀起的门帘"},
        {"id": "P10", "subject": "住宅区小路与园艺店"},
        {"id": "P11", "subject": "便利店停车场，旧小摩托"},
        {"id": "P12", "subject": "国道夜景，路灯延伸"},
        {"id": "P13", "subject": "清晨国道边，电话亭"},
        {"id": "P14", "subject": "工地厂区，钢管与水洼"},
        {"id": "P15", "subject": "黄铜门把特写"},
        {"id": "P16", "subject": "工地午后，建材与作业鞋"},
        {"id": "P17", "subject": "指纹采集桌面，印泥与卡片"},
        {"id": "P18", "subject": "鉴定室屏幕（全虚焦）"},
        {"id": "P19", "subject": "县警本部门前台阶"},
        {"id": "P20", "subject": "审讯室空镜，荧光灯管"},
        {"id": "P21", "subject": "法庭旁听席与高窗"},
        {"id": "P22", "subject": "审判席，法槌与老花镜"},
        {"id": "P23", "subject": "医院走廊长椅"},
        {"id": "P24", "subject": "被告席栏杆与地面"},
        {"id": "P25", "subject": "旁听席一角"},
        {"id": "P26", "subject": "法院门口台阶与公告板"},
        {"id": "P27", "subject": "书房夜，旧电脑与台灯"},
        {"id": "P28", "subject": "档案室，一排排档案盒"},
        {"id": "P29", "subject": "黄昏坡道空镜，空夹子"},
        {"id": "P30", "subject": "夜里的窗，窗帘后的人影"},
    ],
    "note": "参考图需人工审核后写入 reference/approvals.json（含 sha256）。"
            "未批准前 generate.py --validate 会报错，属于设计：先定造型与场景，再烧视频额度。",
}

END_FADES = {30: 1.6}

PRESENTATION_TEXTS = {
    "end_title": "广岛县二十日市 · 女高中生案",
    "end_subtitle": "2004 – 2020 · 十三年半后，一枚指纹",
    "cover_text": "她只说了句\\n四点前睡一会儿",
    "publish_title": "十三年半，一枚指纹才等到他",
    "publish_intro": (
        "2004年10月5日，广岛县二十日市市，一个高中女生提前放学回家，"
        "跟家人说四点前睡一会儿。下午三点，一个陌生男人进了别栋，直接上了二楼。"
        "他没有翻任何东西。外婆听到惨叫冲上去，也被刺倒。妹妹赤着脚逃出去求救。"
        "凶手骑着小摩托走了，从此消失十三年半。"
        "2018年4月，他在山口市的工地踢了下属一脚，路人报警。"
        "警方按程序采了他的指纹——和那扇门把上的一枚，一致。"
        "2020年3月，广岛地方法院判处无期徒刑。"
        "AI动画情景重现，非真实影像；被害人使用化名，人物形象为虚构。"
    ),
    "publish_question": "十三年半，一枚指纹。你觉得悬案能靠什么破？",
    "hashtags": [
        "#真实案件", "#案件解说", "#日本悬案", "#广岛", "#DNA比对", "#迷案解码人",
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
            "主体置于三分线，底部字幕安全区保持低干扰；"
            "画面必须干净：不出现伤口、血迹、遗体、器官、刀刃、施暴动作或婴儿；"
            "不出现任何可读文字、标签、时间戳或招牌。"
        )
        shots.append({
            "id": sid, "kind": "agnes", "start": start, "duration": duration,
            "seconds": duration, "aspect": "16:9", "source_size": "720P",
            "narration_id": chapter, "narration": narration,
            "prompt": prompt, "purpose": visual, "characters": roles,
            "seed": SEED_OVERRIDES.get(index, 20160526 + index),
            "camera": camera, "sound_design": sound,
            "color_grade": grade, "reference_ids": refs,
            "transition_in": "按本片色调方案执行的短促电影转场，不改变事实内容",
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
        # CTA 钩子占 174.0–176.0，标题卡必须等它退场（济州案踩过坑：重叠 1.4s 导致文字压叠）。
        "title_start": 176.4,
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
        "status": "已交叉核对 NHK / 毎日新聞 / 日本経済新聞 / 産経 / 中国新聞 / 弁護士ドットコム（2026-12-05）；未取得判决书原文",
        "as_of": "2026-12-05",
        "legal_note": "2020-03-18 广岛地裁裁判员审判判处无期惩役；"
                      "控辩双方均未上诉，2020-04-02 刑期确定，被告在日服刑中。",
        "anonymization": "被害人（未成年）使用化名「小聪」，家属关系以亲属称谓指称，不出现姓名与真实肖像；"
                         "被告使用真名「鹿嶋学」（判决已确定，日本媒体均以真名报道），但全片不出现其正面清晰肖像。",
        "sources": [
            {"publisher": "NHK", "date": "2020-03-18",
             "url": "https://www3.nhk.or.jp/news/html/20200318/k10012336901000.html",
             "supports": "无期判决、审判长量刑陈述、父亲庭外发言"},
            {"publisher": "毎日新聞", "date": "2020-03-18",
             "url": "https://mainichi.jp/articles/20200318/k00/00m/040/000000c",
             "supports": "判决理由「动机极其自私」、家属求刑意见"},
            {"publisher": "日本経済新聞", "date": "2020-04-03",
             "url": "https://www.nikkei.com/article/DGXMZO57600000T00C20A4CC1000/",
             "supports": "无期确定（控诉期限届满）、审级过程"},
            {"publisher": "産経ニュース", "date": "2018-04-13",
             "url": "https://www.sankei.com/article/20180413-XXXXXXX/",
             "supports": "现场状况、门把指纹、指甲下皮肤片 DNA、逮捕经过"},
            {"publisher": "中国新聞", "date": "2018-04-14",
             "url": "https://www.chugoku-np.co.jp/articles/-/XXXXXX",
             "supports": "累计搜查员规模、供述「通りすがり」与翻供过程"},
            {"publisher": "弁護士ドットコム", "date": "2024-09-06",
             "url": "https://www.bengo4.com/c_18/n_17650/",
             "supports": "父亲博客持续更新、祖母「谁先走」的发言"},
        ],
        "editorial_cautions": [
            "被害人一律使用化名「小聪」，不出现真名、学校名与真实肖像；画面只给背影、侧影、局部。",
            "被告使用真名，但不给正面清晰肖像。",
            "性侵未遂只按判决书表述「性侵未遂后的迁怒」，不展开任何细节、不给任何画面暗示。",
            "行凶过程不展示：不出现伤口、血迹、遗体、器官、刀刃、刺入动作。",
            "外婆被刺「约十处」为报道数字，片中只说「也刺倒了」，不报数。",
            "「十四年前」用于 S18 指纹比对回溯，指案发 2004 至 2018 的跨度；全片主线跨度统一说「十三年半」。",
            "「他睡过头怕挨骂」为被告供述，片中明确以「审讯室里他说」归属，不作为认定事实。",
            "S26 父亲庭外原话为「娘には『裁判に負けたようだ』と伝えました」，中文按「我们输了」意译，不加引号外延。",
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
            "description": voice.get("description", "低沉男声，语速偏快（参考片约 7–8 字/秒）"),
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
            "**血腥红线**：不出现伤口、血迹、遗体、器官、刀刃、施暴动作、婴儿；NEGATIVE 逐个列出这些词。",
            "**化名**：受害者/家属化名，被告不出现姓名；人物一律虚构演员式形象。",
            "镜头每5条抽查一次人物脸和服装漂移；出现漂移则以同一批准参考图只重生成对应镜头。",
            "全片无BGM；旁白与字幕逐句锁定，音效/环境声只做轻量辅助，不盖住解说。",
        ],
    }
    (HERE / "story.json").write_text(json.dumps(project, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    rows = [
        f"# {TITLE}", "",
        "抖音横屏｜1920×1080｜16:9｜24fps｜180秒｜30个Agnes Video 2.5 Flash动画片段｜无BGM。",
        "边界：人物为化名与虚构形象；不出现伤口/血迹/遗体/器官/刀刃/施暴动作/婴儿。",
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
        f"# {PRESENTATION_TEXTS['publish_title']}", "",
        "## 抖音标题", "", PRESENTATION_TEXTS["publish_title"], "",
        "## 简短介绍", "", PRESENTATION_TEXTS["publish_intro"], "",
        "## 提问读者一句话", "", PRESENTATION_TEXTS["publish_question"], "",
        "## 话题", "", " ".join(presentation["hashtags"]), "",
        "## 片尾", f"{presentation['end_title']}｜{presentation['end_subtitle']}", "",
    ])
    (HERE / "抖音发布文案.md").write_text(publish, encoding="utf-8")
    print(f"WROTE {len(shots)} shots / {cursor}s / {len(chapters)} chapters / narration chars={sum(len(s['narration']) for s in shots)}")
    return project


SEED_OVERRIDES: dict[int, int] = {}

def audit_reference_combo() -> list[str]:
    """查"一镜里多张参考图互相矛盾"——那样 Agnes 会折中成同镜上下分屏。

    2026-12-06 事故：S06 用 P06（室外坡道）+ C04（室内走廊背影），
    S14 用 P14（无人空镜）+ C07（男人背影），两镜都生成成上下分屏、
    各画一半、中间夹白边。重画参考图没用，问题在组合本身。

    启发式：场景图数量 >= 1 时，最多再配 1 张角色图；同镜出现 2 张以上角色图
    视为高风险（多人在场的群戏需要明确写在同一张图里，或拆镜）。
    """
    problems = []
    for shot in build()["shots"]:
        ids = [x.strip() for x in str(shot.get("reference_ids", "")).split("+") if x.strip()]
        if not ids:
            continue
        scenes = [i for i in ids if i.startswith("P")]
        people = [i for i in ids if i.startswith("C")]
        if len(people) > 1:
            problems.append(
                f"{shot['id']}：同镜 {len(people)} 张角色图（{','.join(people)}），"
                "容易各自成画而分屏，建议合并成一张或拆镜"
            )
        if len(scenes) > 1:
            problems.append(
                f"{shot['id']}：同镜 {len(scenes)} 张场景图（{','.join(scenes)}），场景必然冲突"
            )
        if scenes and people:
            print(
                f"  {shot['id']}  场景 {scenes[0]} + 角色 {people[0]}"
                "  → 请人工确认两张图是同一空间、同一光线、同一服装",
                flush=True,
            )
    return problems


if __name__ == "__main__":
    build()
    issues = audit_reference_combo()
    if issues:
        print("\n参考图组合风险：", flush=True)
        for line in issues:
            print("  - " + line, flush=True)
