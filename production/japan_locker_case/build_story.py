#!/usr/bin/env python3
"""《藏在储物柜里的人》—— 唯一内容源。

三起互不相关的日本储物柜案，一案约一分钟，用「三扇门」串起来：
  第一扇  东京莺谷，2018：隔几天就来投币的女人
  第二扇  东京站，2015：没上锁的柜子里的黄色行李箱
  第三扇  爱知县濑户市，2026：十多年没人租的储藏室

事实见 FACT_CHECK.md，凡该文件未列出的细节一律不进脚本；未定论的一律不作定性断言。

    python3 production/japan_locker_case/build_story.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "藏在储物柜里的人"
BRANCH = "arena/cdc15412-desktop-tutorial"
FILM_NAME = "藏在储物柜里的人_三分钟_带声音.mp4"
SEED_BASE = 2018092400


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
    "WOMAN": "【C01锚点】四十九岁的东亚女性，非常消瘦，及肩黑发夹着几缕灰白，"
             "深米色旧羊毛大衣、灰色毛衣、黑色布包，神情疲惫",
    "KEEPER": "【C02锚点】五十多岁的东亚男性管理员，藏青色工作服与工作帽，细边银框眼镜",
    "OLD_MAN": "【C03锚点】七十多岁的东亚老人，花白短发，棕色旧开衫，身形消瘦，动作迟缓",
}
CHARACTER_SEEDS = {"WOMAN": SEED_BASE + 51, "KEEPER": SEED_BASE + 52, "OLD_MAN": SEED_BASE + 53}
CHARACTER_REFERENCE_IDS = {"WOMAN": "C01", "KEEPER": "C02", "OLD_MAN": "C03"}

# 旁白之外的声音。只有当事人供述的两句用女声，画面同时标注「本人供述（译文）」。
VOICE_ROLES = {"S09": "woman", "S11": "woman"}

# duration, narration, visual beat, first frame, character roles, camera, sound, color
ROWS = [
    # ---------------- N01 三扇门（0–24s）----------------
    (6, "她给储物柜投了四五年的币，只求一件事：柜门别开。",
     "从漆黑的柜子内部向外看：门缝里露出女人的一只眼睛和扣住门边的两只手。"
     "她屏住呼吸，眼珠慢慢转动，确认身后没有人；随后手指收紧，门缝一点点变窄，光从她脸上退去，只剩一条细线",
     "P01", ["WOMAN"], "固定在柜内，极轻微后退", "心跳，金属柜门慢慢合拢，低频嗡鸣", "冷青暗部，一条窄光"),
    (6, "欠费超一千日元，管理员就会来开门。她不敢停。",
     "微距特写：发抖的手指把一枚没有图案的银色硬币慢慢推进投币口，硬币滑进去消失；"
     "手指停在原处，轻轻按住金属面板，红色指示灯稳稳亮着，把指尖映红",
     "P02", [], "微距，极慢推近", "硬币落下的金属声，机括咔哒", "冷青对指示灯的红"),
    (6, "东京站有个柜子，正相反：没上锁，塞着一只黄色行李箱。",
     "车站通道里人流走动，右侧深色雨衣的模糊人影越走越远，融进人群；"
     "左侧下层储物柜的门没有锁，轻轻晃开一点，露出黄色旧行李箱的一角",
     "P03", [], "贴地缓慢推向柜门", "车站人声，柜门轻轻吱呀", "灰冷日光，一点旧黄"),
    (6, "第三扇门，十多年没人租过。今年十月，它被推开了。",
     "从漆黑的储藏室深处望向门口：锈铁门继续被推开，白光越来越宽，灰尘在光里翻滚；门口的清洁工始终"
     "只是一道漆黑的剪影，面朝屋里停在门槛上，没有走进来，手里的水桶轻轻晃动",
     "P04", [], "固定在室内低处", "生锈铁门长长的吱呀，气流", "大面积黑，一道白光"),

    # ---------------- N02 第一扇门·莺谷（24–68s）----------------
    (7, "第一扇门，东京莺谷。她四十九岁，居无定所，隔几天就来一趟。",
     "雨夜小巷，女人背着布包慢慢往前走，侧头望向右边那排深色储物柜，在柜子前停下脚步；雨丝斜落，高"
     "架上的电车驶过，车窗的光流动起来，墙上的灯管忽明忽暗，积水泛起涟漪",
     "P05", ["WOMAN"], "跟在她身后缓慢前移", "雨声，电车从头顶驶过", "冷青雨夜，粉红霓虹倒影"),
    (6, "二十四小时，两百日元。她没工作，柜子的钱却没断过。",
     "女人一边把硬币送进投币口，一边侧头警惕地看向身后；硬币滑入，"
     "她把手掌按在柜门上停住，呼出一口白气，再慢慢转回头",
     "P06", ["WOMAN"], "轻微手持，缓慢横移", "硬币落下，机括咔哒，雨声远", "暗红对冷青"),
    (6, "直到那天，她被赶出借住的屋子。钥匙，落在了里面。",
     "前景木桌上，钥匙静静躺着，一直不动；背景门外，女人慌张地望向屋里，手还扶着门，门却从里面一点"
     "点合上，把她挡在外面，门缝里的蓝光越来越窄，屋内暗下来，焦点回到桌上的钥匙",
     "P07", ["WOMAN"], "固定机位，焦点从背景的人拉回前景的钥匙", "关门声，钥匙轻响", "屋内昏黄，门外雨蓝"),
    (6, "她怕别人先打开柜门。中秋那天上午，她走进了警察局。",
     "女人背对镜头站在小警署门口，低下头，深吸一口气，然后抬脚往前走，"
     "里面的警察抬起头看向她，地上的积水映着红灯",
     "P08", ["WOMAN"], "从背后缓慢推近", "脚步，自动门滑开", "灰蓝清晨，一盏红灯"),
    (7, "孩子没能活着生下来，我慌了……可我怎么也，丢不掉。",
     "暖黄台灯下，女人坐在床边地毯上，怀里抱着一条叠好的白毛巾，身体极轻地前后晃动，"
     "头越埋越低，肩膀微微发抖；窗外雨水顺着玻璃往下流；毛巾始终是叠好的",
     "P09", ["WOMAN"], "极慢推近，全程安静", "雨打玻璃，钟走一格一格", "暖琥珀，回忆调"),
    (6, "傍晚，警察打开柜门。她说的那个孩子，真的在里面。",
     "从柜子里往外看：手电光在柜内慢慢移过，停住；年长的警察把帽子按在胸前，慢慢低下头，闭上眼睛；"
     "旁边两个人也垂下目光，谁都没有说话、没有走动，暮色蓝光从他们身后涌进来",
     "P10", [], "固定在柜内", "金属柜门打开，随后安静，一下心跳", "暮蓝，手电眩光"),
    (6, "隔几天，我就去付一次钱……四五年了，一直在付。",
     "越过女人的肩膀，对面的女警停下笔，抬头看着她，眼眶发红，伸手把冒热气的茶杯慢慢往她面前推；女"
     "人放在桌上的双手攥紧，又慢慢松开",
     "P11", ["WOMAN"], "越肩缓慢推近女警的脸", "日光灯嗡鸣，笔停下", "冷灰，一盏顶灯"),

    # ---------------- N03 第二扇门·东京站（68–120s）----------------
    (6, "第二扇门，东京站。管理员拖出箱子，却没按规定检查。",
     "管理员双手抓住沉重的黄色旧行李箱，用力把它从柜子里拖出来，身体往后仰；箱子落到地上，他盯着箱"
     "扣看了一眼，迟疑一下，没有打开，把手收了回来；远处人流照常走动",
     "P12", ["KEEPER"], "侧面缓慢横移", "箱子拖过金属边，沉闷落地", "冷绿灯管，旧黄箱体"),
    (6, "它在地下室放了三十五天。没人来取，也没人闻到异味。",
     "地下储藏室，黄色行李箱立在地上，管理员走出去把门带上；"
     "门缝的光在箱子上一点点收窄，房间暗下来，只剩箱子边缘一线反光",
     "P13", ["KEEPER"], "固定低机位", "铁门合上，脚步远去，通风管低鸣", "冷绿渐黑"),
    (6, "期满那天，箱子开了。里面蜷着一位老人，裹着薄被。",
     "从打开的箱子里向上看：年长的管理员捂住嘴，眼睛瞪大，身体往后缩；"
     "年轻同事倒退一步撞上货架，转过头不敢看；头顶灯管闪了一下",
     "P14", ["KEEPER"], "固定在箱内仰拍", "箱扣弹开，一声倒吸气，灯管滋滋", "惨白顶光"),
    (6, "她年过七十，只有一米四。没有明显外伤，也没有名字。",
     "回忆调子的暖光：驼背的老奶奶穿着米色开衫，沿铁路边的小巷慢慢往前走，"
     "电车从旁边驶过，风吹动她的衣角；她停下来歇一歇，再继续走，始终只见背影",
     "P15", [], "跟在身后慢速推进", "远处电车，风", "夕照暖灰"),
    (5, "箱里有两样线索：柏青哥店的毛巾，和八十年代的耳机。",
     "证物台上，戴白手套的手把一条浅绿色旧毛巾轻轻抚平，"
     "再把一副黑色有线耳机往旁边摆正，耳机线慢慢垂落",
     "P16", [], "俯拍缓慢推近", "手套摩擦布料，台灯嗡鸣", "冷白台灯，四周压黑"),
    (6, "刑警去店里挨个问客人。没有一个，见过这只箱子。",
     "柏青哥店里，刑警弯腰把一张空白卡片递到戴鸭舌帽的老人面前，"
     "老人瞥了一眼，摇摇头，摆摆手，转回去盯着机器；钢珠滚动，彩灯闪烁",
     "P17", [], "越肩轻微手持", "钢珠哗啦，机器嘈杂", "艳色灯光压暗"),
    (6, "监控最多只存三周。那天的画面，早就被盖掉了。",
     "监控室里，两名刑警背对镜头盯着整面屏幕墙，屏幕从左到右一块接一块变成雪花，"
     "再熄灭成黑屏；年长刑警的头慢慢垂下去，双手撑着桌面",
     "P18", [], "缓慢后拉", "屏幕雪花声，一块接一块断电", "冷白屏幕渐黑"),
    (6, "警方复原了她的脸。两百五十条线索，没有一条查到她是谁。",
     "昏暗的工作室里，修复师的手指轻轻抹平灰色泥塑头像的脸颊，然后慢慢收回手；侧光一点点移过泥塑的"
     "脸；泥塑始终是一尊静止的雕塑，眼睛和嘴都不动；身后两名刑警静静看着",
     "P19", [], "缓慢环绕推近", "转盘轻响，黏土摩擦", "单侧硬光，半脸在暗处"),
    (5, "最想不通的是：想藏起她的人，为什么不锁门？",
     "从没锁的储物柜里往外看：前景是黄色行李箱模糊的一角，半开的柜门轻轻晃动，"
     "深色雨衣的人影背对着走远，没有回头，消失在出站口的亮光里",
     "P20", [], "固定在柜内低处", "柜门吱呀，脚步远去，低频下沉", "暗柜对灰白出口"),

    # ---------------- N04 第三扇门·濑户（120–167s）----------------
    (6, "第三扇门，在濑户市一栋公寓的院子里，是间出租储藏室。",
     "旧公寓的院子，傍晚，一排六扇锈迹斑斑的储藏室铁门，全都关着；落叶被风卷过地面，楼上晾的衣服轻"
     "轻飘动，一扇窗亮着暖光；镜头缓慢靠近最靠近我们的那一扇关着的门",
     "P21", [], "缓慢向前推近", "风卷落叶，远处一声自行车铃", "暮色灰蓝，一窗暖光"),
    (6, "十月七号上午，清洁工推开门。灯光扫到墙边，停住了。",
     "清洁工站在门口，手电光从地面慢慢移向墙边，突然停住；"
     "他的眼睛慢慢睁大，往后退了半步，手里的水桶晃了一下，灰尘在光里翻滚",
     "P22", [], "室内对着他，缓慢推近脸部", "铁门吱呀，水桶晃动，呼吸停住", "黑暗中一束手电"),
    (6, "有个人靠着墙，还穿着衣服。法医说，他走了约十年。",
     "手电光圈轻轻晃动，照着布满灰尘的水泥墙，墙上是一片深色的人形印痕，像有人长年靠在那里；印痕印"
     "在墙上，始终不动；墙根摆着一双旧皮鞋，灰尘在光里慢慢飘落，屋里没有人",
     "P23", [], "跟着光圈缓慢推近", "低频嗡鸣，灰尘落下的静", "一圈冷光，四周全黑"),
    (5, "合同十多年前就结束了，这间房，之后再没租出去。",
     "储藏室角落，落满灰的高尔夫球包和一副像滑雪板的旧物靠墙立着，"
     "蛛网轻轻晃动，门外的光慢慢移过去",
     "P24", [], "从左到右缓慢横移", "风从门缝钻进来", "灰褐，冷光斜切"),
    (6, "那他是怎么进去的？警方在查：他是不是就住在里面。",
     "暖色情景：狭小的储藏室里，消瘦的老人坐在旧毯子上，靠着墙，"
     "借一盏小灯慢慢倒热水，水汽升起；他抬头看了一眼门缝外的光，又低下头",
     "P25", ["OLD_MAN"], "从门缝缓慢推入", "水倒进杯子，小灯嗡鸣", "一点暖黄，四周冷暗"),
    (6, "前两扇门，是别人关上的。这一扇，也许是他自己关的。",
     "老人的手扶着铁门内侧，把门一点点关上，外面的光在他半张脸上越来越窄，"
     "他最后望了一眼外面，光收成一条线",
     "P26", ["OLD_MAN"], "固定在室内，近景", "铁门缓慢合拢，门闩落下", "暖光收窄成一线"),
    (6, "墙外天天有人经过。十年里，没有一个人来敲过门吗？",
     "漆黑的储藏室里，只有门底透进一条光；门外一双双脚从左往右走过去，有一双停了一下，又走开；光由"
     "白天慢慢变成黄昏，再暗下去，没有人推门",
     "P27", [], "贴地固定", "门外脚步、自行车铃，渐渐安静", "黑暗中一条地缝光"),
    (6, "没有明显外伤，死因不明。他叫什么，到现在也没有公布。",
     "傍晚小雨，年长刑警一手拿着帽子、一手拿着一小束白菊，独自站在敞开的储藏室门前，低着头；他慢慢"
     "弯下腰，把白菊放在门槛边；门里一片漆黑",
     "P28", [], "从背后缓慢推近", "小雨，衣料声", "雨蓝，白菊一点亮"),

    # ---------------- N05 三个人（167–180s）----------------
    (7, "三扇门，三个人。一个没来得及长大，一个没人认领，一个没有名字。",
     "黑暗的长走廊里，三扇不同的铁门并排，全都关着；门前地上分别放着叠好的白毛巾、黄色旧行李箱、旧"
     "皮鞋；三盏顶灯静静亮着，灰尘在三束光里缓慢飘落，除了灰尘什么都没有移动",
     "P29", [], "固定机位，画面不移动", "三下灯亮的闷响，间隔均匀", "三束顶光，其余全黑"),
    (6, "门都开了。哪一扇，最让你放不下？",
     "同一条走廊，三扇门全部敞开，暖光从门里涌出来，灰尘在光里飘，门极轻地晃动；门里空无一人，地上"
     "的白毛巾、行李箱、皮鞋都不动",
     "P30", [], "固定机位，画面不移动", "三下灯灭，最后一声柜门合上", "三束顶光，门内透出暖光"),
]

CHAPTER_BOUNDS = [
    (0, 24, "三扇门"),
    (24, 68, "第一扇门·莺谷"),
    (68, 120, "第二扇门·东京站"),
    (120, 167, "第三扇门·濑户"),
    (167, 180, "三个人"),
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
    _hook("H1", "S01", 0.0, "里面藏着什么？"),
    _hook("H2", "S03", 2.6, "35天，没人发现"),          # 4月26日放入 → 5月31日打开
    _hook("H3", "S05", 0.0, "第一扇门 · 莺谷"),
    _hook("H4", "S07", 3.8, "钥匙没了"),
    _hook("H5", "S10", 4.0, "她没说谎"),
    _hook("H6", "S12", 0.0, "第二扇门 · 东京站"),
    _hook("H7", "S14", 2.6, "装的不是行李"),
    _hook("H8", "S18", 3.9, "晚了两周"),                # 录像最多存三周，第 35 天才开箱：35-21=14 天
    _hook("H9", "S20", 3.0, "偏偏没上锁"),
    _hook("H10", "S21", 0.0, "第三扇门 · 濑户"),
    _hook("H11", "S23", 3.5, "约十年，没人发现"),
    _hook("H12", "S26", 3.9, "从里面关上的？"),
    _hook("CTA", "S30", 2.0, "哪一扇，最让你放不下？"),
]

# 金色注释：MarginV=200，只补 FACT_CHECK.md 里可核实的事实、出处或边界。
EXPLAINERS = [
    _note("S01", "2018年 · 东京莺谷 · 据本人供述"),
    _note("S02", "每24小时200日元 · 欠费超1000日元会开柜检查"),
    _note("S03", "2015年4月26日 · 东京站丸之内南口"),
    _note("S04", "2026年10月7日 · 爱知县濑户市"),
    _note("S05", "2018年 · JR莺谷站旁的投币储物柜"),
    _note("S06", "200日元约合12元人民币"),
    _note("S07", "据共同社、法新社报道"),
    _note("S08", "2018年9月24日上午11时许 · 警视厅尾久署"),
    _note("S09", "本人供述（译文）"),
    _note("S10", "当天17时20分许 · 身长约40厘米，死因不明"),
    _note("S11", "本人供述（译文）· 次日被捕，判决未见公开报道"),
    _note("S12", "2015年4月26日上午9时40分许"),
    _note("S13", "4月26日 → 5月31日"),
    _note("S14", "2015年5月31日上午9时许"),
    _note("S15", "米色开衫 · 花白头发 · 生前很可能驼背"),
    _note("S16", "耳机是1986至1988年产收音机的附件"),
    _note("S17", "毛巾来自埼玉县西部柏青哥（弹珠）店 · 走访据文春在线"),
    _note("S18", "据前侦查人员 · 文春在线"),
    _note("S19", "2015年10月公布头像 · 线索数截至2017年5月"),
    _note("S20", "前侦查人员：这是最大的谜"),
    _note("S21", "爱知县濑户市 · 院内共六间"),
    _note("S22", "2026年10月7日上午10时许"),
    _note("S23", "司法解剖：男性，60至80多岁"),
    _note("S24", "室内有高尔夫球包和像滑雪板的东西"),
    _note("S25", "警方调查方向 · 画面为情景演绎"),
    _note("S26", "只是一种可能，尚无定论"),
    _note("S28", "截至2026年12月22日，未见身份公布"),
]

HIGHLIGHT_PHRASES = [
    "四五年", "柜门别开", "不敢停", "没上锁", "黄色行李箱", "被推开了",
    "第一扇门", "第二扇门", "第三扇门", "三扇门", "三个人",
    "居无定所", "两百日元", "没断过", "钥匙", "警察局", "丢不掉", "真的在里面", "一直在付",
    "没按规定检查", "三十五天", "一位老人", "没有名字", "毛巾", "耳机", "没有一个",
    "被盖掉了", "两百五十条", "她是谁", "为什么不锁门", "停住了", "约十年", "再没租出去",
    "住在里面", "他自己关的", "敲过门", "没有公布", "没来得及长大", "没人认领",
    "藏着什么", "35天", "没了", "没说谎", "不是行李", "晚了两周", "从里面关上", "放不下",
]

# C01–C03 人物设定图、P01–P30 逐镜首帧。ID 须与 build_reference.py 的 ALL 键一致。
REFERENCE_DESIGNS = {
    "characters": [f"C{i:02d}" for i in range(1, 4)],
    "scenes": [f"P{i:02d}" for i in range(1, 31)],
    "props": [],
    "note": "P01–P30 是 S01–S30 的首帧，逐张人工复核后由 approve_references.py 登记；"
            "未登记前 preflight.py 会拦下，不会发出任何 Agnes 视频请求。",
}

PRESENTATION_TEXTS = {
    "end_title": "藏在储物柜里的人",
    "end_subtitle": "日本 · 2015 / 2018 / 2026 · 两人至今身份未明",
    "cover_text": "柜门别打开",
    "publish_title": "她给储物柜投了四五年的币，只求柜门别开",
    "publish_intro": (
        "2018年，东京莺谷站旁，一个居无定所的女人隔几天就去给储物柜投币，直到她自己走进警察局。"
        "2015年，东京站一个没上锁的柜子里塞着黄色行李箱，管理员没按规定检查，它在地下室放了三十五天。"
        "2026年10月，爱知县濑户市，一间十多年没人租的储藏室被清洁工推开。"
        "三起案件互不相关。后两位是谁，到现在都没有公布。"
        "AI动画情景重现，非真实影像；人物为虚构演员式形象。"
    ),
    "publish_question": "三扇门里，哪一扇最让你放不下？",
    "hashtags": ["#真实案件", "#案件解说", "#日本悬案", "#悬疑", "#储物柜", "#迷案解码人"],
}
TITLE_START, TITLE_END = 178.0, 179.9
# 只影响剪辑、不影响生成：trim_in = 从源片第几秒开始用；reframe = [推近倍数, 中心x, 中心y]。
EDIT = {
    "S01": {"reframe": [1.333, .51, .42]},      # 原构图里她只占一条窄缝，手机上看不清眼睛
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
        "cover_concept": "封面取成片第 2 秒的画面（柜缝里的眼睛）加后期标题。",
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
        "status": "三案均已联网核对，见 FACT_CHECK.md；濑户案 CBC 一条只读到搜索结果里的正文摘录，没有打开原页面",
        "as_of": "2026-12-22",
        "legal_note": "三起案件互不相关。莺谷案当事人次日因涉嫌遗弃遗体被捕，未查到起诉或判决的公开报道；"
                      "东京站案、濑户案未公布身份，也没有嫌疑人。片中不对任何人作定性。",
        "sources": [
            {"publisher": "产经新闻", "date": "2018-09-25",
             "url": "https://www.sankei.com/article/20180925-ATFHVWPKZRKYBMB22V7VYVMC4A/",
             "supports": "莺谷案：自首、供述、发现经过、逮捕"},
            {"publisher": "The Straits Times（法新社/共同社）", "date": "2018-09-25",
             "url": "https://www.straitstimes.com/asia/east-asia/woman-in-japan-held-over-keeping-baby-body-in-locker-for-years",
             "supports": "莺谷案：被赶出住处、钥匙留在屋内"},
            {"publisher": "产经新闻", "date": "2015-10-27",
             "url": "https://www.sankei.com/article/20151027-DP4EVF7V6ZMPXAK5WJGDNTA2QA/",
             "supports": "东京站案：开箱经过、公布头像"},
            {"publisher": "产经新闻", "date": "2017-05-31",
             "url": "https://www.sankei.com/photo/story/news/170531/sty1705310011-n1.html",
             "supports": "东京站案：线索数、毛巾、耳机、体貌"},
            {"publisher": "文春在线", "date": "2022-12-31",
             "url": "https://bunshun.jp/articles/-/59457",
             "supports": "东京站案：录像被覆盖、走访、为何不锁门"},
            {"publisher": "产经新闻", "date": "2026-10-07",
             "url": "https://www.sankei.com/article/20261007-6J2E54WXM5J7HD2DIJJ5YVK6RQ/",
             "supports": "濑户案：发现经过"},
            {"publisher": "CBC", "date": "2026-10-08",
             "url": "https://news.livedoor.com/article/detail/32521679/",
             "supports": "濑户案：司法解剖、合同情况"},
        ],
        "editorial_cautions": [
            "女声两句为供述译文，画面标注；其余旁白不替当事人说话。",
            "「四五年」只有本人供述为据；录像被覆盖只有前侦查人员的说法，画面均标出处。",
            "不出现遗体、骨骸、伤口；孩子只以叠好的毛巾代替。",
            "濑户案「住在里面」是警方调查方向，旁白用「也许」，画面标注尚无定论。",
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
        speaker = "（女声·供述）" if shot["voice_role"] == "woman" else ""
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
