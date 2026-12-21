#!/usr/bin/env python3
"""《北海道日高町酒吧墙中藏尸案：新年派对隔墙之谜》—— 唯一内容源：解说词、30 镜分镜、参考图、钩子/注释、发布文案。

这是这部片子**唯一需要动脑写的文件**（模板来自 production/templates/build_story.py，
流水线出处是 production/shanghai_freezer_case/build_story.py —— 一部出片、换声、重渲都跑完的成片）。

用法::

    python3 production/hidaka_bar_wall_case/build_story.py            # 写 story.json + screenplay.md + 抖音脚本.md + 抖音发布文案.md

写法规则（都是前作踩出来的，别省）：

- 30 镜 × 6 秒规划网格，时间轴由本文件的 ROWS 顺序自动累加，合计必须正好 180 秒（结尾校验会卡）；
  时长只能是 2–13 秒的整数。每镜一句解说，TTS 一镜一条，字幕与音频逐字一致。
- 解说要有电影感：前 3 秒 = 反常事实 + 强视觉画面（禁静态 UI/波形/纯文字开场、禁绕弯设问）；
  中段每 20–30 秒一个信息钩子；结尾 8 秒 = 金句 → 互动提问 → 落版；记忆锚点数字 ≥ 5 次强调；
  单句 ≤ 屏显一行（≤16 字），关键词加粗放大。详见 `新题目开工手册.md` §3.1 / §10。
- 数字一律写成中文读法（"二零一六年十月十七日""年仅三十二岁"），TTS 和字幕才一致。
- 不写血腥/侵害过程的具体描写（TTS 审核会拒，红线也不允许）。
- STYLE 在每个提示词最前、NEGATIVE 在最后，generate.py 自动拼接；角色锚点原文插入对应镜头。
  提示词钉死"唯一场景"（去 AI 味：纪实感场景/背影侧脸/无唯美空镜），否定词对视频模型基本没用，
  想去掉某样东西就别给它出现的空间。画面按纪实感写法补手法：强明暗对比/浅景深/升格/暖冷对立。
- 参考图：每镜 __ 张（Agnes 2.5 Flash reference 模式 1–5 张），按 reference/approvals.json 登记；
  没有批准参考图，--validate 直接报错（这是设计：先开造型/场景参考，再烧视频额度）。
- 钩子 H1..Hn：白字黑边、居中偏下（MarginV=275）、每条严格 2 秒；金色注释 MarginV=200，只补可核实事实。
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "北海道日高町酒吧墙中藏尸案：新年派对隔墙之谜"
BRANCH = "arena/315d3a6a-desktop-tutorial"
FILM_NAME = "北海道日高町酒吧墙中藏尸案_新年派对隔墙之谜_三分钟_带声音.mp4"

# 全片统一的画面风格前缀（第 1 位拼接）。TODO：把「世界描述」换成本片的地点/年代/道具；
# 后半句（人物只给虚构演员形象、无可读文字、连续运动、16:9、底部字幕安全区）是流水线规则，别删。
# 注意：style_prefix 参与全部 Agnes 镜头的 request_hash，开工后改一个字 = 30 镜全部重做。
STYLE = (
    "【STYLE】北海道日高町冬季纪实情景重现，二零二五年末至二零二六年初；克制的新闻电影质感，"
    "室内钨丝灯暖黄与室外雪冷蓝形成对照，胶片微颗粒、真实杂物、压低饱和度；"
    "人物均为虚构演员，不还原真实人物肖像，优先背影、侧影、手部与肩部特写；"
    "全片横屏16:9，底部字幕安全区低干扰，真实连续运镜，任何招牌与纸面均不可读。"
)
NEGATIVE = (
    "【NEGATIVE】卡通，Q版，动漫，夸张表情，过度饱和，文字，水印，字幕，可读文字，真实姓名，真实肖像，"
    "血腥，伤口，遗体，尸体，绑缚，勒颈过程，性相关内容，暴力过程，武器，枪械，真实警徽，真实医院标识，"
    "畸形手指，多余肢体，人物面部崩坏，低清晰度，画面闪烁，风格突变，竖屏构图，黑边，静态图加推拉，"
    "幻灯片，拼版，伪招牌，伪造监控界面，屏幕文字，案卷可读文字。"
)

# 角色锚点：generate.py 会把锚点原文拼到对应镜头的提示词中。TODO：按本片实际角色增删。
# 命名建议：ROLE / ROLE_BACK / ROLE_SIDE…… 每个角色一个 seed（character_seeds）。
CHARACTERS: dict[str, str] = {
    "HINANO_BACK": "【C01锚点】虚构成年女性演员，代表护士工藤日菜野；黑发束起、素色日常衣着，仅背影/侧影/手部，不还原任何真实肖像。",
    "GRANDMOTHER_HANDS": "【C02锚点】虚构年长女性，仅出现手部、肩背与模糊侧影；朴素针织衫，不展示清晰面孔。",
    "BAR_OWNER_BACK": "【C03锚点】虚构成年男性演员，代表酒吧经营者；深色围裙、短发，仅背影或肩部以下，不还原真实人物。",
    "CUSTOMERS_SILHOUETTE": "【C04锚点】数名虚构成年顾客，冬季日常服装，仅远景背影与局部动作，不出现可辨认面孔。",
    "INVESTIGATOR_BACK": "【C05锚点】虚构调查人员，冬季深色外套与手套，仅背影/手部，不出现警徽、制服标识或真实面孔。",
}
CHARACTER_SEEDS: dict[str, int] = {
    "HINANO_BACK": 2026124401,
    "GRANDMOTHER_HANDS": 2026124402,
    "BAR_OWNER_BACK": 2026124403,
    "CUSTOMERS_SILHOUETTE": 2026124404,
    "INVESTIGATOR_BACK": 2026124405,
}

# 参考图批准前不得启动视频生成；这里先声明计划中的角色资产编号。
CHARACTER_REFERENCE_IDS: dict[str, str] = {
    "HINANO_BACK": "C01",
    "GRANDMOTHER_HANDS": "C02",
    "BAR_OWNER_BACK": "C03",
    "CUSTOMERS_SILHOUETTE": "C04",
    "INVESTIGATOR_BACK": "C05",
}

# duration, narration, visual beat, design references, character roles, camera, sound, color
# TODO：把下面 30 行改成本片内容。reference ids 对应 reference/approvals.json 里 approved 的条目；
# characters[] 里的角色名必须在 CHARACTERS 里登记；duration 为整数秒、2–13、合计必须正好 180。
ROWS = [
    # ---------------- N01：失踪从跨年夜开始 ----------------
    (6, "客人围着章鱼烧笑谈；据报道，失踪护士就在酒吧一墙之隔。",
     "章鱼烧铁板与升起的蒸汽占据画面前景，边缘仅有几位成年顾客的虚焦肩背轮廓；背景是一整面连续无缝的素木墙和一盏暖灯。画面绝不出现货架、柜台、酒瓶、杯架、菜单、屏幕、招牌、计分器或任何文字标记。",

     "", ["CUSTOMERS_SILHOUETTE"], "固定近景从章鱼烧蒸汽缓慢横移至素木墙；不扫向柜台或房间陈设",
 "室内人声与烤盘轻响渐渐压低，低频环境声", "暖黄派对灯与墙角冷蓝阴影强烈对照"),
    (6, "她叫工藤日菜野，二十八岁；祖母以为，她元旦会去上班。",
     "朴素日式厨房里，祖母的手把两只茶杯放在桌上，年轻女性的外套搭在空椅背；不出现可读文字。",
     "", ["GRANDMOTHER_HANDS", "HINANO_BACK"], "桌面浅景深推近，焦点从空椅移到祖母微颤的手", "茶杯轻碰桌面的声音，屋内时钟微响", "记忆段落暖木色，克制不过度煽情"),
    (6, "她没出现，祖母当天报警；这是警方接到的最早失踪线索。",
     "冬日清晨的日式厨房，空椅、桌面朝下的手机与窗外雪光；没有人物，画面停留在无人回应的家中。",
     "SC02", [], "从空椅缓慢推近到屏幕朝下的手机，不点亮屏幕", "屋内时钟轻响，随后安静", "暖色退去，冷灰光进入"),
    (6, "监控把时间钉在前一天下午四点：她在住家附近买东西。",
     "冬日下午的日高町居民街，虚构女性背影提着无标记纸袋走过一段无店招的临街窗面；构图只见雪路和普通房屋，不出现商店门头、品牌色、标识或监控界面。",
     "", ["HINANO_BACK"], "稳定远景缓慢平移，保持人与街道同框", "远处汽车驶过、雪水滴落", "冷灰蓝现实段，人物边缘略逆光"),
    (6, "她告诉祖母，跨年要和男友过，元旦还要照常上班。",
     "傍晚厨房门口，年轻女性背影轻轻拥抱年长女性，桌上摆着简单年夜菜，两人都不露正脸。",
     "", ["HINANO_BACK", "GRANDMOTHER_HANDS"], "肩后跟拍，停在相握的手上", "厨房锅盖轻响，屋外冬风", "暖色记忆与窗外蓝色夜色对照"),
    # ---------------- N02：她的生活与那间酒吧 ----------------
    (6, "可约定的早晨没有等到她；祖母再也联系不上这个孙女。",
     "同一张厨房桌，手机屏幕朝下、没有界面文字；祖母坐在空椅旁，窗外晨光渐冷。",
     "", ["GRANDMOTHER_HANDS"], "从空椅低角度缓慢绕到停住的电话", "轻微震动后归于安静", "暖色退去，冷灰光进入"),
    (6, "二零二五年夏天，她刚在当地医院开始护士工作，人生才起步。",
     "医院走廊中，虚构护士全程严格背对镜头、只见后脑与肩背，穿纯色深蓝无口袋、无徽章、无字样的简洁上衣，持续向明亮病区深处行走；不展示衣服正面或胸口，不出现白大褂、衣架、储物柜、门牌、设备、告示、标志或任何文字，走廊墙面保持空白。",
     "", ["HINANO_BACK"], "浅景深跟随肩后前行，门口短暂过曝", "布料摩擦与医院远处脚步", "较暖的夏日光，转向清冷病区"),
    (6, "认识她的人说，她认真可靠；闲暇时，她还对狩猎很感兴趣。",
     "桌上整齐摆着护理鞋、素色手套与登山背包；女性只以手部整理装备，不出现枪械或猎物。",
     "", ["HINANO_BACK"], "微距浅景深扫过物件，手部动作自然连续", "拉链声、室外松林风声", "自然绿灰与手部暖光"),
    (6, "报道说，酒吧老板有狩猎执照；这或许让两人有了共同话题。",
     "酒吧关门后的吧台边，两个虚构成年人只见肩背与手势，桌上放着无字地图和咖啡杯，彼此保持距离。",
     "", ["HINANO_BACK", "BAR_OWNER_BACK"], "越肩浅景深缓慢横移，不切正脸", "玻璃杯轻碰、门外风声", "室内暖光、门缝冷光"),
    (6, "那家店在国道旁二楼，有吧台、包厢和飞镖机，是熟客去处。",
     "虚构日高町国道边二楼小酒吧，从入口走过吧台、卡座，停在飞镖机旁；无可读招牌、无真实店名。",
     "", ["CUSTOMERS_SILHOUETTE"], "一镜到底的慢速长跟拍，前景掠过空椅", "飞镖轻响、低声交谈", "暖色灯罩下保留深暗角落"),
    # ---------------- N03：关系与跨年期限 ----------------
    (6, "老板松仓俊彦当时也有妻儿；两人的关系，后来成了调查重点。",
     "吧台内侧，虚构男性只见肩背与双手，慢慢解下深色围裙并放在空桌面；画面不出现照片、相框、家庭成员或其他人物。",
     "", ["BAR_OWNER_BACK"], "从围裙结扣特写缓慢移到空桌面，人物始终背对镜头", "布料摩擦，音乐压低", "低饱和暖色，阴影占画面一半"),
    (6, "庭审中，检方还原两人关系：二零一九年相识，工藤常去松仓的酒吧。",
     "虚构酒吧早期回忆，年轻女性背影第一次走进门，老板从吧台抬头，空间内只有少量客人。",
     "", ["HINANO_BACK", "BAR_OWNER_BACK"], "门外跟入后绕过吧台，慢动作一拍", "门铃声、杯具声渐起", "温暖琥珀色回忆段"),
    (6, "按这一版本，她于二零二五年三月离婚，是为了与松仓再婚。",
     "日间简洁室内窗口前，虚构女性背影捏着完全空白的文件夹，玻璃只反射窗外雪光；背景为干净空白墙面，不出现公告板、通知、海报、标牌或机构标识。",
     "", ["HINANO_BACK"], "隔着玻璃慢推，焦点在手指与文件边缘", "大厅回声与翻纸声", "中性灰色现实光"),
    (6, "同一说法还提到，她要求松仓年内离婚；当时他仍有妻子。",
     "昏暗客厅里，男人背影站在门边，桌上两枚素戒分开放置，窗外积雪反光。",
     "", ["BAR_OWNER_BACK"], "固定中景，灯光从暖色慢慢降到冷色", "暖气声与远处车辆声", "冷暖分区，强对比"),
    (6, "辩方则主张，所谓离婚约定只是工藤单方面制作的文书，松仓并无离婚打算。",
     "法庭桌面，两只虚构律师的手分别压住空白文件一端，文件没有字迹，镜头缓慢横移。",
     "SC01", [], "俯拍横移，停在相隔的双手之间", "纸张摩擦与室内空响", "中性冷灰，避免戏剧化"),
    (6, "一方称有约定，一方说没有；控辩对这段关系各执一词。",
     "狭长走廊两端各站一名虚构人物的背影，中间一盏灯忽明忽暗，双方始终隔着距离。",
     "", ["HINANO_BACK", "BAR_OWNER_BACK"], "居中对称缓慢后退，轻微希区柯克式空间拉伸", "低频钟摆声，不叠加恐怖音效", "走廊一端暖、一端冷"),
    (6, "检方所述的承诺期限，正是二零二五年的最后一天。",
     "冬夜木桌上，一张完全空白的纸被轻轻翻过；窗外雪夜，桌面只亮一盏台灯。画面中不出现日历、数字、字母、格线、印刷或任何纸面文字。",
     "SC02", [], "微距慢动作翻页，镜头沿纸边落到窗外雪夜", "纸页翻动声和风声", "台灯暖黄对抗窗外深蓝"),
    # ---------------- N04：最后行踪与失踪调查 ----------------
    (6, "那个日期逼近时，两人的关系究竟发生了什么，仍有争议。",
     "一条狭窄公寓走廊，两个不同方向的脚步影子短暂交错后分别离开，画面不展示冲突。",
     "", ["HINANO_BACK", "BAR_OWNER_BACK"], "低机位跟随脚步，停在闭合的门前", "脚步声逐渐远去", "阴影切割空间，冷色调"),
    (6, "十二月三十一日下午四点，最后一次监控拍到她在附近买东西。",
     "同一街角的远景复现，虚构女性背影拿着纸袋走进暮色，天光迅速变暗；无监控叠字。",
     "", ["HINANO_BACK"], "固定远景中轻微推进，末尾短暂升格", "车轮过水声与冬风", "灰蓝夜色，路灯暖点"),
    (6, "检方指控工藤在家中遇害；辩方则否认杀人。",
     "公寓楼外的门廊亮着一盏灯，远处一辆车停下又驶离；室内不可见，不表现任何施害过程。",
     "", ["BAR_OWNER_BACK"], "从街道长焦缓慢推进到空门廊，保持克制", "车门轻响、发动机远去", "冷蓝夜景，门灯形成强烈暖色光斑"),
    (6, "起诉书进一步指称，遗体被运回酒吧，藏进墙后，再以木板封住。",
     "紧贴连续素木板墙的储物间特写；画面只见一双穿纯色袖子的手将一块无标记木板缓慢贴向墙面，人物背影仅在画面边缘虚焦。背景除空白木墙外绝无门窗、货架、酒瓶、杯具、相框、照片、装饰或其他物件；不展示遗体。",

     "", ["BAR_OWNER_BACK"], "极近景固定在手和木板范围，沿素木纹缓慢推进；不横摇揭示房间，不出现人物正面，木板遮满画面后黑场半拍", "木板轻触墙面的钝响，随即静音半拍", "窄束冷光，深暗阴影"),
    (6, "警方拆开储物间木板，发现墙内约一张榻榻米大的空间。",
     "调查人员戴手套移开木板，手电光照进狭小空腔；空间保持空镜，不出现遗体或血迹。",
     "", ["INVESTIGATOR_BACK"], "手电光束跟随推进，镜头在空腔边缘停住", "木板拆卸声、手电开关声", "冷白光与暗部高反差"),
    # ---------------- N05：派对、异味与墙后发现 ----------------
    (6, "更刺眼的是，酒吧一月二日就重新营业，熟客照常进店。",
     "新年夜色中的同一家虚构酒吧重新亮灯，几位顾客脱下外套走向吧台，木墙在背景里保持安静。",
     "", ["CUSTOMERS_SILHOUETTE", "BAR_OWNER_BACK"], "门外跟拍入店，掠过挂衣钩后推进吧台", "门铃、衣架声、室内交谈", "外冷内暖，反差明显"),
    (6, "顾客向媒体回忆，店里开着几台空气清净机，异味引人注意。",
     "吧台附近排列几台无品牌空气净化器，虚构顾客侧影停顿并交换眼神，画面不出现可辨认脸。",
     "", ["CUSTOMERS_SILHOUETTE"], "浅景深从机器指示灯移到顾客停住的手", "风扇低鸣压过背景交谈", "冷色灯光渗入暖色酒吧"),
    (6, "章鱼烧派对照常举行；飞镖区旁的墙后，却藏着失踪的工藤。",
     "聚会桌上的章鱼烧冒着热气，客人举杯说笑；背景虚焦处是飞镖机旁那面普通木墙。",
     "", ["CUSTOMERS_SILHOUETTE"], "先微距拍食物，再拉焦到墙面，保持连续运动", "烤盘滋滋声、人声渐远", "暖色前景与冷暗墙面强对照"),
    (6, "一月十日，警方在店内找到遗体；失联约十天的线索终于收束。",
     "清晨后的酒吧被封控，调查人员从储物间取下木板；镜头只见背影、手电与空腔边缘，不见遗体。",
     "", ["INVESTIGATOR_BACK"], "肩后跟拍进入储物区，停在被打开的墙面", "脚步与手套摩擦声，避免警笛轰鸣", "冷灰现实色，局部高光"),
    (6, "松仓当天因涉嫌遗弃遗体被捕；警方确认死者是工藤日菜野。",
     "冬日清晨，虚构调查人员带一名男性背影走出楼门，镜头留在门外，不展示面部或警徽。",
     "", ["INVESTIGATOR_BACK", "BAR_OWNER_BACK"], "长焦静观后缓慢下摇到雪地脚印", "远处车门关闭声", "低饱和冷蓝，简洁克制"),
    # ---------------- N06：只用少量时间交代庭审 ----------------
    (6, "二月，检方以杀人和遗弃起诉；十一月开审，他承认遗弃、否认杀人。",
     "札幌地方法院式样的虚构走廊，律师抱着无字卷宗快步经过，门在身后合上，不出现真实徽章。",
     "SC01", [], "跟随卷宗短跑后减速，聚焦关上的法庭门", "鞋跟回声和文件声", "冷灰蓝，浅景深"),
    (6, "死因争议仍在：辩方主张她可能自杀；截至十二月五日，尚未宣判。",
     "空法庭中控方与辩方桌席相对，中央证物台保持空白，法官席无人；不显示判决书。",
     "SC01", [], "沿中间过道缓慢后退，在空席处停住", "法庭空调声与一记轻微钟声", "平衡冷色，不做胜负式强调"),
    (6, "祖母说，日菜野是她活着的意义。你觉得，哪条线索最关键？",
     "祖母的手轻轻整理空椅上的外套，窗外天色渐亮，镜头停留在空椅与握紧的手，最后淡出系列落版。",
     "", ["GRANDMOTHER_HANDS"], "慢速推近后停住，最后两秒干净落版", "室内轻微晨风与布料声", "暖光回归，温柔但不煽情"),
]

# 章节边界（start 秒, end 秒, 章名）。TODO：按解说节奏重切；章内镜头自动归章。
CHAPTER_BOUNDS = [
    (0, 30, "失踪的约定"),
    (30, 60, "她的人生与酒吧"),
    (60, 102, "关系与跨年期限"),
    (102, 144, "最后行踪与警方调查"),
    (144, 168, "新年营业与墙后发现"),
    (168, 180, "庭审与判决待宣"),
]

SEED_OVERRIDES: dict[int, int] = {
    # 个别镜头对种子重新抽样时登记：3: 20261020,
}

# 钩子大字（白字黑边、居中偏下 MarginV=275、每条严格 2 秒）。TODO：按本片填写；没有钩子就留 []。
HOOKS = [
    {"id": "H1", "start": 0.0, "end": 2.0, "text": "派对隔墙之外", "style": "big_white_black_outline"},
    {"id": "H2", "start": 18.0, "end": 20.0, "text": "最后一次露面", "style": "big_white_black_outline"},
    {"id": "H3", "start": 36.0, "end": 38.0, "text": "她的人生刚开始", "style": "big_white_black_outline"},
    {"id": "H4", "start": 90.0, "end": 92.0, "text": "两种关系版本", "style": "big_white_black_outline"},
    {"id": "H5", "start": 96.0, "end": 98.0, "text": "期限落在跨年夜", "style": "big_white_black_outline"},
    {"id": "H6", "start": 108.0, "end": 110.0, "text": "最后监控：四点", "style": "big_white_black_outline"},
    {"id": "H7", "start": 132.0, "end": 134.0, "text": "酒吧照常营业", "style": "big_white_black_outline"},
    {"id": "H8", "start": 150.0, "end": 152.0, "text": "墙后终于找到她", "style": "big_white_black_outline"},
    {"id": "H9", "start": 168.0, "end": 170.0, "text": "判决还没宣告", "style": "big_white_black_outline"},
]

# 金色注释（MarginV=200，只补可核实事实/时间线/术语）。
EXPLAINERS = [
    {"start": 36.2, "end": 41.6, "text": "二零二五年七月起任护士", "color": "gold"},
    {"start": 66.2, "end": 71.6, "text": "以下为检方庭审主张", "color": "gold"},
    {"start": 108.2, "end": 113.6, "text": "监控时间：十二月三十一日约十六时", "color": "gold"},
    {"start": 126.2, "end": 131.6, "text": "警方于一月十日发现遗体", "color": "gold"},
    {"start": 162.2, "end": 167.6, "text": "起诉不等于判决", "color": "gold"},
]

HIGHLIGHT_PHRASES = [
    "工藤日菜野", "二十八岁", "四点", "跨年", "一月十日", "十天", "尚未宣判",
]

PUBLICATION_DESCRIPTION = (
    "二十八岁护士工藤日菜野跨年前失联，元旦未到岗，祖母报警。警方沿失踪线索调查，"
    "一月十日在日高町一间酒吧墙后发现她的遗体。检方与辩方对死亡经过各执一词；截至二零二六年十二月五日，案件尚未宣判。"
    "片中画面为AI情景重现，非历史影像或案件证据。"
)
READER_QUESTION = "你觉得这起案子里，最后一次监控、酒吧异味，还是墙内空间最关键？"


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
        "end_title": "北海道日高町酒吧墙内遗体案",
        "end_subtitle": "跨年失踪 · 截至二零二六年十二月五日尚未宣判",
        "title_start": 174.6,
        "title_end": 179.5,
        "cover_text": "跨年失联，墙后约十天",
        "cover_concept": "使用 production/mystery-cover-template 系列模板，两行标题：跨年失联 / 墙后约十天；只能使用本期已生成视频截图，不用AI另造画面冒充截图。",
        "publish_title": "北海道酒吧墙后找到失踪护士：失联约十天后",
        "hashtags": ["#北海道日高町", "#真实案件", "#案件纪实", "#判决待宣", "#迷案解码人"],
        "caption_policy": {
            "regular": "白字黑边，底部居中安全区（MarginV=62），逐镜与旁白逐句同步；关键词金色高亮并放大",
            "hook": "白字黑边，大号字幕，居中偏下（MarginV=275），每条停留2秒，不挡主体",
            "explainer": "金色小字，画面中间偏下（MarginV=200），只补充可核实事实，帮助读者看懂",
            "end_title": "只在最后一镜由后期添加标题文字，AI源片禁止自绘文字",
        },
    }

    fact_check = {
        "status": "核实完成：公开报道与庭审进展；未使用判决后续",
        "as_of": "2026-12-05",
        "legal_note": "截至2026-12-05尚无判决；检方指控杀人及遗弃遗体，辩方否认杀人并主张其他可能。不得称松仓为凶手或已定罪。",
        "sources": [
            {"publisher": "UHB北海道文化放送", "date": "2026-01-16", "url": "https://www.uhb.jp/news/single.html?id=56650", "supports": "工藤人物背景、护士工作、狩猎兴趣、12月30日对祖母的交代、12月31日约16时监控、酒吧布局及1月10日发现遗体"},
            {"publisher": "每日新闻", "date": "2026-01-10", "url": "https://mainichi.jp/articles/20260110/k00/00m/040/105000c", "supports": "最初的遗弃遗体逮捕、警方搜索、失踪报案和木板封住的墙内空间"},
            {"publisher": "中央社", "date": "2026-01-12", "url": "https://www.cna.com.tw/news/aopl/202601120002.aspx", "supports": "顾客关于1月2日营业、空气清净机与异味的转述；故事中明确标注为媒体/顾客说法"},
            {"publisher": "UHB北海道文化放送", "date": "2026-02-21", "url": "https://www.uhb.jp/news/single.html?id=57503", "supports": "杀人及遗弃遗体起诉、墙体开口与储藏空间、酒吧营业情况"},
            {"publisher": "每日新闻", "date": "2026-11-26", "url": "https://mainichi.jp/articles/20261126/k00/00m/040/273000c", "supports": "初公判，被告承认遗弃遗体、否认杀人；检辩双方立场"},
            {"publisher": "HBC北海道放送", "date": "2026-12-04", "url": "https://newsdig.tbs.co.jp/articles/hbc/3135887?display=1", "supports": "检辩双方的庭审口径及判决预定时间；截至核查日尚未判决"},
            {"publisher": "HBC北海道放送", "date": "2026-12-04", "url": "https://newsdig.tbs.co.jp/articles/hbc/3135887?page=2", "supports": "关系时间线、检方说法与辩方对离婚约定的异议"},
            {"publisher": "HBC北海道放送", "date": "2026-12-04", "url": "https://newsdig.tbs.co.jp/articles/hbc/3135887?page=3", "supports": "祖母的庭审陈述及判决待宣状态"},
        ],
        "editorial_cautions": [
            "以2026-12-05为截点；判决定于12月11日，当前剧本不得写出后续判决或刑期。",
            "关系、离婚期限与作案过程须明确归属检方指控；辩方主张需单独说明，不写成法院认定。",
            "顾客对异味、空气清净机的说法属于媒体转述，不等于警方结论；不能说全体顾客知情。",
            "使用受害者公开姓名仅为识别案件；AI人物为虚构演员式示意，不还原真实肖像。",
            "不呈现遗体、勒颈或任何作案过程；AI情景重现标注非真实影像，不作为案件证据。",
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
            "description": voice.get("description", "待用户试听并选择的普通话旁白音色"),
            "language": "zh-CN", "target_characters_per_second": 4.2,
            "alignment": "一镜一句，一镜一条TTS与一条字幕；只在确有必要时加速，不慢放",
        },
        "chapters": chapters, "shots": shots,
        "reference_images": ref_images,
        "reference_revision": revision,
        "reference_designs": {
            "characters": ["C01", "C02", "C03", "C04", "C05"],
            "scenes": ["SC01", "SC02"],
            "props": [],
            "note": "参考图资产仅为待设计清单；须制作、登记并批准后方可运行 --validate 或生成视频。",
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
        PUBLICATION_DESCRIPTION,
        "", "## 提问读者一句话", "", READER_QUESTION, "",
        "## 话题", "", " ".join(presentation["hashtags"]), "",
        "## 片尾", f"{presentation['end_title']}｜{presentation['end_subtitle']}",
    ]) + "\n"
    (HERE / "抖音发布文案.md").write_text(publish, encoding="utf-8")
    print(f"WROTE {len(shots)} shots / {cursor}s / {len(chapters)} chapters / narration chars={sum(len(s['narration']) for s in shots)}")
    return project


if __name__ == "__main__":
    build()
