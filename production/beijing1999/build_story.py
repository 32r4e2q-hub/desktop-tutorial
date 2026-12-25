#!/usr/bin/env python3
"""《她就在所有人头顶》（北京西站干尸案 · Elana Fric 案）—— 唯一内容源。

2016-11-30 多伦多，女医生在提出离婚的第三天夜里遇害；次日清晨，35 公里外
河谷桥下的行李箱被发现；2019 年丈夫认罪二级谋杀，被判终身监禁、14 年不得假释。
人物剧情为主、审判极简；角色称谓：女医生 / 丈夫 / 大女儿 / 母亲。

事实见 FACT_CHECK.md（A 级多源才进旁白）；不出现血腥与遗体细节；不作「预谋」定性。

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
SEED_BASE = 2016113000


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
    "WOMAN": "【C01锚点】四十岁的白人女性家庭医生，及肩波浪浅棕发，浅蓝衬衫，神情克制而警觉",
    "HUSBAND": "【C02锚点】四十多岁的南亚裔神经外科医生，深色短发夹灰，金丝眼镜，深色西装白衬衫，神情难以捉摸",
    "GIRL": "【C03锚点】十一岁女孩，深棕长发，浅蓝睡衣，眼神受惊而早熟",
    "MOTHER": "【C04锚点】六十多岁白人女性，花白短发，深色外套，眼神悲伤而坚定",
}
CHARACTER_SEEDS = {
    "WOMAN": SEED_BASE + 51,
    "HUSBAND": SEED_BASE + 52,
    "GIRL": SEED_BASE + 53,
    "MOTHER": SEED_BASE + 54,
}
CHARACTER_REFERENCE_IDS = {"WOMAN": "C01", "HUSBAND": "C02", "GIRL": "C03", "MOTHER": "C04"}

# 旁白之外的声音。冷开场钩子与「有人不想让她走」两句用女声强调。
VOICE_ROLES = {"S01": "woman", "S14": "woman"}

# duration, narration, visual beat, first frame, character roles, camera, sound, color
ROWS = [
    # ---------------- N01 冷开场（0–24s）----------------
    (6, "她就在所有人头顶：如果有一天自己出事，凶手只有一个。",
     "天未亮的厨房窗前，浅棕发的女医生穿浅蓝衬衫独站，一只手轻按在自己腹部，"
     "窗外城市灯影虚化成深蓝夜色，半张脸被冷光勾出轮廓，她凝视玻璃里的自己",
     "P01", ["WOMAN"], "固定机位，极慢推近侧脸", "冰箱低鸣，远处车声，一声轻叹", "深青夜色，一道冷轮廓光"),
    (6, "2016年11月30日深夜，多伦多，两个女儿刚刚睡下。",
     "双人儿童房深夜，两个女孩相拥而眠，一个把脸埋进枕头只露出半张，"
     "百叶窗漏进街灯冷光，墙上的小夜灯泛着暖黄，安静而安全",
     "P02", ["GIRL"], "从门口缓慢横移", "平稳的呼吸声，远处一声狗吠", "夜蓝，一点暖黄"),
    (6, "这本该是普通的一晚，她却再也没有走出这间屋子。",
     "二楼走廊深夜，一扇卧室门虚掩，暖光从门缝淌到地毯上，其余一切沉在冷黑暗中，"
     "走廊里没有人，只剩门缝那条光，画面静止般压抑",
     "P03", [], "贴地缓慢前移向门缝", "木地板轻响一声，随后全静", "深夜蓝对门缝暖橙"),
    (6, "她是社区最信赖的家庭医生，诊室里永远坐着最需要她的人。",
     "清晨的家庭医生诊所候诊室，浅棕发女医生穿白大褂俯身对轮椅上的白发老人微笑，"
     "墙边坐着带孩子的家长，大窗涌进暖色晨光",
     "P04", ["WOMAN"], "从候诊区缓慢横移", "轻声交谈，叫号器远响", "干净暖晨光"),
    # ---------------- N02 完美假面（24–55s）----------------
    (7, "在邻居眼里，他们是恩爱的一家四口：十二年婚姻，三个孩子。",
     "暖光客厅里的全家福时刻，夫妻靠坐在米色沙发上微笑，两个孩子依偎在父母肩头不露脸，"
     "十一岁的大女儿背对镜头举着拍立得，台灯晕出旧照片般的暖意",
     "P05", ["WOMAN", "HUSBAND", "GIRL"], "缓慢环绕半圈", "快门咔嚓，孩子轻笑，台灯嗡鸣", "暖琥珀，怀旧调"),
    (6, "丈夫是顶尖的神经外科医生，手术台上救过无数人。",
     "冷晨光的医院走廊，穿手术服披白大褂的男神经外科医生快步走过，"
     "举着一张胶片迎向顶灯，护士在背景虚化掠过，步态自信",
     "P06", ["HUSBAND"], "侧向跟拍，背景拖出运动模糊", "脚步急促，推车轮声，低语", "冷青医院色"),
    (6, "人前救人，人后失控——没人知道这十二年她是怎么过的。",
     "深夜住宅走廊，卧室门紧闭，门缝漏出暖光，门板上投着男人手臂举起又落下的尖锐影子，"
     "前景地毯上一只女人的手慢慢攥成拳，全镜不见任何面孔，只有影子与手",
     "P07", ["WOMAN"], "固定低机位，焦点在拳头上", "闷响一声，心跳渐起", "门缝暖光对冷暗走廊"),
    (6, "2005年她第一次报警，换来一纸「和平保证书」。",
     "警局柜台特写，一份没有文字的空白文件摊开，钢笔搁在签名线上，"
     "背景警徽虚化，霜灰冬光从窗口切入，纸面完全空白",
     "P08", [], "俯角缓慢推近文件", "纸页翻动，远处电话铃", "冷灰顶光"),
    (6, "她把希望寄托在法庭，换来的却只是一纸禁令。",
     "落雪的石造法院外，穿深色呢大衣的她独自坐在长椅上低头，双手攥着暗红围巾，"
     "背景一个深色西装的男人背影走下台阶没入人群，细雪纷飞",
     "P09", ["WOMAN"], "从侧后缓慢推近", "落雪无声，远处车流", "灰白冬色一点暗红"),
    # ---------------- N03 提出离婚（55–86s）----------------
    (6, "2012年，他们搬到了多伦多。她以为新生活要开始了。",
     "俯拍深色木餐桌，男人的手把一部手机反扣到桌面，对面女人的手伸到一半停住，"
     "两只手隔桌对峙，吊灯投下一圈硬光，不见面孔，屏幕不可见",
     "P10", [], "正俯拍，极慢下降", "瓷器轻碰，冰箱远鸣", "青灰对深木色"),
    (6, "平静只维持了四年。2016年10月，她找了离婚律师。",
     "秋日律师楼会面室，浅蓝衬衫的她双手交叠按在棕色文件夹上，望向窗外飘落的黄叶，"
     "深吸一口气，神色渐渐坚定，暖灰秋光斜进屋里",
     "P11", ["WOMAN"], "越肩缓慢推向窗边", "落叶擦窗，笔帽轻响", "暖灰秋色"),
    (6, "离婚文件递到他面前时，他一句话没说，只是点了点头。",
     "低机位贴着餐桌滑动，一只空白信封被推过抛光木面送向远端，"
     "对面男人的两只手停在桌沿没有去接，背景两个相对而坐的身影虚化，吊灯在信封上落一圈光",
     "P12", ["HUSBAND"], "贴桌面向前滑推", "信封滑过木面，静了一拍", "冷光压暖木"),
    (6, "她对同事说：等手续办完，就带孩子回父母家。",
     "医院休息室暖窗边，浅蓝衬衫的她端着马克杯与背对镜头的同事轻声说话，"
     "放松地笑出声，阳光落在她脸上，背景同事走动虚化",
     "P13", ["WOMAN"], "固定中景，缓慢推近笑容", "轻笑，杯子轻放，走廊人声", "暖窗光对冷内景"),
    (7, "她已经计划好离开——可她没算到，有人不想让她走。",
     "深夜浴室门口，水汽未散，她肩头搭着毛巾转身看向台面上发光的铃响手机，"
     "伸手去接时嘴角还带着笑，窗外是深沉的夜",
     "P14", ["WOMAN"], "门框内缓慢推近", "水汽嘶声，手机震动", "暖黄浴室灯对夜蓝"),
    # ---------------- N04 那一夜（86–110s）----------------
    (6, "11月30日深夜，11岁的大女儿被一阵撞击声惊醒。",
     "深夜二楼走廊，一扇卧室门底的暖光在闪动，门板上两个人影快速移动又骤然停住，"
     "地板小夜灯守着一小圈蓝光，走廊里不见人影",
     "P15", [], "走廊尽头固定，缓慢前移", "闷响两下，骤然安静", "深夜蓝，门缝暖橙"),
    (6, "她听见妈妈尖叫了一声——然后，一切安静了下来。",
     "儿童房夜里，穿浅蓝睡衣的十一岁女孩猛地坐起抱紧被子，"
     "眼睛睁大死死盯着房门，床头小灯照亮她的脸，门缝的光闪了闪又静止",
     "P16", ["GIRL"], "床侧缓慢推近", "被子摩擦，呼吸急促，一声远响", "夜蓝一盏暖灯"),
    (6, "凌晨三点，妈妈还没回家。大女儿打过去，接电话的是爸爸。",
     "深夜没开灯的客厅，十一岁的大女儿穿浅蓝睡衣握着手机贴在耳边，眉头微蹙听着那头，"
     "小夜灯暖光勾出她的侧脸，窗外夜色深沉",
     "P17", ["GIRL"], "侧面中景缓慢推近", "电话接通音，夜的寂静", "暖琥珀对夜窗"),
    (6, "第二天早上七点，他拿着一份空白文件去了警局。",
     "律师楼桌面的过肩近景，一份无字文件夹摊开，男人穿深色西装袖口的双手分放两侧，"
     "对面女人低头的剪影虚化，灰白晨光柔和",
     "P18", [], "过肩固定，轻微推近", "纸页，远处打印机", "冷中性晨灰"),
    # ---------------- N05 谎言与箱子（110–146s）----------------
    (6, "丈夫告诉所有人：妻子离家出走了，自己也联系不上她。",
     "暖色厨房餐桌，她端着菜盘笑意温柔，十一岁女孩在桌边做作业露出侧脸，"
     "前景男人的深色肩影掠过虚化，饭菜热气升腾",
     "P19", ["WOMAN", "GIRL"], "中景缓慢横移", "碗盘轻碰，抽油烟机", "暖家常光"),
    (6, "凌晨四点，丈夫站在窗边，一遍遍刷新手机。",
     "凌晨四点的落地厨房窗前，金丝眼镜深色毛衣的他独站，"
     "窗外路灯橙光渗入，脸被手中手机的死光照亮，一动不动",
     "P20", ["HUSBAND"], "从室内侧后缓慢推近", "冰箱嗡鸣，一声轻点", "暗青夜色一点橙"),
    (7, "那个深夜，丈夫沿着河谷公路往北开，后座放着一个行李箱。",
     "夜间车内的丈夫双手握着方向盘，金丝眼镜映着仪表盘冷光，脸的侧影冷峻，"
     "对向车灯拖成光带划过，挡风玻璃上雨点密布",
     "P21", ["HUSBAND"], "副驾侧固定，轻微手持", "雨刮低扫，轮胎压过湿路", "冷蓝青，琥珀车灯划过"),
    (6, "丈夫删掉通话记录，若无其事地送孩子上学。",
     "夜里厨房岛台，金丝眼镜的他一手撑在台面盯着漆黑的手机屏，"
     "旁边的厨房计时器归零，冷蓝窗光与一盏暖吊灯交叠",
     "P22", ["HUSBAND"], "正面中景缓慢推近", "计时器归零一声，全静", "青蓝对暖吊灯"),
    (5, "第二天傍晚，朋友察觉不对，报了警。",
     "晨光里的主卧地毯，旧行李箱摊开、衣物码放整齐，"
     "箱把上挂着一枚空白行李牌，男人的双手正在调整牌子，不见面孔，纸上无字",
     "P23", ["HUSBAND"], "低机位缓慢环绕", "拉链轻响，布料摩擦", "冷灰晨光透帘"),
    (6, "35公里外的河谷桥下，箱子里装的，是她。",
     "暮色最后几分钟的车道，深色皮卡尾门敞开，"
     "旧行李箱与一只空白牛皮纸信封躺在货箱里，深色外套的男人背对镜头只露出双手，橙色地平线在身后",
     "P24", ["HUSBAND"], "从车尾缓慢推近", "风声，远处公路车流", "深蓝暮色一条橙线"),
    # ---------------- N06 认罪与判决（146–175s）----------------
    (6, "第二天清晨，丈夫在咖啡店被捕。箱子里是他们婚姻的结局。",
     "天亮前的咖啡店停车场，警车蓝红灯扫过湿沥青，"
     "深色外套灰发的男人背对镜头被两名警员左右夹住，呼出白气，冷蓝晨光",
     "P25", ["HUSBAND"], "背后中景缓慢推近", "对讲机杂音，脚踩碎冰", "冷蓝破晓，红蓝灯扫"),
    (6, "2019年，开庭前，丈夫认罪了——二级谋杀。",
     "多伦多法庭内，深色西装的男人站在被告席只拍肩线以上背影，"
     "法官席在背景虚化，高窗投下冷灰光，旁听席空着",
     "P26", ["HUSBAND"], "背后固定，极慢推近", "低语，椅背轻响", "灰青法庭色"),
    (5, "法官判处他终身监禁，14年内不得假释。",
     "法庭证人席，深色连衣裙的少女背影坐在证人椅上面向全庭，"
     "长发垂落肩后，两侧成年人虚化，身旁一把空椅，高窗冷灰光",
     "P27", ["GIRL"], "侧后固定中景", "翻页声，一声清嗓", "灰蓝冷光"),
    (6, "三个孩子，永远失去了他们的母亲。",
     "阴天秋日，三个不同身高的孩子背影走在落叶小径上，"
     "中间的大女孩抬手揽住弟弟妹妹的肩，没人回头，脚下落叶铺满",
     "P28", ["GIRL"], "正后方缓慢跟拍", "踩叶沙沙，风穿过树", "褪色秋灰"),
    (6, "而她，再也回不来了。她早就预感到了结局。",
     "黄昏的空诊室走廊，最后一线橙光穿过高窗落在空候诊椅上，"
     "椅臂上留着一副听诊室，整条走廊没有一个人",
     "P29", [], "固定机位，缓慢横移", "空调低鸣，一声远处关门", "琥珀黄昏对冷阴影"),
    (5, "她若还在，今年该50岁了。你会怎么记住她？",
     "蓝调时分的多伦多雪景，安静公园山坡上一棵秃树前景，"
     "远处一栋公寓塔楼里一扇窗亮着暖光，雪花缓落",
     "P30", [], "固定远景，极慢推近那扇窗", "落雪无声，远处城市低鸣", "深蓝冬色一点暖窗"),
]

CHAPTER_BOUNDS = [
    (0, 24, "冷开场：她就在所有人头顶"),
    (24, 55, "完美假面：12年婚姻"),
    (55, 86, "提出离婚：两天之后"),
    (86, 110, "那一夜：孩子醒着"),
    (110, 146, "谎言与箱子：35公里"),
    (146, 175, "认罪与判决"),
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
    _hook("H1", "S01", 0.0, "她就在所有人头顶"),
    _hook("H2", "S06", 3.0, "他救过无数人"),
    _hook("H3", "S10", 0.0, "新城市没有新生活"),
    _hook("H4", "S14", 3.0, "有人不想让她走"),
    _hook("H5", "S17", 3.9, "电话那头是爸爸"),
    _hook("H6", "S20", 3.0, "凌晨四点"),
    _hook("H7", "S23", 3.0, "箱子里是她"),
    _hook("H8", "S26", 3.0, "认罪"),
    _hook("H9", "S30", 2.0, "你会怎么记住她"),
]

# 金色注释：MarginV=200，只补 FACT_CHECK.md 里可核实的事实、出处或边界。
EXPLAINERS = [
    _note("S01", "挚友作证：她说过「如果我失踪，你会知道是谁干的」"),
    _note("S02", "案发时间与三子女在家：CBC、星报、环球邮报（多源）"),
    _note("S03", "11月30日深夜遇害于家中卧室（多源）"),
    _note("S04", "社区家庭医生：CBC 2016-12-06、Toronto Life"),
    _note("S05", "12年婚姻、三个孩子：CBC、Toronto Life（多源）"),
    _note("S06", "神经外科医生：Toronto Life、CBC（多源）"),
    _note("S07", "婚姻长期紧张：Toronto Life、CBC（多源）"),
    _note("S08", "2005年渥太华指控后撤诉，换12个月和平保证书（CBC、National Post）"),
    _note("S09", "和平保证书：禁接近200米、禁武器、需接受治疗"),
    _note("S10", "2012年迁居多伦多：CBC、Toronto Life（多源）"),
    _note("S11", "2016年10月联系离婚律师：Toronto Star、CBC（庭审披露）"),
    _note("S12", "递交离婚文件：Toronto Star、CTV、CBC（多源）"),
    _note("S13", "计划带孩子回父母家：Toronto Life（叙事铺垫）"),
    _note("S14", "计划离开为多源事实；「不想让她走」为衔接，不定性动机"),
    _note("S15", "11月30日深夜，长女11岁：CBC、Toronto Star、People"),
    _note("S16", "长女证词：撞击、母亲尖叫、然后沉默（多源）"),
    _note("S17", "凌晨来电听到父亲声音：Toronto Star（庭审披露）"),
    _note("S18", "12月1日清晨报警：Toronto Life、CBC（多源）"),
    _note("S19", "对失踪的解释（谎言链）：Toronto Star、CBC"),
    _note("S20", "案发后凌晨异常行为：Toronto Star、CBC（庭审披露）"),
    _note("S21", "河谷公路与行李箱：CBC、National Post（多源）"),
    _note("S22", "删通话记录、送孩子上学：Toronto Star、CBC（庭审披露）"),
    _note("S23", "12月1日晚朋友报警：Toronto Life、CBC（多源）"),
    _note("S24", "12月1日桥下行李箱，距家约35公里：CBC、National Post"),
    _note("S25", "12月2日密西沙加咖啡店被捕：CBC、National Post（多源）"),
    _note("S26", "2019年4月开庭前认罪二级谋杀：CBC、Toronto Star、CTV"),
    _note("S27", "终身监禁、14年内不得假释（控辩联合提议）：CBC、Globe and Mail"),
    _note("S28", "法官：三个孩子永远失去了母亲（判决语录，CBC）"),
    _note("S29", "呼应开篇预感（庭审披露）与死亡事实（多源）"),
    _note("S30", "案发时40岁（多源）→ 2026年约50岁"),
]

HIGHLIGHT_PHRASES = [
    "她就在所有人头顶", "凶手只有一个", "家庭医生", "神经外科", "十二年婚姻", "人前救人",
    "和平保证书", "一纸禁令", "新城市", "离婚律师", "一句话没说", "带孩子回父母家",
    "不想让她走", "撞击声", "尖叫", "安静了下来", "电话那头", "空白文件", "离家出走",
    "凌晨四点", "河谷公路", "通话记录", "行李箱", "35公里", "咖啡店", "认罪",
    "二级谋杀", "终身监禁", "14年", "永远失去", "第50个年头", "你会怎么记住她",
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
    "end_subtitle": "加拿大 · 多伦多 · 2016 · 2019年判处终身监禁",
    "cover_text": "她就在所有人头顶",
    "publish_title": "她提出离婚两天后，出现在桥下的行李箱里",
    "publish_intro": (
        "2016年11月30日深夜，多伦多。她递交离婚文件的第三天，三个孩子睡在隔壁。"
        "次日清晨，35公里外的河谷桥下，一个行李箱被发现。"
        "她早就对挚友说过：如果我出事，你会知道是谁干的。"
        "2019年，开庭前他认罪二级谋杀，被判终身监禁、14年内不得假释。"
        "AI动画情景重现，非真实影像；人物为虚构演员式形象。"
    ),
    "publish_question": "如果她还活着，今年该50岁了——你会怎么记住她？",
    "hashtags": ["#真实案件", "#悬疑", "#多伦多", "#社会新闻", "#她就在所有人头顶", "#迷案解码人"],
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
        "cover_concept": "封面取成片第1秒的画面（窗前的她）加后期标题。",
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
        "status": "全案已联网核对，A级多源事实见 FACT_CHECK.md；判决与认罪为法庭事实",
        "as_of": "2026-12-22",
        "legal_note": "2019-05-09 认罪二级谋杀并被判终身监禁、14年内不得假释。"
                      "片中人物一律用角色称谓；不作「预谋」定性；不出现血腥与遗体细节。",
        "sources": [
            {"publisher": "CBC", "date": "2019-05-09",
             "url": "https://www.cbc.ca/news/canada/toronto/shamji-fric-sentencing-hearing-day-two-1.5129004",
             "supports": "判决：终身监禁、14年假释、法官语录、羁押折抵"},
            {"publisher": "Toronto Star", "date": "2019-04-08",
             "url": "https://www.thestar.com/news/gta/2019/04/08/man-accused-of-killing-toronto-doctor-pleads-guilty-to-second-degree-murder.html",
             "supports": "认罪、长女证词、「如果我出事」名言、5小时短信、离婚律师"},
            {"publisher": "CBC", "date": "2019-04-08",
             "url": "https://www.cbc.ca/news/canada/toronto/shamji-fric-plea-deal-1.5096611",
             "supports": "认罪细节、长女免于出庭"},
            {"publisher": "National Post", "date": "2016-12-10",
             "url": "https://nationalpost.com/news/canada/toronto-doctor-accused-of-killing-wife-appeared-in-court",
             "supports": "2005年和平保证书、2016-12-02被捕"},
            {"publisher": "CBC", "date": "2016-12-09",
             "url": "https://www.cbc.ca/news/canada/toronto/toronto-doctor-killed-1.3876866",
             "supports": "案发、二级谋杀指控、报警经过"},
            {"publisher": "CBC", "date": "2016-12-06",
             "url": "https://www.cbc.ca/news/canada/toronto/toronto-doctor-missing-kleinburg-1.3873795",
             "supports": "失踪、桥下行李箱发现、2012年迁居"},
            {"publisher": "Toronto Life", "date": "2017-05-15",
             "url": "https://torontolife.com/city/brilliant-neurosurgeon-beloved-family-doctor-untold-story-volatile-marriage/",
             "supports": "婚姻细节、地毯与电话、报警当晚、计划离开"},
            {"publisher": "CTV News", "date": "2019-05-09",
             "url": "https://toronto.ctvnews.ca/14-years-without-parole-for-guilty-toronto-doctor-1.4416487",
             "supports": "判决与认罪"},
            {"publisher": "People", "date": "2019-05-09",
             "url": "https://people.com/crime/toronto-doctor-sentenced-life-14-years-killing-wife",
             "supports": "判决、庭审语录"},
            {"publisher": "Global News", "date": "2020-04-24",
             "url": "https://globalnews.ca/news/6879348/toronto-doctor-license-revoked-anaesthesia/",
             "supports": "执照吊销（片中未用）"},
        ],
        "editorial_cautions": [
            "女声两句（S01钩子、S14）为强调语气，非当事人原话；当事人原话只在有庭审出处时引用。",
            "不出现血腥、遗体状态、伤口；发现过程只写「桥下的行李箱」。",
            "不作「预谋」定性；「计划周密」仅指客观行为事实。",
            "量刑为控辩联合提议、法庭采纳，只陈述不评论。",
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
