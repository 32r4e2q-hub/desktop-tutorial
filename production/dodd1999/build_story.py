#!/usr/bin/env python3
"""第三十四期《澳洲海莉案：一枚耳环，二十二年》——本片唯一内容源。

改解说 / 改镜头 / 改钩子 / 改注释 / 改发布文案，全部改在这个文件里，然后：
    python3 production/dodd1999/build_story.py     # 写出 story.json / screenplay.md / 抖音脚本.md / 抖音发布文案.md
    python3 production/dodd1999/preflight.py        # 离线硬闸
    python3 production/dodd1999/generate.py --validate --clips-only
生成物禁止手改（preflight 会用 git diff 抓出来重建）。

事实口径与红线见 FACT_CHECK.md；解说里的每个日期、数字都能在那张时间线里对上。
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "澳洲海莉案：一枚耳环，二十二年"
BRANCH = "arena/0dca6842-desktop-tutorial"
FILM_NAME = "澳洲海莉案_一枚耳环，二十二年_三分钟_带声音.mp4"

# 全片统一的画面风格前缀（第 1 位拼接）。参与全部 Agnes 镜头的 request_hash：
# 开工后改一个字 = 30 镜全部重做。后半句是流水线规则（虚构演员、无可读文字、连续运动、
# 16:9、底部字幕安全区），别删。
STYLE = (
    "【STYLE】照片级写实真人电影画面，澳洲西澳大利亚州小麦带：一望无际的干燥麦茬地、"
    "赭红色土路肩、被太阳晒白的柏油路、路边成排枯瘦的桉树、铁丝网围栏与锈掉的邮箱、"
    "木结构农舍与铁皮棚屋、小得只有一根加油枪的路边加油站、珀斯市区灰白的法院石材、"
    "实验室里冷白的化验台与封存纸袋；九〇年代末的澳洲乡村与二〇一〇年代的鉴定室两种质感并存；"
    "35毫米胶片质感与明显颗粒、浅景深、纪录片式克制推轨与手持轻晃，真实电影摄影曝光，"
    "色彩低饱和偏土黄与冷灰；正午的硬光与屋内荧光的冷白对立；单一连续镜头，"
    "photorealistic live-action cinematic film, 35mm, natural skin texture, Australian true-crime drama grade. "
    "人物一律虚构演员式背影、侧影或手部局部，不还原任何真实人物肖像；"
    "未成年人绝不以人像出现；画面内无任何可读文字或招牌，16:9横屏，底部预留干净字幕安全区。"
)
NEGATIVE = (
    "【NEGATIVE】卡通，Q版，动漫，夸张表情，过度饱和，文字，水印，字幕，可读文字，真实姓名，真实肖像，"
    "血腥，伤口，遗体，尸体，白骨，烧焦痕迹，绑缚，胶带封口，性相关内容，未成年人的面部，"
    "武器，刀，枪，血迹，畸形手指，多余肢体，人物面部崩坏，低清晰度，画面闪烁，风格突变，"
    "竖屏构图，黑边，静态图加推拉，幻灯片，拼版，伪招牌，澳洲原住民旗帜。"
)

# 角色锚点：generate.py 会把锚点原文拼到对应镜头的提示词中。
# 每一个都是虚构演员式形象，只给背影 / 手部 / 侧影。
CHARACTERS: dict[str, str] = {
    "OFFENDER_BACK": "【C01锚点】虚构演员式澳洲白人男性背影与柔化侧影，一九九九年约四十三岁，"
                     "身形壮实、灰褐色短发、晒黑的颈背，穿旧格子衬衫与工装裤，站在乡间加油站与皮卡旁，"
                     "只见背影与肩膀，不还原真实人物肖像",
    "OFFENDER_HANDS": "【C02锚点】虚构演员式成年男性双手局部，指节粗糙、指甲缝里有土，"
                      "搭在皮卡方向盘与挡把上，只见手部不见面孔，不还原真实人物肖像",
    "MOTHER_BACK": "【C03锚点】虚构演员式澳洲白人中年女性背影，一九九九年的厨房里，"
                   "深色开衫、头发随手扎起，坐在木桌前的电话旁，只见背影与后颈，不还原真实人物肖像",
    "FORENSIC_HANDS": "【C04锚点】虚构演员式成年人双手局部，戴白色乳胶手套，"
                      "在化验台上握着镊子与封存纸袋，只见手部不见面孔",
    "HITCHHIKER_BACK": "【C05锚点】虚构演员式澳洲年轻女性背影，二〇〇七年，"
                       "浅色T恤、牛仔裤、脚边放着一只帆布包，站在荒路的路肩上，只见背影与肩膀，"
                       "不还原真实人物肖像",
}
CHARACTER_SEEDS: dict[str, int] = {
    "OFFENDER_BACK": 19990729,
    "OFFENDER_HANDS": 19990730,
    "MOTHER_BACK": 19990731,
    "FORENSIC_HANDS": 20130905,
    "HITCHHIKER_BACK": 20070101,
}

# 角色代号 → 已批准参考图资产编号（与 reference/approvals.json 的键一致）。
CHARACTER_REFERENCE_IDS: dict[str, str] = {
    "OFFENDER_BACK": "C01",
    "OFFENDER_HANDS": "C02",
    "MOTHER_BACK": "C03",
    "FORENSIC_HANDS": "C04",
    "HITCHHIKER_BACK": "C05",
}

# duration, narration, visual beat, design references, character roles, camera, sound, color
# 每个镜头只有一个空间、一个视点、一个动作——2026-12-01 第三十三期的教训：把时间推进、
# 多个动作、多个空间塞进同一支 6 秒镜头时，模型会中途换场景。
ROWS = [
    # ---------------- 第一章 路肩上的一小时（0–30）----------------
    (6, "一九九九年七月二十九日，西澳小麦带的公路边，正午刚过。",
     "干燥的乡间柏油路，从画面下沿一直伸向远处的枯麦茬地，路肩是赭红色的碎石与成排枯草；"
     "被太阳晒白的路面上有一小块被踩乱的浮土，路边一根木桩上缠着一段生锈的铁丝网，"
     "远处的桉树被热浪压得微微抖动。全镜只看这一段路肩，不换场景、不出现人物。",
     "P01", [], "低机位固定，热浪让远处的树线轻微抖动", "热风、远处的蝉鸣、干草摩擦", "正午硬光、土黄与灰白"),

    (6, "十七岁的海莉把背包放在脚边，一个人站在路肩上等着搭车。",
     "同一段路肩的近景：一只洗旧的帆布背包被放在碎石地上，背包前袋开着，旁边散着一张小纸片与一只水壶；"
     "画面里只有背包、水壶与地上的影子，人的身体始终在画面之外。全镜不离开这块路肩。",
     "P01", [], "微距贴地固定，只做极慢的推近", "布料摩擦、碎石轻响、热风", "正午硬光、极低饱和"),

    (6, "她已经走了半个多小时，太阳把路面晒得发白，没有一辆车肯停。",
     "乡道的中远景：一条笔直的双车道延伸出去，路面被晒出油亮的光，两侧是铁丝网与干草，"
     "远处一小片树丛，路的尽头在热浪里化开。全镜只看这条路，没有车、没有人物。",
     "P02", [], "长焦压缩，路面在热浪里缓慢晃动", "热风、远处一只乌鸦的叫声", "蒸腾的热浪、灰黄"),

    (6, "十一点四十，路过的司机最后一次看见海莉；之后，再没有人见过她。",
     "路肩上一处被踩过的浮土特写：碎石被压出浅浅的脚印形状，旁边落着一小截干草，"
     "阴影在几分钟里慢慢变短，画面里没有任何人物与车辆。全镜固定在这一小块地面上。",
     "P01", [], "俯拍固定，只有光与影在浮土上缓慢移动", "极轻的风声、远处铁丝网的颤响", "硬光、土黄"),

    (6, "差不多同一时间，一辆深色皮卡从岔路口拐上来，从她身边开了过去。",
     "岔路口的固定画面：一条土路汇入柏油路，路口中央有被车轮压出的两道干裂车辙，"
     "路边的草被压伏，远处农舍的铁皮屋顶在反光。全镜只看这个岔路口，不出现车辆本体。",
     "P02", [], "中景固定，只有热浪与草叶在动", "引擎的闷响从画外掠过、扬起的尘土", "正午硬光、尘土色"),

    # ---------------- 第二章 十四年（30–60）----------------
    (6, "第二天，家里报了警；此后十四年，这个案子没有任何进展。",
     "农舍厨房的固定画面：木质台面上放着一部老式按键电话与一本摊开的记事簿，"
     "窗外是刺眼的白光，窗台上的植物边缘枯了。全镜停在这张台面上，不出现人物。",
     "P03", ["MOTHER_BACK"], "固定机位，焦点落在电话上", "老式电话的静、虫鸣", "室内冷调、窗外过曝"),

    (6, "八月二日，同伴凭记忆，把海莉失踪那天戴的耳环画了下来。",
     "木桌的俯拍特写：一张白纸上用铅笔勾勒出一只安卡形耳环的轮廓，旁边是被削短的铅笔与橡皮屑，"
     "纸角有一道折痕。全镜只看这张纸与这支笔，不出现手以外的身体。",
     "P04", [], "俯拍固定，只做极慢的推近", "铅笔在纸上的轻响、静下来的房间", "台灯暖白、纸的米黄"),

    (6, "那副耳环是失踪前两天刚买的，店里最后剩的一对，她买走了。",
     "小镇杂货铺的柜台特写：玻璃柜里摆着一排廉价饰品，挂钩上垂着几只形状相似的小耳环，"
     "柜台的木边被磨得发亮，一盏顶灯在玻璃上留下一条长高光。全镜只看这排饰品与柜台。",
     "P05", [], "微距固定，焦点在玻璃与挂钩之间轻微游移", "店里的旧空调声、玻璃轻碰", "顶灯冷白、木头暖褐"),

    (6, "十四年里，警方排查过上百名嫌疑人，一个都对不上，线索全断了。",
     "警局会议室的墙面：一块贴满照片与地图的软木板，照片全部只拍到背面，"
     "旁边钉着一张被反复折叠又摊开的区域地图，红色的线沿着公路画出去。全镜只看这块板，不出现人物。",
     "P06", [], "固定机位，缓慢横移掠过软木板", "荧光灯的嗡声、远处打印机", "荧光冷白、软木暖褐"),

    (6, "二零一三年，死因裁判官决定开庭；十四年前的旧证物，被重新打开。",
     "证物储藏室：一整排金属货架，纸箱上贴着空白标签，靠墙的桌上摊着几只封存纸袋与一卷封条；"
     "一盏感应灯在画面顶端亮着，走廊的光从门缝切进来。全镜只看这排货架，不出现人物。",
     "P07", [], "从货架间缓慢推轨向前，浅景深", "储藏室的回响、纸袋的窸窣", "荧光冷白、旧纸黄"),

    # ---------------- 第三章 一枚耳环（60–90）----------------
    (6, "法医从证物袋里取出那张座套，铺在化验台上，一寸一寸地检查。",
     "化验台的固定画面：一张灰蓝色的汽车座套被平铺在不锈钢台面上，褶皱里还留着干掉的泥土，"
     "台面边缘摆着一只打开的牛皮纸物证袋与一副白手套。全镜只看这张座套与台面。",
     "P08", ["FORENSIC_HANDS"], "俯拍固定，缓慢推近座套的褶皱", "物证袋的纸响、实验室的排风", "冷白、灰蓝"),

    (6, "十四年没人动过的缝线褶皱里，卡着一枚谁也没看见的耳环。",
     "座套织物纤维的微距特写：一枚小巧的安卡形耳环卡在缝线的夹角里，中间嵌着一颗蓝石，"
     "挂钩的末端被压弯，周围的布面上有干裂的泥点。全镜锁在这一小块织物上，焦点只做一次轻移。",
     "P08", [], "微距固定，焦点从缝线移到耳环上的蓝石", "镊子轻碰、呼吸声都很轻", "冷白、蓝石的一点亮"),

    (6, "安卡形、蓝色石头、弯掉的挂钩——和那幅铅笔画一模一样。",
     "两张纸并排的俯拍：左边是铅笔画的耳环图样，右边是耳环被放在白纸上的照片式呈现，"
     "两者形状被摆在同一个视野里，纸面有轻微的反光。全镜固定在这一组并置上，不出现人物。",
     "P04", [], "俯拍固定，缓慢推近两者的对比", "纸页摩擦、台灯电流的细响", "台灯暖白、纸的米黄"),

    (6, "同一辆车的脚垫上，警方还吸出了一根十八毫米长的黑色头发。",
     "另一只物证袋的微距特写：一只封口透明袋里放着一小截黑色发丝，袋口的封条压着空白标签，"
     "台灯的光在塑料表面拉出高光。全镜只看这只袋子与发丝。",
     "P09", [], "微距固定，焦点落在发丝上", "塑料袋的脆响、排风", "冷白、塑料反光"),

    (6, "这根头发被送去三个国家的实验室，检测整整走了三个月才出结果。",
     "实验室走廊的固定画面：一扇带观察窗的门，门内是冷白的光，走廊尽头的推车上放着两只标了记号的箱子，"
     "地面打过蜡、反着灯。全镜只看这条走廊与那两只箱子，不出现人物。",
     "P10", [], "沿走廊缓慢后拉，浅景深", "推车轮子、远处的门禁声", "走廊冷白"),

    # ---------------- 第四章 昆士兰（90–120）----------------
    (6, "线索引向沃克：他正在昆士兰服刑，而海莉的耳环，就卡在他的车里。",
     "昆士兰监狱外墙的固定画面：高高的混凝土墙被雨水冲出深色竖痕，墙头一圈蛇腹铁丝网，"
     "墙根一小片积水，天色压得很低。全镜只看这一段墙，不出现人物。",
     "P11", [], "从墙根低机位缓慢上摇到铁丝网", "风、铁丝网的轻响", "阴天冷灰"),

    (6, "二〇〇七年，昆士兰北部的荒路上，一名三十一岁的女子在路边搭车。",
     "荒路路肩的固定画面：一条被晒裂的土路通向远处，路肩上的草被压出一道空位，"
     "地上一只空的塑料水瓶与一道轮胎印。全镜只看这段路肩，不出现人物与车辆。",
     "P12", ["HITCHHIKER_BACK"], "中景固定，只有热浪与草叶抖动", "热风、远处的货车", "正午强光、红土"),

    (6, "凌晨一点，沃克在荒路上停车，说可以捎那名女子一段，掉头回了住处。",
     "木屋外墙与纱门的固定画面：纱门被推开一道缝，门内的走廊黑着，门口的木台阶被踩出磨损的弧线，"
     "檐下挂着一只用旧的搪瓷盆。全镜只看这扇门与这级台阶，不出现人物。",
     "P13", [], "低机位固定，只有纱门在风里轻轻晃", "纱门弹回的响声、远处的鸟", "阴天、木头冷褐"),

    (6, "第二天一早，那名女子逃了出来，跑到邻居家报警，活了下来。",
     "证物袋与笔录纸的俯拍：一只透明袋里放着一枚普通的小耳环，旁边是一叠打了字的笔录纸，"
     "纸上的字在焦点之外、只有成行的灰影。全镜只看袋子与纸的行距，不出现可读文字。",
     "P09", [], "俯拍固定，焦点落在耳环上", "纸页翻动、笔尖停顿", "冷白、纸的灰白"),

    (6, "她在庭上说，沃克要走了她一只耳环；检方说，那是他的战利品。",
     "审讯室的固定画面：一张金属桌子、对面一把空着的椅子，墙角一台老式录音机，"
     "头顶只有一盏灯，桌面反出一块硬光。全镜只看这张桌子与那把空椅子，不出现人物。",
     "P14", [], "固定机位，焦点落在录音机与桌面之间", "录音机的底噪、椅脚的摩擦", "吊灯硬光、墙面冷绿"),

    # ---------------- 第五章 两度受审（120–150）----------------
    (6, "沃克为这起案子坐了十二年牢；二零一五年十二月，被引渡回珀斯受审。",
     "珀斯机场到达廊桥的固定画面：一条空着的自动步道、玻璃墙外的灰白天空，"
     "地砖上拖着长廊灯的长条反光，尽头一扇通往大厅的自动门。全镜只看这条廊桥，不出现人物。",
     "P15", [], "沿廊桥缓慢推轨向前，浅景深", "自动步道的低频、远处广播的回响", "冷白、玻璃反光"),

    (6, "二〇一八年一月，独任法官裁定沃克谋杀罪成，判他终身监禁。",
     "法院庭审厅的固定画面：深色木质的法官席与围栏，桌上搁着一只木槌与一本合着的卷宗，"
     "旁听席的木椅一排排空着，高窗把光切成几道。全镜只看这个空庭审厅，不出现人物。",
     "P16", [], "从旁听席越过栏杆长焦拍，静止", "庭审厅的回声、纸页", "木质暖褐、高窗冷光"),

    (6, "两年后，上诉法院以一处法律错误推翻定罪，案子发回重审。",
     "上诉法院的走廊：深色木饰面墙、黄铜壁灯、磨亮的水磨石地面，一辆装满卷宗的金属推车停在半路，"
     "文件堆得歪斜，走廊尽头是高大的窗。全镜只看这条走廊与推车，不出现人物。",
     "P17", [], "固定机位，缓慢横移掠过推车", "车轮轻响、黄铜壁灯的电流声", "黄铜暖光、石地冷灰"),

    (6, "二〇二一年重审：控方说，沃克装作好心捎她一程，为的是侵犯她。",
     "陪审席的固定画面：一整排深色木椅与桌面上摊开的笔记本，笔搁在纸边，"
     "杯子里的水只剩一半，侧面的窗透进一层白光。全镜只看这排座位与桌面，不出现人物。",
     "P16", [], "固定机位，浅景深，只有窗光缓慢移动", "空调、椅子轻微的吱声", "冷白、木褐"),

    (6, "陪审团讨论了十一小时半，裁定：谋杀罪名不成立，误杀罪名成立。",
     "合议室门外的固定画面：一条铺着旧地毯的走廊，尽头一扇木门上有一块磨砂玻璃，"
     "门缝下面漏出一条白光，墙上的挂钟指针在走。全镜只看这扇门与这条走廊，不出现人物。",
     "P17", [], "固定机位，只有挂钟的指针在动", "走廊的静、远处电梯铃", "冷白、地毯的暗红"),

    # ---------------- 第六章 没有遗体（150–180）----------------
    (6, "法官认定，海莉死在沃克那一次袭击里；四月，判沃克十八年。",
     "判决书与法槌的俯拍特写：桌上摊着一本厚厚的判决书，页边贴着几张标签，旁边是木槌与一杯水，"
     "台灯的光压在纸面上，字迹成行但不可读。全镜只看这张桌面。",
     "P18", [], "俯拍固定，缓慢推近判决书的页边", "纸页、法槌搁下的闷响", "台灯暖白"),

    (6, "海莉母亲推动的「没有遗体，不予假释」，二〇一八年成了法律。",
     "州议会大厦的外景固定画面：一排浅色石柱与台阶，正午的光从上方落下，"
     "柱子投下的影子整齐地横在石面上，台阶上只有零星落叶。全镜只看这排石柱与台阶，不出现人物。",
     "P19", [], "低机位固定仰拍石柱与台阶", "风、远处的车流", "正午硬光、石白"),

    (6, "二〇二三年，沃克最后一次上诉被驳回；他至今否认杀了海莉。",
     "法院档案室的固定画面：一排排可移动的密集档案柜，其中一列被摇开一道缝，"
     "柜内的卷宗按编号排到尽头，顶灯把铁轨照出一条亮线。全镜只看这列档案柜。",
     "P20", [], "沿铁轨缓慢推轨向前", "柜体的金属摩擦、灯管嗡声", "荧光冷白、铁灰"),

    (6, "二十二年过去了，海莉的遗体还是没有找到，她一直没有回家。",
     "夜里的那段乡道：与开场同一条路，钠灯把沥青照出一小片橙黄，路边木桩上的铁丝网反着光，"
     "路的尽头是黑下去的树线，远处只有一盏路灯。全镜只看这条路，缓慢后拉。",
     "P02", [], "与开场同机位，缓慢后拉，环境保持微动", "夜风、钠灯的电流声、远处狗吠", "钠灯橙黄对夜色冷蓝"),

    (6, "一枚耳环钉住了沃克，却换不来一个地址——你觉得，这样够吗？",
     "证物室外的走廊尽头：一扇关着的铁门，门上一块磨砂小窗透出冷白的光，"
     "地面打过蜡、映出门的轮廓，走廊两侧的灯一盏亮一盏灭。全镜只看这扇门，画面几乎静止。",
     "P20", [], "固定机位，构图不动，只有灯光轻微呼吸", "灯管的嗡声、极远的关门声", "冷白、铁门灰"),
]

# 章节边界（start 秒, end 秒, 章名）。章内镜头自动归章。
CHAPTER_BOUNDS = [
    (0, 30, "第一章 路肩上的一小时"),
    (30, 60, "第二章 十四年"),
    (60, 90, "第三章 一枚耳环"),
    (90, 120, "第四章 昆士兰"),
    (120, 150, "第五章 两度受审"),
    (150, 180, "第六章 没有遗体"),
]

SEED_OVERRIDES: dict[int, int] = {
    # 个别镜头对种子重新抽样时登记：3: 20261020,
}

# 钩子大字（白字黑边、居中偏下 MarginV=275、每条严格 2 秒）。
# 节奏硬指标：≥24 条、相邻空档 ≤8 秒、最后 8 秒必须有钩子、H1–H9 必须齐。
HOOKS = [
    {"id": "H1", "start": 0.4, "end": 2.4, "text": "一九九九年·西澳", "style": "big_white_black_outline"},
    {"id": "H2", "start": 6.4, "end": 8.4, "text": "十七岁·路边搭车", "style": "big_white_black_outline"},
    {"id": "H3", "start": 12.4, "end": 14.4, "text": "半个多小时", "style": "big_white_black_outline"},
    {"id": "H4", "start": 18.4, "end": 20.4, "text": "十一点四十", "style": "big_white_black_outline"},
    {"id": "H5", "start": 24.4, "end": 26.4, "text": "一辆皮卡过去了", "style": "big_white_black_outline"},
    {"id": "H6", "start": 30.4, "end": 32.4, "text": "第二天才报警", "style": "big_white_black_outline"},
    {"id": "H7", "start": 36.4, "end": 38.4, "text": "她画下了那副耳环", "style": "big_white_black_outline"},
    {"id": "H8", "start": 42.4, "end": 44.4, "text": "失踪前两天买的", "style": "big_white_black_outline"},
    {"id": "H9", "start": 48.4, "end": 50.4, "text": "上百名嫌疑人", "style": "big_white_black_outline"},
    {"id": "H10", "start": 54.4, "end": 56.4, "text": "二零一三年重开", "style": "big_white_black_outline"},
    {"id": "H11", "start": 60.4, "end": 62.4, "text": "封存十四年", "style": "big_white_black_outline"},
    {"id": "H12", "start": 66.4, "end": 68.4, "text": "褶皱里卡着它", "style": "big_white_black_outline"},
    {"id": "H13", "start": 72.4, "end": 74.4, "text": "和铅笔画对上了", "style": "big_white_black_outline"},
    {"id": "H14", "start": 78.4, "end": 80.4, "text": "十八毫米的头发", "style": "big_white_black_outline"},
    {"id": "H15", "start": 84.4, "end": 86.4, "text": "三个国家化验", "style": "big_white_black_outline"},
    {"id": "H16", "start": 90.4, "end": 92.4, "text": "沃克·那年四十三岁", "style": "big_white_black_outline"},
    {"id": "H17", "start": 96.4, "end": 98.4, "text": "二〇〇七年·昆士兰", "style": "big_white_black_outline"},
    {"id": "H18", "start": 102.4, "end": 104.4, "text": "第二天她逃了出来", "style": "big_white_black_outline"},
    {"id": "H19", "start": 108.4, "end": 110.4, "text": "他要走了一只耳环", "style": "big_white_black_outline"},
    {"id": "H20", "start": 114.4, "end": 116.4, "text": "我没做过", "style": "big_white_black_outline"},
    {"id": "H21", "start": 120.4, "end": 122.4, "text": "引渡回珀斯", "style": "big_white_black_outline"},
    {"id": "H22", "start": 126.4, "end": 128.4, "text": "谋杀罪成·终身", "style": "big_white_black_outline"},
    {"id": "H23", "start": 132.4, "end": 134.4, "text": "定罪被推翻", "style": "big_white_black_outline"},
    {"id": "H24", "start": 138.4, "end": 140.4, "text": "重审·控方这样说", "style": "big_white_black_outline"},
    {"id": "H25", "start": 144.4, "end": 146.4, "text": "谋杀不成立", "style": "big_white_black_outline"},
    {"id": "H26", "start": 150.4, "end": 152.4, "text": "误杀·十八年", "style": "big_white_black_outline"},
    {"id": "H27", "start": 156.4, "end": 158.4, "text": "没有遗体，不予假释", "style": "big_white_black_outline"},
    {"id": "H28", "start": 162.4, "end": 164.4, "text": "上诉驳回", "style": "big_white_black_outline"},
    {"id": "H29", "start": 168.4, "end": 170.4, "text": "她还是没回家", "style": "big_white_black_outline"},
    {"id": "H30", "start": 174.4, "end": 176.4, "text": "一个地址都没有", "style": "big_white_black_outline"},
]

# 金色注释：只补可核实事实。每条都避开同镜钩子的 2 秒（钩子在最下、注释在上 75 像素）。
EXPLAINERS = [
    # ---- 人物名牌：每个角色第一次出现时点明身份，全片只用人名，不再用「他/她」指代 ----
    {"id": "N1", "start": 32.7, "end": 35.3, "text": "海莉的母亲 · 玛格丽特·多德", "color": "gold"},
    {"id": "N2", "start": 92.7, "end": 95.3, "text": "弗朗西斯·沃克 · 邻居农户 · 始终否认", "color": "gold"},
    {"id": "N3", "start": 99.7, "end": 102.3, "text": "二〇〇七年昆士兰案 · 检方用它证明沃克专挑搭车女人下手", "color": "gold"},

    # ---- 可核实事实 ----
    {"id": "E1", "start": 2.7, "end": 5.3, "text": "1999 年 7 月 29 日 · 西澳巴金加拉 North West Road", "color": "gold"},
    {"id": "E2", "start": 8.7, "end": 11.3, "text": "海莉从东加拉出发，去莫拉附近朋友的农场", "color": "gold"},
    {"id": "E3", "start": 14.7, "end": 17.3, "text": "一名卡车司机和一名女子先后捎过她一段", "color": "gold"},
    {"id": "E4", "start": 20.7, "end": 23.3, "text": "最后一次目击约在上午 11:40", "color": "gold"},
    {"id": "E5", "start": 26.7, "end": 29.3, "text": "遗体与随身物品至今未找到", "color": "gold"},
    {"id": "E6", "start": 38.7, "end": 41.3, "text": "1999 年 8 月 2 日 · 同伴画出耳环草图", "color": "gold"},
    {"id": "E7", "start": 44.7, "end": 47.3, "text": "那副耳环是她失踪前几天在小镇买的", "color": "gold"},
    {"id": "E8", "start": 56.7, "end": 59.3, "text": "2013 年 · 死因裁判官决定开庭，促成冷案复核", "color": "gold"},
    {"id": "E9", "start": 62.7, "end": 65.3, "text": "这张座套于 1999 年 8 月被警方取走封存", "color": "gold"},
    {"id": "E10", "start": 68.7, "end": 71.3, "text": "2013 年 9 月 5 日 · PathWest 化验室", "color": "gold"},
    {"id": "E11", "start": 80.7, "end": 83.3, "text": "这根发丝被编号为 Hair 13", "color": "gold"},
    {"id": "E12", "start": 86.7, "end": 89.3, "text": "控方称 DNA 结果使海莉为来源的可能性为 720 万比一", "color": "gold"},
    {"id": "E14", "start": 96.7, "end": 99.3, "text": "当时沃克因二〇〇七年昆士兰案在服刑 12 年", "color": "gold"},
    {"id": "E15", "start": 104.7, "end": 107.3, "text": "那名女子在庭上说，沃克把耳环留作战利品", "color": "gold"},
    {"id": "E16", "start": 110.7, "end": 113.3, "text": "沃克两次接受讯问，两次都否认", "color": "gold"},
    {"id": "E17", "start": 122.7, "end": 125.3, "text": "2015 年 12 月 · 从昆士兰引渡到珀斯，被控谋杀", "color": "gold"},
    {"id": "E18", "start": 128.7, "end": 131.3, "text": "2018 年 1 月 22 日 · 独任法官裁定谋杀罪成", "color": "gold"},
    {"id": "E19", "start": 134.7, "end": 137.3, "text": "2020 年 2 月 21 日 · 法官未评估不在场陈述，属法律错误", "color": "gold"},
    {"id": "E20", "start": 140.7, "end": 143.3, "text": "重审的焦点：海莉为什么会坐上那辆车", "color": "gold"},
    {"id": "E21", "start": 146.7, "end": 149.3, "text": "2021 年 3 月 31 日 · 陪审团评议约 11.5 小时", "color": "gold"},
    {"id": "E22", "start": 152.7, "end": 155.3, "text": "法官认定：海莉死于沃克实施的那次袭击", "color": "gold"},
    {"id": "E23", "start": 158.7, "end": 161.3, "text": "2018 年 3 月 · 西澳通过「没有遗体，不予假释」", "color": "gold"},
    {"id": "E24", "start": 164.7, "end": 167.3, "text": "2023 年 5 月 2 日 · 三名法官一致驳回定罪与量刑上诉", "color": "gold"},
    {"id": "E25", "start": 170.7, "end": 173.3, "text": "若始终不交代地点，沃克将在狱中待到 2037 年", "color": "gold"},
    {"id": "E26", "start": 176.7, "end": 179.3, "text": "海莉的遗体，二十二年后仍未被找到", "color": "gold"},
]

HIGHLIGHT_PHRASES = [
    "一九九九年", "十七岁", "十四年", "安卡", "耳环", "十八毫米",
    "沃克", "引渡", "谋杀不成立", "误杀", "十八年", "没有遗体", "二〇三七年",
]

# 剧情岗位（§3.3 规则 4）：终章尾部必须依次完成 事实落点 → 制度落点(≥2镜) → 提问。
BEATS: dict[int, str] = {
    1: "事实", 2: "事实", 3: "事实", 4: "事实", 5: "事实",
    6: "事实", 7: "事实", 8: "事实", 9: "事实", 10: "事实",
    11: "事实", 12: "事实", 13: "事实", 14: "制度", 15: "事实",
    16: "事实", 17: "事实", 18: "事实", 19: "事实", 20: "事实",
    21: "事实", 22: "事实", 23: "制度", 24: "事实", 25: "事实",
    26: "事实落点", 27: "制度", 28: "事实", 29: "制度", 30: "提问",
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
            "主体置于三分线，底部字幕安全区保持低干扰；不要任何文字、标签、时间戳或招牌。"
        )
        shots.append({
            "id": sid, "kind": "agnes", "start": start, "duration": duration,
            "seconds": duration, "aspect": "16:9", "source_size": "720P",
            "narration_id": chapter, "narration": narration,
            "prompt": prompt, "purpose": visual, "characters": roles,
            "seed": SEED_OVERRIDES.get(index, 20260101 + index),
            "camera": camera, "sound_design": sound,
            "color_grade": grade, "reference_ids": refs,
            "transition_in": "按本片色调方案执行的短促电影转场，不改变事实内容",
            "transition_out": "以悬念句与短暂停顿收束，环境保持微动",
            "beat": BEATS.get(index, ""),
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
        "end_title": "澳洲海莉案：海莉上了沃克的车，再没有下来",
        "end_subtitle": "1999 – 2023 · 谋杀不成立、误杀罪成；遗体至今未找到",
        "title_start": 178.0,
        "title_end": 179.95,
        "cover_text": "一枚耳环，二十二年悬案",
        "cover_concept": "封面只从本片已生成的视频帧截取，禁止用参考图或另造图冒充本期视频帧。",
        "publish_title": "一枚耳环告破的悬案：她搭上那辆车之后，再也没有回家",
        "publish_caption": (
            "一九九九年七月二十九日，十七岁的海莉在西澳小麦带的乡道上独自搭车，最后一次被看见是上午十一点四十。"
            "警方排查过上百名嫌疑人，十四年没有结果。"
            "二零一三年，死因裁判官决定开庭，警方重新打开封存十四年的证物——在一张汽车座套的褶皱里，"
            "卡着一枚安卡形耳环，与她同伴当年凭记忆画下的图样完全一致；同一批检材里还有一根十八毫米的头发。"
            "耳环把线索引向当地农户弗朗西斯·沃克：他当时正在昆士兰服刑，罪名是在荒路上绑架并性侵一名搭车的女子，"
            "那名女子第二天一早逃了出来、活了下来，而沃克拿走了她一只耳环。"
            "法官后来认定：沃克骗海莉上车是为了侵犯她，海莉反抗，在那次袭击中死去；"
            "沃克把遗体带走藏起，至今没有找到。"
            "AI动画情景重现，非真实影像。"
        ),
        "publish_question": (
            "二〇一八年沃克因谋杀被判终身监禁；二〇二〇年定罪被推翻；"
            "二〇二一年重审，陪审团裁定谋杀不成立、误杀罪成，判十八年——西澳史上最重的误杀刑期。"
            "沃克始终否认，也没有说出海莉的遗体在哪里。"
            "二十二年过去，法律给了沃克一个长度，却没能给海莉的家人一个地址——你觉得，这样算结案了吗？"
        ),
        "hashtags": ["#澳洲海莉案", "#真实案件", "#悬案", "#冷案", "#案件解说", "#迷案解码人"],
        "caption_policy": {
            "regular": "白字黑边，底部居中安全区（MarginV=62），逐镜与旁白逐句同步；关键词金色高亮并放大",
            "hook": "白字黑边，大号字幕，居中偏下（MarginV=275），每条停留2秒，不挡主体",
            "explainer": "金色小字，画面中间偏下（MarginV=200），只补充可核实事实，帮助读者看懂",
            "end_title": "只在最后一镜由后期添加标题文字，AI源片禁止自绘文字",
        },
    }

    fact_check = {
        "status": "英文一手报道交叉核对（ABC News 四篇、WA Today、Mandurah Mail 时间线、The Guardian、PerthNow）+ FACT_CHECK.md 时间线",
        "as_of": "2026-12-02",
        "legal_note": (
            "1999-07-29 失踪；2013 年冷案复核；2015-12 引渡并起诉；2018-01-22 独任法官裁定谋杀罪成，"
            "终身监禁、最低 21 年；2020-02-21 上诉法院推翻定罪并下令重审；2021-03-31 陪审团裁定"
            "谋杀不成立、误杀罪成；2021-04-13 判 18 年、最低 16 年；2023-05-02 上诉被驳回，维持原判。"
            "禁止写「2021 年谋杀罪成」「他已认罪」「已交代遗体位置」。"
        ),
        "sources": [
            {"publisher": "ABC News", "date": "2017-11-25",
             "url": "https://www.abc.net.au/news/2017-11-25/hayley-dodd-murder-trial-of-francis-john-wark-comes-to-a-close/9189038",
             "supports": "耳环发现经过、Tracy Horner、hair 13、昆士兰案索要耳环"},
            {"publisher": "ABC News", "date": "2018-01-22",
             "url": "https://www.abc.net.au/news/2018-01-22/francis-john-wark-verdict-hayley-dodd-murder/9339946",
             "supports": "2018 年谋杀罪成、法官对发丝的保留意见"},
            {"publisher": "ABC News", "date": "2020-02-21",
             "url": "https://www.abc.net.au/news/2020-02-21/francis-wark-faces-new-trial-for-hayley-dodd-murder-after-appeal/11988184",
             "supports": "上诉理由与 2020 年推翻定罪"},
            {"publisher": "ABC News", "date": "2021-04-13",
             "url": "https://www.abc.net.au/news/2021-04-13/wa-francis-wark-sentenced-to-jail-for-hayley-dodd-killing/100063940",
             "supports": "18 年刑期、最低 16 年、no body no parole、2037 年"},
            {"publisher": "WA Today", "date": "2021-03-30",
             "url": "https://www.watoday.com.au/national/western-australia/hayley-dodd-s-killer-convicted-over-her-death-for-a-second-time-20210330-p57f8z.html",
             "supports": "11.5 小时评议、误杀罪成、耳环形制与 1999-08-02 草图"},
            {"publisher": "ABC News", "date": "2023-05-02",
             "url": "https://www.abc.net.au/news/2023-05-02/francis-john-wark-appeal-verdict-over-hayley-dodd-murder/102289612",
             "supports": "2023 年上诉被驳回、2037 年"},
            {"publisher": "Mandurah Mail", "date": "2023-09-21",
             "url": "https://www.mandurahmail.com.au/story/7192823/timeline-how-the-hayley-dodd-case-unfolded/",
             "supports": "1999 年 7 月 29 日前后逐日事实"},
        ],
        "editorial_cautions": [
            "被害人是 17 岁未成年人：全片不出现她的面部、背影或身体，只以背包、耳环、公路、日光等物件呈现。",
            "不呈现性侵与杀害过程，不出现遗体、血迹、武器画面；只写「绑架并性侵」「误杀」这类法律结论。",
            "罪名口径严格分期：2018 谋杀罪成 → 2020 定罪被推翻 → 2021 谋杀不成立、误杀罪成。",
            "「720 万比一」是控方主张；2018 年独任法官明确表示对发丝归属「未被说服」，解说必须交代。",
            "沃克始终否认，须写明；不得暗示他认罪或已交代遗体位置。",
            "昆士兰案受害者只用「一名搭车的女人」，不出现人像、不写细节。",
            "海莉的母亲为在世真实人物：只用背影与侧影，不出现正面。",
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
            "description": voice.get("description", "中文男声，中低音，语速偏慢、尾音下沉，纪录片式克制"),
            "language": "zh-CN", "target_characters_per_second": 4.2,
            "alignment": "一镜一句，一镜一条TTS与一条字幕；只在确有必要时加速，不慢放",
        },
        "chapters": chapters, "shots": shots,
        "reference_images": ref_images,
        "reference_revision": revision,
        "reference_designs": {
            "characters": ["C01", "C02", "C03", "C04", "C05"],
            "scenes": ["P%02d" % i for i in range(1, 21)],
            "props": [],
            "note": "C01–C05 为虚构演员式人物参考（施害者背影与手部 / 母亲背影 / 法医手部 / 二〇〇七年搭车者背影）；"
                    "P01–P20 为一九九九年至二〇二三年西澳小麦带、珀斯法院与化验室的照片级写实场景参考。",
        },
        "presentation": presentation,
        "sfx_only": True,
        "fact_check": fact_check,
        "production_rules": [
            "全片1920x1080、16:9、24fps、180秒，30段连续运动视频；源片720P，后期高质量放大到1080P。",
            "所有Agnes提示词由generate.py自动组合：STYLE在最前，角色锚点逐字插入，NEGATIVE在末尾；文字全部禁止AI自绘，由后期烧录。",
            "每一镜只有一个空间、一个视点、一个动作；跨场景漂移是本期最主要的废片原因，抽帧必须逐镜看。",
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
        "## 简短介绍", "",
        presentation["publish_caption"].replace("AI动画情景重现，非真实影像。", ""),
        "二〇一八年沃克因谋杀被判终身监禁，二〇二〇年定罪被推翻，"
        "二〇二一年重审陪审团裁定谋杀不成立、误杀罪成，判十八年。"
        "沃克始终否认；二十二年过去，海莉的遗体仍然没有找到。",
        "AI动画情景重现，非真实影像；事实依据见 production/dodd1999/FACT_CHECK.md。",
        "", "## 提问读者一句话", "", presentation["publish_question"], "",
        "## 话题", "", " ".join(presentation["hashtags"]), "",
        "## 片尾", f"{presentation['end_title']}｜{presentation['end_subtitle']}",
    ]) + "\n"
    (HERE / "抖音发布文案.md").write_text(publish, encoding="utf-8")
    print(f"WROTE {len(shots)} shots / {cursor}s / {len(chapters)} chapters / narration chars={sum(len(s['narration']) for s in shots)}")
    return project


if __name__ == "__main__":
    build()
