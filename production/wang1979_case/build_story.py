#!/usr/bin/env python3
"""《消失在电梯里的人》—— 第三十八期 · 唯一内容源。

案情：一九七九年三月二十五日，香港九龙观塘康利道二十五号金豪阁，
十二岁的王家伦与八岁的王思琪兄妹，下楼到七楼干爹家后失踪，悬而未破至今。
父亲先后两次交出赎金，八万三千港元经货柜车转交、另三万投进怡和街垃圾箱却无人来取；
勒索电话一方广州口音、一方香港本地口音，号码查无可查；全厦保安称未见孩子外出。
警方对外称「相信两个孩子还活着」，却从不解释依据。四十三年来父母耄耋，下落仍不明。

事实见 FACT_CHECK.md，凡该文件未列出的细节一律不进脚本；凡未定论的一律不作定性断言。
干爹唐某仅为客观呈现的关联人，不做「凶手」指控；全片对「干爹」只写公开报道可证的
「警方从未公开排查过此人」这一层，并明确标注为悬案疑点而非结论。

    python3 production/wang1979_case/build_story.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "消失在电梯里的人"
BRANCH = "arena/wang1979-desktop-tutorial"
FILM_NAME = "消失在电梯里的人_三分钟_带声音.mp4"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


# 风格：一九七九年香港九龙观塘的旧式唐楼与公屋，潮湿、逼仄、烟火气；
# 全片冷青灰悬疑调，暖光只留给「家的记忆」与「线索特写」，形成冷暖对撞。
# 黑色电影式高反差：大面积暗部加一束主光，人脸半明半暗；胶片颗粒与暗角。
# 人物只给背影、侧脸、局部、剪影，不出现正脸清晰肖像；所有文字后期烧录。
STYLE = (
    "【STYLE】电影级写实动画情景复原，明确标注为非真实历史影像；35mm胶片质感、浅景深、长焦压缩，"
    "黑色电影式的冷峻悬疑犯罪纪实氛围；一九七九年香港九龙观塘：康利道的旧式唐楼与金豪阁住宅楼、"
    "狭窄的电梯间与铁栅门、逼仄的楼梯间、潮湿的后巷、二十楼与七楼的走廊、昏黄的楼梯灯、"
    "码头与货柜场的雨夜、警局的档案室；整体压暗（平均亮度约七成以下）、绝不过曝、低饱和，"
    "冷青与灰蓝双色打底，暖琥珀光只留给家的记忆与线索特写；胶片颗粒与暗角；"
    "真实人体比例与自然皮肤纹理，一九七九年的发型与衣着，人物均为虚构演员式形象、不还原任何真实人物肖像；"
    "每个镜头内部两个动作节拍，真实连续运动（呼吸、眨眼、脚步、风吹窗帘、灯光闪烁、雨落），"
    "慢推、慢摇、跟背影、过肩、门缝低视角、压抑的倾斜构图，禁止甩镜与无意义旋转；"
    "16:9横屏宽银幕，主体置于三分线，底部六分之一留作字幕安全区；"
    "场景必须带生活痕迹（晾衣、铁窗、旧报纸、搪瓷杯、楼梯扶手、积水、招牌空白无字），"
    "同一场景不重复超过两镜；所有文字一律后期烧录，AI源片禁止自绘文字。"
)

NEGATIVE = (
    "【NEGATIVE】卡通，Q版，动漫，夸张表情，过度饱和，过曝，白色天空空镜，文字，水印，字幕，可读文字，"
    "真实姓名，真实肖像，血腥，伤口，遗体，尸体，血液，血迹，刀刃，切割，刺伤，酷刑，肢解，"
    "行凶过程，武器特写，绳缚，窒息，性相关内容，暴力过程，婴儿，幼童，"
    "畸形手指，多余肢体，人物面部崩坏，低清晰度，画面闪烁，风格突变，"
    "竖屏构图，黑边，静态图加推拉，幻灯片，拼版，伪招牌，网红脸，恐怖片海报感。"
)

# 角色锚点（虚构演员式形象）。兄妹二人全片只给背影/侧脸/局部，不出现清晰正脸。
CHARACTERS = {
    "BROTHER_BACK": "【C01锚点】十二岁东亚男孩的背影，短发，浅色衬衫与深蓝牛仔裤，"
                    "身形瘦小，右手背有一小块烫伤疤，背着书包的肩带，"
                    "自然皮肤纹理；画面只见背影或肩线，不出现正脸",
    "SISTER_SIDE": "【C02锚点】八岁东亚女孩的侧脸与肩线，齐耳短发，"
                   "浅色碎花上衣，面部处于阴影中（不清晰可辨），上唇与鼻子之间有一道浅浅的猫抓痕，"
                   "紧紧牵着哥哥的手",
    "BROTHER_PART": "【C03锚点】十二岁男孩的局部：一只右手手背（带一小块旧烫伤疤）、"
                    "蓝色边胶鞋、浅蓝牛仔裤的裤脚；不出现面部",
    "MOTHER": "【C04锚点】四十岁上下东亚女性，短发，素色家居上衣，"
              "面容焦急、眼窝微红，站在电梯里叮嘱的姿态，侧脸或背影",
    "FATHER": "【C05锚点】四十岁上下东亚男性，深色衬衫，面容消瘦、眉头紧锁，"
              "长期焦虑疲惫的神情，握着黑色电话听筒的侧影",
    "FATHER_HANDS": "【C06锚点】同一名男性的手与小臂局部：指节粗、指节发白地攥着话筒或一叠钞票，"
                    "深色衬衫袖口；只见手，不出现面部",
    "GODFATHER": "【C07锚点】五十岁上下东亚男性，深色中山装或衬衫，"
                 "逆光下的半张脸或背影，站在楼梯口，神情难辨；仅作关联人客观呈现，不作凶手刻画",
    "ELDER_HAND": "【C08锚点】耄耋老人的手：布满皱纹与老年斑，"
                  "抚过一张泛黄的照片，画面只见手与照片边缘，不出现面部",
}
CHARACTER_SEEDS = {
    "BROTHER_BACK": 1979032501, "SISTER_SIDE": 1979032502, "BROTHER_PART": 1979032501,
    "MOTHER": 1979032503, "FATHER": 1979032504, "FATHER_HANDS": 1979032504,
    "GODFATHER": 1979032505, "ELDER_HAND": 1979032506,
}
CHARACTER_REFERENCE_IDS = {
    "BROTHER_BACK": "C01", "SISTER_SIDE": "C02", "BROTHER_PART": "C03",
    "MOTHER": "C04", "FATHER": "C05", "FATHER_HANDS": "C06",
    "GODFATHER": "C07", "ELDER_HAND": "C08",
}

# duration, narration, visual beat, design references, character roles, camera, sound, color
# 30 镜 × 6 秒 = 180 秒。数字一律中文读法，旁白一镜一句。
ROWS = [
    # ---------------- N01 电梯合上（0–30s）----------------
    (6, "有些日子，注定把一个家庭，拖进四十三年都没有尽头的黑暗。",
     "漆黑的电梯井与老旧铁栅门缓缓合拢：门缝里露出一双蓝色边的胶鞋与浅蓝牛仔裤的裤脚，"
     "孩子的手扶着门边；铁门咔地关上，画面转黑；全镜头固定在这一处电梯口，不切其他场景；"
     "镜头门缝低视角、关门后静止定格",
     "P01", [], "门缝低视角，关门后静止", "低频嗡鸣，电梯叮的一声，一下心跳", "冷青暗部，一束顶光"),
    (6, "一九七九年三月二十五号，星期天。香港观塘，康利道二十五号。",
     "黄昏的康利道：旧式唐楼与金豪阁住宅楼的外墙、密布的晾衣杆与铁窗、"
     "街角亮起的路灯，天色由灰蓝转向暮色；画面中空无一人；"
     "镜头低角度仰拍，沿楼体缓慢上摇",
     "P02", [], "低角度仰拍缓慢上摇", "远处车流，风吹晾衣，街声渐弱", "冷青对暮色暖灰"),
    (6, "王昌耀一家六口住在二十楼。他和七楼的干爹唐某，是生意伙伴，也是世交。",
     "旧楼二十楼的走廊：斑驳的墙皮、搪瓷门牌（空白无字）、楼梯口的铁栅门半开，"
     "一户人家的门虚掩着透出暖光；画面中无人；镜头沿走廊平缓前推",
     "P03", [], "走廊平缓前推", "远处电视声，脚步回响", "昏黄走廊对冷蓝楼梯间"),
    (6, "十二岁的家伦，和八岁的妹妹思琪。他身上的每处细节，后来都成了证据。",
     "楼道转角：十二岁男孩的背影与八岁女孩的侧影并肩站着，哥哥右手背有一小块烫疤，"
     "妹妹上唇与鼻间有一道浅猫抓痕，两人衣着整洁；只见背影与侧脸；"
     "镜头浅景深特写，缓慢横移",
     "P04", ["BROTHER_BACK", "SISTER_SIDE"], "浅景深特写缓慢横移", "纸张翻动的档案感轻响", "暖光打在侧脸，背景冷"),
    (6, "妈妈叮嘱：十一点前，一定回家吃饭。兄妹俩笑着点头，跑向楼下。",
     "电梯轿厢内：一位母亲的侧脸与背影低头叮嘱，两个孩子笑着点头的身影，"
     "楼层数字在门上方跳动（无可读数字）；只见背影与侧脸；镜头门缝视角轻微手持",
     "P05", ["MOTHER", "BROTHER_BACK", "SISTER_SIDE"], "门缝视角轻微手持", "电梯运行声，叮嘱声渐远", "轿厢暖光对门缝冷光"),

    # ---------------- N02 孩子不见了（30–60s）----------------
    (6, "电梯到七楼，兄妹俩蹦跳着跑出去，回头挥手。那是最后一面。",
     "七楼电梯口：铁栅门敞开，两个孩子跑出的背影、回头挥手的一瞬，"
     "走廊尽头一扇半开的门；只见背影，面孔在逆光里；镜头门缝视角，门缓缓合拢后静止",
     "P06", ["BROTHER_BACK", "SISTER_SIDE"], "门缝视角，合拢后静止", "脚步蹦跳声，门咔的一声后骤静", "门口逆光，走廊暗"),
    (6, "中午十二点，父母办完事回家。饭菜摆好，两个孩子，不见了。",
     "二十楼的家中客厅：桌上摆着四副碗筷，挂钟指针指向十二点（无可读数字），"
     "沙发上叠着孩子的衣物；画面中无人；镜头从门口缓慢推入空房间",
     "P07", [], "门口缓慢推入", "挂钟秒针声被放大，门轴轻响", "室内阴影，一束窗光"),
    (6, "他们冲到楼下干爹家。得到的回答只有一句：十一点前，他们就走了。",
     "七楼C座门口：一位中年男性的逆光背影或半张脸，轻轻摇头，"
     "门内是昏暗的房间；只见背影与半脸；镜头过肩，浅景深",
     "P08", ["GODFATHER"], "过肩，浅景深", "门轴声，一句低语，随后静默", "逆光，面部在阴影中"),
    (6, "整条街找遍，游乐场、公园，连医院都问了——怕的是最坏的那种可能。",
     "黄昏到入夜的街景蒙太奇：康利道、街边游乐场、公园长椅、医院急诊走廊，"
     "一双成人的脚急促奔走、推开一扇扇门；画面只见局部；镜头手持跟拍，快速切换",
     "P09", [], "手持跟拍，快速切换", "急促脚步，推门声，人声嘈杂渐强", "天色由亮转暗，冷调"),
    (6, "天黑了。两个孩子，就像从人间蒸发。",
     "入夜的住宅楼外景：金豪阁的窗户亮起零星灯光，楼下街灯拉出长影，"
     "画面中空无一人；镜头固定长镜，缓缓拉远",
     "P10", [], "固定长镜缓缓拉远", "夜风，远处车流，虫鸣", "夜蓝，暖窗零星"),

    # ---------------- N03 勒索电话（60–90s）----------------
    (6, "晚上七点，家里的电话，突然响了。",
     "昏暗的家中：一部黑色转盘电话机搁在矮柜上，电话线蜿蜒，"
     "旁边是一盏台灯；画面中无人；镜头电话机特写，急摇向阴影中的一侧",
     "P11", [], "电话机特写急摇", "刺耳铃声骤起，低频嗡鸣", "台灯暖光对全屋暗"),
    (6, "电话那头说：别找了，你的两个孩子，在我手上。准备二十万。",
     "父亲紧握黑色听筒的侧影，脸色由疑惑转惨白，指节收紧；"
     "只见侧脸与手；镜头面部特写，轻微手持晃动",
     "P12", ["FATHER", "FATHER_HANDS"], "面部特写轻微手持晃动", "听筒里的低语，呼吸变重", "半张脸被冷光切开"),
    (6, "为了让他相信，对方准确说出了孩子的穿着、学校和生日。",
     "桌面的线索特写：摊开的孩子衣物（蓝色边胶鞋、浅蓝牛仔裤）、一本空白练习册、"
     "一只手停在衣物旁；只见手与物件；镜头俯拍缓推",
     "P13", ["FATHER_HANDS"], "俯拍缓推", "纸张摩擦，一次吞咽", "暖光打在衣物，四周暗"),
    (6, "父亲信了。赎金，从二十万，砍到十万。",
     "父亲握听筒的手部特写，指节发白，另一只手按住桌沿；"
     "只见手与话筒；镜头极缓推近那只手",
     "P14", ["FATHER_HANDS"], "极缓推近手部", "听筒里的沉默，一声深呼吸", "冷光，暗部极深"),
    (6, "他们没有报警。怕一旦惊动绑匪，孩子就没了。",
     "深夜的客厅：父母相对而坐的剪影，中间桌上摊着照片，"
     "话筒搁在一旁；只见剪影与桌面；镜头从侧后方固定缓推",
     "P15", ["FATHER", "MOTHER"], "侧后方固定缓推", "低语，时钟滴答", "一盏台灯，四周全暗"),

    # ---------------- N04 交款（90–120s）----------------
    (6, "整整一夜，只凑到八万三千港元。天快亮了。",
     "昏暗台灯下的一张桌子：一叠叠港元钞票被分成几摞，一双手在清点，"
     "窗外的天色泛青；只见手与钞票；镜头俯拍缓慢推近",
     "P16", ["FATHER_HANDS"], "俯拍缓慢推近", "数钞票的窸窣声，远处鸟叫", "台灯暖黄对窗外青灰"),
    (6, "三月二十六号晚八点，他按吩咐，把钱抛进了那辆货柜车。",
     "雨夜的湾仔修顿球场旁：一辆货柜车的后车斗敞开，雨打在地面溅起水花，"
     "一个塑料袋被抛进车斗的瞬间；只见手与车斗；镜头低角度雨中跟拍",
     "P17", ["FATHER_HANDS"], "低角度雨中跟拍", "雨声，车辆低鸣，塑料袋落地的闷响", "钠灯橙对雨夜蓝"),
    (6, "然后回家等消息。可第二天下午，打来的是另一个声音。",
     "雨夜转次日的光影：空荡的家中客厅，电话机静静搁着，窗帘透进白日的光；"
     "画面中无人；镜头固定长镜，光线由暗转亮",
     "P18", [], "固定长镜，光线转亮", "雨声渐停，白日的车流", "夜蓝转冷白"),
    (6, "对方说：钱，我们没收到。父亲听着，脸色骤变。",
     "父亲贴着听筒的侧脸，眉头越皱越紧，脸部在冷光下绷紧；"
     "只见侧脸与手；镜头面部特写，缓慢推近",
     "P19", ["FATHER"], "面部特写缓慢推近", "听筒里的另一道声音，呼吸急促", "冷白侧光，暗部深"),
    (6, "一番拉扯，又加了三万。三月二十八号傍晚，钱被投进了怡和街。",
     "黄昏的怡和街后巷：狭窄的巷道、一排垃圾箱、其中一个箱盖半开，"
     "一只手把信封投入箱口；只见手与垃圾箱；镜头狭窄巷道低视角",
     "P20", ["FATHER_HANDS"], "狭窄巷道低视角", "巷内的风，信封落入的轻响", "巷道暗，一束斜光"),

    # ---------------- N05 惊天反转（120–150s）----------------
    (6, "他以为终于能换回孩子。可到二十九号凌晨，电话没有响。",
     "凌晨的空巷：路灯下的垃圾箱，地面有积水倒映灯光，"
     "一个身影快步走向巷口又停住；只见背影与局部；镜头低角度固定长镜",
     "P21", [], "低角度固定长镜", "极静，只有远处车流与心跳", "钠灯橙对深夜蓝"),
    (6, "他跑回那条巷子。三万块，一分不少，还在垃圾箱里。",
     "手电筒光柱打进垃圾箱内部：一个信封原封不动躺在里面，"
     "光柱边缘是纸箱与杂物；只见光柱与信封；镜头随光柱推进，定格在信封",
     "P22", [], "光柱推进定格信封", "心跳骤停，一声急促吸气", "光柱亮，四周极暗"),
    (6, "绑匪，根本没有来取。他们终于报了警。",
     "警局的门厅与柜台：玻璃隔断、等候的座椅、一块空白的告示板，"
     "画面中无人；镜头从门口平缓推入",
     "P23", [], "门口平缓推入", "脚步声，远处的电话铃", "冷白荧光，灰调"),
    (6, "可那些勒索电话，全是查无可查的单向号码。",
     "警局档案室的桌面：电话追踪板上被划掉的号码（无可读数字）、"
     "摊开的记录纸与一支笔，一只手停在纸边；只见手与纸；镜头俯拍缓推",
     "P24", ["FATHER_HANDS"], "俯拍缓推", "纸页翻动，键盘轻响", "冷白台灯，暗部"),
    (6, "大厦四面有保安，二十四小时巡逻。所有当值都说：没见过孩子出去。",
     "金豪阁的保安室：监控屏幕背对镜头只见灰黑机身背面（无画面）、"
     "值班表（空白无字）、一盏台灯；画面中无人；镜头沿桌面缓慢横移",
     "P25", [], "沿桌面缓慢横移", "监控设备的低鸣，极静", "冷绿屏幕光对暗"),

    # ---------------- N06 悬而未决（150–180s）----------------
    (6, "唯一没被看见的出口，是地下停车场。而那个人，从头到尾没被公开排查过。",
     "空荡的地下停车场：一根根立柱、缓缓驶出的一道车影、"
     "一个逆光的男性背影站在车旁，看不清脸；只见背影；镜头倾斜构图压抑缓推",
     "P26", ["GODFATHER"], "倾斜构图压抑缓推", "引擎低鸣，脚步回响", "冷灰，顶灯一排排远去"),
    (6, "更离奇的是，警方一次次对外说：我们相信，两个孩子还活着。",
     "警局发布会的空镜：一张长桌、几支话筒、一块空白的背景板（无可读文字），"
     "画面中无人；镜头从侧面缓慢前推",
     "P27", [], "侧面缓慢前推", "远处的快门声，低语", "冷白，均匀平光"),
    (6, "却从不解释，凭什么这么笃定。",
     "发布会长桌的特写：摊开的卷宗（纸面不可读）、一只按住纸页的手、"
     "话筒的阴影投在纸上；只见手与纸；镜头极缓推近",
     "P28", ["FATHER_HANDS"], "极缓推近", "极静，一声翻页", "冷白顶光，暗角深"),
    (6, "四十三年过去了。寻人启事还挂在网站上，父母已到耄耋之年。",
     "今日的室内：一双布满皱纹与老年斑的手，抚过一张泛黄的旧照片，"
     "照片里兄妹的笑脸渐渐模糊；只见手与照片边缘；镜头极慢推入",
     "P29", ["ELDER_HAND"], "极慢推入", "纸面的轻响，风声", "暖黄旧照对冷调室内"),
    (6, "而那对兄妹，至今——活不见人，死不见尸。他们，到底去哪了？",
     "泛黄的寻人启事特写与窗外天光：一张旧启事贴在窗边，"
     "逆光里兄妹的笑脸定格后渐渐淡出黑屏；画面主体是启事与窗光；镜头极缓拉远后淡出",
     "P30", [], "极缓拉远后淡出", "BGM渐弱，只剩风声", "暖光褪色转黑"),
]

CHAPTER_BOUNDS = [
    (0, 30, "电梯合上"),
    (30, 60, "孩子不见了"),
    (60, 90, "勒索电话"),
    (90, 120, "交款"),
    (120, 150, "惊天反转"),
    (150, 180, "悬而未决"),
]

SEED_OVERRIDES: dict[int, int] = {}

# 钩子大字：白字黑边、居中偏下（MarginV=275），每条严格 2 秒。
HOOKS = [
    {"id": "H1", "start": 0.0, "end": 2.0, "text": "四十三年", "style": "big_white_black_outline"},
    {"id": "H2", "start": 6.0, "end": 8.0, "text": "一九七九年", "style": "big_white_black_outline"},
    {"id": "H3", "start": 30.0, "end": 32.0, "text": "最后一面", "style": "big_white_black_outline"},
    {"id": "H4", "start": 36.0, "end": 38.0, "text": "孩子不见了", "style": "big_white_black_outline"},
    {"id": "H5", "start": 66.0, "end": 68.0, "text": "在我手上", "style": "big_white_black_outline"},
    {"id": "H6", "start": 90.0, "end": 92.0, "text": "八万三", "style": "big_white_black_outline"},
    {"id": "H7", "start": 120.0, "end": 122.0, "text": "电话没响", "style": "big_white_black_outline"},
    {"id": "H8", "start": 126.0, "end": 128.0, "text": "钱没被取走", "style": "big_white_black_outline"},
    {"id": "H9", "start": 156.0, "end": 158.0, "text": "还活着", "style": "big_white_black_outline"},
    {"id": "CTA", "start": 174.0, "end": 176.0, "text": "他们去哪了？", "style": "big_white_black_outline"},
]

# 金色注释：MarginV=200，只补可核实事实。
EXPLAINERS = [
    {"start": 6.1, "end": 11.9, "text": "1979年3月25日·香港九龙观塘", "color": "gold"},
    {"start": 12.1, "end": 17.9, "text": "康利道25号金豪阁·20楼", "color": "gold"},
    {"start": 18.1, "end": 23.9, "text": "王家伦12岁·王思琪8岁", "color": "gold"},
    {"start": 30.1, "end": 35.9, "text": "下楼到七楼干爹家后失踪", "color": "gold"},
    {"start": 42.1, "end": 47.9, "text": "干爹唐某·住七楼C座", "color": "gold"},
    {"start": 60.1, "end": 65.9, "text": "当晚七时·勒索电话第一次打来", "color": "gold"},
    {"start": 72.1, "end": 77.9, "text": "对方说出穿着·学校·生日", "color": "gold"},
    {"start": 90.1, "end": 95.9, "text": "赎金20万港元砍至10万", "color": "gold"},
    {"start": 102.1, "end": 107.9, "text": "实付8万3千港元", "color": "gold"},
    {"start": 108.1, "end": 113.9, "text": "3月26日晚·货柜车转交", "color": "gold"},
    {"start": 119.1, "end": 124.9, "text": "3月28日·怡和街垃圾箱", "color": "gold"},
    {"start": 126.1, "end": 131.9, "text": "3月29日凌晨·赎金未被取走", "color": "gold"},
    {"start": 132.1, "end": 137.9, "text": "3月28日正式报警", "color": "gold"},
    {"start": 138.1, "end": 143.9, "text": "勒索号码为单向·无法追查", "color": "gold"},
    {"start": 150.1, "end": 155.9, "text": "全厦24小时保安·均称未见", "color": "gold"},
    {"start": 156.1, "end": 161.9, "text": "警方对外称「相信仍活着」", "color": "gold"},
    {"start": 168.1, "end": 173.9, "text": "悬案未破·寻人信息仍在", "color": "gold"},
]

HIGHLIGHT_PHRASES = [
    "四十三年", "一九七九年", "十二岁", "八岁", "最后一面",
    "二十万", "十万", "八万三", "三万", "没被取走",
    "单向号码", "还活着", "活不见人，死不见尸",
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
    "end_title": "香港观塘 · 王氏兄妹失踪案",
    "end_subtitle": "1979 – 至今 · 悬而未破",
    "cover_text": "他们下楼时\\n说了句十一点回来",
    "publish_title": "兄妹下楼后再没回家，赎金没人来取，警方却说相信他们还活着",
    "publish_intro": (
        "一九七九年三月二十五日，香港观塘金豪阁，十二岁的王家伦和八岁的王思琪下楼到七楼干爹家，"
        "从此失踪。父亲先后交出八万三千港元和另一笔三万，钱被投进怡和街的垃圾箱，却始终无人来取。"
        "勒索电话一方广州口音、一方香港本地口音，号码全是单向、查无可查；大厦二十四小时保安，"
        "都说没见过两个孩子出去。更离奇的是，警方一次次对外说相信孩子还活着，却从不解释依据。"
        "四十三年过去，父母已到耄耋之年，兄妹至今活不见人、死不见尸。"
        "AI动画情景重现，非真实影像；人物为虚构演员式形象，不作任何真相对应。"
    ),
    "publish_question": "四十三年了，那对兄妹到底去了哪里？",
    "hashtags": [
        "#真实案件", "#案件解说", "#香港悬案", "#悬疑", "#寻人", "#迷案解码人",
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
            "seed": SEED_OVERRIDES.get(index, 1979032500 + index),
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
        "status": "公开资料口径 + 未实时联网复核项如实标注（本沙箱无实时联网核查能力）",
        "as_of": "2026-12-19",
        "legal_note": "案件至今未破，无任何定罪结论；干爹唐某仅为公开报道中的关联人，"
                      "片中只客观呈现「警方从未公开排查过此人」这一疑点，不作「凶手」定性。",
        "sources": [
            {"publisher": "公开媒体报道（都市怪诞录/今日头条/网易等）", "date": "多源", "url": "见 FACT_CHECK.md", "supports": "时间地点、兄妹年龄与体貌、赎金经过、勒索电话口音、保安证词"},
            {"publisher": "宝贝回家寻人网", "date": "在册", "url": "见 FACT_CHECK.md", "supports": "寻人信息仍在、体貌特征"},
        ],
        "editorial_cautions": [
            "赎金数额口径：20万→10万→实付8.3万（货柜车）→另加3万（垃圾箱未被取走）；媒体与回忆口径或有出入，片中统一此说。",
            "兄妹均为未成年人，仅用角色称谓与虚构演员式形象，不使用真实肖像，不出现清晰正脸。",
            "不展示任何作案、加害过程；赎金交款只写物品与场景，不绘声绘色。",
            "「干爹嫌疑」仅为悬案疑点的客观呈现，非结论；警方「相信还活着」的表述照录但不代为解释依据。",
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
