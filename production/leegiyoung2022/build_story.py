#!/usr/bin/env python3
"""《衣柜里的五天：李基英案》—— 唯一内容源：解说词、30 镜分镜、参考图、钩子/注释、发布文案。

这是这部片子**唯一需要动脑写的文件**（模板来自 production/templates/build_story.py，
流水线出处是 production/shanghai_freezer_case/build_story.py —— 一部出片、换声、重渲都跑完的成片）。

用法::

    python3 production/leegiyoung2022/build_story.py            # 写 story.json + screenplay.md + 抖音脚本.md + 抖音发布文案.md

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
TITLE = "衣柜里的五天：李基英案"
BRANCH = "arena/0dca6842-desktop-tutorial"
FILM_NAME = "衣柜里的五天_李基英案_三分钟_带声音.mp4"

# 全片统一的画面风格前缀（第 1 位拼接）。TODO：把「世界描述」换成本片的地点/年代/道具；
# 后半句（人物只给虚构演员形象、无可读文字、连续运动、16:9、底部字幕安全区）是流水线规则，别删。
# 注意：style_prefix 参与全部 Agnes 镜头的 request_hash，开工后改一个字 = 30 镜全部重做。
STYLE = (
    "【STYLE】照片级写实真人电影画面，二零二二年韩国京畿道坡州与高阳的冬季市郊："
    "零下的干冷空气、结霜的沥青与斑驳的公寓外墙、楼道声控灯的黄白光、河堤的冷灰与法院石阶的阴白；"
    "35毫米胶片质感与明显颗粒、浅景深、纪录片式克制推轨与手持轻晃，真实电影摄影曝光与低饱和色彩；"
    "冷调为主，只有圣诞彩灯与室内暖光作为暖色孤岛，冷暖对立明确；单一连续镜头，"
    "photorealistic live-action cinematic film, 35mm, natural skin texture, Korean true-crime drama grade. "
    "人物一律虚构演员式背影或侧脸，不还原任何真实人物肖像；"
    "画面内无任何可读文字或招牌，16:9横屏，底部预留干净字幕安全区。"
)
NEGATIVE = (
    "【NEGATIVE】卡通，Q版，动漫，夸张表情，过度饱和，文字，水印，字幕，可读文字，真实姓名，真实肖像，"
    "血腥，伤口，遗体，尸体，衣柜里的尸体，钝器击打，挣扎，绑缚，性相关内容，武器，畸形手指，多余肢体，"
    "人物面部崩坏，低清晰度，画面闪烁，风格突变，竖屏构图，黑边，静态图加推拉，幻灯片，拼版，伪招牌。"
)

# 角色锚点：generate.py 会把锚点原文拼到对应镜头的提示词中。TODO：按本片实际角色增删。
# 命名建议：ROLE / ROLE_BACK / ROLE_SIDE…… 每个角色一个 seed（character_seeds）。
CHARACTERS: dict[str, str] = {
    "SUSPECT_BACK": "【C01锚点】虚构演员式韩国男性背影与柔化侧影三十一岁，中等身高、黑色短羽绒外套、深色长裤与运动鞋，肩膀略含，站在公寓电梯厅与法院走廊，不还原真实人物肖像",
    "GIRLFRIEND_BACK": "【C02锚点】虚构演员式韩国女性背影二十余岁，深褐色中长发、米白色短款羽绒服，手里拎着一只塑料袋，站在公寓门口与衣柜前，不还原真实人物肖像",
    "SUSPECT_HANDS": "【C03锚点】虚构演员式成年人双手局部，指节干净、无饰品，握着方向盘与电梯按键，只见手部不见面孔，不还原真实人物肖像",
}
CHARACTER_SEEDS = {
    "SUSPECT_BACK": 20221220,
    "GIRLFRIEND_BACK": 20221225,
    "SUSPECT_HANDS": 20220803,
}

CHARACTER_REFERENCE_IDS: dict[str, str] = {
    "SUSPECT_BACK": "C01",
    "GIRLFRIEND_BACK": "C02",
    "SUSPECT_HANDS": "C03",
}




# duration, narration, visual beat, design references, character roles, camera, sound, color
# TODO：把下面 30 行改成本片内容。reference ids 对应 reference/approvals.json 里 approved 的条目；
# characters[] 里的角色名必须在 CHARACTERS 里登记；duration 为整数秒、2–13、合计必须正好 180。
ROWS = [
    # ---------------- 第一章 十二月二十日（0–30）----------------
    (6, "二零二二年十二月二十日夜里，坡州零下八度。",
     "冬夜的市郊双车道，路面结着薄霜，一辆黑色轿车的前保险杠凹进去一块，车灯照出的光在寒气里发白，远处一辆出租车的顶灯还亮着。",
     "S01", [], "贴地低机位横移，扫过两车的接触点", "远处的车流、怠速引擎与风", "钠灯橙光对夜色冷蓝"),
    (6, "李基英喝了酒，在路口撞上一辆出租车，车头整个凹了进去。",
     "撞击后的路面特写：散落的塑料碎片、刹车痕、出租车后保险杠的裂纹，指尖大小的一滴液体在沥青上反着光。",
     "S01", [], "微距贴近地面缓慢横移", "塑料碎片被风刮动、远处的喇叭", "冷蓝夜色、暖橙反光"),
    (6, "出租车司机五十九岁，这场事故，从头到尾是李基英的全责。",
     "旧出租车驾驶室内，一名五十九岁男性的手搭在磨旧的方向盘上，只有手与前臂入画、没有面孔；仪表盘淡绿微光打在袖口，副驾座椅上摊着一份折起的报纸，后视镜上挂着一串塑料念珠。",
     "S03", [], "从副驾一侧固定机位，浅景深", "引擎低鸣、计价器的轻响", "仪表盘微光对窗外橙黄"),
    (6, "李基英跟司机说，跟我回家拿钱，我们私了。",
     "老公寓地下停车场的入口坡道，卷帘门半开，暖黄灯光漏出来，混凝土坡道上有油渍与融雪盐渍，一道减速带，柱子上没有任何字。两辆车一前一后驶下坡道，车灯把长影拉上墙面。",
     "S04", [], "从坡道上方俯拍，缓慢下压", "轮胎压过减速带、卷帘门回声", "暖黄车库光对夜色"),
    (6, "司机跟着李基英上了楼，电梯门合上。",
     "老式电梯轿厢里，一只手指按下一个没有数字的圆形按钮，拉丝不锈钢面板满是划痕与指纹，金属里反着模糊的肩膀；身后两个人并排站着，全部虚焦，只有深色外套可辨。",
     "S05", ["SUSPECT_HANDS"], "固定机位，焦点落在手指与按键", "电梯运行的闷响、轿厢的电流声", "惨白顶光、金属冷调"),

    # ---------------- 第二章 二十一点四十七分（30–60）----------------
    (6, "一个多小时后，只有李基英一个人下楼。",
     "监控画质、高位俯角、明显噪点与广角畸变：老公寓大堂的水磨石走廊，尽头是玻璃大门。一个黑羽绒外套的男人背对镜头走向门口，手里拎着一只深色塑料袋，地面拖出一道长影。",
     "S06", ["SUSPECT_BACK"], "高位固定，模拟监控视角，轻微变焦", "日光灯电流、门轴", "冷白、低饱和"),
    (6, "出租车被李基英开到一公里外的空地，扔在那里。",
     "坡州郊外的冬季空地，一辆出租车孤零零停在冻土上，顶灯不亮，枯草从结壳的雪里戳出来，身后一道矮水泥墙，远处是公路的橙色灯带。",
     "S07", [], "长焦压缩，从车尾缓慢横移到车头", "风穿过枯草、远处车流", "冷蓝夜色、远处橙光"),
    (6, "那五天，屋里点着香薰，喷掉了一整罐清新剂。",
     "老公寓客厅的茶几，上面并排放着一罐空气清新剂和一支点着的香薰蜡烛，火苗在玻璃杯里轻微抖动，空气里有浮尘，地毯花色老旧，暖气片靠墙，窗帘后是冷的夜色。",
     "S08", [], "桌面高度固定，浅景深，火苗微动", "喷雾的嘶声、蜡烛的轻爆", "暖烛光对冷夜色"),
    (6, "客厅角落的圣诞树一直亮着，树下的礼物包好了，没有人去拆。",
     "狭小客厅角落里的一棵廉价人造圣诞树，彩色小灯一闪一闪，树下堆着几只包装好的礼盒，包装纸反光跳到墙纸上；地上散着电线与一只空速溶咖啡罐。",
     "S09", [], "从树顶缓慢下摇到礼盒", "彩灯的电流声、暖气管的滴答", "圣诞暖彩对室内暗部"),
    (6, "卧室衣柜的门，被一床被子顶住了半边。",
     "昏暗卧室里的廉价胶合板衣柜，推拉门被一床折起的棉被顶住半边、只开着一道缝，门把手上垂着一条针织围巾；地板上有拖鞋蹭出的划痕，一只拖鞋横在画面里。柜内是全黑，什么都看不见。",
     "S10", [], "贴地缓慢推近衣柜门缝，浅景深", "暖气管、屋外的风声", "低照度冷白与木质暖褐"),

    # ---------------- 第三章 圣诞节（60–90）----------------
    (6, "五天后的圣诞节上午，女友照常上门，替李基英喂那只猫。",
     "公寓门口，一个米白色羽绒服的女性背影正在掏钥匙，脚边放着一只装着猫粮的塑料袋，门上的春联式装饰已经卷边。",
     "S11", ["GIRLFRIEND_BACK"], "从背后固定机位，随开门动作微推", "钥匙串的碰撞、远处教堂的钟", "楼道冷白对门内暖光"),
    (6, "猫粮怎么也找不到，她顺手拉开了卧室衣柜的门。",
     "老公寓厨房，上方吊柜门敞着，里面只有几只磕瘪的罐头和一个塑料袋；台面上有水壶、一碗猫粮，地板上散着干粮；视线穿过门洞进到一条暗走廊，光把地面切成一条条。",
     "S12", [], "手持快速甩镜，跟随视线向卧室推进", "橱柜门的弹簧、猫叫", "冷白日光灯"),
    (6, "十一点二十一分，她拨通报警电话；这一天，是圣诞节。",
     "俯拍卧室地毯：一只打翻的猫粮袋，干粮洒了一地，一卷米色电话线拖向门口，画面边缘只有一只穿羊毛袜的脚；窗外雪光把房间照得极白，靠窗处过曝，远处沉进阴影。",
     "S13", [], "俯拍固定，焦点从猫粮袋移到电话线", "电话按键音、急促的呼吸", "雪光冷白"),
    (6, "警车停在楼下，雪地被靴子踩成一片泥水，警戒带拉上了楼道口。",
     "老公寓楼前的雪地，一辆警车斜停着，车顶红蓝灯光一遍遍扫过被踩烂的雪，雪上有泥泞的靴印与车辙，一卷橙色警戒带拴在楼梯扶手上，光秃的树与矮墙在背景里。",
     "S14", [], "低机位固定，红蓝光扫过雪面", "警用无线电、靴子踩雪", "红蓝警灯对雪白"),
    (6, "也就在这一天，另一个家庭正在报警找人，说家里有人半年没回来了。",
     "另一处更旧的韩国住宅门廊，从屋外长焦拍：亮着暖黄灯的门口，光落在压实的雪上，门槛内侧摆着一双室内拖鞋，塑料箱和一辆自行车上积着雪，窗上有霜；门里一个虚焦的身影背对着镜头，没有面孔。",
     "S15", [], "从门廊外侧长焦拍，静止", "风声、电话里的忙音", "门廊暖光对夜色冷蓝"),

    # ---------------- 第四章 房主不见了（90–120）----------------
    (6, "警方去查这间公寓的产权，发现房主早就被报失踪。",
     "夜里的政府机关办公桌，一盏冷白台灯：一叠不动产登记文件，所有字迹都虚化不可读，一枚木柄红色印章，一支黑色钢笔横在纸上，一摞牛皮纸档案夹，一杯凉掉的咖啡；最上面那张纸有一处油亮的指纹反光。",
     "S16", [], "俯拍固定，缓慢推近公章", "纸张翻动、钢笔落桌", "冷白台灯"),
    (6, "房主是个五十岁的女人，和李基英同居过；八月三号之后，再没出现。",
     "昏暗公寓玄关的鞋柜：一双女式短靴还立在原位，皮面上落了薄灰；柜子上方墙面的钥匙钩空着，只留下一块没被晒褪色的浅印；旁边一面积灰的小镜子、一摞没拆的信、一盆枯死的植物。",
     "S17", [], "低角度横移，焦点落在短靴与空钩", "屋内的静、暖气管的滴答", "玄关冷光、木质暖褐"),
    (6, "这半年，李基英一直在用她的手机，刷她的信用卡，付自己的账。",
     "夜里餐桌的桌面：两部手机并排放着，其中一部屏幕亮起，弹出的通知全部虚化不可读；旁边散着几张银行卡、一张折过的当票，屏幕冷光打在卡片与油污的木纹上。",
     "S18", [], "桌面高度固定，浅景深，屏幕光打在卡片上", "手机震动、卡片摩擦桌面", "屏幕冷光对暖木"),
    (6, "八月三号下午，她在这栋房子里停下，五十岁。",
     "客厅地板上，一块地毯从一侧被卷起，露出下面颜色明显更浅的一块方形地板，浅色区边缘积着细灰；贴地视角，只在卷起的地毯与地板之间缓慢横移。",
     "S19", [], "贴地缓慢横移，浅景深", "地毯纤维摩擦、远处车声", "低照度冷白"),
    (5, "她的遗体，被运到坡州孔陵川边的河堤。",
     "坡州孔陵川的冬季河堤：枯黄的芦苇被积雪压弯，河水是铅灰色，堤坝冻土上有一道被车轮压出的泥痕一路伸向水边，天阴得没有层次。",
     "S20", [], "从堤坝上方缓慢下摇到水边", "河水、风穿过芦苇", "铅灰河面、阴天冷白"),

    # ---------------- 第五章 求刑死刑（120–150）----------------
    (5, "警方在河堤挖了几天，李基英指认过抛尸的位置。",
     "河堤边的搜索现场：黄色警戒带横过画面，几把铁锹插在泥里，泥土被翻开成深褐色，护栏外远处站着穿白色防护服的人，全部失焦；天光惨白。",
     "S20", [], "从远处长焦压缩，缓慢横移", "铁锹入土、对讲机杂音", "阴天冷白、泥土褐"),
    (6, "十二月二十九日，警方公开了李基英的姓名、年龄和照片。",
     "警察厅新闻发布厅的一角：长桌上并排架着几支话筒，背景板是纯色、上面没有任何字，板前空无一人，闪光灯在镜头外有节奏地打亮画面，墙面的漆有旧痕。",
     "S16", [], "固定机位，闪光灯节奏性打亮画面", "快门连响、闪光灯充电", "冷白、频闪"),
    (6, "四月的结审庭上，检方给出的求刑意见是死刑。",
     "法院走廊尽头的一扇门，门缝下透出光，门前地砖磨得发亮，长焦压缩下，一个穿西装的身影从画面边缘走过，只剩半个肩膀与一道影。",
     "S18", [], "长焦固定，等人影掠过", "走廊回响、远处门轴", "冷白长影"),
    (6, "二零二三年五月十九日，一审判处李基英无期徒刑。",
     "法院外立面的石阶，台阶上的雪化成水，映着阴白的天；台阶边缘蹲着一个背对镜头的人，正整理摄影包与三脚架，只有背影与设备入画。",
     "S18", [], "低机位缓慢上摇到屋檐", "风声、远处车流", "阴天冷白"),
    (6, "法官说，如果法律允许，本应判他不得假释的无期。",
     "韩国法庭内：深色木质审判台与立式麦克风，旁听席虚焦成一片深色，栏杆前站着一个被告的背影，双肩一动不动，顶光的冷灰压在画面中间。",
     "S18", ["SUSPECT_BACK"], "从旁听席越过人群长焦拍，静止", "法庭空调、翻页声", "冷灰法庭光"),

    # ---------------- 第六章 二十年（150–180）----------------
    (6, "韩国法律仍然保留死刑，但一九九七年之后，再没有执行过一例。",
     "政府机关大楼外的一道铁门，漆起了皮，一条锁链垂着，门内的院子空无一人，只有一棵落了叶的树和几块没化的雪；隔街长焦压缩。",
     "S19", [], "隔着街道长焦压缩，缓慢横移", "风声、远处车流", "阴天冷白"),
    (6, "按韩国刑法，无期徒刑服满二十年，就可以申请假释。",
     "贴着一沓旧日历的墙面特写，纸页被风一页页翻起又落下，最后停在一页空白上，钉眼处的纸角已经卷起，墙面有油烟与旧钉孔。",
     "S19", [], "固定机位，等风翻页", "纸页拍打、风声", "冷白"),
    (6, "同年十月，二审维持无期，另加三十年电子脚链。",
     "法院走廊的另一端，侧窗把光切成一块块方格铺在水磨石地上，一个背影走出画外，只剩光斑和他自己的影子。",
     "S18", [], "固定机位，等人走出画后停留三秒", "脚步声渐远、门合上", "冷白长影"),
    (8, "两名被害人，一个五十九岁，一个五十岁，和李基英都无冤无仇。", 
     "同一条河堤的另一个角度，芦苇在风里整片倒向一侧，冬日河面没有船，天压得很低，水与天在远处几乎分不开。",
     "S20", [], "固定机位，长焦压缩，芦苇摆动", "风穿芦苇、远处水声", "铅灰、低饱和"),
    (6, "如果李基英真的在二零四三年申请假释，谁会去说不同意？",
     "夜里的公寓楼，那间屋子的窗是黑的，楼下停着车，路灯把停车位照成一块暖黄，雪已经化了大半。",
     "S20", [], "与开场同机位，缓慢后拉", "风声、远处车流", "钠灯橙光对夜色冷蓝"),
 ]

# 章节边界（start 秒, end 秒, 章名）。TODO：按解说节奏重切；章内镜头自动归章。
CHAPTER_BOUNDS = [
    (0, 30, "第一章 十二月二十日"),
    (30, 60, "第二章 一个人下楼"),
    (60, 90, "第三章 圣诞节"),
    (90, 120, "第四章 房主不见了"),
    (120, 150, "第五章 求刑死刑"),
    (150, 180, "第六章 二十年"),
]

SEED_OVERRIDES: dict[int, int] = {
    # 个别镜头对种子重新抽样时登记：3: 20261020,
}

# 钩子大字（白字黑边、居中偏下 MarginV=275、每条严格 2 秒）。TODO：按本片填写；没有钩子就留 []。
HOOKS = [
    {"id": "H1", "start": 0.4, "end": 2.4, "text": "衣柜里，藏了五天", "style": "big_white_black_outline"},
    {"id": "H2", "start": 12.4, "end": 14.4, "text": "五十九岁的出租车司机", "style": "big_white_black_outline"},
    {"id": "H3", "start": 24.4, "end": 26.4, "text": "两个人上楼，一个人下楼", "style": "big_white_black_outline"},
    {"id": "H4", "start": 30.4, "end": 32.4, "text": "监控里没有第三个人", "style": "big_white_black_outline"},
    {"id": "H5", "start": 42.4, "end": 44.4, "text": "点着香薰，喷了清新剂", "style": "big_white_black_outline"},
    {"id": "H6", "start": 54.4, "end": 56.4, "text": "衣柜门被一床被子挡住", "style": "big_white_black_outline"},
    {"id": "H7", "start": 60.4, "end": 62.4, "text": "圣诞节上午，她来喂猫", "style": "big_white_black_outline"},
    {"id": "H8", "start": 72.4, "end": 74.4, "text": "十一点二十一分，报警", "style": "big_white_black_outline"},
    {"id": "H9", "start": 84.4, "end": 86.4, "text": "同一天，另一个家庭也在找人", "style": "big_white_black_outline"},
    {"id": "H10", "start": 90.4, "end": 92.4, "text": "房主，已经失踪半年", "style": "big_white_black_outline"},
    {"id": "H11", "start": 102.4, "end": 104.4, "text": "她的手机，一直是李基英在用", "style": "big_white_black_outline"},
    {"id": "H12", "start": 114.4, "end": 116.4, "text": "遗体运到了河堤", "style": "big_white_black_outline"},
    {"id": "H13", "start": 124.4, "end": 126.4, "text": "姓名和照片，全部公开", "style": "big_white_black_outline"},
    {"id": "H14", "start": 130.4, "end": 132.4, "text": "检方求刑：死刑", "style": "big_white_black_outline"},
    {"id": "H15", "start": 136.4, "end": 138.4, "text": "一审判了无期", "style": "big_white_black_outline"},
    {"id": "H16", "start": 142.4, "end": 144.4, "text": "本应判不得假释的无期", "style": "big_white_black_outline"},
    {"id": "H17", "start": 154.4, "end": 156.4, "text": "二十年，可以申请假释", "style": "big_white_black_outline"},
    {"id": "H18", "start": 166.4, "end": 168.4, "text": "两个都是五十几岁的人", "style": "big_white_black_outline"},
    {"id": "H19", "start": 174.4, "end": 176.4, "text": "谁会去说不同意", "style": "big_white_black_outline"},
    {"id": "H1b", "start": 6.4, "end": 8.4, "text": "零下八度，路面结霜", "style": "big_white_black_outline"},
    {"id": "H3b", "start": 18.4, "end": 20.4, "text": "跟我回家拿钱", "style": "big_white_black_outline"},
    {"id": "H6b", "start": 36.4, "end": 38.4, "text": "出租车丢在一公里外", "style": "big_white_black_outline"},
    {"id": "H9b", "start": 48.4, "end": 50.4, "text": "礼物还没拆", "style": "big_white_black_outline"},
    {"id": "H11b", "start": 66.4, "end": 68.4, "text": "找不到猫粮", "style": "big_white_black_outline"},
    {"id": "H13b", "start": 78.4, "end": 80.4, "text": "雪地被踩成泥水", "style": "big_white_black_outline"},
    {"id": "H15b", "start": 96.4, "end": 98.4, "text": "五十岁，同居过", "style": "big_white_black_outline"},
    {"id": "H17b", "start": 119.4, "end": 121.4, "text": "指认过抛尸位置", "style": "big_white_black_outline"},
    {"id": "H16b", "start": 108.4, "end": 110.4, "text": "五十岁，在这里停下", "style": "big_white_black_outline"},
    {"id": "H18b", "start": 148.4, "end": 150.4, "text": "九七年后再没执行过", "style": "big_white_black_outline"},
    {"id": "H19b", "start": 160.4, "end": 162.4, "text": "二审维持原判", "style": "big_white_black_outline"},
]

EXPLAINERS = [
    # ---- 人物名牌：每个角色在片中第一次出现时点明身份，只挂 2.8 秒，不与钩子同帧 ----
    {"id": "N1", "start": 8.7, "end": 11.3, "text": "李基英 · 被告 · 1991 年生", "color": "gold"},
    {"id": "N2", "start": 14.7, "end": 17.3, "text": "出租车司机 · 59 岁 · 本案被害人之一", "color": "gold"},
    {"id": "N3", "start": 62.7, "end": 65.3, "text": "李基英的女友 · 圣诞节上门喂猫", "color": "gold"},
    {"id": "N4", "start": 98.7, "end": 101.3, "text": "女房东 · 50 岁 · 与李基英同居 · 第二名被害人", "color": "gold"},

    {"id": "E1", "start": 2.6, "end": 5.8, "text": "2022 年 12 月 20 日夜，京畿道坡州，零下八度", "color": "gold"},
    {"id": "E2", "start": 26.6, "end": 29.8, "text": "韩国《特定重大犯罪者身份公开法》：警方可公开嫌犯姓名与照片", "color": "gold"},
    {"id": "E3", "start": 110.7, "end": 114.0, "text": "2022 年 8 月 3 日，坡州住处；判决认定击打头部十余次", "color": "gold"},
    {"id": "E4", "start": 138.7, "end": 142.0, "text": "2023 年 5 月 19 日，议政府地法高阳支院一审判无期 + 30 年电子脚链", "color": "gold"},
    {"id": "E5", "start": 156.7, "end": 160.0, "text": "韩国刑法第 72 条：无期刑服满 20 年可申请假释", "color": "gold"},
]

HOOKS.sort(key=lambda h: h["start"])

HIGHLIGHT_PHRASES = [
    "二零二二年十二月二十日", "五十九岁", "衣柜", "五天", "圣诞节",
    "八月三号", "孔陵川", "死刑", "无期", "二十年",
]

# 剧情岗位（§3.3 规则 4）：终章尾部必须依次完成 事实落点 → 制度落点(≥2镜) → 提问。
# 实测：S28 二审结果（事实）、S29 死刑现状与被害人（制度）、S30 提问。
# preflight 用它检查最后三镜的岗位标签，避免"金句→提问"只隔 6 秒吞掉制度信息。
BEATS: dict[int, str] = {
    21: "事实", 22: "事实", 23: "制度", 24: "制度", 25: "事实落点",
    26: "制度", 27: "制度", 28: "事实", 29: "制度", 30: "提问",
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
        "end_title": "衣柜里的五天：李基英案",
        "end_subtitle": "2022 – 2023 · 五天，两条命",
        "title_start": 174.4,
        "title_end": 179.2,
        "cover_text": "衣柜里藏了五天",
        "cover_concept": "封面只从本片已生成的视频帧截取，禁止用参考图或另造图冒充本期视频帧。",
        "publish_title": "衣柜里的五天：圣诞上午，她打开男友的衣柜",
        "publish_caption": "二零二二年十二月二十日深夜，京畿道坡州，他酒驾撞上一辆出租车，说「跟我回家拿钱」，把五十九岁的司机带上了楼。五天后是圣诞节，女友上门喂猫，找不到猫粮，顺手拉开了卧室衣柜。警方顺着这栋公寓的产权查下去，发现真正的房主——那个五十岁的女人，八月三号之后就没再出现过。AI动画情景重现，非真实影像。",
        "publish_question": "一审判了无期，法官说「如果法律允许，本应判不得假释的无期」。可按韩国刑法，无期服满二十年就能申请假释。到那一天，谁会去说不同意？",
        "hashtags": ["#李基英案", "#坡州衣柜藏尸案", "#韩国真实案件", "#真实案件", "#案件解说", "#迷案解码人"],
        "caption_policy": {
            "regular": "白字黑边，底部居中安全区（MarginV=62），逐镜与旁白逐句同步；关键词金色高亮并放大",
            "hook": "白字黑边，大号字幕，居中偏下（MarginV=275），每条停留2秒，不挡主体",
            "explainer": "金色小字，画面中间偏下（MarginV=200），只补充可核实事实，帮助读者看懂",
            "end_title": "只在最后一镜由后期添加标题文字，AI源片禁止自绘文字",
        },
    }

    fact_check = {
        "status": "韩国主流媒体一手报道交叉核对（首尔新闻一审/二审、MBC、KBS、韩国日报）",
        "as_of": "2026-11-29",
        "legal_note": "李基英（1991 年生）2022-12-25 被捕，2023-01-19 以抢劫杀人、报复杀人、弃尸等 9 项罪名起诉；2023-05-19 一审判无期 + 30 年电子脚链，2023-10-19 二审驳回检方上诉维持原判，本人放弃上诉。检方曾求刑死刑。韩国法律保留死刑但 1997-12-30 后未再执行，不得写「韩国没有死刑」。",
        "sources": [
            {"publisher": "首尔新闻", "date": "2023-05-19", "url": "https://www.seoul.co.kr/news/society/2023/05/19/20230519500062", "supports": "一审无期、检方求刑死刑、法官量刑原话"},
            {"publisher": "首尔新闻", "date": "2023-10-19", "url": "https://www.seoul.co.kr/news/society/law/2023/10/19/20231019500080", "supports": "二审维持、放弃上诉、两起作案细节"},
            {"publisher": "MBC", "date": "2023-05-19", "url": "https://imnews.imbc.com/news/2023/society/article/6485269_36126.html", "supports": "30 年电子脚链、判决理由"},
            {"publisher": "韩国日报", "date": "2023-06-03", "url": "https://m.hankookilbo.com/News/Read/A2023053018470005826", "supports": "刑法第 72 条、无期 20 年可申请假释"},
            {"publisher": "KBS", "date": "2023-05-19", "url": "https://www.youtube.com/watch?v=L6Wb9LkjN5U", "supports": "一审判决电视报道"},
        ],
        "editorial_cautions": [
            "只按法院认定的两名被害人写；中文稿里的「三条人命」属渲染，本片不用。",
            "遗体去向只写「弃于坡州孔陵川一带」，不写「找到」也不写「至今未寻获」。",
            "现女友职业（KTV 陪酒）只见于中文二手稿，本片不写职业。",
            "不写「因废死才逃过死刑」：法院给的理由是死刑属极端例外刑罚。",
            "不采用「精神变态」「软饭男」等媒体标签与学者评论。",
            "不展示遗体、衣柜内画面、钝器击打与弃尸过程；不复述求饶与挣扎。",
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
            "scenes": ["S%02d" % i for i in range(1, 21)],
            "props": [],
            "note": "C01-C03 为虚构演员式人物参考；S01-S20 为2022年京畿道坡州/高阳冬季市郊的照片级写实场景参考（S18 法庭、S19 政府机关与日历、S20 夜里的公寓楼）。",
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
        "警方查明他另涉一起：同居的五十岁女房东自去年八月起失踪，遗体弃于坡州孔陵川一带。"
        "2023 年 5 月一审判无期徒刑、附加 30 年电子脚链，同年 10 月二审维持。",
        "AI动画情景重现，非真实影像；事实依据见 production/leegiyoung2022/FACT_CHECK.md。",
        "", "## 提问读者一句话", "", presentation["publish_question"], "",
        "## 话题", "", " ".join(presentation["hashtags"]), "",
        "## 片尾", f"{presentation['end_title']}｜{presentation['end_subtitle']}",
    ]) + "\n"
    (HERE / "抖音发布文案.md").write_text(publish, encoding="utf-8")
    print(f"WROTE {len(shots)} shots / {cursor}s / {len(chapters)} chapters / narration chars={sum(len(s['narration']) for s in shots)}")
    return project


if __name__ == "__main__":
    build()
