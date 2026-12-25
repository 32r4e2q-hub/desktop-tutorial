#!/usr/bin/env python3
"""《她就在所有人头顶》（北京西站干尸案 · 1999）—— 唯一内容源。

1999-10-07 深夜，19岁女孩在北京西站地下车库停车后走向60米外的公司，人间蒸发；
2006-07 大厦翻新，密封七年的地下二层现起风干遗体，牛皮袋里有1999-10-06《北京晚报》；
三名工人一度认罪，2008年一审、2009年二审均以证据不足判处无罪，案件至今未破。
人物剧情为主、庭审反转为高潮；角色称谓：她 / 母亲 / 工人 / 民警，不出现真实姓名。

事实见 FACT_CHECK.md（A 级多源才进旁白）；不出现血腥与遗体细节；性侵只一句带过；
无罪判决按判决口径陈述、不作司法评论。

    python3 production/beijing1999/build_story.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "北京西站干尸案"
BRANCH = "arena/cdc15412-desktop-tutorial"
FILM_NAME = "北京西站干尸案_三分钟_带声音.mp4"
SEED_BASE = 1999100700


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


# 每镜都以审过的首帧开拍（keyframe 模式），所以这里只约束质感和连续性，
# 不罗列其他场景——罗列地点会让模型把几个场景拼进同一帧。
STYLE = (
    "【STYLE】以给定首帧为准向后演绎：电影级写实犯罪剧画面，35mm胶片颗粒、浅景深、低调光、冷青灰色调；"
    "全程只有这一个场景、一个连续镜头，保持首帧里的人物、服装、道具、布光与构图不变，"
    "不切换场景、不拼贴、不分屏；动作真实、缓慢、克制，人体比例正常，手指数量正确；"
    "镜头平稳，禁止甩镜；人物均为虚构演员式形象，画面为AI情景演绎、非真实影像；"
    "底部四分之一保持低干扰，画面里不出现任何文字。"
)

NEGATIVE = (
    "【NEGATIVE】卡通，动漫，夸张表情，过曝，文字，字幕，水印，招牌，数字，标志，"
    "血腥，伤口，暴力过程，裸露，畸形手指，多余肢体，面部崩坏，人物突然消失或增加，"
    "物体凭空变形，画面闪烁，风格突变，镜头切换，拼版，分屏，黑边，竖屏，静止不动的图片。"
)

CHARACTERS = {
    "WOMAN": "【C01锚点】十九岁的中国女孩，齐肩短发，米色风衣挎一只小包，神情明亮而警觉",
    "MOTHER": "【C02锚点】五十多岁的中国妇女，齐耳短发，深色外套，眼神焦虑而倔强",
    "WORKER": "【C03锚点】三十多岁的工地工人，深蓝工装沾着灰，短发黝黑，神情闪躲",
    "POLICE": "【C04锚点】四十岁的中国刑警，深色夹克，疲惫而专注",
}
CHARACTER_SEEDS = {
    "WOMAN": SEED_BASE + 51,
    "MOTHER": SEED_BASE + 52,
    "WORKER": SEED_BASE + 53,
    "POLICE": SEED_BASE + 54,
}
CHARACTER_REFERENCE_IDS = {"WOMAN": "C01", "MOTHER": "C02", "WORKER": "C03", "POLICE": "C04"}

# 旁白之外的声音。冷开场钩子与「手电扫过墙角」两句用女声强调。
VOICE_ROLES = {"S01": "woman", "S14": "woman"}

# duration, narration, visual beat, first frame, character roles, camera, sound, color
ROWS = [
    # ---------------- N01 冷开场（0–24s）----------------
    (6, "写字楼下千人进出，没人知道，头顶藏着一具风干的她。",
     "密封仓库深处，一道手电光柱切开黑暗扫向墙角，墙角一团黑影静止不动，"
     "尘埃在光柱里悬浮，四壁是粗糙的水泥与管道",
     "P01", [], "手电视角缓慢推近墙角", "铁门吱呀，呼吸声，远处滴水", "手电冷白对深黑"),
    (6, "1999年10月7日，北京西站，国庆刚过。",
     "夜色里的火车站广场，地下车库入口的灯箱泛着白光，"
     "一辆出租车驶过溅起微光，人流稀疏，秋夜清冷",
     "P02", [], "固定远景缓慢推近车库入口", "车流远响，广播残响", "夜蓝一点灯箱白"),
    (6, "19岁的她把车停进地下车库，要去对面公司拿份文件。",
     "地下车库立柱之间，齐肩短发的女孩从米色轿车里跨出，挎好小包回身锁车，"
     "顶灯在水泥地上投下一圈冷白光",
     "P03", ["WOMAN"], "立柱后侧固定中景", "车门轻响，锁车提示音两声", "冷白顶灯对深绿车位"),
    (6, "从车位到公司，只有六十米。",
     "夜色人行道上，米色风衣的背影走向亮着灯的写字楼，"
     "路灯把影子拉长，玻璃门里的灯光在前方铺开",
     "P04", ["WOMAN"], "正后方缓慢跟拍", "高跟脚步声，夜风", "路灯橙对写字楼冷光"),
    # ---------------- N02 最后的背影（24–55s）----------------
    (7, "停车场的保安，最后看见的是她走过车场的背影。",
     "值班室窗口内侧视角，穿制服的保安侧影望向窗外，"
     "窗外夜色里一个挎包背影正走过车场，玻璃反着室内的台灯光",
     "P05", [], "窗内过肩固定", "台灯嗡鸣，对讲机沙沙", "室内暖黄对窗外夜蓝"),
    (6, "第二天上午，母亲来叫女儿起床，床是凉的。",
     "清晨卧室，深色外套的母亲俯身摸了摸床单，被子叠得整齐，"
     "窗外灰白晨光落在空枕头上，她的手停在半空",
     "P06", ["MOTHER"], "床侧缓慢推近那只手", "布料摩擦，清晨鸟鸣", "灰白晨光一点暖"),
    (6, "公司说她没来，车库说她的车没动过。",
     "早晨的写字楼大堂，母亲攥着包带与前台接待说话，对方摇了摇头，"
     "大堂时钟的秒针走过，背景人流穿过旋转门",
     "P07", ["MOTHER"], "正面中景缓慢推近", "大堂人声回响，时钟秒针", "冷灰大堂光"),
    (6, "1999年，没有监控，没有定位，人就这么没了。",
     "派出所柜台，民警翻着一本空白登记簿，钢笔搁在纸页旁，"
     "柜台外母亲的双手绞在一起，顶灯惨白",
     "P08", ["MOTHER", "POLICE"], "柜台侧面固定缓慢推近", "纸页翻动，远处电话铃", "惨白顶光"),
    (6, "寻人启事贴满街头，一年过去，音讯全无。",
     "街头公告栏特写，一张只印着女孩照片、没有文字的寻人启事纸角翻卷，"
     "别针锈迹斑斑，背景行人匆匆虚化掠过",
     "P09", [], "正面特写缓慢拉远", "风声，纸角扑动，车流", "褪色纸灰一点暖"),
    # ---------------- N03 七年（55–86s）----------------
    (6, "六十米的路，警方查了七年，没有一条像样的线索。",
     "警局档案室冷光下，民警的手从积案架上抽出一册牛皮纸档案，"
     "档案盒上没有文字，指腹掸去一层薄灰",
     "P10", ["POLICE"], "架间侧拍缓慢推近", "纸盒摩擦，日光灯嗡鸣", "冷青档案室光"),
    (6, "工地建成了写字楼，人潮换了一茬又一茬。",
     "玻璃幕墙写字楼大堂外，人群穿过旋转门进进出出，"
     "秋阳光斑在地面移动，每个人的脚步都很快",
     "P11", [], "门口固定中景", "脚步杂沓，门轴轻响", "清冷秋光"),
    (6, "母亲的桌上，始终多摆着一副碗筷。",
     "家里餐桌俯拍，一双筷子整齐摆在空碗上，母亲的手把碗又摆正了一点，"
     "桌面擦得发亮，热气从旁边的菜盘升起",
     "P12", ["MOTHER"], "正俯拍极慢下降", "瓷器轻碰，抽油烟机远响", "暖家常光"),
    (6, "案卷进了积案库，每年复核一次，年年没结果。",
     "档案室深处，一排排牛皮纸档案盒，民警把一册放回架上又轻轻推正，"
     "顶灯在过道尽头投下一格冷光",
     "P13", ["POLICE"], "过道纵深缓慢前移", "纸盒归架一声，全静", "冷青纵深光"),
    (7, "2006年7月，管理员奉命去打扫，那间封了七年的仓库。",
     "深色仓库门口，一个男人的背影握着手电推开封了七年的铁门，"
     "门轴锈死发出长响，手电光柱切进扑面的黑暗",
     "P14", [], "门后侧拍缓慢跟进", "铁门长响，脚步回声", "黑暗中一道冷白"),
    # ---------------- N04 手电筒下的她（86–110s）----------------
    (6, "手电扫过墙角，一团黑影，一动不动。",
     "仓库深处手电光柱定在墙角，墙角一团黑影静止，管道与水泥墙围出死角，"
     "光柱边缘的尘埃缓缓浮沉，画面克制不前推",
     "P15", [], "手电视角定格两秒后极慢推近", "呼吸声骤重，一滴水落地", "冷白光柱对深黑"),
    (6, "牛皮纸袋里，有一张1999年10月6日的《北京晚报》。",
     "地面证物特写，敞开的牛皮纸袋旁散落几件化妆品，"
     "一份泛黄报纸的一角压在袋口，勘察灯冷光斜切下来",
     "P16", [], "俯角特写缓慢横移", "快门轻响，纸页不动", "勘察灯冷白"),
    (6, "DNA比对确认——她就是七年前失踪的那个女孩。",
     "鉴定中心冷光台面，一只密封证物袋放在灯下，"
     "对面女人的双手捂住了脸、虚化在焦外，台面反着白光",
     "P17", ["MOTHER"], "越证物袋推向那双手", "仪器低鸣，一声压抑的抽泣", "冷白鉴定光"),
    (6, "尸检结论：钝器击打头部。生前，曾遭侵害。",
     "鉴定中心观片灯前，一份没有文字的空白鉴定书摊开，"
     "钢笔搁在签名线旁，医生的剪影在灯箱前停驻",
     "P18", [], "灯箱侧面固定极慢推近", "笔帽轻响，空调低鸣", "灯箱冷光对室内暗"),
    # ---------------- N05 三个人（110–146s）----------------
    (6, "排查指向当年封在地下二层施工的工人。",
     "1999年的地下施工现场，脚手架与水泥袋之间，三名深蓝工装的工人蹲成一排吃饭，"
     "顶灯昏黄，墙上管线裸露",
     "P19", ["WORKER"], "材料堆后侧缓慢横移", "碗筷声，远处敲击", "昏黄工地灯"),
    (6, "老人记得那晚，三个工人看完录像带，慌张地出了门。",
     "简易门卫室夜里，民警侧耳听看门老人比划，台灯昏黄，"
     "老人的手在空中比了一个出去的方向，窗外漆黑",
     "P20", ["POLICE"], "桌面对面中景缓慢推近", "台灯电流声，窗外风", "昏黄台灯对黑窗"),
    (7, "警察一上门，其中一个脱口而出：那件事跟我没关系。",
     "审讯室冷光下，深蓝工装的工人双手撑在桌沿站起，"
     "对面民警坐着不动，桌面上一只搪瓷杯冒着热气",
     "P21", ["WORKER", "POLICE"], "民警肩后固定轻微推近", "椅腿蹭地，搪瓷杯轻响", "顶灯冷白"),
    (6, "没问什么事，他先招了。另外两个，也陆续认了。",
     "审讯室另一角，民警低头记录，对面工装男人低着头，"
     "笔尖在纸面移动，两个人都不说话",
     "P22", ["POLICE", "WORKER"], "侧面中景缓慢横移", "笔尖沙沙，日光灯嗡鸣", "冷青审讯光"),
    (5, "2007年，检察院以强奸罪、故意杀人罪公诉。",
     "检察院大门晨光里，一级级台阶向上，一只深色公文包被提上台阶，"
     "国徽在门楣逆光中只余轮廓",
     "P23", [], "台阶下仰角固定", "脚步上行，清晨鸟鸣", "冷晨光逆剪影"),
    (6, "开庭前，其中一名嫌疑人因病死亡，审理终止。",
     "看守所高窗走廊，一张空担架床被推向尽头，"
     "铁门在远处关上，光栅把地面切成一格一格",
     "P24", [], "走廊纵深固定缓慢推近", "轮轴远响，铁门落锁", "高窗光栅冷灰"),
    # ---------------- N06 无罪（146–175s）----------------
    (6, "2008年一审，当庭——两人齐齐翻供。",
     "法庭被告席，两名深色衣服的男人并排站立的背影，"
     "法官席在背景虚化，高窗冷灰光落在他们肩线上",
     "P25", ["WORKER"], "背后固定极慢推近", "低语，椅背轻响", "灰青法庭色"),
    (6, "三份口供互相矛盾，现场没有指纹，没有DNA。",
     "法官席桌面特写，三摞笔录并排堆叠高低不齐，法槌搁在旁，"
     "一只戴眼镜的手按在最上一摞的边缘",
     "P26", [], "桌面俯角缓慢横移", "纸页翻动一声", "冷灰桌面"),
    (5, "2008年，法院判决：证据不足，两人无罪。",
     "审判长手边的法槌落下特写，纸页被震得微微掀起，"
     "逆光里落下的是剪影，旁听席虚化",
     "P27", [], "法槌特写定格", "法槌一响，全静", "逆光冷灰"),
    (6, "2009年，二审维持原判。检方抗诉，也被驳回。",
     "高院大门外台阶，警车驶下坡道远去，晨光把台阶影子拉长，"
     "大门紧闭，旗杆在风里轻晃",
     "P28", [], "台阶上固定远景", "引擎远去，风声", "冷晨青灰"),
    (6, "认罪的人走出法庭，案子彻底成了悬案。",
     "法院门外阳光刺眼，两个男人的背影走下台阶融入人潮，"
     "逆光把人潮剪成一片晃动的轮廓",
     "P29", ["WORKER"], "门内向外拍剪影缓慢推近", "人潮嘈杂渐起", "刺眼逆光暖白"),
    # ---------------- N07 尾声（175–180s）----------------
    (5, "那六十米，她走了七年。真相呢？",
     "入夜的写字楼下，空旷人行道上米色风衣的背影独自走远，"
     "路灯把影子一格一格投在地面，尽头没有灯",
     "P30", ["WOMAN"], "正后方固定远景", "夜风，脚步渐远", "路灯橙对深黑夜"),
]

CHAPTER_BOUNDS = [
    (0, 24, "冷开场：头顶的秘密"),
    (24, 55, "60米：最后的背影"),
    (55, 86, "七年：无人认领的等待"),
    (86, 110, "2006：手电筒下的她"),
    (110, 146, "三个人：录像带与供词"),
    (146, 175, "无罪：疑罪从无"),
    (175, 180, "尾声"),
]

SEED_OVERRIDES: dict[int, int] = {}

START: dict[str, float] = {}
END: dict[str, float] = {}
_cursor = 0.0
for _i, _row in enumerate(ROWS, 1):
    START[f"S{_i:02d}"] = _cursor
    _cursor += _row[0]
    END[f"S{_i:02d}"] = _cursor


def _hook(hid: str, shot: str, offset: float, text: str) -> dict:
    start = round(START[shot] + offset, 2)
    return {"id": hid, "start": start, "end": round(start + 2.0, 2), "text": text,
            "style": "big_white_black_outline"}


def _note(shot: str, text: str) -> dict:
    return {"start": round(START[shot] + 0.2, 2), "end": round(END[shot] - 0.1, 2),
            "text": text, "color": "gold"}


# 钩子大字：白字黑边、居中偏下（MarginV=275），每条严格 2 秒。
# 不重复同一时刻的口播，只补一层悬念或一个推得出来的事实；时刻跟着真实配音走。
HOOKS = [
    _hook("H1", "S01", 0.0, "头顶藏着她"),
    _hook("H2", "S06", 3.0, "床是凉的"),
    _hook("H3", "S10", 0.0, "六十米，七年"),
    _hook("H4", "S14", 3.0, "封了七年"),
    _hook("H5", "S19", 3.0, "三个工人"),
    _hook("H6", "S22", 3.0, "他先招了"),
    _hook("H7", "S25", 0.0, "当庭翻供"),
    _hook("H8", "S27", 3.0, "疑罪从无"),
    _hook("H9", "S30", 2.0, "你怎么看这判决"),
]

# 金色注释：MarginV=200，只补 FACT_CHECK.md 里可核实的事实、出处或边界。
EXPLAINERS = [
    _note("S01", "发现于密封地下二层：新浪、网易、知乎（多源）"),
    _note("S02", "案发日期1999-10-07晚22时许（判决口径，多源）"),
    _note("S03", "停车后步行回公司（西站对面联发大厦）：多源"),
    _note("S04", "车位到公司约60米：北恒大厦物业、媒体（多源）"),
    _note("S05", "保安最后看见其背影：媒体转述（北恒大厦员工回忆）"),
    _note("S06", "次日家属发现未归、公司称没来：多源"),
    _note("S07", "家属先到公司打听再到派出所：多源"),
    _note("S08", "1999年监控未普及，仅寻回车辆：新浪、网易"),
    _note("S09", "寻人无果、案件挂起：多源（叙事铺垫）"),
    _note("S10", "六年多无实质线索，2006年才突破：多源"),
    _note("S11", "大厦落成启用、人员更替：知乎、百度（案情转述）"),
    _note("S12", "家属多年等待（细节为叙事铺垫，不指向具体事实）"),
    _note("S13", "积案定期复核机制：网易、知乎（案情转述）"),
    _note("S14", "2006年7月仓库管理员打扫发现：新浪、网易、知乎（多源）"),
    _note("S15", "密封干燥环境形成风干遗体：媒体与法医转述（多源）"),
    _note("S16", "牛皮袋内有化妆品与1999-10-06《北京晚报》（多源关键物证）"),
    _note("S17", "物品辨认＋DNA确认身份：新浪、网易、知乎（多源）"),
    _note("S18", "钝器多次击打头面部致颅脑损伤；曾受侵害（多源，细节不展开）"),
    _note("S19", "1999年10月地下二层封闭、仅施工人员可进：判决与物业（多源）"),
    _note("S20", "值班人员称三人看完录像带后神色慌张外出：腾讯、新浪"),
    _note("S21", "杨某先脱口「与我无关」再交代（讯问细节，多源转述）"),
    _note("S22", "三人初步供认挟持、侵害、铁管击打、抛尸风机室：判决口径"),
    _note("S23", "2007年北京市检察院提起公诉（强奸罪、故意杀人罪）"),
    _note("S24", "王姓嫌疑人2007年病亡，法院终止审理：判决口径（多源）"),
    _note("S25", "2008年一审，两名被告人当庭翻供：判决口径（多源）"),
    _note("S26", "口供矛盾、无指纹DNA、内裤无精斑、「用刀」与尸检不符：判决说理"),
    _note("S27", "2008年一中院以证据不足判杨某、赵某无罪：判决口径"),
    _note("S28", "2009年北京高院二审维持、驳回抗诉：判决口径（多源）"),
    _note("S29", "两被告获释、案件未破：多源；不作司法评论"),
    _note("S30", "1999→2026，案件已27年未侦破（频道口径与时间推算）"),
]

HIGHLIGHT_PHRASES = [
    "风干的她", "六十米", "背影", "床是凉的", "没有监控", "寻人启事",
    "六年", "封了七年", "北京晚报", "DNA", "生人熟地", "录像带",
    "跟我没关系", "陆续认了", "提起公诉", "翻供", "没有指纹", "证据不足",
    "无罪", "疑罪从无", "悬案", "真相呢",
]

# C01–C04 人物设定图、P01–P30 逐镜首帧。ID 须与 build_reference.py 的 ALL 键一致。
REFERENCE_DESIGNS = {
    "characters": [f"C{i:02d}" for i in range(1, 5)],
    "scenes": [f"P{i:02d}" for i in range(1, 31)],
    "props": [],
    "note": "P01–P30 是 S01–S30 的首帧，逐张人工复核后由 approve_references.py 登记；"
            "未登记前 preflight.py 会拦下，不会发出任何 Agnes 视频请求。",
}

PRESENTATION_TEXTS = {
    "end_title": "她就在所有人头顶",
    "end_subtitle": "北京 · 1999 · 2006年现尸 · 至今未破",
    "cover_text": "她就在所有人头顶",
    "publish_title": "60米的路，她走了七年",
    "publish_intro": (
        "1999年10月7日深夜，北京西站。19岁女孩停好车，走过60米就到了公司，"
        "却从那晚起人间蒸发。2006年夏天，大厦翻新，密封七年的地下二层现起一具风干的她——"
        "牛皮袋里还压着一张1999年10月6日的《北京晚报》。三名工人一度认罪，"
        "却在2008年因证据不足被判无罪，2009年二审维持。27年过去，案子仍未侦破。"
        "AI动画情景重现，非真实影像；人物为虚构演员式形象。"
    ),
    "publish_question": "如果那60米有监控，结局会不一样吗？",
    "hashtags": ["#真实案件", "#悬疑", "#北京", "#社会新闻", "#她就在所有人头顶", "#迷案解码人"],
}
TITLE_START, TITLE_END = 178.0, 179.9
# 只影响剪辑、不影响生成：trim_in = 从源片第几秒开始用；reframe = [推近倍数, 中心x, 中心y]。
EDIT: dict[str, dict] = {}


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
        prompt = f"{visual}。运镜：{camera}。色调：{grade}。真实连续运动贯穿全镜，不要任何文字。"
        shots.append({
            "id": sid, "kind": "agnes", "start": start, "duration": duration,
            "seconds": duration, "aspect": "16:9", "source_size": "720P",
            "narration_id": chapter, "narration": narration,
            "voice_role": VOICE_ROLES.get(sid, "narrator"),
            "prompt": prompt, "purpose": visual, "characters": roles,
            "seed": SEED_OVERRIDES.get(index, SEED_BASE + index),
            "camera": camera, "sound_design": sound,
            "color_grade": grade, "reference_ids": refs, **EDIT.get(sid, {}),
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
        "title_start": TITLE_START,
        "title_end": TITLE_END,
        "cover_text": PRESENTATION_TEXTS["cover_text"],
        "cover_concept": "封面取成片第1秒的画面（手电与墙角黑影）加后期标题。",
        "publish_title": PRESENTATION_TEXTS["publish_title"],
        "hashtags": PRESENTATION_TEXTS["hashtags"],
        "caption_policy": {
            "regular": "白字黑边，底部居中安全区（MarginV=62），按逐字时间戳与旁白同步；关键词金色并放大",
            "hook": "白字黑边，大号字幕，居中偏下（MarginV=275），每条停留2秒，不挡主体",
            "explainer": "金色小字，画面中间偏下（MarginV=200），只补充可核实事实",
            "end_title": "只在最后一镜由后期添加标题文字，AI源片禁止自绘文字",
        },
    }

    fact_check = {
        "status": "全案已联网核对，A级多源事实见 FACT_CHECK.md；无罪判决为法庭事实",
        "as_of": "2026-12-22",
        "legal_note": "2008年一审、2009年二审均以证据不足判决无罪并维持。"
                      "片中人物一律用角色称谓，不出现真实姓名；不渲染性侵与血腥细节；"
                      "判决只陈述不评论，不作「真凶」指向。",
        "sources": [
            {"publisher": "新浪新闻", "date": "2022-03-30",
             "url": "https://k.sina.cn/article_6926187981_19cd53dcd00100ylii.html",
             "supports": "案发、发现、物证、供述与无罪结果（多点转述）"},
            {"publisher": "新浪新闻", "date": "2023-09-21",
             "url": "https://k.sina.com.cn/article_1823348853_6cae187502001bd2x.html",
             "supports": "判决口径：供述矛盾、无精斑、指认不符、2008/2009审级"},
            {"publisher": "网易新闻", "date": "2022-02-25",
             "url": "https://m.163.com/dy/article/H12PB1CJ055260YU.html",
             "supports": "失踪、2006年发现、DNA确认、三人供述与翻供"},
            {"publisher": "知乎·大案纪实", "date": "2020-09-14",
             "url": "https://zhuanlan.zhihu.com/p/242863882",
             "supports": "详细案情：车库、60米、封闭地下二层、审讯与判决说理"},
            {"publisher": "百度百科TA说", "date": "2022-08-06",
             "url": "https://wapbaike.baidu.com/tashuo/browse/content?id=5bb6134f989232d8d14f1da9",
             "supports": "物业锁闭出入口疑点、讯问与勘验矛盾"},
            {"publisher": "Reddit·UnresolvedMysteries", "date": "2023-02-20",
             "url": "https://www.reddit.com/r/UnresolvedMysteries/comments/xyxpk4/",
             "supports": "英文综述：1999失踪、2006发现、2008无罪、2009维持"},
        ],
        "editorial_cautions": [
            "女声两句（S01钩子、S14发现）为强调语气，非当事人原话。",
            "不出现真实姓名（受害者与三名嫌疑人一律角色称谓）；面部为虚构演员式形象。",
            "遗体只以「黑影／风干的她」暗示，不呈现任何遗体、伤口与血腥细节。",
            "性侵事实仅一句带过，不展开、不复现场景。",
            "无罪判决按判决口径陈述证据不足，不作司法评论，不指向「真凶」。",
            "值班老人、碗筷等待等细节属叙事铺垫，均以金色注释标注来源边界。",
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
            "role_voice_ids": {k: v["voice_id"] for k, v in voice.get("roles", {}).items()},
            "description": voice.get("description", "悬疑纪录片向低沉普通话男声，克制压抑"),
            "language": "zh-CN", "target_characters_per_second": 4.2,
            "alignment": "一镜一句，一镜一条TTS；只在确有必要时加速，不慢放",
        },
        "chapters": chapters, "shots": shots,
        "reference_images": ref_images,
        "reference_revision": revision,
        "reference_designs": REFERENCE_DESIGNS,
        "presentation": presentation,
        "sfx_only": True,
        "fact_check": fact_check,
        "production_rules": [
            "全片1920x1080、16:9、24fps、180秒，30段连续运动视频；每镜以审过的首帧开拍。",
            "所有Agnes提示词由generate.py自动组合：STYLE在最前，角色锚点逐字插入，NEGATIVE在末尾；文字全部后期烧录。",
            "全片无BGM；环境声与音效只垫在旁白下面。",
        ],
    }
    (HERE / "story.json").write_text(json.dumps(project, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    rows = [
        f"# {TITLE}", "",
        "抖音横屏｜1920×1080｜16:9｜24fps｜180秒｜30个Agnes Video 2.5 Flash动画片段｜无BGM。",
        "", "| 镜头 / 时间 | 旁白 | 画面与运镜 | 首帧 | 音效/环境声备注 |", "|---|---|---|---|---|",
    ]
    for shot, row in zip(shots, ROWS):
        _, narration, visual, refs, roles, camera, sound, grade = row
        end = shot["start"] + shot["duration"]
        ts = lambda sec: f"{int(sec) // 60:02d}:{int(sec) % 60:02d}"
        speaker = "（女声·强调）" if shot["voice_role"] == "woman" else ""
        rows.append(f"| {shot['id']} / {ts(shot['start'])}–{ts(end)} | {speaker}{narration} | "
                    f"{visual}（{camera}；{grade}） | {refs} + {','.join(roles) or '无角色'} | {sound} |")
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
