#!/usr/bin/env python3
"""《夏威夷曼诺阿一家五口悲剧：第一通 911 之后》内容源。

只做非血腥、克制的案件解说；警方案情进展均标明来源归属。完整来源与边界见 FACT_CHECK.md。
运行后生成 story.json、screenplay.md、抖音脚本.md、抖音发布文案.md。
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "夏威夷曼诺阿一家五口悲剧：第一通911之后"
BRANCH = "arena/315d3a6a-desktop-tutorial"
FILM_NAME = "夏威夷曼诺阿一家五口悲剧_第一通911之后_三分钟_带声音.mp4"

STYLE = (
    "【STYLE】电影级写实3D动画情景重现，明确标注为非真实影像；35mm胶片质感、浅景深、长焦压缩，"
    "克制的犯罪纪实影调；2024年夏威夷檀香山曼诺阿住宅区、普通住宅室内、城市警务接线空间与新闻发布会场景；"
    "雨后清晨的青灰自然光、室内暖灯与警务空间冷白光形成冷暖对照，低饱和、适度颗粒、自然曝光；"
    "所有人物均为虚构演员式形象，不还原真实人物肖像，家庭成员只用远景剪影或背影，不给未成年人脸部特写；"
    "不重现任何暴力、自杀、伤害或遗体；主要用空房间、门廊、电话、抽象文件、警务设备传达信息；"
    "画面16:9横屏，主体位于三分线附近，底部六分之一留字幕安全区；每镜均为连续运动或有环境微动，不用静态图推拉冒充视频；"
    "不出现真实地址、真实姓名、警方徽章、品牌、可读屏幕文字或伪文字；AI情景重现不是历史影像。"
)
NEGATIVE = (
    "【NEGATIVE】卡通，Q版，动漫，过度饱和，猎奇，恐怖片怪物，真实肖像，真实地址，真实姓名，真实徽章，"
    "血腥，血迹，伤口，遗体，尸体，凶器，刀刃，枪，施暴过程，自杀过程，儿童受伤，儿童遇害画面，"
    "校服特写，可读文字，伪文字，字幕，水印，真实电话界面，真实聊天记录，警方标识，品牌标识，"
    "畸形手指，多余肢体，面部崩坏，画面闪烁，风格突变，竖屏，黑边，拼版，静态幻灯片。"
)

CHARACTERS = {
    "TENANT_BACK": "【C01锚点】成年女性租客的虚构示意形象，普通深色家居外套，始终仅背影或肩部局部，面部不可辨认，不还原真实人物",
    "OFFICER_BACK": "【C02锚点】成年警员虚构示意形象，朴素深色制服外套但无徽章无标识，只见背影，不还原真实人员",
    "FAMILY_SILHOUETTES": "【C03锚点】一户虚构家庭的远景剪影，成年人与三个不同身高的孩子，仅远景剪影、不出现可识别面孔或校服；非真实人物",
}
CHARACTER_SEEDS = {"TENANT_BACK": 2024031001, "OFFICER_BACK": 2024031002, "FAMILY_SILHOUETTES": 2024031003}
CHARACTER_REFERENCE_IDS = {"TENANT_BACK": "C01", "OFFICER_BACK": "C02", "FAMILY_SILHOUETTES": "C03"}

# duration, narration, visual, refs, roles, camera, sound, grade
ROWS = [
    (6, "第一通九一一打进来时，悲剧却早已发生数小时。", "清晨住宅外景，远处警灯在树叶间掠过，门廊空无一人；镜头从街角缓慢推向房屋，窗帘轻动。", "S01", [], "街角长焦缓推", "远处警笛、晨风", "青灰"),
    (6, "二零二四年三月十日，檀香山曼诺阿，悲剧发生。", "曼诺阿安静住宅街航拍下降至普通房屋群；不拍真实地址，不聚焦特定门牌。", "S02", [], "航拍缓降", "风声、远处鸟鸣", "雨后冷青"),
    (6, "调查材料指认父亲为作案者。一家五口全部遇难。", "窗外隔着玻璃看向室内，五个虚构剪影在客厅暖灯下短暂同框，随后窗帘掠过遮住画面。", "S03+C03", ["FAMILY_SILHOUETTES"], "隔窗缓移", "室内模糊生活声渐弱", "暖转冷"),
    (6, "嫌疑人已死亡，没有庭审；公众只能看到调查记录。", "空法庭长椅与关闭的法庭门，镜头从旁听席平稳后退；不出现法槌或判决文本。", "S04", [], "缓慢后移", "空调低鸣", "冷白"),
    (6, "租客回忆，凌晨屋里传来令人不安的呼喊声。", "住宅楼下层走廊，房门紧闭，墙上一盏灯微微闪烁；镜头贴墙慢移，不出现争执或伤害。", "S05", [], "贴墙横移", "远处模糊声响、空调声", "暗青"),
    (6, "租客听见呼喊后锁门；她回忆，约在凌晨两点半。", "门内侧的门锁与一只手轻轻落下，镜头只拍手部与门锁，不展示任何暴力；门外光线变化。", "S05+C01", ["TENANT_BACK"], "门锁微距缓推", "门锁轻响、压低环境音", "冷灰"),
    (6, "早上八点三十四分，第一通九一一报警电话终于响起。", "警务接线台的耳机与亮起的指示灯，屏幕完全虚焦、没有字；接线员背影转向电话。", "S06", [], "设备侧面缓推", "电话铃声、按键声", "冷白"),
    (6, "来电称附近有人尖叫。警员赶到，却没找到来电者。", "警车停在普通住宅街边，两名警员背影查看空荡门廊；画面无警徽、无门牌。", "S01+C02", ["OFFICER_BACK"], "长焦跟移", "车门轻响、脚步声", "青灰"),
    (6, "赶到的警员没听见尖叫；敲门之后，仍无人应答。", "门外警员敲门后停下，镜头从门把移到远处空街；不拍任何真实住户。", "S02+C02", ["OFFICER_BACK"], "门把到空街的摇镜", "敲门声、街道静音", "冷青"),
    (6, "发布会上，调查者说明：国际号码当时无法回拨。", "接线员背影面对一排设备，手停在耳机旁；屏幕保持无字的虚焦色块。", "S06", [], "肩后缓推", "低频设备声", "冷白"),
    (6, "警车驶离。一次回拨能否改写结局？无人知道。", "警车沿住宅街缓缓驶离，镜头留在未关严的窗帘与清晨树影上。", "S01", [], "固定后拉远", "引擎声渐远", "阴冷晨光"),
    (6, "九点十五分，同一来电者再次拨通九一一求助。", "空接线台前，一只耳机轻轻晃动，背景指示灯闪烁；镜头缓慢推近后停住。", "S06", [], "微距缓推", "单次提示音、留白", "冷白"),
    (6, "第二通电话后，警员见到租客；她从窗边求助。", "警车重新驶入同一街口，成年女性虚构背影站在门廊外，警员从远处靠近。", "S01+C01+C02", ["TENANT_BACK", "OFFICER_BACK"], "远景跟移", "警笛短促、脚步声", "冷青"),
    (6, "警员随后进入住宅；屋里的一家五口，全部遇难。", "只拍住宅外墙窗户与地面，一道背影从窗边走向街道另一端；动作克制、不展示危险细节。", "S02+C01", ["TENANT_BACK"], "窗外侧向平移", "窗框轻响、脚步声", "冷灰"),
    (6, "调查从这里展开：手机资料、电子记录与亲友访谈。", "住宅后门外，警员背影进入画面，镜头停留在门外走廊，不进入室内、不展示现场。", "S05+C02", ["OFFICER_BACK"], "门外缓推后停", "门轻响、环境声收束", "冷白"),
    (6, "设备资料被逐条梳理，亲友也接受了逐一访谈。", "警务办公室桌面铺着无字文件与关闭的手机，调查人员背影在玻璃墙后移动。", "S07", [], "桌面横移", "纸张摩擦、低声交谈不可辨", "冷蓝"),
    (6, "三月十五日，调查进展首次在发布会上正式公开。", "新闻发布会的空讲台与一排麦克风，背景没有可读标识；镜头从空座位缓推至讲台。", "S08", [], "旁听席缓推", "快门声、室内混响", "冷白"),
    (6, "财务压力浮出水面：车贷、学费、贷款，一层压一层。", "餐桌上一叠无字账单、计算器与未拆信封；镜头掠过物件，不出现数字或真实账单。", "P01", [], "桌面俯拍横移", "纸张翻动、钟表滴答", "暖褐转冷"),
    (6, "诊所收入不足，欠税也加重压力——发布会披露。", "夜晚普通轿车停在街边，驾驶位只有模糊背影；挡风玻璃反射城市灯光，不出现品牌。", "S09", [], "车外缓慢绕行", "雨声、车内空调声", "冷蓝"),
    (6, "二月短信进入调查时间线，成为公开调查的一条线索。", "一部手机放在桌面，屏幕只呈抽象的无字光块；旁边两只杯子相隔一段距离。", "P02", [], "手机微距缓推", "一声消息提示后静音", "冷白"),
    (6, "妻子曾提议搬去日本、与父母同住，最终没能成行。", "玄关放着一只未合上的旅行箱，门外晨光照进来；画面中无人，镜头缓慢向门外移动。", "P03", [], "由室内向门外缓移", "拉链轻响、风声", "暖光与冷光交界"),
    (6, "亲友后来回忆，提议被拒后，他变得沉默而疏远。", "餐桌两侧空椅子之间留出明显距离，一盏灯轻微晃动；不出现争吵或肢体冲突。", "S03", [], "对称构图缓慢后拉", "灯具轻响、房间底噪", "深褐冷影"),
    (6, "三月，亲属收到威胁短信；这是调查人员公布的线索。", "电话放在桌面，远处另一张椅子缓慢虚焦；不出现短信原文、危险物品或实施过程。", "P02", [], "浅景深拉焦", "电话震动一次后停", "冷灰"),
    (6, "动机被归于财务困境；这是警方判断，并非判决。", "新闻发布会讲台上的麦克风特写，后方记者席虚化；画面不呈现可读字幕或文字。", "S08", [], "麦克风前缓推", "快门声渐弱", "冷白"),
    (6, "公开材料有限，无法还原每个人当时的全部处境。", "家中餐桌只留一盏灯，空椅子围成不完整的圆；镜头从门口缓慢后退。", "S03", [], "门口缓退", "墙钟声、低频环境音", "暖转冷"),
    (6, "国际号码无法回拨，这个疑问仍留在公开时间线上。", "接线设备与住宅街两处空间以反射式玻璃构图衔接，镜头从耳机移向窗外街灯。", "S06+S01", [], "焦点转移", "电话铃声淡出至风声", "冷青"),
    (6, "失联的紧急来电，怎样更快定位并确认求助者安全？", "现代化接线中心的抽象空间，工作人员背影同时关注多个无字屏幕，镜头平稳横移。", "S06", [], "横向跟移", "键盘轻响、耳机提示音", "冷白"),
    (6, "五条生命不是谜题，更不该被剪成猎奇的悬念。", "社区纪念处的鲜花与空白卡片，风轻轻吹动花瓣；不出现姓名、遗像或校服。", "S10", [], "花束近景缓移", "风声、远处人群低语", "柔和灰暖"),
    (6, "嫌疑人已经死亡，公众听不到他的当庭陈述和解释。", "空法庭门缓缓合上，镜头停在门外；不出现法槌或文书。", "S04", [], "门外缓慢后退", "门锁轻响、静音", "冷灰"),
    (6, "下一通求助若再失联，我们最该先改变哪一步？", "清晨住宅街逐渐亮起，镜头由门廊缓慢拉远，留出字幕与片尾标题空间。", "S01", [], "缓慢拉远", "晨风、鸟鸣", "由冷转中性"),
]

CHAPTER_BOUNDS = [(0, 30, "第一通报警"), (30, 60, "第一次到场"), (60, 90, "第二次求助"), (90, 120, "警方调查"), (120, 150, "调查公布"), (150, 180, "没有审判的答案")]
HOOKS = [
    {"id": "H1", "start": 0.0, "end": 2.0, "text": "第一通报警之后", "style": "big_white_black_outline"},
    {"id": "H2", "start": 24.0, "end": 26.0, "text": "案发数小时后", "style": "big_white_black_outline"},
    {"id": "H3", "start": 48.0, "end": 50.0, "text": "无法回拨国际号码", "style": "big_white_black_outline"},
    {"id": "H4", "start": 72.0, "end": 74.0, "text": "九点十五分，再次报警", "style": "big_white_black_outline"},
    {"id": "H5", "start": 96.0, "end": 98.0, "text": "短信资料，出现新线索", "style": "big_white_black_outline"},
    {"id": "H6", "start": 114.0, "end": 116.0, "text": "财务困境", "style": "big_white_black_outline"},
    {"id": "H7", "start": 132.0, "end": 134.0, "text": "调查结论，不是判决", "style": "big_white_black_outline"},
    {"id": "H8", "start": 156.0, "end": 158.0, "text": "没有刑事审判", "style": "big_white_black_outline"},
    {"id": "H9", "start": 162.0, "end": 164.0, "text": "真实悲剧不是猜谜", "style": "big_white_black_outline"},
    {"id": "CTA", "start": 168.0, "end": 170.0, "text": "怎样改进失联来电处置？", "style": "big_white_black_outline"},
]
EXPLAINERS = [
    {"start": 2.1, "end": 5.8, "text": "二零二四年三月十日 · 檀香山曼诺阿", "color": "gold"},
    {"start": 36.1, "end": 41.8, "text": "租客回忆：约凌晨两点至两点半听见尖叫", "color": "gold"},
    {"start": 48.1, "end": 53.8, "text": "首次来电：早晨八点三十四分", "color": "gold"},
    {"start": 72.1, "end": 77.8, "text": "再次来电：早晨九点十五分", "color": "gold"},
    {"start": 96.1, "end": 101.8, "text": "调查进展：二零二四年三月十五日公开", "color": "gold"},
    {"start": 114.1, "end": 119.8, "text": "车贷 · 学费 · 贷款压力（公开调查资料）", "color": "gold"},
    {"start": 132.1, "end": 137.8, "text": "调查判断，不是法院裁决", "color": "gold"},
    {"start": 156.1, "end": 161.8, "text": "嫌疑人已死亡 · 没有刑事审判", "color": "gold"},
]
HIGHLIGHT_PHRASES = ["第一通报警", "国际号码", "八点三十四分", "九点十五分", "财务困境", "没有刑事审判"]
PUBLISH_TITLE = "第一通911之后，报警人为何没能被找到？｜曼诺阿一家五口案"
HASHTAGS = ["#真实案件", "#案件解说", "#夏威夷", "#曼诺阿", "#公共安全", "#非真实影像"]
CAPTION = (
    "二零二四年三月十日，夏威夷檀香山曼诺阿，一户家庭五人遇难。公开调查时间线记载："
    "案发数小时后，住宅租客曾两次拨打九一一；第一次，警员没能找到报警者，系统也无法回拨国际号码。"
    "三月十五日的调查发布会披露手机资料与亲友访谈线索，并将动机归于财务困境。"
    "这是调查判断，不是法院裁决；嫌疑人已死亡，本案没有刑事审判。我们不推断一次回拨能否改变结局。"
    "AI动画情景重现，非真实影像；人物均为虚构示意。"
)
QUESTION = "紧急来电失联时，哪一步最该优先完善，才能尽快确认位置与安全？"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def build() -> dict:
    cursor = 0
    shots = []
    for index, (duration, narration, visual, refs, roles, camera, sound, grade) in enumerate(ROWS, 1):
        start = cursor
        cursor += duration
        chapter = f"N{min(6, start // 30 + 1):02d}"
        shots.append({
            "id": f"S{index:02d}", "kind": "agnes", "start": start, "duration": duration,
            "seconds": duration, "aspect": "16:9", "source_size": "720P", "narration_id": chapter,
            "narration": narration,
            "prompt": f"{visual} 连续运动，运镜：{camera}；16:9横屏，底部留字幕安全区；不出现文字。",
            "purpose": visual, "characters": roles, "seed": 2026120500 + index,
            "camera": camera, "sound_design": sound, "color_grade": grade,
            "reference_ids": refs, "transition_in": "克制短转场，不改变事实",
            "transition_out": "以事实钩子收束，环境保持微动",
        })
    if len(shots) != 30 or cursor != 180:
        raise AssertionError(f"Expected 30 shots / 180s, got {len(shots)} / {cursor}s")

    chapters = []
    for idx, (start, end, name) in enumerate(CHAPTER_BOUNDS, 1):
        text = "".join(s["narration"] for s in shots if start <= s["start"] < end)
        chapters.append({"id": f"N{idx:02d}", "title": name, "start": start, "duration": end-start, "text": text})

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
        "onscreen_label": "AI动画情景重现 · 非真实影像", "highlight_phrases": HIGHLIGHT_PHRASES,
        "hooks": HOOKS, "explainers": EXPLAINERS,
        "end_title": "曼诺阿一家五口悲剧", "end_subtitle": "夏威夷 · 二零二四年 · 第一通报警之后",
        "title_start": 174.6, "title_end": 179.5,
        "cover_text": "第一通911之后", "cover_concept": "封面使用本期成片抽帧制作；不用参考图或另造图冒充视频帧。",
        "publish_title": PUBLISH_TITLE, "hashtags": HASHTAGS,
        "caption_policy": {
            "regular": "白字黑边，底部安全区，逐镜与旁白同步；关键词金色高亮",
            "hook": "白字黑边，大号字幕，居中偏下，每条严格两秒",
            "explainer": "金色小字，只补可核实事实并标注警方口径",
            "end_title": "最后一镜由后期加标题，AI源片不生成文字",
        },
    }
    sources = [
        {"publisher": "Hawaii News Now", "date": "2024-03-15", "url": "https://www.hawaiinewsnow.com/2024/03/15/causes-death-murdered-family-are-revealed-grieving-relatives-search-path-forward/", "supports": "警方财务困境说法、短信及发布会调查进展"},
        {"publisher": "Spectrum News", "date": "2024-03-16", "url": "https://spectrumlocalnews.com/hi/hawaii/news/2024/03/16/motive-manoa-murder-suicide-financial-troubles", "supports": "两次911来电、时间、国际号码不能回拨与调查口径"},
        {"publisher": "Hawaii News Now", "date": "2024-03-13", "url": "https://www.hawaiinewsnow.com/2024/03/13/they-may-never-release-motive-questions-mount-over-cause-manoa-homicide/", "supports": "嫌疑人死亡、可能没有刑事审判及公开信息边界"},
    ]
    fact_check = {
        "status": "公开报道已联网核查；未获取警方原始调查报告全文；警方动机说法均明确归属，当前案件最终调查状态未核实",
        "as_of": "2026-12-05",
        "legal_note": "警方公开调查结论，不是法院判决；嫌疑人死亡，本案无刑事审判。",
        "sources": sources,
        "editorial_cautions": [
            "事件五名死者包括嫌疑人；避免将其简单写成仍待猜测的悬案。",
            "警方将财务困境列为动机；不写成法院认定，也不推演未公开心理。",
            "第一通来电无法回拨的事实，不证明回拨即可改变结果；不归罪来电者、租客、邻居或警员。",
            "不出现暴力、自杀、伤害、遗体、凶器或儿童遇害画面；人物为虚构示意，不还原真实肖像。",
            "全片常驻“AI动画情景重现 · 非真实影像”。",
        ],
    }
    project = {
        "title": TITLE, "film_name": FILM_NAME, "target_duration": 180, "width": 1920, "height": 1080,
        "fps": 24, "model": "agnes-video-2.5-flash", "source_size": "720P", "branch": BRANCH,
        "style_prefix": STYLE, "style_rumor_prefix": STYLE, "negative_prompt": NEGATIVE,
        "characters": CHARACTERS, "character_seeds": CHARACTER_SEEDS,
        "character_reference_ids": CHARACTER_REFERENCE_IDS,
        "narration_spec": {"voice_id": voice_id, "description": voice.get("description", "待试听确认的悬疑纪录片普通话旁白"),
                            "language": "zh-CN", "target_characters_per_second": 4.2,
                            "delivery_style": "电影感克制叙事、节奏递进、归属措辞多样；来源清楚但避免重复口头标签",
                            "alignment": "一镜一句、一镜一条TTS与字幕；不慢放、不加速"},
        "chapters": chapters, "shots": shots, "reference_images": ref_images, "reference_revision": revision,
        "reference_designs": {"characters": ["C01", "C02", "C03"],
                              "scenes": ["S01", "S02", "S03", "S04", "S05", "S06", "S07", "S08", "S09", "S10"],
                              "props": ["P01", "P02", "P03"],
                              "note": "需先制作并审核参考图，登记 SHA-256、尺寸与 revision；目前尚无批准参考图，不可执行视频生成。"},
        "presentation": presentation, "sfx_only": True, "fact_check": fact_check,
        "production_rules": [
            "全片1920x1080、16:9、24fps、180秒、30镜；实际口播时长需逐条合成实测。",
            "所有情景重现全程标注AI动画情景重现·非真实影像；人物形象为虚构示意。",
            "不出现血腥、遗体、凶器、施暴过程、自杀过程或儿童伤害画面。",
            "警方调查口径必须明确归属；不得暗示警方动机认定是法庭裁决。",
            "全片无BGM；旁白与字幕逐句一致；音效不盖过解说。",
        ],
    }
    (HERE / "story.json").write_text(json.dumps(project, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def ts(sec: float) -> str:
        return f"{int(sec)//60:02d}:{int(sec)%60:02d}"
    table = [f"# {TITLE}", "", "横屏｜1920×1080｜16:9｜24fps｜规划180秒｜30镜｜新旁白重录中；旧版成片待替换。", "",
             "> 所有时间均为30镜×6秒的规划时间；解说稿尚未TTS测时。", "",
             "| 镜头/时间 | 旁白 | 画面与运镜 | 参考图 | 音效 |", "|---|---|---|---|---|"]
    for shot, row in zip(shots, ROWS):
        _, narration, visual, refs, roles, camera, sound, grade = row
        table.append(f"| {shot['id']} / {ts(shot['start'])}–{ts(shot['start']+shot['duration'])} | {narration} | {visual}（{camera}；{grade}） | {refs} / {','.join(roles) or '无角色'} | {sound} |")
    screenplay = "\n".join(table) + "\n"
    (HERE / "screenplay.md").write_text(screenplay, encoding="utf-8")
    (HERE / "抖音脚本.md").write_text(screenplay, encoding="utf-8")
    publish = "\n".join([
        f"# {PUBLISH_TITLE}", "", "## 抖音标题", "", PUBLISH_TITLE, "", "## 简短介绍", "", CAPTION, "",
        "## 话题", "", " ".join(HASHTAGS), "", "## 提问读者一句话", "", QUESTION, "",
        "## 片尾", f"{presentation['end_title']}｜{presentation['end_subtitle']}",
        "", "## 事实核查", "", "警方公布的调查判断不是法院判决；本案无刑事审判。详见 FACT_CHECK.md。", "",
    ])
    (HERE / "抖音发布文案.md").write_text("\n".join(publish), encoding="utf-8")
    print(f"WROTE {len(shots)} shots / {cursor}s / {len(chapters)} chapters / narration chars={sum(len(s['narration']) for s in shots)}")
    return project


if __name__ == "__main__":
    build()
