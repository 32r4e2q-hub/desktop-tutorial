#!/usr/bin/env python3
"""《抱川红胶桶案：消失的丈夫，守口如瓶的儿子》—— 唯一内容源：解说词、30 镜分镜、参考图、钩子/注释、发布文案。

用法::

    python3 production/pocheon2014/build_story.py        # 写 story.json / screenplay.md / 抖音脚本.md / 抖音发布文案.md

写作纪律（沿用第二十九期的去 AI 味要求）::

- 不说「不是X而是Y」「你以为X其实Y」「不只是X更是Y」这类假对比句壳；不用空转词；
- 每条解说必须有可核实的专名、时间、地点或物件（全部来自 FACT_CHECK.md）；
- 丈夫被杀部分：一审认定、二审改判无罪、终审维持——必须写清楚，不得写成法院认定她杀了丈夫；
- 不展示遗体、白骨、桶内、勒颈与投药过程；画面只用楼梯、垃圾袋、桶盖上的盐袋、法医走廊、法院；
- 人物一律虚构演员背影或侧脸，不还原真实肖像；孩子不拍受虐画面，只拍空屋与凉掉的饭；
- 30 镜 × 6 秒 = 180 秒；每镜一句解说，TTS 一镜一条。
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "抱川红胶桶案：消失的丈夫，守口如瓶的儿子"
BRANCH = "arena/0dca6842-desktop-tutorial"
FILM_NAME = "抱川红胶桶案_消失的丈夫，守口如瓶的儿子_三分钟_带声音.mp4"

# 全片统一画面风格前缀（第 1 位拼接）。改一个字 = 30 镜全部重做。
STYLE = (
    "【STYLE】照片级写实真人电影画面，二零一四年韩国京畿道抱川市的老旧别墅区；"
    "35毫米胶片质感与轻微颗粒、浅景深、旧墙皮与塑料桶的磨损纹理、"
    "纪录片式克制推轨与手持微晃，室内发绿的日光灯管对窗外阴天冷光，"
    "真实电影摄影曝光与低饱和色彩，单一连续镜头，"
    "photorealistic live-action cinematic film, 35mm, natural skin texture, "
    "documentary crime thriller grade. 人物一律虚构演员式背影或侧脸，不还原任何真实人物肖像；"
    "画面内无任何可读文字或招牌，16:9横屏，底部预留干净字幕安全区。"
)
NEGATIVE = (
    "【NEGATIVE】anime, cartoon, illustration, painting, 3D render, CG render, stylized, comic book, "
    "doll-like skin, plastic skin, oversaturated, no readable text, no subtitles, no watermark, "
    "no blood, no gore, no corpse, no skeleton, no body, no body parts, no drug, no pill, no weapon, "
    "no strangling, no violence, no struggle, no child in distress, no deformed hands, no extra limbs, "
    "no face distortion, no flicker, no collage, no split screen, no montage, no static image"
)

# 角色锚点：generate.py 会把锚点原文拼到对应镜头的提示词中，并按 character_reference_ids 解析参考图。
CHARACTERS: dict[str, str] = {
    "MOTHER_BACK": "【C01锚点】虚构演员式韩国女性背影与四分之三侧脸五十一岁，齐耳短发染得发干、深红短袖上衣与深色长裤，站在公寓楼梯拐角，不还原真实人物肖像",
    "HUSBAND_BACK": "【C02锚点】虚构演员式韩国男性背影与柔和侧影四十一岁，短发、旧夹克，站在牧场院子与公寓阳台，不还原真实人物肖像",
    "MOTHER_FACE": "【C03锚点】虚构演员式韩国女性坐姿侧脸五十一岁，短发、深色针织衫，双手交叠放在金属桌面上，低头不看镜头，不还原真实人物肖像",
}
CHARACTER_SEEDS: dict[str, int] = {
    "MOTHER_BACK": 20140729,
    "HUSBAND_BACK": 20041001,
    "MOTHER_FACE": 20150211,
}

CHARACTER_REFERENCE_IDS: dict[str, str] = {
    "MOTHER_BACK": "C01",
    "HUSBAND_BACK": "C02",
    "MOTHER_FACE": "C03",
}

# duration, narration, visual beat, design references, character roles, camera, sound, color
ROWS = [
    # ---------------- 第一章 二楼那个哭声（0–30）----------------
    (6, "二零一四年七月二十九日，晚上九点四十，京畿道抱川。",
     "雨后的老旧别墅区，二楼一扇窗亮着发绿的灯管光，窗帘被风吹起一角，楼下垃圾桶旁积着水，一只野猫从楼道口溜出去。",
     ["S01"], [], "低机位缓慢右移，最后停在二楼窗口", "雨滴落地与远处狗叫", "冷青夜色，窗光发绿"),
    (6, "一个邻居拿起对讲机报警，说二楼的孩子哭了一整天。",
     "楼道墙上那部老式对讲机，塑料外壳裂了口，一只男人的手按下通话键，指示灯亮起，画面不见人脸。",
     ["S02"], [], "手部特写，镜头随手指微推", "对讲机电流、忙音与报门牌的人声", "暗绿走廊灯"),
    (6, "那户人家姓李，屋里只有一个八岁的男孩，没有大人。",
     "门缝下面的光被一道影子挡住；门口地上一只小小的塑料拖鞋，旁边一碗凉掉的饭，镜头不越过门槛。",
     ["S03"], [], "贴地极低机位，缓慢前推至门缝", "孩子断续的抽噎与冰箱低鸣", "门缝暖光对走廊冷光"),
    (6, "警察推开门，迎面是一堵用垃圾袋垒到胸口的墙。",
     "门从外面被推开，垃圾袋顶到门板，塑料反着走廊的光，几只飞虫在灯管下打转，警用手电的光扫过去又扫回来。",
     ["S03"], [], "从门外向门内平移，垃圾堆占满前景", "塑料袋摩擦与飞虫嗡声", "手电冷白对灯管绿"),
    (6, "一百升的袋子，屋里堆了十九个；虫子绕着灯管飞。",
     "垃圾堆从地面码到接近天花板，最上面一袋被压破，露出压扁的空瓶和旧报纸，光线从袋缝里漏下来。",
     ["S15"], [], "仰拍垃圾堆，缓慢摇下", "塑料袋窸窣与远处的记录笔", "低照度灰绿"),
    # ---------------- 第二章 一只桶，两个人（30–60）----------------
    (6, "垃圾堆的角落里，立着一只红色的橡胶桶。",
     "垃圾袋之间的缝隙里露出一只红色橡胶桶，桶身有几道旧划痕，周围的地面拖出过一道弧形的痕迹。",
     ["S04"], [], "纵深推镜，从垃圾堆缝隙穿过对准桶", "远处对讲机杂音与脚步回声", "红光对灰绿环境"),
    (6, "桶盖上压着一袋十公斤的盐。搬开以后，是两具遗体。",
     "桶盖特写，盐袋压在正中，袋口用胶带缠了几圈，边缘结着白色盐霜，镜头停在桶沿，不下探。",
     ["S04"], [], "垂直俯拍，缓慢下降至盐袋", "塑料摩擦与搬运的闷响", "冷白顶光"),
    (6, "上面那具裹着毛毯，是她一起在糖果厂上班的同事。",
     "工厂更衣室的铁皮柜，柜门半开，里面挂着两件同款白色工作围裙，胸前的名牌被刻意打虚。",
     ["S05"], [], "侧向横移掠过柜门，停在围裙", "铁柜合页与远处机器声", "荧光冷白"),
    (6, "下面那具已经白骨化，是她失踪十年的丈夫，朴某。",
     "法医所的走廊，不锈钢推车停在白瓷墙边，车上盖着白布，尽头一扇百叶门，门口挂着的白大褂一动不动。",
     ["S11"], [], "沿走廊朝百叶门缓慢直推", "推车轮与通风口风声", "冷白强对比"),
    (6, "朴某一九六四年生，二零零四年秋天以后，再没人见过他。",
     "牧场院子，围栏锈住，泥地上留着干硬的车辙，一个穿旧夹克的背影站在院门口望着空路，始终没有回头。",
     ["S07"], ["HUSBAND_BACK"], "从他背后缓慢跟拍，停在院门口", "风穿过铁丝网与远处牛铃", "阴天灰绿"),
    # ---------------- 第三章 十年，没有人报警（60–90）----------------
    (5, "十年，从父母到兄弟，没有一个人替他报过失踪。",
     "农场老屋的一台旧座机，听筒被搁在机身上，电话线绕了一圈；屏风后是暗的，没有人。",
     ["S08"], [], "俯拍落在电话机上，缓慢下降", "拨号音与挂断的轻响", "昏黄钨丝灯"),
    (6, "没有葬礼，没有死亡申报，桶就一直放在那间屋里。",
     "空掉的客厅，墙上取走相框的位置留着一块比周围浅的方形印子，日光从窗口斜切进来，慢慢移过那块印子。",
     ["S06"], [], "固定镜头，等光线移过墙印", "空房间回声与远处的门", "冷白窗光与暖褐墙"),
    (6, "一九九五年，六岁的次子死于车祸，这个家从那年开始裂。",
     "废弃的厨房，水槽里摞着用过的碗，水面浮着一层灰；窗台上一只塑料水杯只剩一口水。",
     ["S09"], [], "沿操作台缓慢横移，最后停在水杯", "水滴与冰箱压缩机", "冷白对污渍的暖褐"),
    (6, "她失眠、抑郁，医院记录里，安眠药是按板拿的。",
     "药房柜台，抽屉被拉开一半，里面是一板一板剪开的空药板，铝箔撕开，硬光从上方压下来。",
     ["S12"], [], "从抽屉缝隙横移，焦点落在空药板", "抽屉滑轨与塑料袋声", "医院冷白"),
    (6, "二零一三年夏天，同事跟她要回一笔钱，两个人在电话里吵翻。",
     "更衣室角落的一张塑料凳，凳上一部旧手机亮着屏幕（界面全虚化），旁边摊着没扣好的工作服。",
     ["S05"], [], "低机位微距，缓慢推近手机背光", "手机振动与走廊的脚步", "冷白对暖黄"),
    # ---------------- 第四章 药、围巾和那通电话（90–120）----------------
    (6, "她把安眠药倒进酒里，说是鼻炎药；等他睡沉，用围巾勒住他。",
     "审讯室，金属桌上一只玻璃杯与一只纸杯并排，灯光从正上方压下，杯壁反着白光，画面里没有人手。",
     ["S13"], [], "桌面高度固定，缓慢横移", "日光灯电流与远处关门声", "低照度冷白"),
    (6, "然后她打给他妹妹：他跟别的女人跑了，别再找他。",
     "老座机再次入画，听筒已被拿起，螺旋线绷直了一截，窗外天光压在桌面上，屏风后的暗处没有任何动静。",
     ["S08"], [], "侧面固定，轻微手持", "听筒里的杂音与挂断", "昏黄对冷窗光"),
    (6, "那年九月起，她几乎不回家，八岁的孩子一个人守着两只桶。",
     "门后的世界：垃圾袋堵着走道，一只孩子的水杯放在地上，光从门缝里斜切进来，照到杯子就断了。",
     ["S03"], [], "从门外向内极缓慢推近水杯", "孩子的呼吸与远处电视声", "门缝暖光对冷走廊"),
    (6, "在纺织厂宿舍被抓时，她以为儿子已经饿死了。",
     "宿舍走廊，铁架床从门里露出来，塑料衣柜门开着，一只行李袋倒在地上、衣服散了一半，天刚亮。",
     ["S10"], [], "从走廊尽头缓慢推入房间", "早班机器预热与鸟声", "清晨冷蓝"),
    (5, "邻居后来才说，那哭声他们听了不止一天，听了很久。",
     "深夜的别墅外墙，几扇窗都黑着，只有二楼那扇还透着绿光；窗台上摆着几个空酒瓶。",
     ["S01"], [], "隔着街长焦压缩，缓慢横移", "风声与纱窗晃动", "夜色冷蓝，窗光发绿"),
    (6, "整栋楼都听见了，可没有谁上楼去敲那扇门。",
     "楼梯间的转角，一个短发的背影扶着铁栏杆站着，没有上去也没有下来，墙面涂料成片剥落，灯管闪了一下。",
     ["S02"], ["MOTHER_BACK"], "从楼下半层仰拍，手持轻晃", "楼梯间的回音与远处的关门声", "发绿日光灯对窗外冷光"),
    # ---------------- 第五章 九百二十三片（120–150）----------------
    (6, "遗体腐烂得太厉害，法医从一小片残存的皮肤上取了指纹。",
     "法医所走廊尽头的百叶门，门缝里透出白光；推车已经推走，地面只剩一道水痕，反着顶灯。",
     ["S11"], [], "静止后极缓慢后拉", "通风口风声与橡胶鞋底", "冷白，强对比"),
    (6, "丈夫的肝脏里，多西拉敏五十二点九七毫克，到了致死量。",
     "灯箱上摊开一页检验报告，表格线清晰，字迹全部虚成墨迹，一支笔压在第一行，纸面有轻微的卷边。",
     ["S16"], [], "俯拍微距横移掠过纸面", "纸张翻动与笔尖停顿", "冷白灯箱光"),
    (6, "处方记录显示，八年里她分四十八次，买走九百二十三片安眠药。",
     "药房抽屉被完全拉开，空药板一层压着一层，几片铝箔的背面反着光，抽屉的钢轨露在外面。",
     ["S12"], [], "沿抽屉横移，最后停在一板空药板", "抽屉滑轨与药板摩擦", "医院冷白"),
    (6, "十七岁的长子后来承认，他和母亲一起把父亲搬进了那只桶。",
     "同一个空房间的另一个角度，地板上留着一道被拖过的浅痕，墙角堆着卷起来的旧毛毯，窗帘被风顶起。",
     ["S06"], [], "贴地横移，沿地面的痕迹推进", "布料摩擦与窗框轻响", "冷白窗光"),
    # ---------------- 第六章 十八年（150–180）----------------
    (6, "可他被问话时先说父亲离家，再改口说父亲是自然死亡。",
     "审讯室的桌上放着一杯没动过的水，杯壁结着指纹雾，椅子空着，画面只到桌面与椅背。",
     ["S13"], ["MOTHER_FACE"], "桌面高度固定，轻微手持", "日光灯电流与椅子挪动", "冷白对暖褐桌面"),
    (6, "测谎仪给出的结论是：他的说法，接近事实。",
     "测谎室的袖带缠在一只手臂上，导线垂到桌边，纸带走纸的滚轮还在空转，纸带上只有细密的线。",
     ["S17"], [], "侧面固定，焦点从手臂移到滚轮", "纸带摩擦与放大的心跳声", "冷灰"),
    (6, "隐匿尸体罪的追诉时效早过了，他一天都没有被追究。",
     "法院立案窗口的柜台，一枚印章被按下又抬起，纸面上只留下一个模糊的红痕，柜台玻璃反着人影。",
     ["S14"], [], "俯拍手部，缓慢推近印章", "印章落纸的闷响", "冷白对红"),
    (8, "二审把丈夫那部分改判无罪，二十四年减到十八年；大法院驳回双方上告。",
     "法院外立面，石阶被雨水打湿，一个撑黑伞的背影走上台阶；镜头停在他身后，旗杆上的旗被风扯直。",
     ["S14"], [], "低机位缓慢上摇，跟到台阶尽头", "雨声与远处车流", "阴天冷白"),
    (6, "如果那通电话早来两个月，这只桶还会不会放十年？",
     "二楼那扇窗，灯灭了，窗帘被风掀起一角又落下，窗台上摆着一只塑料水杯，杯里的水反着一点天光。",
     ["S01"], [], "固定镜头，缓慢拉焦到窗台上的水杯", "风声与远处狗叫", "夜色冷蓝"),
]

CHAPTER_BOUNDS = [
    (0, 30, "第一章 二楼那个哭声"),
    (30, 60, "第二章 一只桶，两个人"),
    (60, 90, "第三章 十年，没有人报警"),
    (90, 120, "第四章 药、围巾和那通电话"),
    (120, 150, "第五章 九百二十三片"),
    (150, 180, "第六章 十八年"),
]

SEED_OVERRIDES: dict[int, int] = {
    # 个别镜头对种子重新抽样时登记：3: 20261020,
}

HOOKS = [
    {"id": "H1", "start": 0.4, "end": 2.4, "text": "孩子在屋里哭了一整天", "style": "big_white_black_outline"},
    {"id": "H2", "start": 6.4, "end": 8.4, "text": "邻居拿起了对讲机", "style": "big_white_black_outline"},
    {"id": "H3", "start": 12.4, "end": 14.4, "text": "屋里只有一个八岁男孩", "style": "big_white_black_outline"},
    {"id": "H4", "start": 18.4, "end": 20.4, "text": "门后是垃圾，垒到胸口", "style": "big_white_black_outline"},
    {"id": "H5", "start": 24.4, "end": 26.4, "text": "一百升的袋子，十九个", "style": "big_white_black_outline"},
    {"id": "H6", "start": 30.4, "end": 32.4, "text": "垃圾堆里，一只红桶", "style": "big_white_black_outline"},
    {"id": "H7", "start": 36.4, "end": 38.4, "text": "桶盖上压着十公斤盐", "style": "big_white_black_outline"},
    {"id": "H8", "start": 42.4, "end": 44.4, "text": "桶里是两个人", "style": "big_white_black_outline"},
    {"id": "H9", "start": 48.4, "end": 50.4, "text": "丈夫，失踪十年", "style": "big_white_black_outline"},
    {"id": "H10", "start": 60.4, "end": 62.4, "text": "十年，没人报过失踪", "style": "big_white_black_outline"},
    {"id": "H11", "start": 65.4, "end": 67.4, "text": "没有葬礼，没有死亡申报", "style": "big_white_black_outline"},
    {"id": "H12", "start": 77.4, "end": 79.4, "text": "安眠药是按板拿的", "style": "big_white_black_outline"},
    {"id": "H13", "start": 89.4, "end": 91.4, "text": "她把药倒进酒里", "style": "big_white_black_outline"},
    {"id": "H14", "start": 95.4, "end": 97.4, "text": "他跟别的女人跑了", "style": "big_white_black_outline"},
    {"id": "H15", "start": 101.4, "end": 103.4, "text": "孩子一个人守着两只桶", "style": "big_white_black_outline"},
    {"id": "H16", "start": 107.4, "end": 109.4, "text": "她以为儿子已经饿死", "style": "big_white_black_outline"},
    {"id": "H17", "start": 118.4, "end": 120.4, "text": "没有一个人上楼敲门", "style": "big_white_black_outline"},
    {"id": "H18", "start": 124.4, "end": 126.4, "text": "一小片皮肤上的指纹", "style": "big_white_black_outline"},
    {"id": "H19", "start": 136.4, "end": 138.4, "text": "九百二十三片安眠药", "style": "big_white_black_outline"},
    {"id": "H20", "start": 142.4, "end": 144.4, "text": "十七岁，他抬过那具遗体", "style": "big_white_black_outline"},
    {"id": "H21", "start": 148.4, "end": 150.4, "text": "他说：父亲是自然死亡", "style": "big_white_black_outline"},
    {"id": "H22", "start": 154.4, "end": 156.4, "text": "测谎结果：接近事实", "style": "big_white_black_outline"},
    {"id": "H23", "start": 160.4, "end": 162.4, "text": "追诉时效，早就过了", "style": "big_white_black_outline"},
    {"id": "H24", "start": 166.4, "end": 168.4, "text": "二十四年，减到十八年", "style": "big_white_black_outline"},
    {"id": "H25", "start": 174.4, "end": 176.4, "text": "如果早两个月开门", "style": "big_white_black_outline"},
]

EXPLAINERS = [
    {"id": "E1", "start": 2.6, "end": 5.8, "text": "报案时间：2014年7月29日21时40分，京畿道抱川市新北面", "color": "gold"},
    {"id": "E2", "start": 54.6, "end": 58.8, "text": "朴某1964年生，2004年秋后失踪；遗体靠一小片残存皮肤上的指纹确认", "color": "gold"},
    {"id": "E3", "start": 78.0, "end": 81.8, "text": "2001–2006年，她在抱川一家医院购药48次，共923片安眠药", "color": "gold"},
    {"id": "E4", "start": 130.6, "end": 134.8, "text": "多西拉敏检出52.97mg/kg，属致死量区间（14–300mg/kg）", "color": "gold"},
    {"id": "E5", "start": 166.8, "end": 170.8, "text": "2015年12月27日大法院驳回双方上告，18年确定；丈夫部分无罪", "color": "gold"},
]

HIGHLIGHT_PHRASES = [
    "二零一四年七月二十九日", "八岁", "红色橡胶桶", "二零零四年", "十年",
    "九百二十三片安眠药", "接近事实", "二十四年", "无罪", "十八年",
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
        "end_title": "抱川红胶桶案",
        "end_subtitle": "2014 · 一只桶，两个人，十年",
        "title_start": 174.4,
        "title_end": 179.2,
        "cover_text": "一只红桶，两个人",
        "cover_concept": "封面只从本片已生成的视频帧截取，禁止用参考图或另造图冒充本期视频帧。",
        "publish_title": "抱川红胶桶案：一个孩子哭了一天，才有人开门",
        "publish_caption": "二零一四年七月，京畿道抱川，邻居报警说二楼的孩子哭了一整天。警察进门后，垃圾堆里有一只红色胶桶，桶盖上压着一袋盐。桶里是两个人：一个是她一起上班的同事，另一个是失踪十年的丈夫。她认了前一起杀人，丈夫那部分从被捕到终审，一句没松口。AI动画情景重现，非真实影像。",
        "publish_question": "长子当年十七岁，帮母亲搬过那具遗体；追诉时效过了，他没有一天被追究。如果那通电话早来两个月，会不一样吗？",
        "hashtags": ["#抱川红胶桶案", "#韩国真实案件", "#真实案件", "#案件解说", "#悬疑", "#迷案解码人"],
        "caption_policy": {
            "regular": "白字黑边，底部居中安全区（MarginV=62），逐镜与旁白逐句同步；关键词金色高亮并放大",
            "hook": "白字黑边，大号字幕，居中偏下（MarginV=275），每条停留2秒，不挡主体",
            "explainer": "金色小字，画面中间偏下（MarginV=200），只补充可核实事实，帮助读者看懂",
            "end_title": "只在最后一镜由后期添加标题文字，AI源片禁止自绘文字",
        },
    }

    fact_check = {
        "status": "公开报道与判决报道交叉核对；判决书原文未实时复核（见 FACT_CHECK.md 第 5 节）",
        "as_of": "2026-11-25",
        "legal_note": "李某杀同事、遗弃儿童有罪；丈夫被杀部分一审认定有罪，二审改判无罪，2015-12-27 大法院终审维持，18 年确定。全片不得写成法院认定她杀了丈夫。",
        "sources": [
            {"publisher": "联鸿通讯社", "date": "2014-08-27", "url": "https://www.yna.co.kr/view/AKR20140827123651060", "supports": "起诉、毒物检出、923 片购药、长子与时效"},
            {"publisher": "联鸿通讯社", "date": "2015-12-27", "url": "https://www.yna.co.kr/view/AKR20151227024600004", "supports": "大法院终审 18 年确定、丈夫部分无罪"},
            {"publisher": "首尔经济", "date": "2026-01-20", "url": "https://www.sedaily.com/article/14173471", "supports": "现场、桶与盐、指纹、长子陈述"},
            {"publisher": "法律新闻", "date": "2015-02-11", "url": "https://www.lawtimes.co.kr/news/91075", "supports": "一审 24 年与量刑理由"},
            {"publisher": "MoneyToday", "date": "2015-09-17", "url": "https://news.mt.co.kr/mtview.php?no=2015091711098224386", "supports": "二审改判 18 年、丈夫部分无罪理由"},
            {"publisher": "中央日报英文版", "date": "2014-08-05", "url": "https://koreajoongangdaily.joins.com/2014/08/05/socialAffairs/Prosecutors-further-investigate-alleged-murders-in-Pocheon/2993061.html", "supports": "丈夫 2004 年失踪、与家人断绝往来"},
        ],
        "editorial_cautions": [
            "尸体隐匿罪追诉时效：韩媒有 5 年与 7 年两种写法，本片只说「早就过了」，不写具体年数。",
            "丈夫死因：一审认定中毒死，二审认定无法认定死因、该部分无罪；解说必须保留二审结论。",
            "遗弃起点：检方称 2014 年 9 月起，另有报道称杀害同事后即开始；本片只写「两个多月」。",
            "被告与被害人只用姓氏，不给全名；不使用真实照片与真实肖像。",
            "不展示遗体、白骨、桶内、投药与勒颈过程；只用楼梯、垃圾堆、桶与盐袋、法医走廊、法院。",
            "孩子不拍受虐画面，只拍空屋、凉掉的饭与水杯。",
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
            "scenes": ["S01", "S02", "S03", "S04", "S05", "S06", "S07", "S08", "S09", "S10", "S11", "S12", "S13", "S14", "S15", "S16", "S17"],
            "props": [],
            "note": "C01/C02/C03 为虚构演员式人物参考；S01-S17 为二零一四年韩国抱川的照片级写实场景参考，已登记 approvals.json。",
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
