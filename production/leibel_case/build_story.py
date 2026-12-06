#!/usr/bin/env python3
"""《他写过一本杀人漫画》第三十六期 —— 唯一内容源。

案情：2016 年洛杉矶，图像小说作者杀害未婚妻。
事实见 `FACT_CHECK.md`，凡该文件未列出的细节一律不进脚本。

主创明确要求（2026-12-05）：
- **化名**：受害者称「伊安娜」，不出现真名与真实肖像
- **注意边界**：不拍伤口 / 血迹 / 遗体 / 器官 / 行凶过程 / 婴儿
- **参考图多张**：40 张（C01–C10 人物 + P01–P30 场景），画面丰富
- **人物可有正脸**：本片正脸比例提高到 ~35%（前片仅 15%），但仍为虚构演员式形象
- **画面丰富不血腥**：靠场景层次、光影、生活痕迹，不靠暴力
- **解说生动吸引人**：短句、钩子、悬念推进

    python3 production/leibel_case/build_story.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "他写过一本杀人漫画"
BRANCH = "arena/e09bbf89-desktop-tutorial"
FILM_NAME = "他写过一本杀人漫画_三分钟_带声音.mp4"

# 风格总述：好莱坞西区的冷调夜晚 + 庭审的冷白光，暖色只给「她」与「回忆」。
STYLE = (
    "【STYLE】电影级写实3D动画情景复原，明确标注为非真实历史影像；35mm胶片质感、浅景深、长焦压缩，"
    "参考片式克制冷峻的犯罪纪实氛围；2016年洛杉矶西好莱坞与乌克兰基辅："
    "棕榈与悬铃木的街影、粉墙公寓与铁艺栏杆、百叶窗、地下车库的荧光灯、"
    "斑驳的瓷砖走廊、庭审大厅的冷白高窗、加州的强日照与夜里的霓虹；"
    "整体压暗（平均亮度约七成以下）、绝不过曝、低饱和（饱和度约四分之一）、冷蓝与琥珀双色打底，"
    "暖光只留给人物与回忆；真实人体比例与自然皮肤纹理（毛孔、法令纹、眼袋、油光），"
    "2015–2018年的发型与衣着，人物均为虚构演员式形象、不还原任何真实人物肖像；"
    "每个镜头内部两个动作节拍，真实连续运动（呼吸、眨眼、脚步、百叶窗晃动、风吹棕榈叶、灯光变化），"
    "慢推、慢摇、跟背影、过肩，禁止甩镜与无意义旋转；16:9横屏宽银幕，主体置于三分线，"
    "底部六分之一留作字幕安全区；场景必须带生活痕迹（墙皮、电线、晾衣、旧报纸、地毯压痕），"
    "同一场景不重复超过两镜；所有文字一律后期烧录，AI源片禁止自绘文字。"
)
# 参考图在 2026-12-06 重画过 P06/P14/P18/P28 四张（S06/S14/S18/S28 对应重做）。
# 其余镜头是用旧版参考图生成的，必须把 revision 钉在旧 commit 上，
# 否则 request_hash 会随全局 revision 一起漂移，render 会判定"与已批准分镜不符"。
LEGACY_REFERENCE_REVISION = "0bc5683e77e356ef7d827e191e9cc0255cb7ac84"
REDRAWN_REFERENCE_SHOTS = {6, 14, 18, 28}

NEGATIVE = (
    "【NEGATIVE】卡通，Q版，动漫，夸张表情，过度饱和，过曝，白色天空空镜，文字，水印，字幕，可读文字，"
    "真实姓名，真实肖像，血腥，伤口，遗体，尸体，血液，血迹，刀刃，切割，酷刑，肢解，"
    "行凶过程，武器特写，绳缚，窒息，性相关内容，裸露，暴力过程，婴儿，幼童，"
    "畸形手指，多余肢体，人物面部崩坏，低清晰度，画面闪烁，风格突变，"
    "竖屏构图，黑边，静态图加推拉，幻灯片，拼版，伪招牌，网红脸，恐怖片海报感。"
)

# 角色锚点（虚构演员式形象）。本片正脸比例提高到约 35%。
CHARACTERS = {
    # —— 受害者（化名伊安娜）
    "IANA": "【C01锚点】30岁东欧白人女性，深褐色长卷发垂至肩下，一双深邃的灰绿色眼睛，"
            "浅色衬衫外搭米白针织开衫，淡妆，神情温柔但眼底有疲惫，"
            "乌克兰人特征，自然皮肤纹理与细纹",
    "IANA_SMILE": "【C02锚点】同一名白人女性正面半身，微笑，长发披肩，米白开衫，"
                  "手里端着咖啡杯，背景是失焦的洛杉矶街景，暖阳侧光",
    "IANA_SIDE": "【C03锚点】同一名白人女性侧脸，深褐色长卷发，米白开衫，"
                 "视线望向画外，神情若有所思",
    "IANA_BACK": "【C04锚点】同一名白人女性背影，深褐色长卷发，米白开衫与浅色长裙，"
                 "瘦削的肩线，站在公寓门口",
    # —— 嫌疑人（一律不出现姓名）
    "MAN": "【C05锚点】35岁白人男性，微胖、发际线略后移的深色短发，戴细框眼镜，"
           "浅蓝色衬衫袖子卷起，神态阴郁、下颌绷紧，眼下有明显眼袋，"
           "加拿大裔白人特征，自然皮肤纹理",
    "MAN_SEAT": "【C06锚点】同一名白人男性，坐在凌乱书桌前的正面半身，"
                "细框眼镜，浅蓝衬衫，台灯从侧面打来，脸上半明半暗，眼神偏执",
    "MAN_BACK": "【C07锚点】同一名白人男性背影，浅蓝衬衫，细框眼镜，"
                "站在落地窗前，窗外是洛杉矶夜里的棕榈剪影",
    "MAN_COURT": "【C08锚点】同一名白人男性出庭形象，深藏青西装、白衬衫，"
                 "比先前明显发福，细框眼镜，面无表情直视前方",
    # —— 母亲（化名奥尔加）
    "OLGA": "【C09锚点】58岁东欧白人女性，灰金色短发，深色大衣配围巾，"
            "眼角深刻皱纹，眼睛红肿，神情焦急而倔强，"
            "手里攥着一部旧手机",
    "OLGA_SEAT": "【C10锚点】同一名白人女性，坐在法院长椅上，双手交握放在膝上，"
                 "深色大衣，低头，肩线塌下去",
}
CHARACTER_SEEDS = {
    "IANA": 2016050301, "IANA_SMILE": 2016050301, "IANA_SIDE": 2016050301, "IANA_BACK": 2016050301,
    "MAN": 2016050302, "MAN_SEAT": 2016050302, "MAN_BACK": 2016050302, "MAN_COURT": 2016050302,
    "OLGA": 2016050303, "OLGA_SEAT": 2016050303,
}
CHARACTER_REFERENCE_IDS = {
    "IANA": "C01", "IANA_SMILE": "C02", "IANA_SIDE": "C03", "IANA_BACK": "C04",
    "MAN": "C05", "MAN_SEAT": "C06", "MAN_BACK": "C07", "MAN_COURT": "C08",
    "OLGA": "C09", "OLGA_SEAT": "C10",
}

# duration, narration, visual beat, design references, character roles, camera, sound, color
ROWS = [
    # ---------------- N01 破门（0–30s）----------------
    (6, "洛杉矶，西好莱坞。一扇门，三天没有打开。",
     "清晨的公寓走廊：浅粉墙面、暗红地毯、一排紧闭的房门，尽头的窗户透进一线灰白的光；"
     "走廊灯管有一根在轻微闪烁，地毯上有一道拖拽留下的压痕；镜头贴着地毯极缓向前推",
     "P01", [], "贴地极缓前推", "走廊尽头的水滴声，远处电梯机械声", "冷灰绿，荧光灯微闪"),
    (6, "敲门，没人应。打电话，转语音信箱。",
     "门外的特写：黄铜门牌（无可读数字）、门框上一圈旧的快递贴纸残胶、"
     "门缝下透不出一丝光；一只戴婚戒的手握成拳，抬手又放下；镜头固定，只让阴影移动",
     "P02+C09", ["OLGA"], "固定长镜", "指节叩门三下，鞋底在地毯上蹭动", "走廊冷光，门板暖木色"),
    (6, "伊安娜的母亲从乌克兰飞来，只为了帮忙带孩子。",
     "基辅老公寓的窗边：旧暖气片、窗台上的搪瓷杯、玻璃罐里的干花，"
     "窗外是灰白的雪与苏联式楼群；一名灰金短发的女人把行李箱扣上，抬头看了一眼墙上的全家福（照片背面朝外）",
     "P03+C09", ["OLGA"], "缓推至窗", "行李箱锁扣咔哒，暖气片的细响", "基辅冷白，室内暖褐"),
    (6, "五月三号孩子出生。二十天后，她消失了。",
     "医院走廊与住宅玄关的对照剪辑感：先是走廊尽头的一排塑料椅与地面的水磨石反光，"
     "再切到玄关：一双女式平底鞋歪在门口，鞋头朝里，包挂在钩上，没人动过",
     "P04", [], "缓慢横移", "远处婴儿监护仪的有节奏提示音，随后骤静", "冷白水磨石对暖褐玄关"),
    (6, "警方破门的那一夜，房间里亮着一盏灯。",
     "被撞开的门框：锁舌崩裂，门板上有一处凹痕，门内被一张掀翻的床垫斜斜顶住；"
     "走廊的光从门缝切进黑暗的室内，照亮飘着的灰尘；镜头从门外向门内极缓推进",
     "P05", [], "门外向内极缓推进", "门轴的一声长响，然后是安静", "走廊冷白切入室内暗褐"),

    # ---------------- N02 她是谁（30–60s）----------------
    (6, "她叫伊安娜。基辅人，一九八六年生。",
     "基辅的夏末街景：栗树成荫的坡道、晾在阳台上的白床单、老式无轨电车的电线，"
     "一名年轻女性的背影提着布袋走上坡；画面完整铺满 16:9 画幅，上下边缘不留任何黑边；"
     "镜头跟背影缓缓上移",
     "P06", [], "跟背影上移", "电车集电杆的摩擦声，风吹床单", "暖褐与橄榄绿"),
    (6, "她念完法学院，在税务局做检察官，专办逃税案。",
     "办公室内景：96 年的东欧办公室，绿色台灯、成堆的牛皮纸卷宗、"
     "打字机与贴在墙上的手写表格（无可读文字）；一名女性侧脸翻着卷宗，指尖划过纸页；镜头过肩缓推",
     "P07+C03", ["IANA_SIDE"], "过肩缓推", "纸页翻动，打字机被推开", "暖黄台灯，暗部厚"),
    (6, "二十八岁那年，她把一切留在了身后，去洛杉矶。",
     "机场到达大厅：大玻璃外的加州强光过曝成一片白，行李转盘在转，"
     "一名女性拖着两个大箱子走出闸口，抬头看指示牌（牌面抽象，无可读文字）；镜头低角度跟拍",
     "P08+C02", ["IANA_SMILE"], "低角度跟拍", "行李轮子碾过地砖，远处的广播模糊", "强光逆光，边缘发白"),
    (6, "伊安娜做模特，也做翻译。她想在这里有个家。",
     "摄影棚的侧逆光：柔光箱、反光板、化妆台上的刷子与卷发棒，一面落地镜；"
     "镜中的女性正在别耳环，神情专注；镜头从镜外缓缓推近镜面",
     "P09+C01", ["IANA"], "向镜面缓推", "化妆刷的细响，远处快门", "暖白柔光，背景压暗"),
    (6, "二〇一五年，她遇见了一个安静的男人。",
     "洛杉矶派对的一角：露台、串灯、手里端着的酒杯、烟雾在灯下成柱；"
     "一名男性坐在角落的单人沙发里，低着头看手机，与周围的人隔开；镜头从他背后横移绕过",
     "P10+C05", ["MAN"], "背后横移绕行", "人声模糊成一片，冰块碰杯", "琥珀暖光对深蓝夜空"),

    # ---------------- N03 他是谁（60–90s）----------------
    (6, "他生在加拿大最有钱的家庭。父亲盖了半个多伦多。",
     "多伦多北郊的雪后果园式宅邸：车道、铁门、修剪过的松篱，一辆深色轿车停在门口，"
     "车窗里映出枯树；画面中空无一人；镜头高机位缓摇，雪地在灰天下一片惨白",
     "P11", [], "高机位缓摇", "风穿过松枝，远处铲雪车", "雪白对深绿，冷极"),
    (6, "他在好莱坞写剧本、拍电影，还出过一本漫画。",
     "书房的夜：打字机、摊开的速写本、贴满便签的白板（便签抽象无可读字）、"
     "墙上钉着几张分镜草图（线条抽象）；一盏台灯把桌面照成孤岛；镜头缓慢升起俯拍",
     "P12+C06", ["MAN_SEAT"], "缓慢升起俯拍", "笔尖刮纸，键盘停顿", "暖黄灯泡对冷蓝窗"),
    (6, "书里写着一种死法：割喉，倒吊放干。",
     "极近的桌面特写：一本硬壳漫画摊开，纸张泛黄，画面被刻意虚焦与裁切，"
     "只留版面的黑白色块与分格线（无具体图像、无可读文字）；一只手按在书脊上；镜头俯拍极缓推进",
     "P13", [], "俯拍极缓推进", "书页被压平的轻响，指节碰桌面", "暖褐纸张，周围全黑"),
    (6, "但那几年，他真正上瘾的，是赌桌。",
     "深夜赌场门口的空镜：湿柏油、霓虹反光在水洼里碎成一片、"
     "旋转门里透出的光带、无人的人行道、远处一辆车的尾灯慢慢远去；镜头长焦压缩，隔着热浪",
     "P14", [], "长焦压缩", "远处车流，打火机一声", "霓虹冷紫对柏油黑"),
    (6, "钱没了，控制欲涨了。他不许伊安娜出门。",
     "公寓内景：地毯被反复踩出的痕迹、茶几上摊开的单据（抽象）、"
     "半拉的百叶窗把光切成横条；一名女性背影站在窗边，手指搭在窗框上；镜头从门缝向内看",
     "P15+C04", ["IANA_BACK"], "门缝视角缓推", "百叶窗叶片轻碰，空调低鸣", "横条冷光，暗部极深"),

    # ---------------- N04 那本书（90–120s）----------------
    (6, "孩子出生之后，他恨上了这个孩子。",
     "婴儿房门口的一角：只拍到半开的门、门内的夜灯、地上一只鞋、"
     "墙上贴着的卡通贴纸（抽象，无字形）；镜头停住，不进房间",
     "P16", [], "止步长镜", "夜灯的电流声，远处婴儿的呼吸（极轻）", "暖夜灯对走廊冷光"),
    (6, "他嫉妒伊安娜把注意力，全给了这个孩子。",
     "客厅夜：沙发上的凹陷、茶几上的酒杯与打翻的烟灰缸、"
     "电视未关的蓝光映在天花板上；一名男性正面半身坐在沙发边缘，双手撑在膝上；镜头缓慢环绕",
     "P17+C05", ["MAN"], "缓慢环绕", "电视雪花噪点，冰块融化", "电视蓝光对暖褐家具"),
    (6, "案发那天清晨，她只给母亲发了一条短信。",
     "黑暗中的手机屏幕极近特写：屏幕亮着，但界面完全虚焦，"
     "只剩几条横向的柔光带与一片冷蓝辉光，任何图标与文字都不可辨认；"
     "一只手在屏幕上方停住；镜头俯拍极缓推近",
     "P18", [], "俯拍极缓推近", "手机震动一次，随后静音", "冷蓝屏光，周围全暗"),
    (6, "五月二十五号，有人在楼下等一个不会下来的人。",
     "公寓楼下的人行道：棕榈的影子被路灯拉得极长，铁艺门、门铃面板（无按钮标识）、"
     "一名灰金短发女性抬头望着三楼那扇亮着的窗；镜头从她的肩后向上摇",
     "P19+C09", ["OLGA"], "过肩向上摇", "夜风，远处狗吠，门铃无人应答", "钠灯暖橙对夜蓝"),
    (6, "三天里，警员来了两次。第二次，他们撞开了门。",
     "公寓车库与楼梯间：混凝土台阶、墙上的消防管道、地下车库的荧光灯管，"
     "两名制服警员的背影快步上楼，手电光在墙上扫过；镜头跟背影向上摇",
     "P20", [], "跟背影向上摇", "脚步回响，对讲机电流杂音", "车库荧光冷白，水泥灰"),

    # ---------------- N05 审判（120–150s）----------------
    (6, "房间里发生的事，法庭后来用了一个词：酷刑。",
     "空荡的法庭内部：高窗、木制法槌、旁听席的深色木椅一排排空着，"
     "只有光柱里的灰尘在动；一名法警的背影站在门内；镜头固定，只让尘埃浮动",
     "P21", [], "固定长镜", "法槌一声，余音被吸走", "冷白高窗光，暗部极黑"),
    (6, "检方说，他是照着那本漫画做的。连细节都对得上。",
     "证物台：透明证物袋并排摆放，里面是折叠的床单与一只鞋（袋内无可辨内容物），"
     "旁边立着编号牌（无可读数字）；一双手戴着手套把袋子摆正；镜头俯拍横移",
     "P22", [], "俯拍横移", "塑料袋摩擦，桌面被拖动", "冷白无反光，背景全黑"),
    (6, "辩护律师说：那本漫画，那个男人既没写也没画。",
     "辩护席：桌面上一摞卷宗与一杯水，一支笔滚到桌沿停住；"
     "一名穿深色套装的女律师侧脸低头翻页；镜头过肩缓推",
     "P23", [], "过肩缓推", "纸页翻动，水杯落桌", "冷灰，侧光"),
    (6, "陪审团用了不到四个小时。三项罪名，全部成立。",
     "陪审团席的空位与法槌座：木栏、麦克风、桌上的一杯水；"
     "十二把椅子空着，椅背的木纹清晰；镜头缓慢横移，最后停在法槌上",
     "P24", [], "缓慢横移停在法槌", "椅子被推开的一声，然后是寂静", "冷白对深棕木"),
    (6, "二〇一八年六月二十六日，终身监禁，不得假释。",
     "宣判后的走廊：冷白灯管、抛光地砖上倒映着两个走远的背影；"
     "一名穿藏青西装、明显发福的男性背影被法警带向走廊尽头；镜头固定，看他走远",
     "P25+C08", ["MAN_COURT"], "固定远观", "皮鞋踏过地砖，门在远处合上", "冷白灯管，长影"),

    # ---------------- N06 余波（150–180s）----------------
    (6, "法官说，这个案子的残忍，无法想象。",
     "法官席的空镜：高背椅、桌面上的卷宗与一副老花镜，"
     "背后的墙上是一枚无字的金属徽章；镜头极缓推近那副老花镜",
     "P26", [], "极缓推近", "空调低鸣，纸页被风翻动", "冷白，深棕，庄严"),
    (6, "她母亲在法庭上只说了一句：这个怪物，毁了我们一家。",
     "法院长椅：一名灰金短发的女性坐着，双手交握放在膝上，"
     "深色大衣，肩膀塌下去；镜头从侧后方极缓推近她的侧脸",
     "P27+C10", ["OLGA_SEAT"], "侧后方极缓推近", "人群走远的脚步，抽纸巾的声音", "冷灰，一束顶光"),
    (6, "孩子最后跟着外婆，回了乌克兰。",
     "基辅的冬天：老楼的院子、积雪、晾在栏杆上的深色衣物、"
     "一扇亮着暖黄灯的窗；院子空无一人；镜头从院子向上摇到那扇窗",
     "P28", [], "向上摇至窗", "风，远处教堂钟声一次", "雪白对暖黄窗，冷极"),
    (6, "那本漫画再版过一次。现在，它成了证物。",
     "书架的横移：一排排书脊（无可读文字），最右边空出一个位置，"
     "积着一层灰；镜头沿书架横移，停在那个空位上",
     "P29", [], "沿书架横移停下", "灰尘落在木板上，极静", "暖褐书脊，冷调暗部"),
    (6, "他写下的那个故事，最后写进了自己的判决书。",
     "庭审记录本与钢笔的特写：纸面写满无法辨读的手写体，"
     "一支钢笔横放在纸上，笔尖还沾着墨；镜头极缓推进到纸面纹理",
     "P30", [], "极缓推进", "钢笔落在纸上的轻响", "暖白纸面对冷灰背景"),
]

# 章节边界：六章，每章 30 秒、5 镜。
CHAPTER_BOUNDS = [
    (0, 30, "一扇没开的门"),
    (30, 60, "从基辅到洛杉矶"),
    (60, 90, "那本漫画"),
    (90, 120, "五月"),
    (120, 150, "六天审判"),
    (150, 180, "判决之后"),
]

# 钩子大字：白字黑边、居中偏下（MarginV=275），每条严格 2 秒。
HOOKS = [
    {"id": "H1", "start": 0.0, "end": 2.0, "text": "门三天没开", "style": "big_white_black_outline"},
    {"id": "H2", "start": 12.0, "end": 14.0, "text": "她消失了", "style": "big_white_black_outline"},
    {"id": "H3", "start": 22.0, "end": 24.0, "text": "他就在里面", "style": "big_white_black_outline"},
    {"id": "H4", "start": 42.0, "end": 44.0, "text": "她本是检察官", "style": "big_white_black_outline"},
    {"id": "H5", "start": 66.0, "end": 68.0, "text": "他写过一本漫画", "style": "big_white_black_outline"},
    {"id": "H6", "start": 84.0, "end": 86.0, "text": "割喉，倒吊，放干", "style": "big_white_black_outline"},
    {"id": "H7", "start": 108.0, "end": 110.0, "text": "罪名：酷刑", "style": "big_white_black_outline"},
    {"id": "H8", "start": 138.0, "end": 140.0, "text": "不到四小时", "style": "big_white_black_outline"},
    {"id": "H9", "start": 162.0, "end": 164.0, "text": "终身，不得假释", "style": "big_white_black_outline"},
    {"id": "CTA", "start": 174.0, "end": 176.0, "text": "虚构与现实，谁能分清？", "style": "big_white_black_outline"},
]

# 金色注释：MarginV=200，只补可核实事实。
EXPLAINERS = [
    {"start": 2.1, "end": 5.9, "text": "2016年5月·洛杉矶西好莱坞", "color": "gold"},
    {"start": 8.1, "end": 11.9, "text": "母亲奥尔加（化名）·从基辅赶来", "color": "gold"},
    {"start": 14.1, "end": 17.9, "text": "外孙女于2016年5月3日出生", "color": "gold"},
    {"start": 20.1, "end": 23.9, "text": "2016年5月26日·警方破门", "color": "gold"},
    {"start": 32.1, "end": 35.9, "text": "1986年生于乌克兰基辅", "color": "gold"},
    {"start": 38.1, "end": 41.9, "text": "法学学位·曾在税务系统任检察官", "color": "gold"},
    {"start": 44.1, "end": 47.9, "text": "2014年移民美国", "color": "gold"},
    {"start": 62.1, "end": 65.9, "text": "父亲为加拿大地产商·1976年奥运帆船选手", "color": "gold"},
    {"start": 68.1, "end": 71.9, "text": "2010年出版图像小说《Syndrome》", "color": "gold"},
    {"start": 96.1, "end": 99.9, "text": "检方认定动机：嫉妒新生儿", "color": "gold"},
    {"start": 122.1, "end": 125.9, "text": "罪名：一级谋杀·酷刑·加重伤害", "color": "gold"},
    {"start": 128.1, "end": 131.9, "text": "辩方主张：他既未撰写也未绘制该书", "color": "gold"},
    {"start": 140.1, "end": 143.9, "text": "2018年6月20日定罪", "color": "gold"},
    {"start": 146.1, "end": 149.9, "text": "2018年6月26日宣判", "color": "gold"},
    {"start": 152.1, "end": 155.9, "text": "主审法官：马克·温德姆", "color": "gold"},
    {"start": 164.1, "end": 167.9, "text": "女儿监护权归外婆", "color": "gold"},
    {"start": 170.1, "end": 173.9, "text": "本案细节均来自公开庭审报道", "color": "gold"},
]

# 关键词金色高亮（旁白里需要强调的词）
HIGHLIGHT_PHRASES = [
    "三天没有打开", "转语音信箱", "消失了", "酷刑", "终身监禁", "不得假释",
    "全部成立", "照着那本漫画", "证物", "证词",
]

# 40 张参考图：C01–C10 人物、P01–P30 场景。
REFERENCE_DESIGNS = {
    "characters": [
        {"id": "C01", "subject": "伊安娜正面（深褐长卷发/米白开衫）"},
        {"id": "C02", "subject": "伊安娜微笑半身（持咖啡杯/暖阳侧光）"},
        {"id": "C03", "subject": "伊安娜侧脸"},
        {"id": "C04", "subject": "伊安娜背影（公寓门口）"},
        {"id": "C05", "subject": "嫌疑人正面（细框眼镜/浅蓝衬衫）"},
        {"id": "C06", "subject": "嫌疑人坐书桌前（台灯半明半暗）"},
        {"id": "C07", "subject": "嫌疑人背影（落地窗前）"},
        {"id": "C08", "subject": "嫌疑人出庭（藏青西装/发福）"},
        {"id": "C09", "subject": "母亲奥尔加（灰金短发/深色大衣）"},
        {"id": "C10", "subject": "母亲坐在法院长椅"},
    ],
    "scenes": [
        {"id": "P01", "subject": "公寓走廊，粉墙暗红地毯"},
        {"id": "P02", "subject": "紧闭的公寓门与门框"},
        {"id": "P03", "subject": "基辅老公寓窗边与暖气片"},
        {"id": "P04", "subject": "医院走廊与住宅玄关（对照）"},
        {"id": "P05", "subject": "被撞开的门与斜顶的床垫"},
        {"id": "P06", "subject": "基辅夏末街景，晾着的白床单"},
        {"id": "P07", "subject": "96年东欧办公室，绿台灯与卷宗"},
        {"id": "P08", "subject": "洛杉矶机场到达大厅强光"},
        {"id": "P09", "subject": "摄影棚柔光箱与落地镜"},
        {"id": "P10", "subject": "洛杉矶露台派对，串灯与酒杯"},
        {"id": "P11", "subject": "多伦多雪后宅邸车道"},
        {"id": "P12", "subject": "书房夜，打字机与白板"},
        {"id": "P13", "subject": "摊开的硬壳漫画（版面虚焦）"},
        {"id": "P14", "subject": "赌场外围停车场，霓虹反光"},
        {"id": "P15", "subject": "公寓内景，半拉百叶窗"},
        {"id": "P16", "subject": "婴儿房门口一角（不进房）"},
        {"id": "P17", "subject": "客厅夜，电视蓝光与酒杯"},
        {"id": "P18", "subject": "手机屏幕极近特写"},
        {"id": "P19", "subject": "公寓楼下人行道，棕榈长影"},
        {"id": "P20", "subject": "车库与楼梯间，荧光灯管"},
        {"id": "P21", "subject": "空荡法庭内部，高窗"},
        {"id": "P22", "subject": "证物台与透明证物袋"},
        {"id": "P23", "subject": "辩护席，卷宗与水杯"},
        {"id": "P24", "subject": "陪审团席空椅与法槌座"},
        {"id": "P25", "subject": "宣判后走廊，抛光地砖倒影"},
        {"id": "P26", "subject": "法官席空镜，老花镜与徽章"},
        {"id": "P27", "subject": "法院长椅，顶光"},
        {"id": "P28", "subject": "基辅冬天老楼院子与暖黄窗"},
        {"id": "P29", "subject": "书架横移，最右空出一格"},
        {"id": "P30", "subject": "庭审记录本与钢笔特写"},
    ],
    "note": "参考图需人工审核后写入 reference/approvals.json（含 sha256）。"
            "未批准前 generate.py --validate 会报错，属于设计：先定造型与场景，再烧视频额度。",
}

PRESENTATION_TEXTS = {
    "end_title": "他写过一本杀人漫画",
    "end_subtitle": "2016 – 2018 · 三年后，他照着它动了手",
    "cover_text": "他照着\\n自己写的书\\n杀了一个人",
    "publish_title": "他写过一本杀人漫画，后来书里的事成了真",
    "publish_intro": (
        "2016年5月，洛杉矶西好莱坞。一扇公寓门三天没开，"
        "从乌克兰赶来的母亲在门外一遍遍拨号。"
        "门被撞开的那天，伊安娜三十岁，孩子出生刚满三周。"
        "而那个男人，六年前出过一本漫画，书里写着一种死法——"
        "几年后，检方在法庭上说：那个男人是照着这本书做的。辩方当庭否认。"
        "2018年6月，他被判终身监禁，不得假释。"
        "AI动画情景重现，非真实影像；人物为化名与虚构形象。"
    ),
    "publish_question": "一个人把自己写过的故事，变成了真的——这算预谋，还是疯狂？",
    "hashtags": ["#真实案件", "#案件解说", "#悬疑", "#洛杉矶", "#庭审纪实", "#迷案解码人"],
}


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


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
        if index not in REDRAWN_REFERENCE_SHOTS:
            shots[-1]["reference_revision_override"] = LEGACY_REFERENCE_REVISION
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
        "status": "已交叉核对 LA Times / AP / CBC / People / CBS / National Post（2026-12-05）；未取得判决书原文",
        "as_of": "2026-12-05",
        "legal_note": "2018-06-20 陪审团裁定一级谋杀、酷刑、加重伤害全部成立；"
                      "2018-06-26 判处终身监禁、不得假释。判决已生效，被告在加州服刑。",
        "anonymization": "受害者及家属使用化名；被告全片不出现姓名，称「那个男人」。"
                         "理由：本案含酷刑与性侵指控，受害者幼女仍在世。",
        "sources": [
            {"publisher": "Los Angeles Times", "date": "2018-06-26",
             "url": "https://www.latimes.com/local/lanow/la-me-20180626-blake-leibel-sentencing-20180626-story.html",
             "supports": "判决结果、法官原话、检方「作案蓝本」论点、案发与发现时间线"},
            {"publisher": "AP News", "date": "2018-06-26",
             "url": "https://apnews.com/general-news-631c9602d4ae402ba53f6fa62dba42dc",
             "supports": "罪名、终身监禁、家庭背景、Syndrome 出版信息"},
            {"publisher": "CBC News", "date": "2018-06-26",
             "url": "https://www.cbc.ca/news/canada/toronto/toronto-sentence-blake-leibel-real-estate-california-girlfriend-murder-1.4723560",
             "supports": "父亲背景、判决、辩方观点"},
            {"publisher": "People", "date": "2018-06-26",
             "url": "https://people.com/crime/trust-fund-graphic-novelist-sentenced-to-life-in-prison-for-torturing-fiancee-next-to-baby-daughter/",
             "supports": "母亲证词、检方动机认定、物证"},
            {"publisher": "CBS Los Angeles", "date": "2018-06-20",
             "url": "https://www.cbsnews.com/losangeles/news/weho-man-guilty-girlfriends-gruesome-slaying/",
             "supports": "定罪日期、陪审团评议时长、母亲报警经过"},
            {"publisher": "National Post", "date": "2018-06-26",
             "url": "https://nationalpost.com/news/world/canadian-graphic-novelist-blake-leibel-sentenced-to-life-in-prison-with-no-chance-of-parole",
             "supports": "法官量刑陈述、赔偿金额、女儿去向"},
        ],
        "editorial_cautions": [
            "受害者、母亲、女儿一律使用化名；被告不出现姓名。",
            "YouTube 原视频中「尸体被清理」「外卖订单时间」等细节未见主流媒体交叉证实，本期不采用。",
            "辩方主张「他既未撰写也未绘制《Syndrome》」必须在片中提及，不可只呈现检方版本。",
            "行凶过程不展示：不出现伤口、血迹、遗体、器官、刀刃、施暴动作、婴儿。",
            "「酷刑」为法庭认定的罪名（torture），可直接引用；具体手法一律不描述。",
            "受害者职业表述采用「法学学位，曾在税务系统任检察官」，与 LA Times 一致。",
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
