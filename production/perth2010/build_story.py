#!/usr/bin/env python3
"""《珀斯完美犯罪：他借了别人的护照，却败给一张交警照片》—— 第五十四期 · 唯一内容源。

2010年9月30日澳大利亚珀斯 Balga 区孙丹（Dan Sun）遇害案，凶手为分居丈夫赵诺（Nuo "Arnold" Zhao）。
事实见 FACT_CHECK.md，凡该文件未列出的细节一律不进脚本；口径冲突取稳妥表述。

按抖音精选计划「获得感 / 惊喜感 / 表达力 / 感染力」四维与「人感 + 加工度」设计：
1. 首秒抛本案最强反常事实「案发三周前已回国，却被澳洲高速交警拍到」，不先铺背景；
2. 单案深挖，每 30 秒一次转折（不在场证明 → 冻结财产 → 招聘广告与交警照片 →
   四十二天布局 → 傍晚伏击与一夜逃亡 → 五年追凶与无期判决），无并列支线；
3. 金色注释给出可核实时间线与证据清单，设计「收藏点」；片尾金句 + 开放提问 + 落版；
4. 去 AI 味：纪实摄影式质感、真实皮肤纹理与瑕疵、实用光源、胶片颗粒、非对称构图，
   NEGATIVE 明确排除塑料磨皮、CGI 光滑、过饱和与对称完美构图；
5. 严格畸变审查由 CI 的 distortion_audit.py 执行，不合格镜通过 qa/auto_retry_*.json
   回灌本文件生成新 seed/提示词变体后自动重做，不手改生成物。
   本文件仅在 CI 上运行，本地只编写不执行。

    python3 production/perth2010/build_story.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "珀斯完美犯罪_他借了别人的护照却败给一张交警照片"
BRANCH = "arena/ewha2002-desktop-tutorial"
FILM_NAME = "珀斯完美犯罪_他借了别人的护照却败给一张交警照片_三分钟_带声音.mp4"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def retry_params() -> tuple[dict[str, int], dict[str, str]]:
    """CI 自动重做回灌参数；文件不存在时为空，不影响首次生成。"""
    seeds: dict[str, int] = {}
    variants: dict[str, str] = {}
    seed_file = HERE / "qa" / "auto_retry_seeds.json"
    if seed_file.is_file():
        try:
            seeds = {str(k): int(v) for k, v in
                     json.loads(seed_file.read_text(encoding="utf-8")).get("seeds", {}).items()}
        except (ValueError, TypeError, json.JSONDecodeError):
            seeds = {}
    variant_file = HERE / "qa" / "auto_retry_variants.json"
    if variant_file.is_file():
        try:
            variants = {str(k): str(v) for k, v in
                        json.loads(variant_file.read_text(encoding="utf-8")).get("variants", {}).items()}
        except (ValueError, TypeError, json.JSONDecodeError):
            variants = {}
    return seeds, variants


# 【去 AI 味 · STYLE】纪实摄影式情景复原，不追求「精致假」，追求「拍得到」。
# 二零一零年珀斯郊区：旧水泥车道、铁皮信箱、氧化的白车漆、钠灯与阴天散射光、
# 报摊、长途公路、入境闸机、证物桌与法庭长廊；另有一零年代沈阳旧楼门廊。
# 真实皮肤毛孔、细纹与瑕疵，衣物褶皱与磨损，生活杂物随机摆放；非对称构图、手持微晃；
# 胶片颗粒、柔和高光滚降、极轻色差与光学暗角；低饱和冷灰蓝对暖钠橙，绝不过曝。
STYLE = (
    "【STYLE】纪实摄影风格的真实情景复原，明确标注为非真实历史影像；35mm胶片实拍质感、"
    "手持摄影的自然微晃与呼吸感、轻微失焦与真实光学暗角、柔和高光滚降、细密胶片颗粒与极轻色差；"
    "二零一零年澳大利亚珀斯 Balga 郊区与沈阳旧楼：旧水泥车道、铁皮信箱、氧化的白色旧轿车漆面、"
    "潮湿树影、钠灯街灯、报摊、纳拉伯平原荒凉公路、入境闸机、调查室与法庭长廊；"
    "以实用光源为主（街灯、车内仪表、百叶窗、台灯、阴天散射光），自然明暗过渡，"
    "整体压暗、绝不过曝、低饱和，冷灰蓝打底，暖钠橙只留给线索与记忆；"
    "真实人体比例与自然皮肤纹理（可见毛孔、细纹、轻微瑕疵与真实油光），绝不磨皮；"
    "衣物褶皱与磨损，生活杂物随机且克制地摆放，非对称构图、不完美但有生活逻辑；"
    "人物均为虚构演员式形象，只给背影、侧脸阴影、肩线或手部局部，不出现清晰正脸，"
    "不还原任何真实人物肖像；每个镜头内部两个真实连续动作节拍"
    "（呼吸、衣角被风吹动、纸页翻动、车灯亮起、手指轻叩、门链轻响、光斑掠过车漆），"
    "慢推、慢摇、过肩、监控高角度、门缝低视角、长焦压缩，禁止甩镜与无意义旋转；"
    "16:9横屏宽银幕，主体置于三分线，底部六分之一留作字幕安全区；"
    "所有文字一律后期烧录，AI源片禁止自绘文字。"
)

# 【去 AI 味 · NEGATIVE】重点排除塑料感、蜡像脸、CGI 光滑、过饱和与解剖畸变。
NEGATIVE = (
    "【NEGATIVE】卡通，动漫，Q版，3D渲染，CGI，游戏引擎画面，AI塑料感，磨皮，蜡像脸，"
    "过度光滑皮肤，完美对称五官，网红脸，过度锐化，高饱和霓虹，梦幻光斑，镜头炫光堆砌，"
    "HDR过曝，白色天空空镜，夸张广角拉伸，完美摆拍感，文字，水印，字幕，可读文字，"
    "真实姓名，真实肖像，血腥，伤口，遗体，尸体，血液，血迹，绑缚，绳结，窒息过程，"
    "施暴动作，暴力过程，武器，刀具，枪支，鱼枪，铁锤，畸形手指，多余肢体，融合手指，"
    "人物面部崩坏，身体比例失调，低清晰度，画面闪烁，风格突变，竖屏构图，黑边，"
    "静态图加推拉，幻灯片，拼版，伪招牌，恐怖片海报感，新闻台标，婴儿或幼童形象。"
)

# 角色锚点（虚构演员式形象）。全部只给背影/侧脸阴影/局部，不出现清晰正脸。
CHARACTERS = {
    "VICTIM_BACK": "【C01锚点】二十七岁东亚女性的背影与肩线，深色素净上衣与长裤，长发自然垂落略显凌乱，"
                   "手边常有一只素色手提包，站在旧车道或玄关；只见背影与肩线，不出现正脸，皮肤纹理真实无磨皮",
    "VICTIM_HANDS": "【C02锚点】同一名女性的手与小臂局部：指节自然、无修饰，握着车钥匙或包带，袖口有轻微褶皱；"
                    "只见手与物件，不出现面部",
    "MOTHER_BACK": "【C03锚点】五十岁上下东亚女性的侧影与背影，素色开衫，头发用简单发夹束起，肩背微倦，"
                   "提着塑料袋或扶着车门；只见背影与侧影，不出现清晰正脸",
    "HUSBAND_BACK": "【C04锚点】三十岁上下东亚男性的逆光背影与肩线，深色休闲衬衫与长裤，"
                    "身形普通、不夸张肌肉，站在门廊、车窗或机场玻璃廊；只见轮廓与肩线，不出现清晰正脸；"
                    "虚构演员式形象，不还原任何真实人物肖像",
    "HUSBAND_SIDE": "【C05锚点】同一名男性的侧脸阴影与手：下颌与颧骨沉在暗部，不可辨认，"
                    "手指搭在方向盘或桌沿，有真实皮肤纹理；不出现清晰正脸",
    "DRIVER_SIDE": "【C06锚点】四十岁上下东亚男性的侧影与手部局部：握方向盘，指节放松，"
                   "夜色中面部沉在阴影里；只见侧影与手，不出现清晰正脸",
    "OFFICER_HANDS": "【C07锚点】调查员的手与小臂局部：薄手套指尖按住空白文件夹、相框边缘或无字光盘，"
                     "袖口朴素；只见手与纸，不出现面部",
    "ELDER_BACK": "【C08锚点】六十岁上下东亚女性的门廊背影与手部局部：素色家居衫，手扶门链或停在半开的门后，"
                  "只见背影与手，不出现清晰正脸",
}
CHARACTER_SEEDS = {
    "VICTIM_BACK": 2010093001, "VICTIM_HANDS": 2010093001,
    "MOTHER_BACK": 2010093002,
    "HUSBAND_BACK": 2010093003, "HUSBAND_SIDE": 2010093003,
    "DRIVER_SIDE": 2010093004,
    "OFFICER_HANDS": 2010093005, "ELDER_BACK": 2010093006,
}
CHARACTER_REFERENCE_IDS = {
    "VICTIM_BACK": "C01", "VICTIM_HANDS": "C02", "MOTHER_BACK": "C03",
    "HUSBAND_BACK": "C04", "HUSBAND_SIDE": "C05", "DRIVER_SIDE": "C06",
    "OFFICER_HANDS": "C07", "ELDER_BACK": "C08",
}

# duration, narration, visual beat, design references, character roles, camera, sound, color
# 30 镜 × 6 秒 = 180 秒。数字一律中文读法，旁白一镜一句。
ROWS = [
    # ---------------- N01 最完美的不在场（0–30s）首秒强反常 ----------------
    (6, "他案发三周前就回国了，可澳洲交警拍到了他。",
     "深夜荒凉公路检查站：警车顶灯没有字样的微光扫过湿冷路面，一台老式相机闪光后，"
     "档案桌上两张空白相框边缘被手并排对齐，纸面无肖像无文字；镜头手持微晃后缓推",
     "P01", ["OFFICER_HANDS"], "手持微晃后缓推", "相机快门一响，风声，骤静", "冷灰蓝对警灯微白"),
    (6, "二零一零年九月三十日傍晚，珀斯巴尔加区。",
     "黄昏的郊区住宅街：低矮租住单元、旧水泥车道与铁皮信箱，潮湿树影落在路面上，"
     "一盏钠灯刚刚亮起；镜头低角度缓慢横移",
     "P02", [], "低角度缓慢横移", "远处车流，晚风，树叶轻响", "暮色灰蓝对钠灯暖橙"),
    (6, "二十七岁的孙丹和母亲康洁申，刚把车停进车道。",
     "窄车道上的旧轿车：后备箱半开，两只素色手提袋搁在边沿，一老一少两道背影走向屋门，"
     "只见背影与肩线；镜头过肩浅景深缓推",
     "P03", ["VICTIM_BACK", "MOTHER_BACK"], "过肩浅景深缓推", "引擎熄火，后备箱合拢", "钠灯光晕对深暗树影"),
    (6, "她正准备去接两岁的女儿，却在车旁遭遇伏击。",
     "半开的车门与车内后视镜：副驾驶座上放着一只儿童用品的素色布袋，画面不出现任何人体或血迹，"
     "窗外暮色压暗；镜头门缝低视角缓推",
     "P04", [], "门缝低视角缓推", "车门轻响，环境声压低", "车内仪表微光对浓黑暮色"),
    (6, "警方赶到时，现场只剩一段邻居监控和一道侧影。",
     "监控高角度下的空车道：一盏路灯把树影拉长，监控镜头反光里一道模糊人影一闪而过，"
     "面部不可辨；镜头固定高角度微推",
     "P05", ["HUSBAND_BACK"], "固定高角度微推", "远处警笛渐近，脚步回音", "冷青暗部，强明暗对比"),

    # ---------------- N02 最可疑的人有最硬的证据（30–60s）转折 ----------------
    (6, "最可疑的人，是分居才五个月的丈夫赵诺。",
     "空旷豪宅门廊与客厅：落地窗外树影摇晃，一张未收拾的餐桌上搁着空杯，"
     "一道男性背影停在窗边，面孔不可辨；镜头长焦缓慢前推",
     "P06", ["HUSBAND_BACK"], "长焦缓慢前推", "木地板轻响，钟摆声", "暮光冷灰对室内余暖"),
    (6, "可他的出入境记录显示，案发时人远在沈阳。",
     "边境柜台与无字护照页：一只戴薄手套的手翻过空白纸页，旋转闸机冷光映在金属边缘，"
     "纸面无任何文字与照片；镜头俯拍微距缓推",
     "P07", ["OFFICER_HANDS"], "俯拍微距缓推", "闸机轻响，纸页摩擦", "冷白荧光，阴影浓重"),
    (6, "孙丹提起离婚，法院通知冻结他在澳洲的财产。",
     "律师办公室桌面：一叠无字文件夹与空白表格被灯光斜切，一只手停在封面边缘没有翻开，"
     "窗外是珀斯的阴天；镜头侧面极缓横移",
     "P08", ["OFFICER_HANDS"], "侧面极缓横移", "纸页轻响，窗外车声", "阴天散射光，低饱和"),
    (6, "家中搜出潜水装备，目击者却说他披着长发。",
     "车库工具墙的柔焦虚影与潜水挂具轮廓（不呈现任何攻击性器具实体），门缝漏进一线冷光，"
     "一道模糊侧影掠过；镜头浅景深缓摇",
     "P09", ["HUSBAND_SIDE"], "浅景深缓摇", "挂钩轻碰，极静", "一束侧光对深暗车库"),
    (6, "警方一度把调查方向，指向当地一名渔民。",
     "海滨栈桥与暮色水面：空长椅被风吹湿，远处一道模糊背影沿堤岸走远，"
     "面孔与身份不可辨；镜头长焦缓慢横移",
     "P10", ["HUSBAND_BACK"], "长焦缓慢横移", "海浪轻拍，风声", "冷蓝水面，压暗"),

    # ---------------- N03 一张广告，一张照片（60–90s）转折 ----------------
    (6, "可案发前三周，他在悉尼报纸登过招司机的广告。",
     "夜色报摊的一角：摊开的报纸只有空白栏位与模糊图片边缘，无可读文字，"
     "一只手指压住广告栏，旧街灯照亮纸面纤维；镜头微距缓推",
     "P11", ["OFFICER_HANDS"], "微距缓推", "纸页轻擦，街灯电流声", "钠灯暖黄对暗夜"),
    (6, "广告要求：一个人开车，从悉尼横穿澳洲到珀斯。",
     "空旷的横贯公路：无字路牌剪影立在荒漠边，车内后视镜与方向盘局部映着单调的远光，"
     "不见人脸；镜头车内低视角缓推",
     "P12", ["DRIVER_SIDE"], "车内低视角缓推", "轮胎碾过接缝，风噪", "暮色冷灰，仪表微光"),
    (6, "人明明在中国，为什么要在澳洲找长途司机？",
     "调查室桌前：几张无字卡片与细线被重新排列，一只手把两张卡片并排推到台灯下，"
     "纸面空白；镜头俯拍缓摇",
     "P13", ["OFFICER_HANDS"], "俯拍缓摇", "纸卡轻擦，钟摆放大", "台灯暖黄对冷暗桌面"),
    (6, "转机来自高速交警的一张例行照片。",
     "纳拉伯平原荒凉公路：警车停在路肩，顶灯无字微光扫过枯黄路面，一台相机抬起，"
     "快门一瞬光斑掠过；镜头侧面缓推",
     "P14", [], "侧面缓推", "快门轻响，风声，引擎怠速", "冷灰黄昏，强反差"),
    (6, "照片里的乘客，和赵诺几乎一模一样。",
     "交警档案桌：两只空白相框边缘被手缓缓对齐，纸面无肖像无文字，"
     "一束侧光掠过塑料封套反光；镜头俯拍极缓推近",
     "P15", ["OFFICER_HANDS"], "俯拍极缓推近", "封套摩擦，极静", "一束侧光，暗部占比大"),

    # ---------------- N04 四十二天的布局（90–120s）收藏点：时间线 ----------------
    (6, "九月十日，他持本人护照回国，向伴郎岳某借护照。",
     "沈阳旧楼玄关：两本合起的空白护照边角被一只手交叠在旧木桌上，"
     "另一只手停在桌沿，只见手与纸边；镜头门缝低视角缓推",
     "P16", ["HUSBAND_SIDE"], "门缝低视角缓推", "木桌轻响，楼道回音", "室内暖黄对楼道冷暗"),
    (6, "九月二十三日，他顶着岳某的护照从悉尼入境。",
     "悉尼机场玻璃廊：一道逆光男性背影拖着旧行李箱经过入境闸机，"
     "冷光把影子拉长，面孔不可辨；镜头长焦缓慢横移",
     "P17", ["HUSBAND_BACK"], "长焦缓慢横移", "滚轮声，远处广播模糊", "冷蓝玻璃光对深暗"),
    (6, "九月二十四日，受雇司机载他横穿澳洲抵达珀斯。",
     "长途车内的夜色：仪表盘微光映着方向盘与一只握盘的手，副驾驶侧脸沉在阴影里，"
     "窗外是单调的荒漠路灯；镜头过肩浅景深缓推",
     "P18", ["DRIVER_SIDE", "HUSBAND_SIDE"], "过肩浅景深缓推", "引擎低鸣，轮胎声", "仪表冷光对浓黑夜色"),
    (6, "九月二十八日，他用假身份买下一辆二手白色三菱。",
     "旧车行停车场：一辆氧化漆面的白色旧轿车车尾与一串钥匙局部停在暮光里，"
     "地面有油污与水痕；镜头低角度缓慢横移",
     "P19", ["HUSBAND_SIDE"], "低角度缓慢横移", "钥匙轻碰，远处车声", "暮色冷灰对白车微光"),
    (6, "案发前两天，他悄悄住回自己那套空着的豪宅。",
     "深夜豪宅书房：电脑屏幕泛着无字冷光，一只手停在鼠标旁，桌上空杯与翻卷的纸角，"
     "百叶窗把光影切成细条；镜头侧面极缓推近",
     "P20", ["HUSBAND_SIDE"], "侧面极缓推近", "鼠标轻响，风扇低鸣", "屏幕冷光对满屋暗"),

    # ---------------- N05 傍晚伏击与一夜逃亡（120–150s）转折 ----------------
    (6, "九月三十日傍晚，他化装后守在孙丹家门外。",
     "黄昏车道对面：那辆白色旧轿车静静停着，车窗映着树影与一块模糊侧影，"
     "驾驶座面孔不可辨，街灯刚亮；镜头手持微晃缓推",
     "P21", ["HUSBAND_SIDE"], "手持微晃缓推", "引擎怠速，风声压低", "钠灯暖橙对冷暗车窗"),
    (6, "康洁申下车的一瞬，先是一记未中的突袭，随后被击倒。",
     "车道地面特写：一只素色手提包滑落在旧水泥地上，车窗玻璃留下一道裂纹反光，"
     "画面不出现任何人体、血迹或器具；镜头低角度缓推后定格",
     "P22", [], "低角度缓推后定格", "玻璃轻响，一声闷响后骤静", "强明暗对比，暮色压暗"),
    (6, "孙丹当场身亡，母亲重伤后长期昏迷。",
     "半开的车门与车内后视镜：一只手垂在座椅边、袖口有自然褶皱，画面不见血迹与伤口，"
     "暮色从车窗漫进来；镜头门缝低视角极缓拉远",
     "P23", ["VICTIM_HANDS"], "门缝低视角极缓拉远", "车门轻磕，环境声几乎归零", "冷青暮色，低饱和"),
    (6, "他连夜让司机送回悉尼，三日离境回中国。",
     "凌晨高速服务区：加油站的冷白灯照着空荡车道，一辆车驶入夜色，尾灯拖出长线，"
     "画面无人正脸；镜头长焦缓慢横移",
     "P24", ["DRIVER_SIDE"], "长焦缓慢横移", "引擎加速，风噪渐远", "冷白站灯对浓黑夜色"),
    (6, "次日警察上门，他母亲却说儿子已在中国两周多。",
     "清晨门廊：一位年长女性的背影隔着半开的门链与一道制服剪影对话，"
     "面孔不可辨，门廊灯还亮着；镜头门内低视角固定缓推",
     "P25", ["ELDER_BACK"], "门内低视角固定缓推", "门链轻响，压低的对话声", "冷白晨光对门廊余暖"),

    # ---------------- N06 五年追凶与判决（150–180s）转折与收束 ----------------
    (6, "中澳没有引渡条约，证据与承诺来回走了五年。",
     "两张隔着半球的办公桌意象：摊开的空白地图与无字卷宗，百叶窗光影缓缓移过，"
     "一只手停在纸边；镜头长焦缓慢横移",
     "P26", ["OFFICER_HANDS"], "长焦缓慢横移", "纸页翻动，钟摆声", "冷白侧光，暗角深"),
    (6, "上海警方在零口供下重采证人，织起十一册案卷。",
     "证物室长桌：一叠装订卷宗与五十四张空白光盘整齐排开，一只手抚过封脊，"
     "纸面与盘面均无可读文字；镜头俯拍极缓推近",
     "P27", ["OFFICER_HANDS"], "俯拍极缓推近", "光盘轻碰，纸页摩擦", "冷白顶光，深暗背景"),
    (6, "二零一五年十二月，上海一中院一审判处无期徒刑。",
     "法庭长廊：高窗投下斜长光带，一扇厚重木门缓缓合拢，长椅上搁着一份卷宗，"
     "画面无人；镜头沿走廊缓推",
     "P28", [], "沿走廊缓推", "木门合拢，脚步回音", "冷灰高窗光，暗角"),
    (6, "他拼命保住的财产，最终拍卖成女儿的成长基金。",
     "旧书桌与台灯：一只素色存折与一张只剩模糊背影的家庭合影被手轻轻抚平，"
     "照片上无清晰五官；镜头侧面缓推，微升格",
     "P29", ["OFFICER_HANDS"], "侧面缓推，微升格", "纸面轻响，留白", "暖琥珀线索光对冷暗"),
    (6, "一张交警照片拆穿的完美犯罪，还漏掉了哪一环？",
     "泛黄卷宗与空白相框边缘被年长双手缓缓合拢，窗外天光渐暗，画面淡出黑屏；"
     "只见手与纸边；镜头极缓拉远后淡出",
     "P30", ["OFFICER_HANDS"], "极缓拉远后淡出", "纸页轻响，风声，留白", "暖黄旧纸褪色转黑"),
]

CHAPTER_BOUNDS = [
    (0, 30, "最完美的不在场"),
    (30, 60, "最可疑的人"),
    (60, 90, "一张广告一张照片"),
    (90, 120, "四十二天的布局"),
    (120, 150, "傍晚伏击与逃亡"),
    (150, 180, "五年追凶"),
]

SEED_OVERRIDES: dict[int, int] = {}

# 钩子大字：白字黑边、居中偏下（MarginV=275），每条严格 2 秒。
HOOKS = [
    {"id": "H1", "start": 0.0, "end": 2.0, "text": "三周前已回国", "style": "big_white_black_outline"},
    {"id": "H2", "start": 6.0, "end": 8.0, "text": "2010年·珀斯", "style": "big_white_black_outline"},
    {"id": "H3", "start": 24.0, "end": 26.0, "text": "只剩一段监控", "style": "big_white_black_outline"},
    {"id": "H4", "start": 42.0, "end": 44.0, "text": "财产被冻结", "style": "big_white_black_outline"},
    {"id": "H5", "start": 66.0, "end": 68.0, "text": "一张招聘广告", "style": "big_white_black_outline"},
    {"id": "H6", "start": 78.0, "end": 80.0, "text": "高速交警照片", "style": "big_white_black_outline"},
    {"id": "H7", "start": 96.0, "end": 98.0, "text": "借来的护照", "style": "big_white_black_outline"},
    {"id": "H8", "start": 126.0, "end": 128.0, "text": "傍晚19:30", "style": "big_white_black_outline"},
    {"id": "H9", "start": 162.0, "end": 164.0, "text": "零口供定罪", "style": "big_white_black_outline"},
    {"id": "CTA", "start": 174.0, "end": 176.0, "text": "漏掉了哪一环？", "style": "big_white_black_outline"},
]

# 金色注释：MarginV=200，只补可核实事实，构成可收藏的时间线与证据清单。
EXPLAINERS = [
    {"start": 6.1, "end": 11.9, "text": "2010年9月30日 19:30 · 珀斯 Balga 区 Stedham Way", "color": "gold"},
    {"start": 12.1, "end": 17.9, "text": "孙丹 27岁 · 沈阳籍 · 部分报道译作孙红", "color": "gold"},
    {"start": 18.1, "end": 23.9, "text": "康洁申 53岁 · 案发时来珀斯探望女儿", "color": "gold"},
    {"start": 30.1, "end": 35.9, "text": "赵诺 Nuo Zhao · 部分报道译作赵言 · 分居约五个月", "color": "gold"},
    {"start": 42.1, "end": 47.9, "text": "2010年初 · 孙丹提起离婚诉讼并申请冻结财产", "color": "gold"},
    {"start": 54.1, "end": 59.9, "text": "曾怀疑当地渔民 · 后经查证排除", "color": "gold"},
    {"start": 60.1, "end": 65.9, "text": "2010年9月4日 · 悉尼《澳洲新报》招聘司机广告", "color": "gold"},
    {"start": 72.1, "end": 77.9, "text": "要求由悉尼驾车横穿澳洲至珀斯", "color": "gold"},
    {"start": 78.1, "end": 83.9, "text": "9月20日深夜 · 纳拉伯平原高速交警截停拍照", "color": "gold"},
    {"start": 90.1, "end": 95.9, "text": "2010年9月10日 · 持本人护照回国向伴郎借护照", "color": "gold"},
    {"start": 96.1, "end": 101.9, "text": "岳某为其婚礼伴郎 · 证件照与其相似", "color": "gold"},
    {"start": 102.1, "end": 107.9, "text": "2010年9月23日 · 持岳某护照入境悉尼", "color": "gold"},
    {"start": 108.1, "end": 113.9, "text": "2010年9月24日 · 司机宋峰载其抵达珀斯", "color": "gold"},
    {"start": 114.1, "end": 119.9, "text": "2010年9月28日 · 假身份购入二手白色三菱", "color": "gold"},
    {"start": 120.1, "end": 125.9, "text": "2010年9月30日 · 化装后埋伏在住处外", "color": "gold"},
    {"start": 138.1, "end": 143.9, "text": "2010年10月3日 · 持岳某护照离境，未再入境澳洲", "color": "gold"},
    {"start": 150.1, "end": 155.9, "text": "2011年8月澳方通报 · 2012年12月指定上海管辖", "color": "gold"},
    {"start": 156.1, "end": 161.9, "text": "中方承诺不执行死刑 · 案卷十一册 · 光盘五十四张", "color": "gold"},
    {"start": 162.1, "end": 167.9, "text": "2015年12月 · 上海市第一中级人民法院一审判处无期徒刑", "color": "gold"},
    {"start": 168.1, "end": 173.9, "text": "珀斯财产依法拍卖 · 所得设立女儿成长基金", "color": "gold"},
]

HIGHLIGHT_PHRASES = [
    "三周前就回国", "交警拍到了他", "不在场", "冻结", "招聘司机", "横穿澳洲",
    "借护照", "岳某", "白色三菱", "零口供", "无期徒刑", "成长基金", "完美犯罪",
]

# 38 张参考图：C01–C08 人物、P01–P30 场景。ID 列表须与 build_reference.py 的 ALL 键一致。
REFERENCE_DESIGNS = {
    "characters": [f"C{i:02d}" for i in range(1, 9)],
    "scenes": [f"P{i:02d}" for i in range(1, 31)],
    "props": [],
    "note": "参考图需人工审核后写入 reference/approvals.json（含 sha256/dimensions）。"
            "各图设计说明见 build_reference.py 的 CHARACTER_PROMPTS / SCENE_PROMPTS。",
}

END_FADES = {30: 1.6}

PRESENTATION_TEXTS = {
    "end_title": "澳大利亚 · 珀斯 Balga 孙丹案",
    "end_subtitle": "2010 – 一张高速交警照片拆穿的完美犯罪",
    "cover_text": "他三周前就回国了，交警却在案发时拍到了他",
    "publish_title": "他三周前就回国了，澳洲交警却在案发时拍到了他｜2010年珀斯孙丹案，一张照片拆穿「完美犯罪」",
    "publish_intro": (
        "2010年9月30日傍晚，澳大利亚珀斯 Balga 区，27岁的沈阳籍女子孙丹与母亲康洁申回到家门前，"
        "孙丹当场身亡，母亲重伤后长期昏迷。最大嫌疑人是分居约五个月的丈夫赵诺，可他的出入境记录显示，"
        "案发时人已回到沈阳三周，几乎拥有完美不在场证明。转折来自两条不起眼的线索："
        "案发前他在悉尼华文报纸登过招聘长途司机的广告；而高速交警在纳拉伯平原的一张例行照片里，"
        "拍到了持友人岳某护照入境、长相与他几乎一致的男子。借护照、雇司机、买白色旧车、化装伏击、"
        "连夜逃回悉尼——四十二天布局被一一还原。中澳无引渡条约，案件移交上海，中方承诺不执行死刑，"
        "上海警方在零口供下重采证人、形成十一册案卷。2015年12月，上海市第一中级人民法院一审判处赵诺无期徒刑。"
        "视频为AI动画情景重现、非真实影像，已按平台要求自主声明；人物为虚构演员式形象，不作任何真相对应。"
    ),
    "publish_question": "从借护照到交警那张照片，你觉得这套「完美逃脱计划」最早是在哪一步露馅的？",
    "hashtags": [
        "#真实案件", "#案件解说", "#澳洲真实案件", "#珀斯孙丹案", "#完美犯罪", "#迷案解码人",
    ],
    "collection_note": (
        "【可收藏 · 四十二天时间线】9/4 悉尼登招聘司机广告 → 9/10 持本人护照回国借护照 → "
        "9/20 纳拉伯平原交警拍照 → 9/23 持岳某护照入境悉尼 → 9/24 司机载至珀斯 → "
        "9/28 假身份买白色三菱 → 9/30 19:30 案发 → 10/3 持岳某护照离境 → "
        "2015年12月 上海一中院一审判处无期徒刑。"
    ),
}


def build() -> dict:
    cursor = 0.0
    retry_seeds, retry_variants = retry_params()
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
            "主体置于三分线，非对称但克制，底部字幕安全区保持低干扰；不要任何文字、标签、时间戳或招牌。"
        )
        variant = retry_variants.get(sid, "").strip()
        if variant:
            prompt = f"{prompt} {variant}"
        shots.append({
            "id": sid, "kind": "agnes", "start": start, "duration": duration,
            "seconds": duration, "aspect": "16:9", "source_size": "720P",
            "narration_id": chapter, "narration": narration,
            "prompt": prompt, "purpose": visual, "characters": roles,
            "seed": retry_seeds.get(sid, SEED_OVERRIDES.get(index, 2010093000 + index)),
            "camera": camera, "sound_design": sound,
            "color_grade": grade, "reference_ids": refs,
            "transition_in": "按本片冷灰蓝纪实色调执行的短促电影转场，不改变事实内容",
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
            "explainer": "金色小字，画面中间偏下（MarginV=200），只补充可核实事实与时间线证据清单",
            "end_title": "只在最后一镜由后期添加标题文字，AI源片禁止自绘文字",
        },
    }

    fact_check = {
        "status": "中澳权威公开报道交叉核实（澎湃新闻、解放日报、The West Australian、Brisbane Times、中国侨网、澳洲唐人街）",
        "as_of": "2026-12-31",
        "legal_note": "2015年12月上海市第一中级人民法院一审判处赵诺无期徒刑；中澳无引渡条约，"
                      "澳方以中方不执行死刑承诺为前提移交证据。赵诺母亲宋铁培仅被控事后从犯，最终判决待复核，不进正片。",
        "sources": [
            {"publisher": "澎湃新闻", "date": "2016-01", "url": "https://thepaper.cn/newsDetail_forward_1421261", "supports": "作案经过、不在场证明、9/4招聘广告、9/10–10/3时间线、无期判决、财产与女儿安置"},
            {"publisher": "解放日报 / 中国宁波网", "date": "2016-01-17", "url": "https://daily.cnnb.com.cn/dnsb/html/2016-01/17/content_928640.htm", "supports": "零口供、量刑承诺、2011/8通报、2012/12/20指定管辖、2013/3司法协助"},
            {"publisher": "The West Australian", "date": "2016-09-24", "url": "https://thewest.com.au/news/wa/airport-arrest-as-killers-mother-flies-in-ng-ya-119133.amp", "supports": "事后从犯指控、分居与财产动机、邻居监控车辆、康洁申伤情"},
            {"publisher": "Brisbane Times", "date": "2016-09-24", "url": "https://www.brisbanetimes.com.au/national/western-australia/perth-airport-arrest-over-2010-balga-murder-case-20160924-grnjy9.html", "supports": "铁锤与刀、分居五个月、事后从犯指控"},
            {"publisher": "中国侨网", "date": "2016-09-27", "url": "https://www.chinaqw.com/hqhr/2016/09-27/105661.shtml", "supports": "宋铁培无罪答辩、译名与判决"},
            {"publisher": "澳洲唐人街", "date": "2016-01", "url": "https://news.china.com.au/243743.html", "supports": "纳拉伯平原交警照片、9/20截停、白色三菱与银色奔驰、9/29凌晨影像"},
            {"publisher": "China.org.cn", "date": "2016-01-18", "url": "https://www.china.org.cn/china/2016-01/18/content_37598743.htm", "supports": "无期徒刑、不执行死刑承诺、上海一中院"},
        ],
        "editorial_cautions": [
            "首秒钩子取自本案「案发三周前已回国却被高速交警拍到」，不挪用任何前作情节。",
            "不写「斧子」「两人作案」「雇杀手」「土著渔民作案」「绑架女儿」等已排除或无司法结论的讹传。",
            "不展示遗体、血迹、伤口、施暴动作、鱼枪/铁锤/刀等武器实体；仅以空车道、裂纹反光与手部局部侧写。",
            "全部人物为虚构演员式形象，不使用真实照片做再创作；全片常驻「AI动画情景重现 · 非真实影像」。",
            "抖音精选标准：单案深挖、首秒反常事实、每30秒一次转折、金色注释给可核实时间线作为收藏点；发布页自主声明内容由AI生成。",
            "去AI味：纪实摄影质感、真实皮肤纹理与瑕疵、实用光源、胶片颗粒、非对称构图；不规避AI生成标识。",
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
            "逐镜执行严格畸变审查（distortion_audit.py）：正脸、解剖比例、肤色连通域、闪烁、过曝过饱和、AI塑料感、光流形变；不合格自动换seed重做，最多3轮。",
            "渲染后执行胶片化去AI味后期（film_finish.py），保持180秒/4320帧/48kHz并通过qc.py与verify_master.py复检。",
            "全片无BGM；旁白与字幕逐句锁定，音效/环境声只做轻量辅助，不盖住解说。",
        ],
    }
    (HERE / "story.json").write_text(json.dumps(project, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    rows = [
        f"# {TITLE}", "",
        "抖音横屏｜1920×1080｜16:9｜24fps｜180秒｜30个Agnes Video 2.5 Flash动画片段｜无BGM。",
        "抖音精选结构：单案深挖｜首秒抛三周前已回国却被交警拍到｜每30秒一次转折｜金色注释时间线作为收藏点。",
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
        "## 可收藏时间线（评论/合集补充）", "", PRESENTATION_TEXTS["collection_note"], "",
        "## AI 内容自主声明", "", "本视频画面为AI动画情景重现、非真实历史影像；发布时请在「高级设置→发文助手自主声明」勾选「内容由AI生成」。", "",
        "## 话题", "", " ".join(presentation["hashtags"]), "",
        "## 片尾", f"{presentation['end_title']}｜{presentation['end_subtitle']}",
    ]) + "\n"
    (HERE / "抖音发布文案.md").write_text(publish, encoding="utf-8")
    print(f"WROTE {len(shots)} shots / {cursor}s / {len(chapters)} chapters / narration chars={sum(len(s['narration']) for s in shots)}")
    return project


if __name__ == "__main__":
    build()
