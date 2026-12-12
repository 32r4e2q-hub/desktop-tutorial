#!/usr/bin/env python3
"""《岛根女大学生遇害案：七年后，关键影像指向已死男子》—— 唯一内容源：解说词、30 镜分镜、参考图、钩子/注释、发布文案。

这是这部片子**唯一需要动脑写的文件**（模板来自 production/templates/build_story.py，
流水线出处是 production/shanghai_freezer_case/build_story.py —— 一部出片、换声、重渲都跑完的成片）。

用法::

    python3 production/shimane_hiraoka2009/build_story.py            # 写 story.json + screenplay.md + 抖音脚本.md + 抖音发布文案.md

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
TITLE = "岛根女大学生遇害案：七年后，关键影像指向已死男子"
BRANCH = "arena/315d3a6a-desktop-tutorial"
FILM_NAME = "岛根女大学生遇害案_七年后，关键影像指向已死男子_三分钟_带声音.mp4"

# 全片统一的画面风格前缀（第 1 位拼接）。TODO：把「世界描述」换成本片的地点/年代/道具；
# 后半句（人物只给虚构演员形象、无可读文字、连续运动、16:9、底部字幕安全区）是流水线规则，别删。
# 注意：style_prefix 参与全部 Agnes 镜头的 request_hash，开工后改一个字 = 30 镜全部重做。
STYLE = (
    "【STYLE】二零零九年日本岛根县滨田市与广岛县北广岛町的纪实情景复原，冷湿海风、普通郊区商场、学生宿舍与山林；"
    "现实调查使用冷蓝灰与硬侧光，回忆场景仅少量暖色，画面有自然杂物、阴影和真实曝光落差；"
    "电影级写实摄影，浅景深与缓慢但持续的真实运镜，演员均为虚构复合形象，不还原任何真实人物长相；"
    "横屏十六比九，底部字幕安全区，AI动画情景重现，非真实影像。"
)
NEGATIVE = (
    "【NEGATIVE】动漫，卡通，夸张表情，真实人物肖像，真实姓名，伤口，遗体，血腥，肢解，绑缚，窒息过程，侵害过程，"
    "犯罪教程，武器特写，真实涉案照片，警徽，制服编号，品牌标识，文字，水印，字幕，数字，伪文字，招牌，海报，路牌，"
    "可辨识文件内容，夸张哭泣，恐怖片怪物，畸形手指，多余肢体，脸部崩坏，过度磨皮，静态图加推拉，幻灯片，分屏，拼版，竖屏，黑边。"
)

# 角色锚点：generate.py 会把锚点原文拼到对应镜头的提示词中。TODO：按本片实际角色增删。
# 命名建议：ROLE / ROLE_BACK / ROLE_SIDE…… 每个角色一个 seed（character_seeds）。
CHARACTERS: dict[str, str] = {
    "VICTIM_BACK": "【被害人视觉锚点】十九岁日本女大学生虚构复合形象；只拍背影、肩部或手部，不出现正脸；米色开衫、深蓝裙、素色单肩包；不表现受害过程。",
    "SUSPECT_SHADOW": "【嫌疑人视觉锚点】三十岁出头日本男性虚构复合形象；深灰外套、浅色衬衫、深色长裤；只用背影或阴影侧身，平静克制，不演绎犯罪行为，不暗示真实长相。",
    "INVESTIGATOR": "【调查人员视觉锚点】五十岁左右日本男性虚构调查员；深色便装、灰发；不出现警徽、编号或可识别机构标记；仅在证据整理场景出现。",
    "CLASSMATE_BACK": "【同学视觉锚点】十九岁左右日本女大学生虚构复合形象；橄榄绿外套、短发、素色肩包；仅背影，不代表任何真实证词。",
    "FAMILY_BACK": "【家属视觉锚点】五十岁左右日本女性虚构复合形象；深蓝外套与灰围巾，仅远景背影；不伪造真实发言或表情。",
    "HIKER_BACK": "【登山者视觉锚点】六十岁左右日本男性虚构复合形象；棕色登山外套、橄榄色针织帽、背包；仅背影；不还原真实目击者。",
}
CHARACTER_SEEDS: dict[str, int] = {
    "VICTIM_BACK": 20261201, "SUSPECT_SHADOW": 20261202,
    "INVESTIGATOR": 20261203, "CLASSMATE_BACK": 20261204,
    "FAMILY_BACK": 20261205, "HIKER_BACK": 20261206,
}

# 角色代号 → 已批准参考图资产编号（与 reference/approvals.json 的键一致）。
# generate.py 按它解析每镜的 characters[] → 参考图 URL；参与全部 request_hash——
# 一旦与已烧掉的批次不一致，渲染会拒绝使用已签收片段。开工后不要随意改动。
CHARACTER_REFERENCE_IDS: dict[str, str] = {
    "VICTIM_BACK": "R01",
    "SUSPECT_SHADOW": "R02",
    "INVESTIGATOR": "C03",
    "CLASSMATE_BACK": "R04",
    "FAMILY_BACK": "R05",
    "HIKER_BACK": "R06",
}

# duration, narration, visual beat, design references, character roles, camera, sound, color
# TODO：把下面 30 行改成本片内容。reference ids 对应 reference/approvals.json 里 approved 的条目；
# characters[] 里的角色名必须在 CHARACTERS 里登记；duration 为整数秒、2–13、合计必须正好 180。
ROWS = [
    # N01：反常事实与失踪（00:00–00:30）
    (6, "七年之后，警方从被删除过数据的数码相机里，找到了关键影像。", "唯一场景：昏暗证据室的木桌，戴手套的手翻转无品牌数码相机，屏幕保持黑色；只出现相机与桌面，强侧光、浅景深，不出现照片内容", "S06", [], "微距缓慢推进，焦点从机身滑向USB", "轻微塑料触碰声与低室内底噪", "冷蓝灰，黑位深，亮部克制"),
    (6, "但线索指向的那名男子，在案件发生后不久就已经死亡。", "唯一场景：夜色中的空旷山路，远处车灯穿过雨雾后消失，前景只有护栏和湿路面；无人、无事故残骸", "S02", [], "低机位沿护栏缓慢横移，灯光远去", "夜风与远处车辆掠过声", "冷青灰，强明暗对比"),
    (6, "时间回到二零零九年，岛根县的滨田市。", "唯一场景：二零零九年滨田市普通街区的黄昏，旧式电线、低矮店面与潮湿路面，画面无可读招牌和文字", "S01", [], "高位缓慢下降至街道水平线", "海风、远处车辆与电线轻响", "回忆段微暖，但阴影保持冷"),
    (6, "十九岁的平冈都，是当地大学一年级的学生。", "唯一场景：校园宿舍窗边的桌面，摊开的无字笔记本、素色单肩包与一盏台灯；不出现人物正脸或可读文字", "S03", [], "浅景深从空椅移向书包", "纸张轻响与宿舍远处脚步声", "室内暖灯与窗外冷蓝对照"),
    (6, "十月二十六日，她在商场打完工，走进了夜色。", "唯一场景：普通郊区商场员工出口外的湿夜停车场，年轻女子仅以背影离开，米色开衫、深蓝裙和单肩包", "", ["VICTIM_BACK"], "固定低机位后拉，人物渐远", "自动门关闭声、雨滴与远车声", "冷暖灯光交界，人物背光"),
    (6, "那一晚，她没有回到宿舍；家人再也联系不上她。", "唯一场景：安静的大学宿舍走廊，短发女同学背影停在一扇关闭的房门前，橄榄绿外套；墙面无告示、号码或文字", "", ["CLASSMATE_BACK"], "从走廊远端长跟拍，停在空门前", "日光灯嗡鸣与渐远脚步", "冷白顶灯形成硬阴影"),
    # N02：搜寻与发现（00:36–01:00）
    (6, "电话始终没有接通，家人察觉异常后报了警。", "唯一场景：深夜宿舍桌面，一部旧款翻盖手机静置在木桌上，屏幕熄灭；旁边是未打开的信封和空椅，不出现文字", "S03", [], "镜头贴桌缓慢掠过熄灭的屏幕", "电话振动后归于安静，室内底噪", "冷灰色，手机反光微弱"),
    (6, "警方开始沿着她最后出现的路线，寻找可能的目击线索。", "唯一场景：小型调查会议室里，便衣调查员背影站在空白白板旁，桌面只有无标签封套；没有路线图、制服徽章或文字", "S06", [], "肩后缓慢推近，焦点落在手指划过空白地图", "纸张摩擦与钟表轻响", "硬侧光，冷色现实段"),
    (6, "可是离开商场之后，那段夜路没有留下清晰的目击答案。", "唯一场景：滨田市夜间街道与路口，空荡人行道、关门店面和一盏闪烁路灯；无人、无可读标志", "S01", [], "沿路边低位缓慢前移", "风声与稀疏车流", "高反差冷蓝，浅景深"),
    (6, "十一月六日，广岛县北广岛町的臥龙山，发现了女性遗体。", "唯一场景：十一月山林山道，一名登山者停下脚步望向林间；画面只见背影与雾气，不出现任何遗体、血迹或物证", "", ["HIKER_BACK"], "远景缓慢推近，树枝前景遮挡", "湿叶、风声与脚步停顿", "冷绿灰，局部光束"),
    (6, "警方确认，死者是失踪十多天的平冈都。", "唯一场景：山林边缘的搜寻现场，警戒线之外只有警灯在雾中反射，画面不出现遗体或可辨识文字", "S05", [], "长焦缓慢横移，警灯虚化", "远处对讲机噪音不可辨词，风声", "冷色，警灯少量红蓝反光"),
    # N03：七年悬案（01:06–01:30）
    (6, "岛根与广岛两县警方随即组成联合调查本部。", "唯一场景：普通会议室里的两张空椅、一张长桌与空白白板，桌面没有文件或地图；没有制服徽章或文字", "S06", [], "从空椅滑向地图墙，人物只作侧后景", "纸张翻动、空调低噪", "中性冷灰，硬侧光"),
    (6, "山林给出了发现地点，却没有说明她究竟在哪里遇害。", "唯一场景：臥龙山雾中岔路，湿树根、石阶与两条消失在林中的路径；无人物、无遗留物", "S05", [], "从岔路中央缓慢俯冲前移", "林间风与水滴声", "深绿黑位，薄雾逆光"),
    (6, "案发地点、具体经过和动机，公开信息都没有给出答案。", "唯一场景：空置调查室里，一张没有文字的白板和空椅，板上没有照片、字迹或符号", "S06", [], "慢慢拉焦，由白板虚化到空椅", "空调声渐弱", "低饱和冷灰，留白"),
    (6, "调查跨过县界，也跨过最初几个月，线索仍然稀少。", "唯一场景：岛根与广岛交界的山路，雨后路面向远处弯去，路边只有无标记护栏", "S02", [], "高位俯拍沿弯道缓慢下降", "雨后滴水与远处风声", "冷青色，远景雾化"),
    (6, "七年里，警方不断重看旧资料，案件却迟迟没有突破。", "唯一场景：空置调查会议室的桌面上放着几只无标签纸箱和空白封套，背景是完全空白的白板；无人物无文字", "S06", [], "沿空桌缓慢平移，焦点落在空白封套", "纸箱轻响、灯管嗡鸣", "暗部厚重，冷色"),
    (6, "更反常的是，后来被警方锁定的男子，早已不在人世。", "唯一场景：老式住宅房间里，男子背影站在窗帘旁，面部完全沉入阴影，动作克制，无任何犯罪行为", "", ["SUSPECT_SHADOW"], "缓慢绕至侧后方，停在肩线", "窗外风声与室内钟摆", "背光剪影，强明暗"),
    # N04：关键影像浮现（01:42–02:00）
    (6, "二零零九年十一月八日，他在山口县一场交通事故中死亡。", "唯一场景：夜间高速公路护栏与雨后的空路面，远处车辆灯光掠过；不展示事故现场、车辆残骸或伤亡", "S02", [], "低机位沿路肩缓慢移动", "轮胎远去声与风声", "冷色，远灯虚化"),
    (6, "遗体发现两天后，调查最重要的对象已无法接受询问。", "唯一场景：普通调查会议室里一把空椅、一张素桌与关闭的门；无人物无文字，不出现观察窗或警徽", "S06", [], "缓慢推向空椅，最后停住", "荧光灯与门外轻微回响", "冷灰、留白"),
    (6, "直到二零一六年，警方重新检查与这名男子有关的遗物。", "唯一场景：证据室木桌上放着无品牌数码相机和USB，调查员戴手套翻看相机外壳", "S06", [], "微距从USB移向相机，浅景深", "手套摩擦桌面、设备轻响", "硬侧光，冷暖对立"),
    (6, "相机和USB中的一批已删除图像，终于被技术人员恢复。", "唯一场景：黑暗证据室的显示器只反射模糊光点，屏幕内容不可见；桌边是相机与USB，无任何可读界面", "S06", [], "从显示器反光缓慢拉焦至存储设备", "电脑风扇低噪，不出现提示音", "蓝黑色，浅景深"),
    (6, "警方称，这些图像把被害人和相关物证，连到了男子身上。", "唯一场景：证据室桌面上的相机、USB与空白封套形成三角构图；不展示图像内容，不出现遗体", "S06", [], "俯拍缓慢旋转四分之一圈", "纸封套轻响与室内底噪", "冷灰高反差"),
    (6, "这属于警方调查判断，并没有经过法庭质证。", "唯一场景：无人法庭旁的空走廊，一扇关闭的门与长椅，墙面没有标牌和文字", "S08", [], "长焦压缩空间，慢慢后退", "空旷脚步回声", "冷白到深灰渐变"),
    # N05：移送与法律边界（02:06–02:30）
    (6, "七年后，警方的调查方向终于指向这个已经死亡的男子。", "唯一场景：调查室桌上无字时间线纸条被一只戴手套的手轻轻收拢，不出现真实姓名、日期或照片", "S06", [], "俯拍推近后停在空白纸面", "纸张摩擦声", "现实段冷灰，克制"),
    (6, "二零一六年十二月，警方以杀人等嫌疑将他移送检察机关。", "唯一场景：日本地方检察机关建筑外的雨夜台阶，远景空无一人，墙面无徽标、招牌或文字", "S09", [], "缓慢仰拍建筑线条，不显门牌", "雨声与远处车辆声", "冷蓝色，硬侧光"),
    (6, "但移送不等于定罪；这名被移送者已经无法出庭。", "唯一场景：空法庭木质长椅与关闭的法庭门，画面没有法徽、文字或人物", "S08", [], "沿长椅缓慢横移，停在空位", "木地板回响与钟声", "低饱和冷色"),
    (6, "二零一七年一月，检方因被疑人死亡，作出不起诉处理。", "唯一场景：办公桌上一张完全空白的文件封套被合上，旁边只有熄灭的台灯；无可读文字", "S06", [], "顶拍慢慢合拢封套", "纸页合拢声", "中性灰，阴影分明"),
    # N06：余下的空白与互动（02:30–03:00）
    (10, "没有庭审，动机与具体地点也未有答案；警方的调查判断，再也无法在法庭上接受检验。", "唯一场景：相机与USB静置在无字黑桌上，窗外冷光缓慢移过，最后两秒画面渐暗并留白", "S06", [], "俯拍缓慢下沉，最后两秒自然渐暗", "低沉环境声收束，无音乐", "冷黑转场，留白"),
    (3, "证据不能替代审判。", "唯一场景：空法庭长椅的侧面，窗光缓慢移动，无人物", "S08", [], "短促推近后定住", "轻微室内混响", "冷灰"),
    (5, "你觉得公众该如何看待这类未完成的结论？", "唯一场景：夜色中的空山路尽头亮起一点微光，画面保持无人物；最后两秒留空供后期品牌落版", "S02", [], "慢慢前移后渐暗", "风声收束", "冷色淡出"),
]

# 章节边界（start 秒, end 秒, 章名）。TODO：按解说节奏重切；章内镜头自动归章。
CHAPTER_BOUNDS = [
    (0, 30, "失踪之夜"), (30, 60, "山林发现"),
    (60, 90, "七年悬案"), (90, 120, "影像出现"),
    (120, 150, "移送与不起诉"), (150, 180, "无法完成的审判"),
]

SEED_OVERRIDES: dict[int, int] = {
    # 个别镜头对种子重新抽样时登记：3: 20261020,
}

# 钩子大字（白字黑边、居中偏下 MarginV=275、每条严格 2 秒）。TODO：按本片填写；没有钩子就留 []。
HOOKS = [
    {"id": "H1", "start": 0.0, "end": 2.0, "text": "七年后，关键影像", "style": "big_white_black_outline"},
    {"id": "H2", "start": 24.0, "end": 26.0, "text": "她最后出现的地方", "style": "big_white_black_outline"},
    {"id": "H3", "start": 36.0, "end": 38.0, "text": "她没有回到宿舍", "style": "big_white_black_outline"},
    {"id": "H4", "start": 48.0, "end": 50.0, "text": "山林发现了她", "style": "big_white_black_outline"},
    {"id": "H5", "start": 72.0, "end": 74.0, "text": "地点不等于答案", "style": "big_white_black_outline"},
    {"id": "H6", "start": 96.0, "end": 98.0, "text": "嫌疑人早已死亡", "style": "big_white_black_outline"},
    {"id": "H7", "start": 108.0, "end": 110.0, "text": "删掉的影像被恢复", "style": "big_white_black_outline"},
    {"id": "H8", "start": 126.0, "end": 128.0, "text": "移送，不等于定罪", "style": "big_white_black_outline"},
    {"id": "H9", "start": 162.0, "end": 164.0, "text": "没有审判的结局", "style": "big_white_black_outline"},
]

# 金色注释（MarginV=200，只补可核实事实/时间线/术语）。TODO：按本片填写；没有注释就留 []。
EXPLAINERS = [
    {"start": 24.0, "end": 27.0, "text": "2009年10月26日｜岛根县滨田市", "color": "gold"},
    {"start": 48.0, "end": 51.0, "text": "2009年11月6日｜广岛县北广岛町", "color": "gold"},
    {"start": 108.0, "end": 111.0, "text": "相机与USB中的已删除图像", "color": "gold"},
    {"start": 144.0, "end": 147.0, "text": "2016年12月｜警方移送", "color": "gold"},
    {"start": 150.0, "end": 153.0, "text": "2017年1月｜检方不起诉", "color": "gold"},
]

HIGHLIGHT_PHRASES = ["七年", "十月二十六日", "十一月六日", "数码相机", "USB", "移送", "不起诉", "没有审判"]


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
        "end_title": "岛根女子大学生遇害案",
        "end_subtitle": "二零零九 · 关键影像指向已故嫌疑人",
        "title_start": 177.5,
        "title_end": 180.0,
        "cover_text": "七年后\n关键影像指向已死男子",
        "cover_concept": "横版成片完成后才能选用本片视频帧；本轮无期数，不生成系列封面。",
        "publish_title": "失踪七年后，关键影像指向已死嫌疑人｜岛根女子大学生遇害案",
        "hashtags": ["#真实案件", "#案件解说", "#岛根案件", "#法律边界"],
        "caption_policy": {
            "regular": "白字黑边，底部居中安全区（MarginV=62），逐镜与旁白逐句同步；关键词金色高亮并放大",
            "hook": "白字黑边，大号字幕，居中偏下（MarginV=275），每条停留2秒，不挡主体",
            "explainer": "金色小字，画面中间偏下（MarginV=200），只补充可核实事实，帮助读者看懂",
            "end_title": "只在最后一镜由后期添加标题文字，AI源片禁止自绘文字",
        },
    }

    fact_check = {
        "status": "首轮公开资料核查完成；正式发布前需二次复核警方移送、检方不起诉及姓名读音；关键结论均按警方说法归因",
        "as_of": "2026-12-05",
        "legal_note": "警方2016年将已死亡男子以相关嫌疑移送；检方2017年1月因被疑人死亡不起诉；没有庭审或定罪判决。",
        "sources": [
            {"publisher": "产经新闻", "date": "2016-12-20", "url": "https://www.sankei.com/article/20161220-VBI5NKUF5FNXRB5VTMNO73XKYE/", "supports": "警方记者会、七年调查与未解问题"},
            {"publisher": "产经新闻", "date": "2016-12-20", "url": "https://www.sankei.com/article/20161220-SY3LHNF2RBNWDAMMOK3SAKFEOA/", "supports": "警方称恢复相机与USB中已删除图像"},
            {"publisher": "朝日电视台", "date": "2017-03-16", "url": "https://news.tv-asahi.co.jp/news_society/articles/000096618.html", "supports": "移送、嫌疑人死亡及检方不起诉"},
        ],
        "editorial_cautions": [
            "案件报道的具体钟点略有差异，脚本只使用有多源支持的日期，不说具体时间。",
            "被害人只用背影或道具，不出现正脸；其他人物皆为虚构复合形象。",
            "警方的调查判断不能写成法院定罪；全片明确没有审判，检方因被疑人死亡不起诉。",
            "不展示遗体、暴力过程、真实涉案照片、相机恢复出的图像或可读文件内容。",
            "不推测动机、案发地点或事故是否故意；公开材料未回答的问题保持未解。",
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
            "characters": ["C01", "C02", "C03", "C04", "C05", "C06"],
            "scenes": ["R01", "R02", "R04", "R05", "R06", "S01", "S02", "S03", "S05", "S06", "S08", "S09"],
            "props": [],
            "note": "角色图与R01/R02/R04/R05/R06已由用户批准；S场景图完成16:9中心裁边并获用户确认；C01仅背影不露脸；R03和P01因不合规细节拒用。"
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
        "平冈都于二零零九年在岛根县失踪，警方七年后根据恢复的影像将一名已故男子移送检察机关。检方因被疑人死亡不起诉，案件没有经过审判；关键线索与未解之处见 FACT_CHECK.md。AI动画情景重现，非真实影像。",
        "", "## 提问读者一句话", "", "如果嫌疑人已死亡，警方公布的证据怎样才能被公众充分检验？", "",
        "## 话题", "", " ".join(presentation["hashtags"]), "",
        "## 片尾", f"{presentation['end_title']}｜{presentation['end_subtitle']}",
    ]) + "\n"
    (HERE / "抖音发布文案.md").write_text(publish, encoding="utf-8")
    print(f"WROTE {len(shots)} shots / {cursor}s / {len(chapters)} chapters / narration chars={sum(len(s['narration']) for s in shots)}")
    return project


if __name__ == "__main__":
    build()
