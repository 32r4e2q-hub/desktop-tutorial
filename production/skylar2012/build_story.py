#!/usr/bin/env python3
"""《致命闺蜜：斯凯勒案》—— 唯一内容源：解说词、30 镜分镜、参考图、钩子/注释、发布文案。

用法::

    python3 production/skylar2012/build_story.py     # 写 story.json / screenplay.md / 抖音脚本.md / 抖音发布文案.md

写作纪律（沿用去 AI 味要求）::

- 不说「不是X而是Y」「你以为X其实Y」这类假对比句壳；不用空转词；
- 每条解说必须有可核实的专名、时间、地点或物件（全部来自 FACT_CHECK.md）；
- 不展示遗体、伤口、血迹、刀具、行凶与埋尸过程；画面只用窗、车、加油站、林间土路、法院、寻人启事；
- 三人一律虚构演员式背影侧脸，不还原真实肖像；不写求饶细节，不做猎奇；
- 动机两句都写（认罪时的「不喜欢她了」，2023 假释听证的「怕秘密恋情被说出去」），不合并成单一结论；
- 30 镜合计 180 秒；每镜一句解说，TTS 一镜一条。
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "致命闺蜜：斯凯勒案"
BRANCH = "arena/0dca6842-desktop-tutorial"
FILM_NAME = "致命闺蜜_斯凯勒案_三分钟_带声音.mp4"

# 全片统一画面风格前缀（第 1 位拼接）。改一个字 = 30 镜全部重做。
STYLE = (
    "【STYLE】照片级写实真人电影画面，二零一二年美国西弗吉尼亚州摩根敦与宾州边界的矿区小镇；"
    "35毫米胶片质感与明显颗粒、浅景深、木结构外墙与沥青路面的旧纹理、"
    "纪录片式克制推轨与手持轻晃，钠灯橙光对夜林冷蓝，真实电影摄影曝光与低饱和色彩，单一连续镜头，"
    "photorealistic live-action cinematic film, 35mm, natural skin texture, teenage-girl drama thriller grade. "
    "人物一律虚构演员式背影或侧脸，不还原任何真实人物肖像；"
    "画面内无任何可读文字或招牌，16:9横屏，底部预留干净字幕安全区。"
)
NEGATIVE = (
    "【NEGATIVE】anime, cartoon, illustration, painting, 3D render, CG render, stylized, comic book, "
    "doll-like skin, plastic skin, oversaturated, no readable text, no subtitles, no watermark, "
    "no blood, no gore, no corpse, no body, no weapon, no knife, no wound, no violence, no struggle, "
    "no crying child, no deformed hands, no extra limbs, no face distortion, no flicker, "
    "no collage, no split screen, no montage, no static image"
)

# 角色锚点：generate.py 会把锚点原文拼到对应镜头的提示词中，并按 character_reference_ids 解析参考图。
CHARACTERS: dict[str, str] = {
    "SKYLAR_BACK": "【C01锚点】虚构演员式美国白人少女背影与侧脸十六岁，深金色长直发、浅灰帽衫与牛仔裤，站在公寓楼下与林间土路上，不还原真实人物肖像",
    "EDDY_BACK": "【C02锚点】虚构演员式美国白人少女背影与柔和侧影十六岁，深褐长卷发、深色外套，握方向盘或站在法院台阶上，不还原真实人物肖像",
    "SHOAF_FACE": "【C03锚点】虚构演员式美国白人少女坐姿侧脸十六岁，浅棕马尾、素色卫衣，双手交叠放在金属桌面上，低头不看镜头，不还原真实人物肖像",
}
CHARACTER_SEEDS = {
    "SKYLAR_BACK": 20120706,
    "EDDY_BACK": 20120707,
    "SHOAF_FACE": 20130103,
}

CHARACTER_REFERENCE_IDS: dict[str, str] = {
    "SKYLAR_BACK": "C01",
    "EDDY_BACK": "C02",
    "SHOAF_FACE": "C03",
}

# duration, narration, visual beat, design references, character roles, camera, sound, color
ROWS = [
    # ---------------- 第一章 午夜那扇窗（0–30）----------------
    (6, "二零一二年七月六日，西弗吉尼亚州斯塔城。",
     "夜里的两层木结构公寓楼，二楼一扇窗的纱窗被顶开一条缝，楼下停车位上停着一辆深色轿车，车灯没开，排气在灯下泛白。",
     ["S01"], [], "从街对面低机位缓慢横移，停在二楼窗口", "蝉声、远处州际公路的车流与怠速的引擎", "钠灯橙光对夜色冷蓝"),
    (6, "十六岁的斯凯勒从窗户翻出去，直接上了那辆车。",
     "纱窗被从里面推开，一只穿帆布鞋的脚先落到雨棚上，再接住落下的灰色帽衫身影，镜头始终在楼下仰拍。",
     ["S01"], ["SKYLAR_BACK"], "仰拍固定，轻微手持晃动", "纱窗弹回、铁皮雨棚的轻响", "橙光边缘、暗部偏蓝"),
    (6, "开车的是她最好的朋友，十六岁的谢莉娅。",
     "车内视角：驾驶座上深褐长发的背影，后视镜里掠过一盏盏路灯，副驾与后座的影子被切成一条条。",
     ["S02"], ["EDDY_BACK"], "从后排越过座椅向前拍，固定机位", "引擎低频、转向灯的滴答", "仪表盘微光对窗外橙黄"),
    (6, "后座还有一个人，蕾切尔。三个人同校，几乎天天在一起。",
     "后座的一只手扶着车窗边缘，指甲上涂着剥落的深色指甲油，窗外是掠过的加油站顶灯。",
     ["S02"], [], "微距固定，焦点落在手指与窗外光斑", "夜风灌入与塑料袋的窸窣", "冷蓝夜色、橙色光斑"),
    (6, "家里那晚只知道一件事：她不见了。",
     "清晨的公寓客厅，茶几上一部翻盖手机亮着未接来电，沙发扶手上搭着校服外套，窗帘半开，光很白。",
     ["S03"], [], "从门口向茶几缓慢推进", "挂钟走秒、冰箱低鸣", "清晨冷白"),
    # ---------------- 第二章 过界二十分钟（30–60）----------------
    (6, "第二天，家人在斯塔城报了失踪。",
     "小镇警察局的接待口，柜台上一叠纸质表格与一支拴着珠链的圆珠笔，玻璃反着街对面的招牌灯。",
     ["S04"], [], "隔着柜台缓慢横移", "打印机走纸、对讲机底噪", "日光灯冷白"),
    (6, "警方先按离家出走处理：她翻窗出去，自己上的车。",
     "物证室的长桌，一只透明证物袋里装着一截被剪断的纱窗边条，标签上的字迹全部虚化。",
     ["S04"], [], "垂直俯拍，缓慢下降", "塑料袋摩擦与荧光灯电流", "冷白顶光"),
    (5, "可监控里那辆车，属于谢莉娅。",
     "夜间加油站停车场，监控质感的画面：一辆深色轿车缓缓滑过油泵，车身反着顶灯的白光。",
     ["S05"], [], "固定高位机位，模拟监控视角", "加油站广播与油泵的咔哒", "冷白顶灯对夜色"),
    (6, "她先承认接过人，又说一小时后把人放在了家门口。",
     "警局走廊尽头的木质长椅上，一个深褐长发的背影坐着，双手撑着膝盖，面前的墙是素色涂料，只有一只消防栓和一盏应急灯，墙面上没有任何张贴物。",
     ["S02"], ["EDDY_BACK"], "从走廊尽头长焦压缩，静止后微推", "日光灯电流与远处打字机", "冷白偏绿"),
    (6, "但手机信号把她带到了州界另一边，宾夕法尼亚。",
     "夜色里的一块州界路牌，字迹被虚化成反光，路两侧是密林，路面泛着湿光。",
     ["S06"], [], "车头视角向前缓慢推进", "轮胎压过碎石、夜风", "冷蓝夜色、车灯白"),
    # ---------------- 第三章 六个月（60–90）----------------
    (6, "九月，联邦调查局和州警一起进来，开始一个个问同学。",
     "学校走廊，一排蓝色储物柜，几张卷边的寻人启事贴在柜门上，字迹虚化，学生的书包擦过镜头。",
     ["S07"], [], "沿储物柜缓慢横移，跟住一只书包", "走廊混响、柜门合上的闷响", "荧光冷白"),
    (6, "她的父母在路口发传单，谢莉娅就站在旁边，一起发。",
     "镇口十字路口，两个背影站在路边，一人抱着一摞纸，一辆车驶过时纸页被风翻起。",
     ["S08"], ["EDDY_BACK"], "从马路对面长焦拍，轻微手持", "车流、纸页拍打与远处喇叭", "阴天灰白"),
    (6, "有同学后来作证：科学课上，她们压低声音说过一个计划。",
     "教室最后一排，摊开的笔记本与一支笔，黑板上只有被擦过的白痕，窗外树影晃动。",
     ["S09"], [], "从后门缝向内缓慢推进", "走廊铃声、粉笔擦过黑板", "荧光冷白"),
    (6, "当时所有人都以为，那是玩笑，没人报警。",
     "储物柜前的走廊空镜，地上掉着一张揉皱的纸，风从门缝进来把它翻了个面。",
     ["S07"], [], "固定低机位，等纸被风翻动", "风声与远处上课铃", "冷白、长影"),
    (6, "六个月里，她们照常发推、照常上学、照常来问进展。",
     "夜色里的停车场，两名少女的背影并排坐在车尾，手机屏幕的光打在她们的下颌与膝盖上。",
     ["S10"], [], "从车后侧方低机位，静止后缓推", "手机提示音、远处狗叫", "夜色冷蓝、屏幕白光"),
    # ---------------- 第四章 数到三（90–120）----------------
    (6, "二零一二年十二月二十八日，蕾切尔在家失控。",
     "深夜的卧室门口，走廊灯从门缝切进来，地板上倒着一只翻倒的椅子，地上散着充电线。",
     ["S11"], [], "从门缝向内固定，轻微手持", "急救车的鸣笛由远及近", "走廊暖光对房间冷暗"),
    (6, "母亲打了急救电话；背景音里是女儿的尖叫。",
     "客厅茶几上一部无绳电话的听筒被搁着，通话指示灯一闪一闪，窗外的巡逻车灯扫过墙面。",
     ["S11"], [], "俯拍固定，光斑缓慢扫过", "对讲机杂音与远处的警笛", "红蓝闪动对室内暖黄"),
    (5, "她被送进精神科病房，住了五天。",
     "医院走廊，蓝色塑料椅排成一列，尽头的安全门上方一盏指示灯亮着，地面反着白光。",
     ["S12"], [], "沿走廊极缓慢直推", "推车轮、通风口与远处广播", "临床冷白"),
    (6, "出院那天，她让母亲直接把她送到律师办公室。",
     "律所会客室，桌上的纸巾盒被抽空了一半，深色沙发一角陷下去，百叶窗把街景切成一条条。",
     ["S13"], [], "从门口侧向固定，百叶窗光影", "空调低鸣、纸张翻动", "暖褐与百叶冷光"),
    (6, "就在那间办公室里，她说出了那六个字：我们数到三。",
     "审讯桌的金属表面，一杯没动过的水，杯壁结着指纹雾；桌面反光里只有天花板灯管。",
     ["S13"], ["SHOAF_FACE"], "桌面高度固定，轻微手持", "日光灯电流、椅子轻响", "低照度冷白"),
    # ---------------- 第五章 林子里的三十英里（120–150）----------------
    (6, "车往北开了大约三十英里，过界，进林子。",
     "白天航拍视角的林地土路，两侧是密密的落叶林，路面留着两道车辙，尽头隐进树影。",
     ["S06"], [], "贴地低空缓慢向前推进", "风穿过树叶、远处乌鸦", "阴天灰绿"),
    (6, "她们用的是两把从家里带出来的厨房刀。",
     "林间泥地上一个被踩塌的草丛，旁边是被压倒的蕨类，画面里没有任何刀具。",
     ["S14"], [], "微距贴近地面缓慢横移", "枯枝断裂、远处的风", "冷绿暗部"),
    (6, "动手的信号，是其中一个人轻轻说：一、二、三。",
     "树干特写，树皮上有一道旧划痕，镜头缓慢上摇到枝叶缝隙里漏下的天光。",
     ["S14"], [], "垂直缓慢上摇，浅景深", "极轻的风声、树叶摩擦", "冷绿对天光白"),
    (6, "斯凯勒身中几十刀，土太硬，她们只盖了落叶。",
     "林地上堆起的落叶与断枝，边缘露出被压平的腐叶层，镜头只停在覆盖物表面。",
     ["S14"], [], "固定后极缓慢后拉，露出整片林地", "风声与远处公路的低鸣", "低饱和冷绿"),
    (6, "二零一三年一月十六日，蕾切尔带警察回到这里。",
     "清晨的林地边缘，几辆警车的顶灯在林间闪，警戒带系在两棵树之间，风把它拉直。",
     ["S14"], [], "从远处长焦拍，缓慢横移", "警用无线电、树枝上的鸟", "清晨冷蓝、警灯红蓝"),
    # ---------------- 第六章 两个判决（150–180）----------------
    (6, "二零一三年五月，蕾切尔认二级谋杀；次年二月，判三十年。",
     "法院走廊，木质长椅与石墙，一名少女的背影在律师陪同下走向法庭门，门把手反着光。",
     ["S15"], ["SHOAF_FACE"], "从背后跟拍至门口，随门合拢收住", "门轴、走廊回响", "冷白、石墙灰"),
    (6, "二零一四年一月，谢莉娅认一级谋杀，庭上一句道歉都没有。",
     "法庭内的木质围栏与麦克风，旁听席虚焦，一名深褐长发的背影在桌前站着，肩膀一动不动。",
     ["S16"], ["EDDY_BACK"], "从旁听席越过人群长焦拍，静止", "法庭的空调、翻页声", "冷灰法庭光"),
    (6, "终身监禁，带仁慈条款：服刑十五年后可申请假释。",
     "同一条法院走廊的另一端，窗格把光切成方块铺在地上，一名背影走出画面，只剩光斑。",
     ["S16"], [], "固定机位，等人走出画后停留三秒", "脚步声渐远、门合上", "冷白长影"),
    (8, "二零一三年，西弗吉尼亚通过斯凯勒法：孩子一失踪，警报当天就能发。",
     "州议会大楼外，旗杆上的旗被风扯直，台阶上没有人，一只手把一份文件的边角按住。",
     ["S17"], [], "隔着广场长焦压缩，缓慢横移", "风声与旗帜的拍打", "阴天灰白"),
    (6, "如果那天有人把玩笑当真，她还会翻出那扇窗吗？",
     "同一条街的同一栋公寓，二楼的窗关着，纱窗换了新的一层，路灯下空无一人。",
     ["S01"], [], "与开场同机位，缓慢后拉", "蝉声、远处车流", "钠灯橙光对夜色冷蓝"),
]

CHAPTER_BOUNDS = [
    (0, 30, "第一章 午夜那扇窗"),
    (30, 60, "第二章 过界二十分钟"),
    (60, 90, "第三章 六个月"),
    (90, 120, "第四章 数到三"),
    (120, 150, "第五章 林子里的三十英里"),
    (150, 180, "第六章 两个判决"),
]

SEED_OVERRIDES: dict[int, int] = {
    # S09 首版软木板上出现可读伪文字（WATE），换种子重做。
    9: 20261126,
}

HOOKS = [
    {"id": "H1", "start": 0.4, "end": 2.4, "text": "凌晨零点三十，她翻窗上了车", "style": "big_white_black_outline"},
    {"id": "H2", "start": 12.4, "end": 14.4, "text": "开车的是她最好的朋友", "style": "big_white_black_outline"},
    {"id": "H3", "start": 24.4, "end": 26.4, "text": "那晚，家里只知道她不见了", "style": "big_white_black_outline"},
    {"id": "H4", "start": 36.4, "end": 38.4, "text": "警方先当成离家出走", "style": "big_white_black_outline"},
    {"id": "H5", "start": 47.4, "end": 49.4, "text": "先说：一小时后送到家门口", "style": "big_white_black_outline"},
    {"id": "H6", "start": 53.4, "end": 55.4, "text": "手机信号过了州界", "style": "big_white_black_outline"},
    {"id": "H7", "start": 65.4, "end": 67.4, "text": "她站在旁边一起发传单", "style": "big_white_black_outline"},
    {"id": "H8", "start": 77.4, "end": 79.4, "text": "全班都当成了玩笑", "style": "big_white_black_outline"},
    {"id": "H9", "start": 89.4, "end": 91.4, "text": "深夜，她在家失控了", "style": "big_white_black_outline"},
    {"id": "H10", "start": 101.4, "end": 103.4, "text": "精神科病房，住了五天", "style": "big_white_black_outline"},
    {"id": "H11", "start": 112.4, "end": 114.4, "text": "她说：我们数到三", "style": "big_white_black_outline"},
    {"id": "H12", "start": 124.4, "end": 126.4, "text": "两把家里的厨房刀", "style": "big_white_black_outline"},
    {"id": "H13", "start": 136.4, "end": 138.4, "text": "土太硬，只盖了落叶", "style": "big_white_black_outline"},
    {"id": "H14", "start": 148.4, "end": 150.4, "text": "二级谋杀，判三十年", "style": "big_white_black_outline"},
    {"id": "H15", "start": 154.4, "end": 156.4, "text": "一级谋杀，一句道歉都没有", "style": "big_white_black_outline"},
    {"id": "H16", "start": 160.4, "end": 162.4, "text": "终身监禁，带仁慈条款", "style": "big_white_black_outline"},
    {"id": "H17", "start": 166.4, "end": 168.4, "text": "孩子一失踪，警报就能发", "style": "big_white_black_outline"},
    {"id": "H18", "start": 174.4, "end": 176.4, "text": "那扇窗，再没人翻回来", "style": "big_white_black_outline"},
]

EXPLAINERS = [
    {"id": "E1", "start": 2.6, "end": 5.8, "text": "斯凯勒·尼斯，16 岁，刚读完高二；三人同校，家住斯塔城", "color": "gold"},
    {"id": "E2", "start": 53.6, "end": 56.8, "text": "宾州韦恩镇一带的林地，距她家约三十英里", "color": "gold"},
    {"id": "E3", "start": 112.6, "end": 115.8, "text": "2013 年 1 月 3 日，蕾切尔·肖夫在律师办公室向警方供述", "color": "gold"},
    {"id": "E4", "start": 148.6, "end": 151.8, "text": "2014 年 2 月 26 日判 30 年；谢莉娅 2014 年 1 月认罪，终身、15 年后可申请假释", "color": "gold"},
    {"id": "E5", "start": 166.6, "end": 169.8, "text": "Skylar's Law（2013）：失踪儿童不必先确认遭绑架，即可发 Amber 警报", "color": "gold"},
]

HIGHLIGHT_PHRASES = [
    "二零一二年七月六日", "十六岁", "谢莉娅", "蕾切尔", "六个月",
    "数到三", "三十英里", "三十年", "终身监禁", "斯凯勒法",
]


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
            "color_grade": grade, "reference_ids": "+".join(refs),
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
        "end_title": "致命闺蜜：斯凯勒案",
        "end_subtitle": "2012 – 2014 · 一扇窗，两个朋友",
        "title_start": 174.4,
        "title_end": 179.2,
        "cover_text": "最好的朋友，数到三",
        "cover_concept": "封面只从本片已生成的视频帧截取，禁止用参考图或另造图冒充本期视频帧。",
        "publish_title": "致命闺蜜：16岁女孩翻窗上了朋友的车，再没回家",
        "publish_caption": "二零一二年七月六日凌晨，西弗吉尼亚州斯塔城，十六岁的斯凯勒从卧室窗户翻出去，上了两个最好朋友的车。车开过州界，进了宾州的林子。六个月里，那两个女孩照常上学、发推，还陪着她的父母在路口发寻人传单。十二月，其中一人在家崩溃，住进精神科病房；出院那天，她直接去了律师办公室。AI动画情景重现，非真实影像。",
        "publish_question": "同学在科学课上听过她们压低声音说一个计划，都当成玩笑，没人报警。一句玩笑和一条命之间，该由谁来负责？",
        "hashtags": ["#斯凯勒案", "#致命闺蜜", "#美国真实案件", "#真实案件", "#案件解说", "#迷案解码人"],
        "caption_policy": {
            "regular": "白字黑边，底部居中安全区（MarginV=62），逐镜与旁白逐句同步；关键词金色高亮并放大",
            "hook": "白字黑边，大号字幕，居中偏下（MarginV=275），每条停留2秒，不挡主体",
            "explainer": "金色小字，画面中间偏下（MarginV=200），只补充可核实事实，帮助读者看懂",
            "end_title": "只在最后一镜由后期添加标题文字，AI源片禁止自绘文字",
        },
    }

    fact_check = {
        "status": "公开报道交叉核对；庭审笔录原文未实时复核（见 FACT_CHECK.md 第 5 节）",
        "as_of": "2026-11-25",
        "legal_note": "两人均按成年人起诉并认罪，无陪审团审判：蕾切尔·肖夫二级谋杀，2014-02-26 判 30 年、服刑 10 年可申请假释；谢莉娅·艾迪一级谋杀，2014-01 判终身、15 年可申请假释。两人均在押，不得写「已释放」。",
        "sources": [
            {"publisher": "Wikipedia", "date": "2026", "url": "https://en.wikipedia.org/wiki/Murder_of_Skylar_Neese", "supports": "时间线、认罪与量刑、Skylar's Law"},
            {"publisher": "ABC News", "date": "2019-08-02", "url": "https://abcnews.com/US/teenage-killers-eerie-tweets-stabbing-friend-death/story?id=64541231", "supports": "认罪日、量刑与庭上未道歉"},
            {"publisher": "WV MetroNews", "date": "2013-09", "url": "https://wvmetronews.com/", "supports": "谢莉娅被起诉一级谋杀、绑架、共谋"},
            {"publisher": "truecrimecasehistories", "date": "2026", "url": "https://truecrimecasehistories.com/cases/skylar-neese/", "supports": "凌晨0:30上车、数到三、几十刀、Skylar's Law"},
        ],
        "editorial_cautions": [
            "刀数：报道有「50余刀」「数十刀」，本片写「几十刀」，不给具体数字。",
            "动机两句都写：认罪时「不喜欢她了」；2023年假释听证另称怕秘密恋情被说出去。不合并、不定论。",
            "谢莉娅假释年限：多源为15年，另有25年与推算年份的说法，本片只写15年，不写出狱年份。",
            "不展示遗体、伤口、血迹、刀具、行凶与埋尸过程；不复述求饶细节。",
            "三人一律用虚构演员背影侧脸，不使用真实照片与真实肖像。",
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
            "characters": ["C01", "C02", "C03"],
            "scenes": ["S%02d" % i for i in range(1, 18)],
            "props": [],
            "note": "C01-C03 为虚构演员式人物参考；S01-S17 为2012年西弗吉尼亚与宾州边界的照片级写实场景参考。",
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
        "## 简短介绍", "", presentation["publish_caption"], "",
        "## 提问读者一句话", "", presentation["publish_question"], "",
        "## 话题", "", " ".join(presentation["hashtags"]), "",
        "## 片尾", f"{presentation['end_title']}｜{presentation['end_subtitle']}",
    ]) + "\n"
    (HERE / "抖音发布文案.md").write_text(publish, encoding="utf-8")
    print(f"WROTE {len(shots)} shots / {cursor}s / {len(chapters)} chapters / narration chars={sum(len(s['narration']) for s in shots)}")
    return project


if __name__ == "__main__":
    build()
