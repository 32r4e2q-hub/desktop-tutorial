#!/usr/bin/env python3
"""《济州律师案：二十年冷案》—— 唯一内容源。

风格基线来自主创上传的参考片（《深渊无间·石油小城》），逐帧扫描结论见
`REF_STYLE_SCAN.md`；本案事实见 `FACT_CHECK.md`，所有数字与专有名词都必须能在那里找到出处。

    python3 production/jeju_lawyer_case/build_story.py

写作要点（与参考片对齐）：
- 30 镜 × 6 s 网格，合计正好 180 s；参考片镜头中位 2.9 s，本片 30 镜受流水线限制，
  因此每镜内部用「同一场景内的两个动作节拍」模拟快切，禁止单镜只放一个静止画面。
- 参考片影调：平均亮度 ~74/255、不过曝、饱和度 ~24、冷蓝灰打底（B−G ≈ −9），
  暖黄只给「人」与「回忆」。本片按济州岛 90 年代写：海风、玄武岩矮墙、柑橘园、渔港、
  老式公寓、邮局、绿色列车与渡轮；「雨」「海雾」「绿漆走廊」是贯穿母题。
- 人物写实：亚洲面孔、毛孔与法令纹、90 年代发型服装；正脸不超过 15%，多用背影/侧脸/手部。
- 不加血腥：只用「车内」「数刀」「心脏贯穿」这类法医结论级表述。
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "济州律师案：二十年冷案"
BRANCH = "arena/e09bbf89-desktop-tutorial"
FILM_NAME = "济州律师案_二十年冷案_三分钟_带声音.mp4"

# 风格总述：把参考片的量化参数写成提示词。改一个字 = 30 镜全部重做，开工后别动。
STYLE = (
    "【STYLE】电影级写实3D动画情景复原，明确标注为非真实历史影像；35mm胶片质感、浅景深、长焦压缩，"
    "参考片式克制冷峻的犯罪纪实氛围；1999–2023年韩国济州：玄武岩矮墙、柑橘园、渔港、海雾、"
    "老式公寓与邮局、绿色旅客列车与渡轮、褪色瓷砖走廊、搪瓷缸与转盘电话；"
    "整体压暗（平均亮度约七成以下）、绝不过曝、低饱和（饱和度约四分之一）、冷蓝灰打底，"
    "暖黄只留给人物与回忆；真实人体比例与自然皮肤纹理（毛孔、法令纹、油光），"
    "90年代发型与衣着，人物均为虚构演员式形象、不还原任何真实人物肖像；"
    "每个镜头内部两个动作节拍，真实连续运动（呼吸、眨眼、脚步、海风、雨丝、灯光变化），"
    "慢推、慢摇、跟背影，禁止甩镜与无意义旋转；16:9横屏宽银幕，主体置于三分线，"
    "底部六分之一留作字幕安全区；场景必须带生活痕迹（墙皮、电线、煤炉、晾衣、旧报纸），"
    "同一场景不重复超过两镜；所有文字一律后期烧录，AI源片禁止自绘文字。"
)
NEGATIVE = (
    "【NEGATIVE】卡通，Q版，动漫，夸张表情，过度饱和，过曝，白色天空空镜，文字，水印，字幕，可读文字，"
    "真实姓名，真实肖像，血腥，伤口，遗体，尸体，血液特写，行凶过程，武器特写，绑缚，窒息，"
    "性相关内容，暴力过程，畸形手指，多余肢体，人物面部崩坏，低清晰度，画面闪烁，风格突变，"
    "竖屏构图，黑边，静态图加推拉，幻灯片，拼版，伪招牌，网红脸，韩剧滤镜。"
)

# 角色锚点（虚构演员式形象）。命名与种子一一对应。
CHARACTERS = {
    "LAWYER": "【C01锚点】44岁东亚男性，首尔大学毕业的检察官出身律师，中分短发、略后退的发际线，"
              "细框眼镜，深灰西装外穿驼色大衣，神情克制温和，普通长相，自然皮肤纹理与法令纹",
    "LAWYER_SIDE": "【C02锚点】同一名男性侧脸，细框眼镜，驼色大衣，神情疲惫平静",
    "LAWYER_BACK": "【C03锚点】同一名男性背影，驼色大衣，深灰西装，黑色公文包",
    "WOMAN": "【C04锚点】30岁前东亚女性，齐肩黑发、发梢内扣，米色针织衫，气色偏冷，"
             "神情沉静警觉，普通长相，可见毛孔与细纹",
    "WOMAN_BACK": "【C05锚点】同一名女性背影，齐肩黑发，米色针织衫，深色长裙",
    "INFORMANT": "【C06锚点】55岁东亚男性，短发花白、面色黝黑，深色夹克配旧衬衫，"
                 "东南亚闷热气候下的汗意，眼神闪烁，神情复杂",
    "INFORMANT_BACK": "【C07锚点】同一名男性背影，深色夹克，旧衬衫，身形偏瘦",
    "DETECTIVE": "【C08锚点】40岁东亚男性刑警，黑色短发、胡茬，藏蓝夹克，"
                 "神情疲惫而专注，普通长相",
    "DETECTIVE_BACK": "【C09锚点】同一名刑警背影，藏蓝夹克，手持手电筒",
    "YOUNG_MAN": "【C10锚点】26岁东亚男性，贴在公寓墙上的旧照片式形象，90年代中分短发，"
                 "浅色衬衫，神情放松，照片边缘泛黄",
}
CHARACTER_SEEDS = {
    "LAWYER": 19990001, "LAWYER_SIDE": 19990001, "LAWYER_BACK": 19990001,
    "WOMAN": 19990002, "WOMAN_BACK": 19990002,
    "INFORMANT": 20190003, "INFORMANT_BACK": 20190003,
    "DETECTIVE": 19990004, "DETECTIVE_BACK": 19990004,
    "YOUNG_MAN": 19990005,
}
CHARACTER_REFERENCE_IDS = {
    "LAWYER": "C01", "LAWYER_SIDE": "C02", "LAWYER_BACK": "C03",
    "WOMAN": "C04", "WOMAN_BACK": "C05",
    "INFORMANT": "C06", "INFORMANT_BACK": "C07",
    "DETECTIVE": "C08", "DETECTIVE_BACK": "C09",
    "YOUNG_MAN": "C10",
}

# duration, narration, visual beat, design references, character roles, camera, sound, color
ROWS = [
    # ---------------- N01 钩子（0–30s）----------------
    (6, "一九九九年十一月五日。济州岛的天，还没亮。",
     "黎明前的济州老街，湿漉漉的玄武岩矮墙与电线杆，远处海雾漫过屋顶；一盏路灯在雾里忽明忽暗，雨水顺着瓦檐滴落；镜头极缓横移，雾中隐现一辆停靠的深色轿车轮廓",
     "P01", [], "极缓横移", "远处海浪与雨滴声，低频铺底", "冷蓝灰，雾中低照度"),
    (6, "一辆车停在路边。车里的人，再没有下来。",
     "同一街角，雨停后的水洼映出车灯；画面只给车轮、水洼倒影与车门把手局部，雨丝掠过；镜头贴地缓推，避开人体与血迹",
     "P02", [], "贴地缓推", "雨声渐弱，远处第一班公交的引擎声", "冷蓝，湿地面反光"),
    (6, "车里的人叫李承勇，四十四岁，检察官出身。",
     "办公室内景：木桌上一份折起的法律文书（无可读文字，只呈现纸张与压痕）、搪瓷缸冒热气、墙上的旧挂历；男子从画面外伸手关掉台灯；镜头过桌缓摇",
     "P03+C01", ["LAWYER"], "过桌缓摇", "挂钟走针，搪瓷缸轻碰", "暖黄台灯与冷窗光对半"),
    (6, "心口被贯穿。可钱包还在，一分钱没少。",
     "法医室内景，只用冷白无反光：不锈钢台面上摊开的物证袋、老式相机与皮尺（回避遗体）；一双手把钱包放进证物袋；镜头俯拍缓降",
     "P04", [], "俯拍缓降", "证物袋的塑料摩擦声", "冷白，压暗背景"),
    (6, "这不是抢劫。有人，是冲着他来的。",
     "济州警察厅走廊，绿色墙裙、褪色公告板与长条木凳；两名刑警背影快步穿过，手电光扫过墙面；镜头跟背影缓摇",
     "P05+C08", ["DETECTIVE"], "跟背影缓摇", "皮鞋踏地回响，对讲机杂音", "绿漆冷调"),

    # ---------------- N02 死者（30–60s）----------------
    (6, "他曾是首尔的检察官，同学里出过总检察长。",
     "90年代初首尔，审判庭外的长走廊，穿西装的年轻男子背影走向高窗，光从窗缝切进来；镜头低角度跟拍",
     "P06+C03", ["LAWYER_BACK"], "低角度跟拍", "回声脚步，远处庄严的楼内混响", "冷灰与窗光"),
    (6, "一九九二年，他辞掉公职，回了故乡。",
     "渡轮甲板：他从霭霭晨雾里的码头上岸，深色大衣被海风吹起一角，远处济州港的旧仓库与吊机；镜头缓缓后拉",
     "P07+C02", ["LAWYER_SIDE"], "缓缓后拉", "海风、缆绳、海鸥", "冷蓝晨光，湿冷"),
    (6, "他第一个案子，替被开除的女工讨说法。",
     "事务所内景：折叠桌上摊着旧卷宗，女人坐在对面双手绞着手帕，男人推过一杯热水；镜头过肩，只给背部与手部",
     "P08+C04+C03", ["LAWYER_BACK", "WOMAN"], "过肩缓推", "热水壶的咕嘟声，窗外的雨", "暖黄台灯，暗部厚"),
    (6, "岛上的警察都知道，这个人不好糊弄。",
     "警局接待室，男人侧脸对着桌上摊开的地图与笔录纸，一名刑警低头记录；镜头小幅横移",
     "P09+C02+C08", ["LAWYER_SIDE", "DETECTIVE"], "小幅横移", "钢笔划纸，远处门轴声", "冷灰，侧光"),
    (6, "也正因为这样，有人希望他永远闭嘴。",
     "深夜小巷，唯一一盏钠灯照着湿墙，一个背影停在灯下又退回黑暗；镜头静止，只让影子慢慢拉长",
     "P10+C09", ["DETECTIVE_BACK"], "静止长镜", "风穿过铁皮棚，远处狗吠", "钠灯暖橙对冷黑"),

    # ---------------- N03 二十年（60–90s）----------------
    (6, "济州警方设了搜查本部，七个组，四十多人。",
     "1999年搜查本部：长桌上摊满地图与档案袋，墙上钉着时间线，十余名刑警围站；镜头缓慢升起俯拍",
     "P11", [], "缓慢升起俯拍", "电话铃、椅子拖动、压低的人声", "冷绿荧光灯"),
    (6, "悬赏一千万，挨家挨户问了半年，无人被锁定。",
     "居民区巷口，刑警拿着照片（画面只见背面）敲门，门缝里探出半张脸；镜头跟拍背影",
     "P12+C09", ["DETECTIVE_BACK"], "跟拍背影", "敲门声，门内电视杂音", "阴天散射，低饱和"),
    (6, "一年后，本部解散。案子归入「长期未结」。",
     "空荡的办公室，白板上还留着没擦干净的名字与箭头，日光灯管剩一根在闪；纸箱贴着封条堆在门口；镜头缓推",
     "P13", [], "缓推", "日光灯滋滋声，纸箱落地", "冷白，灰绿"),
    (6, "按当时的法律，杀人案的追诉时效，是十五年。",
     "老式挂历一格一格被红笔划掉，最后一格停在二零一四年十一月；镜头对准挂历，手入画划下最后一笔",
     "P14", [], "固定特写", "红笔划纸的沙沙声", "暖褐纸色对冷墙"),
    (6, "二零一四年十一月四日，时效到期。",
     "济州海边，阴云压海，旧渔船在浪里起伏，雨点打进海面；镜头缓慢下沉，海平线压低",
     "P15", [], "缓慢下沉", "海浪、风、雨，低频轰鸣", "铁灰蓝，冷到发青"),

    # ---------------- N04 越洋来电（90–120s）----------------
    (6, "二零一五年，韩国修法，杀人罪废除追诉时效。",
     "国会大楼外的台阶，雨后地面积水，几名穿西装的人背影撑伞走上台阶；镜头仰拍缓缓上移",
     "P16", [], "仰拍上移", "雨伞开合，远处车流", "冷灰，湿反光"),
    (6, "四年后，一通越洋电话打进电视台。",
     "深夜剪辑室：监视器泛蓝光，桌上摊着采访提纲与冷掉的咖啡，一只手抓起转盘电话听筒；镜头从监视器反打",
     "P17", [], "反打缓推", "电话铃、磁带转动、空调低鸣", "冷蓝屏光"),
    (6, "电话那头的人说：我就是这起案子的共犯之一。",
     "柬埔寨某处闷热的旧公寓：吊扇慢转，男人坐在床沿握着手机，汗湿的衬衫贴背，窗外霓虹在雨里化成光斑；镜头侧后方缓推",
     "P18+C06+C07", ["INFORMANT", "INFORMANT_BACK"], "侧后方缓推", "吊扇、雨声、远处摩托", "暖橙霓虹对冷暗"),
    (6, "他自称是行动队员。动手的，是他的兄弟。",
     "桌上摊开的手绘草图：一把窄而细长的刀，线条粗糙，旁边是一张济州地图的复印件；镜头俯拍缓推",
     "P19", [], "俯拍缓推", "铅笔声，纸页翻动", "暖黄台灯"),
    (6, "他说出的那些细节，警方从没对外公开过。",
     "济州老城巷口，一盏路灯坏着，黑着；镜头沿灯杆升到巷子深处，湿墙反光",
     "P20", [], "沿杆上升", "风穿过巷子，远处海潮", "冷黑，只有湿墙微光"),

    # ---------------- N05 遣返（120–150s）----------------
    (6, "节目播出后重启调查。二零二一年，他落网。",
     "金边街头，警车顶灯在雨里旋转，街边摊棚被风掀起；镜头隔着雨幕长焦压缩",
     "P21", [], "长焦压缩", "雨、警笛、摩托引擎", "湿霓虹，冷暗"),
    (6, "八月二十日，他被押上回国的航班。",
     "机场廊桥与舷梯，夜色里一名男子被两名制服人员夹在中间走下舷梯，全程只见背影；镜头长焦跟拍",
     "P22", [], "长焦跟拍", "引擎余响、脚步、对讲机", "停机坪钠灯暖橙压冷蓝"),
    (6, "所有人都以为，这一次终于要有个结果了。",
     "济州法院门口，雨里挤着记者与摄像机的剪影，闪光灯连成一片；镜头从高处缓降",
     "P23", [], "高处缓降", "快门声、雨、低语", "冷灰，闪光点缀"),
    (6, "二零二二年二月，一审判决：杀人罪，无罪。",
     "空荡的法庭内部，法槌落在木座上，旁听席只坐着几个背影；镜头固定，只让尘埃在光柱里浮动",
     "P24", [], "固定长镜", "法槌一声，余音被吸走", "冷白高窗光，暗部极黑"),
    (6, "只有威胁节目制作人的部分，被判了一年半。",
     "法院侧门台阶，一名男子撑着黑伞独自走下，人影在雨里缩短；镜头高位俯瞰",
     "P25", [], "高位俯瞰", "雨、伞骨轻响", "冷灰，伞面反光"),

    # ---------------- N06 终局（150–180s）----------------
    (6, "检方上诉。二审推翻一审：有期徒刑十二年。",
     "二审法庭外走廊，光从百叶窗切成一条条横纹，两名西装背影一前一后走过；镜头横移跟拍",
     "P26", [], "横移跟拍", "脚步声，远处门开合", "冷白横纹光"),
    (6, "二零二三年一月，大法院撤销判决，发回重审。",
     "极近的仰角特写：只拍大法院穹顶的上半部与一圈檐口，建筑占满整个画框，"
     "看不到完整立面、看不到台阶全貌、看不到两侧配楼，天空只在穹顶边缘露出窄窄一条。"
     "铅皮的接缝与铜绿的排水口占满前景，镜头极缓贴近穹顶曲面上推。"
     "画面里没有任何平面可以承载悬挂物；不出现招牌、发光字、匾额、横幅、旗帜、广告牌",
     "P27", [], "仰拍上摇", "鸽翅扑棱，风", "冬日冷蓝"),
    (6, "理由是：只有间接证据，证明不了杀人的故意。",
     "桌上摊开的卷宗与放大镜，一双手翻到最后一页停住；镜头特写缓推，纸张纹理清晰",
     "P28", [], "特写缓推", "翻页声，放大镜落在桌面", "暖黄桌面压冷光"),
    (6, "重审无罪。二十四年后，案子重新未结。",
     "济州海边夜里的防波堤，远处灯塔转了一圈；一个背影独自站着，风把衣角吹起；镜头极缓后拉",
     "P29+C05", ["WOMAN_BACK"], "极缓后拉", "海浪、风、灯塔的机械声", "冷蓝夜，灯塔暖点"),
    (6, "那通越洋电话，还藏着什么？你怎么看。",
     "旧照片册被翻开：泛黄的全家福与一张年轻男子的证件照，一只手轻轻抚过纸面；镜头极缓推进到照片边缘",
     "P30+C10", ["YOUNG_MAN"], "极缓推进", "纸页翻动，远处海浪", "暖褐旧照对冷桌面"),
]

# 章节边界：六章，每章 30 秒、5 镜。
CHAPTER_BOUNDS = [
    (0, 30, "天亮之前"),
    (30, 60, "岛上的律师"),
    (60, 90, "十五年时效"),
    (90, 120, "越洋来电"),
    (120, 150, "二十二年后"),
    (150, 180, "重新未结"),
]

SEED_OVERRIDES: dict[int, int] = {}

# 钩子大字：白字黑边、居中偏下（MarginV=275），每条严格 2 秒。
# 钩子：对齐仓库既有 30 镜成片的密度（9 个 + 1 个 CTA），
# 每 10–20 秒一次、3–7 字短促金句，不能每章只打一枪（那样节奏会塌）。
HOOKS = [
    {"id": "H1", "start": 0.0, "end": 2.0, "text": "凌晨六点四十八分", "style": "big_white_black_outline"},
    {"id": "H2", "start": 7.0, "end": 9.0, "text": "他再没下车", "style": "big_white_black_outline"},
    {"id": "H3", "start": 19.0, "end": 21.0, "text": "一分钱没少", "style": "big_white_black_outline"},
    {"id": "H4", "start": 31.0, "end": 33.0, "text": "检察官出身", "style": "big_white_black_outline"},
    {"id": "H5", "start": 55.0, "end": 57.0, "text": "四十多人，一无所获", "style": "big_white_black_outline"},
    {"id": "H6", "start": 79.0, "end": 81.0, "text": "十五年，到期了", "style": "big_white_black_outline"},
    {"id": "H7", "start": 103.0, "end": 105.0, "text": "「我是共犯之一」", "style": "big_white_black_outline"},
    {"id": "H8", "start": 133.0, "end": 135.0, "text": "一审：无罪", "style": "big_white_black_outline"},
    {"id": "H9", "start": 163.0, "end": 165.0, "text": "重审：无罪", "style": "big_white_black_outline"},
    {"id": "CTA", "start": 174.0, "end": 176.0, "text": "二十四年，你怎么看？", "style": "big_white_black_outline"},
]

# 金色注释：MarginV=200，只补可核实事实。
EXPLAINERS = [
    {"start": 2.1, "end": 5.9, "text": "案发地：济州市三徒二洞，济州北小学附近", "color": "gold"},
    {"start": 62.1, "end": 65.9, "text": "搜查本部：7 个组、40 余人，悬赏 1000 万韩元", "color": "gold"},
    {"start": 80.1, "end": 85.9, "text": "追诉时效 2014-11-04 到期", "color": "gold"},
    {"start": 90.1, "end": 95.9, "text": "2015 年修法：杀人罪废除时效，海外逃亡期不计入", "color": "gold"},
    {"start": 110.1, "end": 115.9, "text": "2019-10 柬埔寨来信；节目 2020-06-27 播出", "color": "gold"},
    {"start": 122.1, "end": 125.9, "text": "2021-08-20 经仁川机场遣返", "color": "gold"},
    {"start": 132.1, "end": 135.9, "text": "一审 2022-02-17：杀人无罪，威胁罪 1 年 6 个月", "color": "gold"},
    {"start": 152.1, "end": 155.9, "text": "二审 12 年 → 大法院 2023-01-12 撤销发回", "color": "gold"},
    {"start": 172.1, "end": 175.9, "text": "2023-07-26 发回重审无罪确定", "color": "gold"},
]

HIGHLIGHT_PHRASES = [
    "心脏被贯穿", "一分钱没少", "十五年", "二零一四年十一月四日",
    "共犯之一", "二十二年", "无罪", "重审", "未结",
]

# 参考图资产（每镜按 reference_ids 引用；Agnes reference 模式 1–5 张）。
# 实拍参考尚未拍摄/生成，登记为 approved 前 --validate 会失败——这是设计。
REFERENCE_DESIGNS = {
    # 这份清单必须与 shots[].reference_ids / characters[] 实际引用到的资产一一对应；
    # preflight 用它来算「应有几张参考图」，漏登就会让闸门对漏掉的那几张假绿。
    "characters": [
        {"id": "C01", "subject": "李承勇（虚构演员式形象）正面半身", "note": "44岁，细框眼镜，驼色大衣"},
        {"id": "C02", "subject": "同一名男子侧脸特写", "note": "细框眼镜，鬓角灰白"},
        {"id": "C03", "subject": "同一名男子背影全身", "note": "驼色大衣，黑色公文包"},
        {"id": "C04", "subject": "女当事人（虚构）正面半身", "note": "30岁前，齐肩黑发，米色针织衫"},
        {"id": "C05", "subject": "同一名女性背影全身", "note": "米色针织衫，律所书架窗前"},
        {"id": "C06", "subject": "举报者（虚构）正面半身", "note": "55岁，短发花白，深色夹克"},
        {"id": "C07", "subject": "同一名男性背影全身", "note": "床边握手机，吊扇，雨窗霓虹"},
        {"id": "C08", "subject": "刑警（虚构）正面半身", "note": "40岁，藏蓝夹克"},
        {"id": "C09", "subject": "同一名刑警背影全身", "note": "藏蓝夹克，绿荧光办公室"},
        {"id": "C10", "subject": "旧照片中的年轻男子（虚构）", "note": "26岁，90年代中分短发，泛黄照片质感"},
    ],
    "scenes": [
        {"id": "P01", "subject": "济州老街黎明，海雾与玄武岩矮墙"},
        {"id": "P02", "subject": "雨后街角，深色轿车停靠（只见车轮与水洼）"},
        {"id": "P03", "subject": "1990年代律师事务所内景"},
        {"id": "P05", "subject": "济州警察厅绿漆走廊"},
        {"id": "P06", "subject": "首尔法院高窗拱廊"},
        {"id": "P07", "subject": "济州渡轮码头清晨"},
        {"id": "P08", "subject": "律所会客角（重做版，无任何印刷品）"},
        {"id": "P09", "subject": "警局值班桌"},
        {"id": "P10", "subject": "深夜小巷，单盏钠灯"},
        {"id": "P11", "subject": "1999年搜查本部办公室"},
        {"id": "P12", "subject": "90年代居民巷"},
        {"id": "P13", "subject": "解散后的空办公室"},
        {"id": "P15", "subject": "济州冬日海面"},
        {"id": "P16", "subject": "国会大楼台阶"},
        {"id": "P17", "subject": "深夜剪辑室"},
        {"id": "P18", "subject": "柬埔寨闷热公寓夜景"},
        {"id": "P20", "subject": "济州老城巷口，路灯坏着"},
        {"id": "P21", "subject": "金边雨夜街头"},
        {"id": "P22", "subject": "仁川机场夜间停机坪"},
        {"id": "P23", "subject": "济州法院门口，雨中记者群"},
        {"id": "P24", "subject": "空荡的法庭内部"},
        {"id": "P25", "subject": "法院侧门台阶，黑伞独行"},
        {"id": "P26", "subject": "二审法庭外走廊，百叶窗横纹光"},
        {"id": "P27", "subject": "大法院穹顶与石阶"},
        {"id": "P29", "subject": "济州海边防波堤夜景"},
    ],
    "props": [
        {"id": "P04", "subject": "法医物证台与证物袋"},
        {"id": "P14", "subject": "老式挂历与红笔（无数字）"},
        {"id": "P19", "subject": "手绘刀形线稿与无标注地图"},
        {"id": "P28", "subject": "卷宗与放大镜"},
        {"id": "P30", "subject": "泛黄照片册"},
    ],
    "note": "参考图需人工审核后写入 reference/approvals.json（含 sha256）。"
            "未批准前 generate.py --validate 会报错，属于设计：先定造型与场景，再烧视频额度。",
}

PRESENTATION_TEXTS = {
    "end_title": "济州律师案",
    "end_subtitle": "1999 – 2023 · 二十四年，重新未结",
    "cover_text": "二十四年了\\n他还是没等到答案",
    "publish_title": "他死于1999年，凶手2021年才落网，2023年又无罪——韩国最曲折的冷案",
    "publish_intro": (
        "1999年11月5日清晨，韩国济州岛，44岁的检察官出身律师李承勇被发现死在自己的车里。"
        "钱包一分没少，现场没有可用的物证。一年后搜查本部解散，2014年追诉时效到期。"
        "2019年10月，一名滞留柬埔寨的男子主动联系电视台，说自己是共犯之一。"
        "2015年韩国废除杀人罪追诉时效，海外逃亡期不计入——他最终被遣返受审。"
        "2022年一审杀人无罪，二审改判12年，2023年大法院撤销发回，重审无罪。"
        "案件重回未结。AI动画情景重现，非真实影像；事实依据见 FACT_CHECK.md。"
    ),
    "publish_question": "如果一通海外电话就能重启二十年前的案子，你相信它是真的吗？",
    "hashtags": ["#真实案件", "#案件解说", "#悬疑", "#冷案", "#济州岛", "#普法"],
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
            "seed": SEED_OVERRIDES.get(index, 20261105 + index),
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
        "end_title": PRESENTATION_TEXTS["end_title"],
        "end_subtitle": PRESENTATION_TEXTS["end_subtitle"],
        # CTA 钩子占 174.0–176.0，标题卡必须等它退场。
        # 原值 174.6 会让「二十四年，你怎么看？」直接压在「济州律师案」上（实测 175.0/175.6 两帧撞车）。
        "title_start": 176.4,
        "title_end": 179.5,
        "cover_text": PRESENTATION_TEXTS["cover_text"],
        "cover_concept": "封面只用本片已生成视频截图；禁止用参考图或另造图冒充本期视频帧。",
        "publish_title": PRESENTATION_TEXTS["publish_title"],
        "hashtags": PRESENTATION_TEXTS["hashtags"],
        "caption_policy": {
            "regular": "白字黑边，底部居中安全区（MarginV=62），逐镜与旁白逐句同步；关键词金色高亮并放大",
            "hook": "白字黑边，大号字幕，居中偏下（MarginV=275），每条停留2秒，不挡主体",
            "explainer": "金色小字，画面中间偏下（MarginV=200），只补充可核实事实，帮助读者看懂",
            "end_title": "只在最后一镜由后期添加标题文字，AI源片禁止自绘文字",
        },
    }

    fact_check = {
        "status": "已联网核对韩媒公开报道（2026-12-05）；未取得判决书原文",
        "as_of": "2026-12-05",
        "legal_note": "2022-02-17 一审杀人无罪；二审改判 12 年；2023-01-12 大法院撤销发回；"
                      "2023-07-26 发回重审无罪确定，案件重回未结。片中不得表述为「已定罪」或「服刑中」。",
        "sources": [
            {"publisher": "매일경제", "date": "2023-07-26", "url": "https://www.mk.co.kr/news/society/10793541",
             "supports": "一审无罪、非法滞留柬埔寨被遣返、时间地点与处分结果"},
            {"publisher": "경향신문", "date": "2023-01-12", "url": "https://www.khan.co.kr/article/202301121624001",
             "supports": "大法院撤销 12 年判决、发回光州高法"},
            {"publisher": "헤드라인제주", "date": "2022-02-17", "url": "https://www.headlinejeju.co.kr/news/articleView.html?idxno=476691",
             "supports": "一审判决内容、时效停止的认定"},
            {"publisher": "이데일리", "date": "2025-09-19", "url": "https://www.edaily.co.kr/news/read?mediaCodeNo=257&newsId=01085686642302088",
             "supports": "案发细节、搜查本部规模、节目与逮捕时间线"},
            {"publisher": "미디어제주", "date": "2021-08-24", "url": "https://www.mediajeju.com/news/articleView.html?idxno=332197",
             "supports": "国际刑警红色通缉、2021-08-20 遣返"},
            {"publisher": "스타투데이", "date": "2020-06-28", "url": "https://www.mk.co.kr/star/hot-issues/view/2020/06/659767/",
             "supports": "节目播出、其自述与手绘凶器"},
        ],
        "editorial_cautions": [
            "报告日期有 1999-11-05 与 1991 两种写法，采用 1999-11-05（多家一致）。",
            "节目播出日采用 2020-06-27；2019-10 为其接受采访、取得证言的时间。",
            "受害者使用真实姓名与年龄（公开报道一致），但不使用真实肖像，人物为虚构演员式形象。",
            "被告一律称「那名男子」，不写姓名。",
            "行凶过程不展示，只用「车内」「数刀」「心脏贯穿」等法医结论级表述。",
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
            "description": voice.get("description", "低沉男声，语速偏快（参考片约 7–8 字/秒）"),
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
            "风格基线来自 REF_STYLE_SCAN.md：平均亮度≤80、不过曝、饱和度22–26、冷蓝灰打底、暖光只给人物。",
            "镜头每5条抽查一次人物脸和服装漂移；出现漂移则以同一批准参考图只重生成对应镜头。",
            "全片无BGM；旁白与字幕逐句锁定，音效/环境声只做轻量辅助，不盖住解说。",
        ],
    }
    (HERE / "story.json").write_text(json.dumps(project, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    rows = [
        f"# {TITLE}", "",
        "抖音横屏｜1920×1080｜16:9｜24fps｜180秒｜30个Agnes Video 2.5 Flash动画片段｜无BGM。",
        "风格基线：REF_STYLE_SCAN.md（参考片 126 镜 / 中位 2.9 s / 平均亮度 74 / 饱和度 24 / 冷蓝灰）。",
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
        f"# {PRESENTATION_TEXTS['publish_title']}", "",
        "## 抖音标题", "", PRESENTATION_TEXTS["publish_title"], "",
        "## 简短介绍", "", PRESENTATION_TEXTS["publish_intro"], "",
        "## 提问读者一句话", "", PRESENTATION_TEXTS["publish_question"], "",
        "## 话题", "", " ".join(presentation["hashtags"]), "",
        "## 片尾", f"{presentation['end_title']}｜{presentation['end_subtitle']}", "",
    ])
    (HERE / "抖音发布文案.md").write_text(publish, encoding="utf-8")
    print(f"WROTE {len(shots)} shots / {cursor}s / {len(chapters)} chapters / narration chars={sum(len(s['narration']) for s in shots)}")
    return project


if __name__ == "__main__":
    build()
