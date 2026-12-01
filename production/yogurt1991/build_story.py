#!/usr/bin/env python3
"""《奥斯汀酸奶店案：警方两次破案，两次都被推翻》—— 唯一内容源：解说词、30 镜分镜、参考图、钩子/注释、发布文案。

这是这部片子**唯一需要动脑写的文件**（模板来自 production/templates/build_story.py，
流水线出处是 production/shanghai_freezer_case/build_story.py —— 一部出片、换声、重渲都跑完的成片）。

用法::

    python3 production/yogurt1991/build_story.py            # 写 story.json + screenplay.md + 抖音脚本.md + 抖音发布文案.md

写法规则（都是前作踩出来的，别省）：

- 30 镜 × 6 秒规划网格，时间轴由本文件的 ROWS 顺序自动累加，合计必须正好 180 秒（结尾校验会卡）；
  时长只能是 2–13 秒的整数。每镜一句解说，TTS 一镜一条，字幕与音频逐字一致。
- 解说要有电影感：前 3 秒 = 反常事实 + 强视觉画面（禁静态 UI/波形/纯文字开场、禁绕弯设问）；
  中段每 20–30 秒一个信息钩子；结尾 8 秒 = 金句 → 互动提问 → 落版；记忆锚点数字 ≥ 5 次强调；
  单句 ≤ 屏显一行（≤16 字），关键词加粗放大。详见 `新题目开工手册.md` §3.1 / §10。
- 数字一律写成中文读法（"一九九一年十二月六日""年仅十三岁"），TTS 和字幕才一致。
- 不写血腥/侵害过程的具体描写（TTS 审核会拒，红线也不允许）。
- STYLE 在每个提示词最前、NEGATIVE 在最后，generate.py 自动拼接；角色锚点原文插入对应镜头。
  提示词钉死"唯一场景"（去 AI 味：纪实感场景/背影侧脸/无唯美空镜），否定词对视频模型基本没用，
  想去掉某样东西就别给它出现的空间。画面按纪实感写法补手法：强明暗对比/浅景深/升格/暖冷对立。
- 参考图：每镜 1 张（Agnes 2.5 Flash reference 模式 1–5 张），按 reference/approvals.json 登记；
  没有批准参考图，--validate 直接报错（这是设计：先开造型/场景参考，再烧视频额度）。
- 钩子 H1..Hn：白字黑边、居中偏下（MarginV=275）、每条严格 2 秒；金色注释 MarginV=200，只补可核实事实。

本片事实边界见 `FACT_CHECK.md`：四人写"被错误定罪 / 已获正式平反"；Brashers 写"被认定为凶手"、
**不写"已定罪"**（他已死、从未受审）；四名被害少女只在旁白与物证里出现，不做人像还原。
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "奥斯汀酸奶店案：警方两次破案，两次都被推翻"
BRANCH = "arena/0dca6842-desktop-tutorial"
FILM_NAME = "奥斯汀酸奶店案_警方两次破案，两次都被推翻_三分钟_带声音.mp4"

# 全片统一的画面风格前缀（第 1 位拼接）。
# 后半句（人物只给虚构演员形象、无可读文字、连续运动、16:9、底部字幕安全区）是流水线规则，别删。
# 注意：style_prefix 参与全部 Agnes 镜头的 request_hash，开工后改一个字 = 30 镜全部重做。
STYLE = (
    "【STYLE】照片级写实真人电影画面，美国德州奥斯汀，跨越一九九一年到二零二六年的同一片街区："
    "九十年代的水泥商场停车场、钠灯橙黄的光斑、冬夜潮湿的沥青、薄荷绿瓷砖的小店后厨、"
    "成排的档案纸箱与荧光灯、深色木质的法院与法庭、阴天的铁丝网高墙、南方的闷热与逆光；"
    "35毫米胶片质感与明显颗粒、浅景深、纪录片式克制推轨与手持轻晃，真实电影摄影曝光与低饱和色彩；"
    "冷暖对立明确——室内的荧光冷白对店外钠灯的橙黄；单一连续镜头，"
    "photorealistic live-action cinematic film, 35mm, natural skin texture, American true-crime drama grade. "
    "人物一律虚构演员式背影或侧脸或手部局部，不还原任何真实人物肖像；被害的未成年人绝不以人像出现；"
    "画面内无任何可读文字或招牌，16:9横屏，底部预留干净字幕安全区。"
)
NEGATIVE = (
    "【NEGATIVE】卡通，Q版，动漫，夸张表情，过度饱和，文字，水印，字幕，可读文字，真实姓名，真实肖像，"
    "血腥，伤口，遗体，尸体，烧焦痕迹，绑缚，胶带封口，性相关内容，未成年人的面部，武器，枪，"
    "血迹，畸形手指，多余肢体，人物面部崩坏，低清晰度，画面闪烁，风格突变，竖屏构图，黑边，"
    "静态图加推拉，幻灯片，拼版，伪招牌。"
)

# 角色锚点：generate.py 会把锚点原文拼到对应镜头的提示词中。
# 命名建议：ROLE / ROLE_BACK / ROLE_SIDE…… 每个角色一个 seed（character_seeds）。
CHARACTERS: dict[str, str] = {
    "DETECTIVE_BACK": "【C01锚点】虚构演员式美国白人男性背影与柔化侧影四十余岁，灰发短、格纹衬衫外搭深色夹克，肩膀宽厚，站在档案室与深夜办公室里，不还原真实人物肖像",
    "DETECTIVE_HANDS": "【C02锚点】虚构演员式成年人双手局部，指节干净、戴透明取证手套或空手，握着镊子、证物袋与电话听筒，只见手部不见面孔，不还原真实人物肖像",
    "SUSPECT_BACK": "【C03锚点】虚构演员式美国青年男性背影与侧影，一九九九年样貌二十岁上下，深色短袖T恤、工装裤，短发，站在审讯室、法庭与监狱大门，不还原真实人物肖像",
    "SUSPECT_HANDS": "【C04锚点】虚构演员式年轻男性双手局部，手背有细汗、指节搁在金属审讯桌上，只见手部不见面孔，不还原真实人物肖像",
    "GRIEVERS_BACK": "【C05锚点】虚构演员式中年美国男女背影，深色外套，并肩站在夜色里的店门口，手里拿着花，不还原真实人物肖像",
}
CHARACTER_SEEDS = {
    "DETECTIVE_BACK": 20260101,
    "DETECTIVE_HANDS": 20260102,
    "SUSPECT_BACK": 19911206,
    "SUSPECT_HANDS": 19991001,
    "GRIEVERS_BACK": 20251206,
}

CHARACTER_REFERENCE_IDS: dict[str, str] = {
    "DETECTIVE_BACK": "C01",
    "DETECTIVE_HANDS": "C02",
    "SUSPECT_BACK": "C03",
    "SUSPECT_HANDS": "C04",
    "GRIEVERS_BACK": "C05",
}


# duration, narration, visual beat, design references, character roles, camera, sound, color
ROWS = [
    # ---------------- 第一章 午夜之后（0–30）----------------
    (6, "一九九一年十二月六日午夜，奥斯汀北城的小店还亮着灯。",
     "夜里的社区商业中心停车场，一个固定机位始终停在湿沥青的低处：画面右侧是薄荷绿与奶白色相间的店面外墙与半开的卷帘门，门缝里透出一线白光，左侧是空着的车位与一棵树，钠灯把沥青照成橙黄，地上一小片积水映着灯。全镜不离开这个停车位，不进入店内，不出现后厨。",
     "P01", [], "单机位固定，只有钠灯的光斑与积水涟漪轻微变化", "钠灯的电流声、远处高速车流", "钠灯橙黄对夜色冷蓝"),
    (6, "这家酸奶店正要打烊，四个女孩还在里面。",
     "小店后厨的近景：只见一段不锈钢操作台，台面上并排摆着四只塑料杯与一把长柄勺，杯壁挂着水汽，后方墙面是薄荷绿瓷砖，头顶荧光灯管在画面外，冷白光落在台面边缘。全镜停在这一段台面上，没有人物进出，不切到停车场或店外。",
     "P02", [], "微距固定，焦点落在四只杯子上，只做极慢的推近", "冰柜压缩机的低鸣、荧光灯的嗡声", "荧光冷白对薄荷绿墙面"),
    (6, "十几分钟后，浓烟从卷帘门底下翻了出来。",
     "店门口的一个固定细节：只拍卷帘门底下那一道缝，灰白色的浓烟贴着地面从缝里持续涌出、在地面上铺开又散掉，门框下缘被熏黑，湿沥青反射着远处的红蓝光。全镜不动，画面里始终只有这道门缝与地面，不出现店内、消防员或整栋建筑。",
     "P03", [], "贴地固定的低机位，只有浓烟持续外涌", "火场的闷响、远处警笛、水声", "消防红蓝对浓烟的灰白"),
    (6, "火灭之后，吧台后面的地漏里躺着一枚黄铜弹壳。",
     "一片潮湿的地砖特写：砖缝里积着水与黑色灰烬，一枚黄铜色的手枪弹壳横躺在圆形金属地漏的格栅边上，旁边立着一把白色塑料标尺，画面内没有任何字迹。全镜锁在这一小块地面上，焦点从格栅移到弹壳再停住，背景始终是模糊的地砖，不切到停车场、走廊或法庭。",
     "P04", [], "微距贴地固定，焦点从格栅移到弹壳后停住", "滴水声、远处的对讲机杂音", "手电冷白、黄铜反光"),
    (6, "四名少女没能出来，十三岁到十七岁。",
     "小店后厨的同一面墙的固定构图：四条颜色不同的围裙并排挂在墙上的一排金属挂钩上，其中一条的下摆垂得很低、被风轻轻带动，墙面是擦得发亮的薄荷绿瓷砖，画面里没有任何人。全镜只看这面墙，镜头不摇不切，不出现操作台、店外或法庭。",
     "P02", [], "固定机位，构图不动，只有围裙下摆轻微摆动", "冰柜停机后的静、荧光灯的嗡声", "荧光冷白、极低饱和"),

    # ---------------- 第二章 第一次破案（30–60）----------------
    (6, "案子冷了八年，一九九九年，专案组重新把它翻开。",
     "夜里的专案组办公室：几张拼起来的长桌上堆满牛皮纸文件盒和卷起的现场图纸，一块大白板立在墙边、板面擦得发白、上面只有磁扣与胶带痕，天花板荧光灯管晃着光罩，窗外是黑的。",
     "P06", [], "从文件盒横移向白板，缓慢推近", "空调出风、纸张翻动、电话铃声", "荧光冷白对窗外的黑"),
    (6, "没有新物证，靠的是审讯室里几十个小时的问话。",
     "一九九九年警局审讯室的桌面特写：镜头只对着铁桌的一角，桌上放着一台双卡录音机，两只磁带轮在慢慢转；画面边缘是审讯者的双手搭在桌沿，墙面是刷过多次的浅灰绿，一盏吊灯从上方打下硬光。全镜固定在这张桌面上，不摇到走廊、不切到街景或后厨。",
     "P07", ["SUSPECT_HANDS"], "固定机位，焦点始终落在录音机的磁带轮", "磁带的底噪、椅子腿的摩擦", "吊灯暖白对墙面冷绿"),
    (6, "十月，四名住在案发地附近的本地青年被逮捕带走。",
     "一条笔直走廊的中段，长焦压缩：水磨石地面刚被拖过、留着一道水痕，一个穿深色短袖的年轻男性背影从画面前方沿走廊走向尽头那扇双开门，只见肩膀与短发；镜头始终停在走廊这一头，画面里不出现任何车辆、法庭或球场。",
     "P07", ["SUSPECT_BACK"], "固定机位长焦，等人影走到走廊尽头后停住", "脚步声、门的弹簧、远处对讲机", "冷白走廊光"),
    (6, "其中两人作出供述，还在口供里互相指认了对方。",
     "法院石阶旁的一小段人行地面：被雨打湿的石板反着阴白的天光，画面里只有一双走过的皮鞋与一把撑开的黑伞的伞沿，其余全部虚焦，画面内没有任何文字与车辆。全镜低机位固定在这一块湿石板上，不切到街道、档案柜或路口。",
     "P08", [], "低机位贴地固定，只有脚步与伞沿从画面前掠过", "风声、远处的车流与快门", "阴天冷白"),
    (6, "二零零一到二零零二年，一个判了死刑，一个判了终身。",
     "法庭内：深色木质法官席与围栏，旁听席木椅一排排空着，斜射的顶光落在栏杆上；被告席只剩一个穿深色衣服的背影，肩膀一动不动，画面里没有任何文字。",
     "P11", ["SUSPECT_BACK"], "从旁听席越过栏杆长焦拍，静止", "法庭空调、纸页翻动", "冷灰法庭光"),

    # ---------------- 第三章 全部推翻（60–90）----------------
    (6, "可是现场的物证，一件都没有指到这几个人身上。",
     "证物与卷宗的特写：一张铺开的白纸上是放大的弹壳照片与划痕图样，旁边并排放着三个封好的透明证物袋，袋子上的标签全部空白，桌上有一支笔与一副白手套。",
     "P12", [], "俯拍固定，缓慢推近证物袋", "纸张摩擦、手套的轻响", "冷白台灯"),
    (6, "从二零零六年起，德州刑事上诉法院一次次推翻这些定罪。",
     "上诉法院的走廊：深色木饰面墙、黄铜壁灯、磨亮的水磨石地面，一辆装满卷宗的金属推车正被推过，车上的文件夹堆得歪斜，走廊尽头是高大的窗，光在墙上排成斜格。",
     "P10", [], "跟随推车横移，浅景深", "车轮碾过地面的轻响、远处的门轴", "黄铜暖光对石地冷灰"),
    (6, "理由不是出现了新证据，是当年的取证和审讯违反了宪法。",
     "空荡的法庭：法官席空着，桌上一只木槌搁在垫子上，证人席的椅子空着，高窗把光切成几道落在木地板上，空气里有细小的浮尘。",
     "P11", [], "固定机位，光斑缓慢移动", "空房间的回声、远处脚步", "木质暖褐对高窗冷光"),
    (6, "二零零九年十月，检方撤销全部指控，卷宗被合上。",
     "卷宗特写：一叠厚卷宗被合上，一条黄色橡皮筋被绕上去，纸页边缘磨得起毛，桌角有一杯凉掉的咖啡与一枚回形针，窗外的光是阴天。",
     "P12", [], "桌面高度固定，浅景深", "纸页合拢、橡皮筋绷紧", "冷白与旧纸黄"),
    (6, "其中两个人，已经在监狱的高墙后面待了整整十年。",
     "阴天的监狱高墙：混凝土墙面被雨水冲出深色的竖痕，顶端一圈蛇腹铁丝网，墙根有杂草与一小片积水，一只鸟从墙头的灯架旁掠过，天色压得很低。",
     "P09", [], "从墙根低机位缓慢上摇到铁丝网", "风声、铁丝网的轻响", "阴天冷灰"),

    # ---------------- 第四章 一枚弹壳（90–120）----------------
    (6, "案子又冷了十三年，二零二二年，警探杰克逊接手了它。",
     "警局档案室：成排的金属货架上码着牛皮纸档案盒，标签全部空白，一张长桌子上摊着几份打开的卷宗，一个穿格纹衬衫的男人背影站在货架前，手里抽出一只档案盒。",
     "P13", ["DETECTIVE_BACK"], "从货架间缓慢推轨向前，浅景深", "货架的金属轻响、纸张摩擦", "荧光冷白、纸盒的黄"),
    (6, "杰克逊重新翻出那枚弹壳，它在证物柜里躺了三十一年。",
     "证物台：一张白纸，一枚黄铜弹壳被镊子夹着悬在白纸上方，弹壳底部在灯下反出细密划痕；旁边放着一只拆开的旧纸证物袋，袋口有折过的痕。",
     "P14", ["DETECTIVE_HANDS"], "微距固定，焦点在弹壳底部", "镊子的轻碰、纸袋的沙沙声", "台灯冷白、黄铜暖调"),
    (6, "二零二五年六月，杰克逊把这枚弹壳送进弹道信息网。",
     "证物台上的显微镜与取样台：目镜、载物台、一枚弹壳被固定在小夹具里，斜射的光压在弹壳侧壁的划痕上，旁边是一台老式显示器，屏幕只发出蓝光、没有字。",
     "P14", ["DETECTIVE_HANDS"], "从目镜缓慢横移到弹壳夹具", "风扇、设备通电的轻响", "屏幕蓝光对台灯冷白"),
    (6, "当天就命中肯塔基州一九九八年的一起命案，弹壳同源。",
     "深夜的办公室：桌角一盏台灯，一部老式座机的话筒被一只手放下，听筒线还晃着，桌上摊着打印出来的比对图表、只有曲线没有文字，窗外是黑的，只有几盏远处的灯。",
     "P15", ["DETECTIVE_HANDS"], "桌面高度固定，浅景深", "听筒落下的轻响、空调", "台灯暖黄对窗外夜色"),
    (6, "弹道结论很干脆：隔了七年，是同一把枪。",
     "夜里的县道：双车道的沥青路被车灯扫出一段，路边一块空白的反光路牌，远处是黑压压的树线；路面中央有一道旧的车辙痕，风吹着路肩的干草。",
     "P16", [], "从路面低机位缓慢后拉", "风穿过干草、远处夜鸟", "车灯暖白对夜色冷蓝"),

    # ---------------- 第五章 第二个证据（120–150）----------------
    (6, "八月，南卡罗来纳州又传来了第二份比对结果。",
     "南卡罗来纳的旧公路旁：正午的强光，路肩是红土与松针，一根电线杆的影子压在地上，路对面是一家关门的小店、门外一块空白的招牌板，空气里有热浪的抖动。",
     "P16", [], "长焦压缩，热浪抖动，静止", "蝉声、远处的卡车", "正午强光、红土色"),
    (6, "十三岁的艾米指甲缝里，配上了同一个人的DNA。",
     "实验室台面：一只培养皿盖着，旁边是几支移液枪与贴了空白标签的冻存管，一束冷白光从上方落下，玻璃器皿的边缘反出细亮的高光。",
     "P12", [], "微距固定，浅景深", "设备的低鸣、液体的轻响", "实验室冷白"),
    (6, "那个人叫布拉舍斯，和奥斯汀毫无关系。",
     "一九九九年的汽车旅馆走廊：室外走廊的顶灯隔一盏亮一盏，铁栏杆在夜里反着光，一扇门半开，门内的电视蓝光晃在走廊地面上，走廊尽头停着一辆警车，红蓝光很淡。",
     "P17", [], "沿走廊缓慢推轨向前，浅景深", "远处的警笛、电视的杂音", "钠灯橙黄对电视蓝"),
    (6, "而这个人，早在一九九九年就死在密苏里的一家汽车旅馆。",
     "汽车旅馆外景：夜里的两层楼汽车旅馆，楼梯在外墙、铁扶手生了锈，几扇窗亮着、几扇黑着，停车场只有一辆旧车，一盏路灯把招牌柱照成一片空白。",
     "P17", [], "从停车场低机位缓慢上摇到二楼走廊", "夜风、远处的货车", "路灯暖黄对夜空深蓝"),
    (6, "三十四年后警方宣布破案，可这个人从来没有经过审判。",
     "新闻发布厅：长桌上一排麦克风与支架，背景板是纯色的、上面没有任何字，桌后空着，闪光灯在镜头外一下一下打亮画面，墙面上有旧的钉孔。",
     "P18", [], "固定机位，闪光灯节奏性打亮画面", "快门连响、闪光灯充电", "冷白与频闪"),

    # ---------------- 第六章 事实无罪（150–180）----------------
    (6, "二零二六年二月十九日，法官当庭宣告四人事实无罪。",
     "法院外的高石阶全景：一层层湿石阶从画面下沿向上收拢，顶端是两根浅色石柱与一扇关着的深色大门，清晨的光从右侧低角度打上来，石栏杆的影子斜斜地横在一级级台阶上，画面边缘只有一角黑伞的伞沿与一双皮鞋掠过后离开，没有其他人。全镜固定在同一条视线上，只见台阶、石柱与大门，不摇到旗杆或警车。",
     "P08", [], "低机位固定仰拍整段石阶，只有光影与伞沿掠过", "清晨的车流、快门声", "清晨暖光对石阶冷灰"),
    (6, "五月，奥斯汀市议会批准了三千五百万美元的和解。",
     "市议会会议厅：长条木桌、桌上并排的麦克风与一瓶水，桌后是一排空着的黑色皮椅，头顶的筒灯在木桌上排出一列光斑，旁听席在背景里虚焦。",
     "P21", [], "固定机位，缓慢横移", "空调、椅子转动、翻页", "木质暖褐、筒灯冷白"),
    (6, "三十四年，四个人，换回来一张纸和一句道歉。",
     "市议会外的走廊：墙上挂着一排空白的装框文件，地板打蜡反光，一个男人的背影站在走廊尽头看窗外，只剩肩膀与后颈，窗外是奥斯汀的晴天。",
     "P21", ["SUSPECT_BACK"], "长焦固定，等人影停住", "走廊回响、远处电梯铃", "冷白走廊、窗外亮"),
    (6, "其中一个人对记者说：这个道歉，我不接受。",
     "夜里的店门口原址：人行道上一小片混凝土地面，摆着四束用纸包着的花、几只玻璃罐里的蜡烛还在烧，火苗被风压低；一个中年男人的背影站在花前，肩膀一动。",
     "P19", ["GRIEVERS_BACK"], "从背后低位固定，火苗在近景", "风、纸包装的摩擦、远处的车", "烛光暖黄对夜色冷蓝"),
    (6, "三十四年里被浪费掉的，真的只是时间吗？",
     "现在的那片街区：夜里的小商场，店面已经换了招牌——招牌是空白的，卷帘门全部拉下，停车场只剩一辆车，一盏钠灯在风里轻微晃动，光一圈一圈扫过沥青。",
     "P20", [], "与开场同机位，缓慢后拉", "风声、钠灯的电流声", "钠灯橙黄对夜色冷蓝"),
]

# 章节边界（start 秒, end 秒, 章名）。章内镜头自动归章。
CHAPTER_BOUNDS = [
    (0, 30, "第一章 午夜之后"),
    (30, 60, "第二章 第一次破案"),
    (60, 90, "第三章 全部推翻"),
    (90, 120, "第四章 一枚弹壳"),
    (120, 150, "第五章 第二个证据"),
    (150, 180, "第六章 事实无罪"),
]

SEED_OVERRIDES: dict[int, int] = {
    # 个别镜头对种子重新抽样时登记：3: 20261020,
}

# 钩子大字（白字黑边、居中偏下 MarginV=275、每条严格 2 秒）。
HOOKS = [
    {"id": "H1", "start": 0.4, "end": 2.4, "text": "午夜刚过", "style": "big_white_black_outline"},
    {"id": "H2", "start": 6.4, "end": 8.4, "text": "四个女孩在打烊", "style": "big_white_black_outline"},
    {"id": "H3", "start": 12.4, "end": 14.4, "text": "店里起火了", "style": "big_white_black_outline"},
    {"id": "H4", "start": 18.4, "end": 20.4, "text": "地漏里一枚弹壳", "style": "big_white_black_outline"},
    {"id": "H5", "start": 24.4, "end": 26.4, "text": "最小的十三岁", "style": "big_white_black_outline"},
    {"id": "H6", "start": 30.4, "end": 32.4, "text": "案子冷了八年", "style": "big_white_black_outline"},
    {"id": "H7", "start": 36.4, "end": 38.4, "text": "没有新物证", "style": "big_white_black_outline"},
    {"id": "H8", "start": 42.4, "end": 44.4, "text": "四名青年被捕", "style": "big_white_black_outline"},
    {"id": "H9", "start": 48.4, "end": 50.4, "text": "口供互相指认", "style": "big_white_black_outline"},
    {"id": "H10", "start": 54.4, "end": 56.4, "text": "一个死刑，一个终身", "style": "big_white_black_outline"},
    {"id": "H11", "start": 60.4, "end": 62.4, "text": "物证一件都没有", "style": "big_white_black_outline"},
    {"id": "H12", "start": 66.4, "end": 68.4, "text": "定罪被推翻", "style": "big_white_black_outline"},
    {"id": "H13", "start": 72.4, "end": 74.4, "text": "取证和审讯违宪", "style": "big_white_black_outline"},
    {"id": "H14", "start": 78.4, "end": 80.4, "text": "全部指控撤销", "style": "big_white_black_outline"},
    {"id": "H15", "start": 84.4, "end": 86.4, "text": "整整十年", "style": "big_white_black_outline"},
    {"id": "H16", "start": 90.4, "end": 92.4, "text": "又冷了十三年", "style": "big_white_black_outline"},
    {"id": "H17", "start": 96.4, "end": 98.4, "text": "弹壳躺了三十一年", "style": "big_white_black_outline"},
    {"id": "H18", "start": 102.4, "end": 104.4, "text": "送进全国弹道网", "style": "big_white_black_outline"},
    {"id": "H19", "start": 108.4, "end": 110.4, "text": "当天就命中", "style": "big_white_black_outline"},
    {"id": "H20", "start": 114.4, "end": 116.4, "text": "同一把枪", "style": "big_white_black_outline"},
    {"id": "H21", "start": 120.4, "end": 122.4, "text": "第二份比对结果", "style": "big_white_black_outline"},
    {"id": "H22", "start": 126.4, "end": 128.4, "text": "指甲缝里的DNA", "style": "big_white_black_outline"},
    {"id": "H23", "start": 132.4, "end": 134.4, "text": "真凶有名字了", "style": "big_white_black_outline"},
    {"id": "H24", "start": 138.4, "end": 140.4, "text": "他早已死亡", "style": "big_white_black_outline"},
    {"id": "H25", "start": 144.4, "end": 146.4, "text": "从来没有经过审判", "style": "big_white_black_outline"},
    {"id": "H26", "start": 150.4, "end": 152.4, "text": "事实无罪", "style": "big_white_black_outline"},
    {"id": "H27", "start": 156.4, "end": 158.4, "text": "三千五百万美元", "style": "big_white_black_outline"},
    {"id": "H28", "start": 162.4, "end": 164.4, "text": "一张纸，一句道歉", "style": "big_white_black_outline"},
    {"id": "H29", "start": 168.4, "end": 170.4, "text": "这个道歉，不接受", "style": "big_white_black_outline"},
    {"id": "H30", "start": 174.4, "end": 176.4, "text": "只是时间吗", "style": "big_white_black_outline"},
]

EXPLAINERS = [
    # ---- 人物名牌：每个角色在片中第一次出现时点明身份，只挂 2.6 秒，落在本镜钩子结束之后 ----
    {"id": "N1", "start": 26.7, "end": 29.3, "text": "四名被害人 · 珍妮弗 17 · 莎拉 15 · 伊丽莎 17 · 艾米 13", "color": "gold"},
    {"id": "N2", "start": 92.7, "end": 95.3, "text": "丹尼尔·杰克逊 · 奥斯汀警局冷案组警探", "color": "gold"},
    {"id": "N3", "start": 134.7, "end": 137.3, "text": "罗伯特·布拉舍斯 · 警方认定为凶手 · 1999 年已死亡", "color": "gold"},

    # ---- 可核实事实注释 ----
    {"id": "E1", "start": 2.7, "end": 5.3, "text": "1991 年 12 月 6 日 · 德州奥斯汀 West Anderson Lane", "color": "gold"},
    {"id": "E2", "start": 20.7, "end": 23.3, "text": "现场唯一的弹道物证：一枚 .380 口径手枪弹壳", "color": "gold"},
    {"id": "E3", "start": 44.7, "end": 47.3, "text": "1999 年 10 月逮捕四人；现场没有任何物证指向他们", "color": "gold"},
    {"id": "E4", "start": 80.7, "end": 83.3, "text": "2009 年 10 月 28 日，检方撤销全部指控", "color": "gold"},
    {"id": "E5", "start": 104.7, "end": 107.3, "text": "NIBIN：美国全国弹道信息网络，可跨州比对弹壳", "color": "gold"},
    {"id": "E6", "start": 152.7, "end": 155.3, "text": "2026 年 2 月 19 日 · 法官 Dayna Blazey 宣告四人事实无罪", "color": "gold"},
    {"id": "E7", "start": 158.7, "end": 161.3, "text": "2026 年 5 月 · 市议会批准 3500 万美元和解", "color": "gold"},
]

HOOKS.sort(key=lambda h: h["start"])

HIGHLIGHT_PHRASES = [
    "一九九一年十二月六日", "三十四年", "弹壳", "口供", "十年",
    "事实无罪", "没有经过审判", "三千五百万", "道歉",
]

# 剧情岗位（§3.3 规则 4）：终章尾部必须依次完成 事实落点 → 制度落点(≥2镜) → 提问。
BEATS: dict[int, str] = {
    1: "事实", 2: "事实", 3: "事实", 4: "事实", 5: "事实",
    6: "事实", 7: "事实", 8: "事实", 9: "事实", 10: "事实",
    11: "事实", 12: "事实", 13: "制度", 14: "事实", 15: "事实",
    16: "制度", 17: "事实", 18: "事实", 19: "事实", 20: "事实",
    21: "事实", 22: "事实", 23: "事实", 24: "事实", 25: "事实",
    26: "事实落点", 27: "制度", 28: "制度", 29: "制度", 30: "提问",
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
        "end_title": "奥斯汀酸奶店案：34 年，两次破案，两次被推翻",
        "end_subtitle": "1991 – 2026 · 四个人无罪，一个人从未受审",
        "title_start": 178.0,
        "title_end": 179.95,
        "cover_text": "两次破案，两次被推翻",
        "cover_concept": "封面只从本片已生成的视频帧截取，禁止用参考图或另造图冒充本期视频帧。",
        "publish_title": "两次破案，两次被推翻：奥斯汀酸奶店案的三十四年",
        "publish_caption": (
            "一九九一年十二月六日午夜，德州奥斯汀一家自助酸奶店起火，四名少女没能出来。"
            "排水沟里只有一枚点三八口径的弹壳，此后再没找到第二件弹道物证。"
            "一九九九年，四名本地青年被逮捕；其中两人在长时间审讯中作出供述并互相指认，"
            "二零零一到二零零二年分别被判死刑与终身监禁——而现场没有任何物证指向他们。"
            "二零零六年起定罪被一次次推翻，二零零九年检方撤销全部指控；"
            "二零二二年警探杰克逊接手，把那枚弹壳送进全国弹道信息网，当天就命中肯塔基州另一起命案。"
            "AI动画情景重现，非真实影像。"
        ),
        "publish_question": (
            "二零二六年二月，法官宣告四人事实无罪；五月，市议会批准三千五百万美元和解。"
            "真凶早已在一九九九年自杀，从来没有经过审判；当年办案的人，没有一个被追究。"
            "三十四年里被浪费掉的，不只是时间——你觉得，还应该有什么？"
        ),
        "hashtags": ["#奥斯汀酸奶店案", "#美国真实案件", "#冤案", "#真实案件", "#案件解说", "#迷案解码人"],
        "caption_policy": {
            "regular": "白字黑边，底部居中安全区（MarginV=62），逐镜与旁白逐句同步；关键词金色高亮并放大",
            "hook": "白字黑边，大号字幕，居中偏下（MarginV=275），每条停留2秒，不挡主体",
            "explainer": "金色小字，画面中间偏下（MarginV=200），只补充可核实事实，帮助读者看懂",
            "end_title": "只在最后一镜由后期添加标题文字，AI源片禁止自绘文字",
        },
    }

    fact_check = {
        "status": "英文一手报道交叉核对（CNN、CBS News、NBC/AP、ABC News、Texas Monthly、FOX 7 Austin）+ 时间线索引",
        "as_of": "2026-11-25",
        "legal_note": (
            "1991-12-06 案发；1999-10 逮捕四人，Springsteen 判死刑、Scott 判终身（2001–2002）；"
            "2006–2008 德州刑事上诉法院推翻定罪，2009-10-28 撤销全部指控；2025-09-29 奥斯汀警方认定 "
            "Robert Eugene Brashers 为凶手（1999 年已自杀，从未受审）；2026-02-19 法官 Dayna Blazey 宣告四人事实无罪；"
            "2026-05 市议会批准 3500 万美元和解。禁止写「Brashers 已被定罪」或「凶手已被判刑」。"
        ),
        "sources": [
            {"publisher": "CNN", "date": "2026-05-13", "url": "https://www.cnn.com/2026/05/13/us/yogurt-shop-murders-wrongly-accused-men-settlement", "supports": "3500 万和解、四人平反、Brashers 1999 年自杀、定罪被推翻时间线"},
            {"publisher": "CBS News", "date": "2026", "url": "https://www.cbsnews.com/news/yogurt-shop-murders-are-two-never-identified-customers-key-to-solving-austin-texas-case/", "supports": "1999 年逮捕、供述与翻供、2009 年撤诉、2026-02-19 平反"},
            {"publisher": "NBC News / AP", "date": "2026-02-19", "url": "https://www.nbcnews.com/news/us-news/judge-declares-4-men-wrongly-accused-1991-austin-yogurt-shop-murders-innocent", "supports": "法官 Dayna Blazey 宣告事实无罪"},
            {"publisher": "ABC News", "date": "2025-09-29", "url": "https://abcnews.go.com/US/austin-yogurt-shop-murders-suspect-dna/story", "supports": "警探 Daniel Jackson、2025-06 弹壳送 NIBIN、8 月指甲缝检材匹配"},
            {"publisher": "Texas Monthly", "date": "2026", "url": "https://www.texasmonthly.com/news-politics/yogurt-shop-murders-exoneration/", "supports": "Welborn「Their apology is not accepted」、无警探被追责"},
            {"publisher": "FOX 7 Austin", "date": "2026-05", "url": "https://www.fox7austin.com/news/austin-yogurt-shop-murders-wrongly-accused-suspect-pushes-austin-police-reforms", "supports": "和解金额与 Scott 推动问询程序改革"},
            {"publisher": "Wikipedia", "date": "2026", "url": "https://en.wikipedia.org/wiki/1991_Austin_yogurt_shop_murders", "supports": "案发地点、四名被害人姓名与年龄、判决与撤诉日期索引"},
        ],
        "editorial_cautions": [
            "Brashers 只写「警方认定为凶手」，立刻补「没有经过审判」；不写「已定罪」「已判刑」。",
            "四人一律写「被错误定罪 / 已获正式平反 / 事实无罪」，不写任何暗示其有罪的表述。",
            "四名被害人是未成年人，全片不出现人像（含背影），只以围裙、杯子、座椅、花束等物证与场景呈现。",
            "不写性侵、遗体状态、纵火与枪击的具体过程；不出现任何武器画面。",
            "不转述供述内容，只写「作出供述」「互相指认」。",
            "不点名指控办案人员，只写制度性事实（无物证定罪、定罪被推翻、无人被追责）。",
            "3500 万是市府与三名在世者及 Pierce 家属的和解，不是被害人家属的赔偿。",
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
            "description": voice.get("description", "TODO 试音选定后的音色描述"),
            "language": "zh-CN", "target_characters_per_second": 4.2,
            "alignment": "一镜一句，一镜一条TTS与一条字幕；只在确有必要时加速，不慢放",
        },
        "chapters": chapters, "shots": shots,
        "reference_images": ref_images,
        "reference_revision": revision,
        "reference_designs": {
            "characters": ["C01", "C02", "C03", "C04", "C05"],
            "scenes": ["P%02d" % i for i in range(1, 22)],
            "props": [],
            "note": "C01–C05 为虚构演员式人物参考（警探背影/取证手部/青年嫌犯背影与手部/家属背影）；"
                    "P01–P21 为一九九一年至二零二六年德州奥斯汀同一街区的照片级写实场景参考。",
        },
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
        "## 简短介绍", "",
        presentation["publish_caption"].replace("AI动画情景重现，非真实影像。", ""),
        "警方在二零二五年认定真凶为罗伯特·布拉舍斯——他与奥斯汀毫无关联，早在一九九九年就自杀身亡，从未受审。"
        "二零二六年二月，法官宣告四人事实无罪。",
        "AI动画情景重现，非真实影像；事实依据见 production/yogurt1991/FACT_CHECK.md。",
        "", "## 提问读者一句话", "", presentation["publish_question"], "",
        "## 话题", "", " ".join(presentation["hashtags"]), "",
        "## 片尾", f"{presentation['end_title']}｜{presentation['end_subtitle']}",
    ]) + "\n"
    (HERE / "抖音发布文案.md").write_text(publish, encoding="utf-8")
    print(f"WROTE {len(shots)} shots / {cursor}s / {len(chapters)} chapters / narration chars={sum(len(s['narration']) for s in shots)}")
    return project


if __name__ == "__main__":
    build()
