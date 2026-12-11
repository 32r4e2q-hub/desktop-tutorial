#!/usr/bin/env python3
"""《Banfield双尸案：他说救妻，陪审团判双重谋杀》—— 唯一内容源：解说词、30 镜分镜、参考图、钩子/注释、发布文案。

这是这部片子**唯一需要动脑写的文件**（模板来自 production/templates/build_story.py，
流水线出处是 production/shanghai_freezer_case/build_story.py —— 一部出片、换声、重渲都跑完的成片）。

用法::

    python3 production/banfield_2023/build_story.py            # 写 story.json + screenplay.md + 抖音脚本.md + 抖音发布文案.md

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
TITLE = "Banfield双尸案：他说救妻，陪审团判双重谋杀"
BRANCH = "arena/315d3a6a-desktop-tutorial"
FILM_NAME = "Banfield双尸案_他说救妻，陪审团判双重谋杀_三分钟_带声音.mp4"

# 全片统一的画面风格前缀（第 1 位拼接）。已按本片地点、年代与安全边界设定。
# 后半句（人物只给虚构演员形象、无可读文字、连续运动、16:9、底部字幕安全区）是流水线规则，别删。
# 注意：style_prefix 参与全部 Agnes 镜头的 request_hash，开工后改一个字 = 30 镜全部重做。
STYLE = (
    "【STYLE】美国弗吉尼亚州北部郊区、二零二三至二零二六年的克制法庭纪实情景复原；冷灰冬日自然光，室内实际暖灯，真实生活杂物、轻微手持呼吸与不完全对称构图。所有人物均为明确虚构的演员式示意，不还原真实肖像；法庭与住宅只作非特定空间，不仿造真实法庭、地址或机构标识。每镜单一连续场景与可信动作，避免唯美空镜；16:9横屏，底部留字幕安全区，不出现可读文字、姓名或招牌。"
)
NEGATIVE = (
    "【NEGATIVE】卡通，动漫，Q版，血腥，伤口，遗体，尸体，暴力过程，武器特写，性内容，性暴力，裸露，儿童受伤，"
    "真实人脸复刻，真实姓名文字，真实地址，警徽，机构标识，法庭标志，文字，水印，字幕，伪文字，招牌，"
    "塑料皮肤，夸张表情，完美摆拍，广告布光，过度饱和，畸形手指，多余肢体，脸部崩坏，"
    "闪烁，风格突变，漂浮运镜，场景跳变，竖屏，黑边，静态照片加推拉，幻灯片，拼版。"
)

# 角色锚点：generate.py 会把锚点原文拼到对应镜头的提示词中。角色锚点按本片已核实出场人物设定。
# 命名建议：ROLE / ROLE_BACK / ROLE_SIDE…… 每个角色一个 seed（character_seeds）。
CHARACTERS: dict[str, str] = {
    "CHRISTINE_SIDE": "【C01锚点】三十多岁美国女性虚构演员，深棕色中长发、朴素针织衫或护士工作服，只用侧脸/背影，温和稳重；绝不仿真 Christine Banfield 本人。",
    "BRENDAN_SIDE": "【C02锚点】四十岁上下美国男性虚构演员，短棕发、普通深色外套或衬衫，克制表情，只用侧脸/背影；绝不仿真 Brendan Banfield 本人。",
    "JULIANA_SIDE": "【C03锚点】二十多岁巴西裔女性虚构演员，深色卷发、普通家居或工作服，侧脸/背影，表情克制；绝不仿真 Juliana Peres Magalhaes 本人。",
    "JOSEPH_BACK": "【C04锚点】三十多岁美国男性虚构演员，短发、普通夹克，只从背后或肩后观察，不表现攻击动作；绝不仿真 Joseph Ryan 本人。",
    "DETECTIVE_SIDE": "【C06锚点】四十多岁便装调查员虚构演员，素色夹克、侧脸，手持无文字文件夹；无警徽、无真实机构标识。",
    "PROSECUTOR_SIDE": "【C07锚点】四十岁左右女性检察官虚构演员，深色西装、沉着，在通用法庭内发言；不仿真任何真实检察官。",
    "DEFENSE_SIDE": "【C08锚点】五十岁左右男性辩护律师虚构演员，深色西装、手持空白文件夹，在通用法庭发言；不仿真真实律师。",
    "JUDGE_SIDE": "【C09锚点】六十岁左右女性法官虚构演员，深色法袍、法庭中景，不出现可读徽章或真实法庭布景；不仿真真实法官。",
    "FAMILY_PAIR": "【C10锚点】两位成年女性亲属的虚构示意，一位中年、一位年长，素色衣着，仅在法庭外走廊或背影发言；不仿真 Christine 或 Joseph 的真实家属。",
}
CHARACTER_SEEDS: dict[str, int] = {
    "CHRISTINE_SIDE": 20264001, "BRENDAN_SIDE": 20264002,
    "JULIANA_SIDE": 20264003, "JOSEPH_BACK": 20264004,
    "DETECTIVE_SIDE": 20264006,
    "PROSECUTOR_SIDE": 20264007, "DEFENSE_SIDE": 20264008,
    "JUDGE_SIDE": 20264009, "FAMILY_PAIR": 20264010,
}
CHARACTER_REFERENCE_IDS: dict[str, str] = {
    "CHRISTINE_SIDE": "C01", "BRENDAN_SIDE": "C02",
    "JULIANA_SIDE": "C03", "JOSEPH_BACK": "C04",
    "DETECTIVE_SIDE": "C06",
    "PROSECUTOR_SIDE": "C07", "DEFENSE_SIDE": "C08",
    "JUDGE_SIDE": "C09", "FAMILY_PAIR": "C10",
}

# duration, narration, visual beat, design references, character roles, camera, sound, color
# 30 行旁白与分镜已按 FACT_CHECK.md 编写；reference ids 对应 reference/approvals.json 里 approved 的条目；
# characters[] 里的角色名必须在 CHARACTERS 里登记；duration 为整数秒、2–13、合计必须正好 180。
ROWS = [
    (6, '一场假约会，最后酿成两条人命。', '昏暗住宅走廊，丈夫背影停在卧室门口，室内只有摇晃灯影；不展示任何伤害或遗体。', '', ['BRENDAN_SIDE'], '肩后缓慢推进，到门口停住', '低沉室内空调声、短促电话振动', '冷灰暗部'),
    (6, '案发日是二零二三年二月二十四日。', '弗吉尼亚郊区清晨，约瑟夫的虚构背影沿人行道走向一处普通住宅，远处车辆驶过，无警车标识。', '', ['JOSEPH_BACK'], '手持从街角缓慢靠近，不进入住宅', '冬日风声、远处车辆', '冷蓝灰'),
    (6, '死者是克里斯汀·班菲尔德和约瑟夫·瑞安。', '空卧室门外的走廊，门半掩，画面只见静止的门与一盏灯；不进入房间、不出现血迹。', '', ['CHRISTINE_SIDE'], '固定中景轻微呼吸感', '房间底噪、远处电话声', '低饱和冷灰'),
    (6, '布伦丹是克里斯汀的丈夫，后来被判双重谋杀。', '丈夫侧影走进通用住宅门厅，停步望向楼上，不展示奔跑或武器。', '', ['BRENDAN_SIDE'], '侧后方跟拍三步后停住', '脚步、门轴轻响', '冷灰'),
    (6, '约瑟夫原本不认识他们，为什么会上门？', '检察官在通用法庭桌前翻开空白文件夹，画面另一侧留出空椅，人物不看镜头。', '', ['PROSECUTOR_SIDE'], '低机位缓慢横移', '纸张翻动、空旷法庭混响', '冷灰与暖木色对照'),
    (6, '克里斯汀是儿科重症护士，也是这家的母亲。', '虚构护士侧影在医院走廊整理空白文件夹，远处自然人流虚化；不出现患者。', '', ['CHRISTINE_SIDE'], '走廊长焦轻推', '医院环境声、推车远声', '柔和中性'),
    (6, '布伦丹是她丈夫，曾任税务执法人员。', '丈夫独自在普通家庭餐桌旁收拾文件，桌上无可读字样，空椅保留生活痕迹。', '', ['BRENDAN_SIDE'], '斜侧面缓慢推近', '纸张摩擦、时钟滴答', '室内暖光压进冷阴影'),
    (6, '朱莉安娜是住家互惠生，负责照看他们的女儿。', '年轻女性背影把儿童画册放在客厅桌上，孩子不入镜；画面保留家庭日常痕迹。', '', ['JULIANA_SIDE'], '中景平移，保持距离', '纸页、轻微玩具声', '暖色但克制'),
    (6, '约瑟夫·瑞安三十九岁，和班菲尔德夫妇素不相识。', '成年男子背影在普通郊区路边看手机，屏幕完全黑且无字，远处住宅模糊。', '', ['JOSEPH_BACK'], '肩后跟拍，轻微手持', '冬日风声、车辆驶过', '冷蓝灰'),
    (6, '控方称，布伦丹和朱莉安娜发展婚外情。', '安静儿童房里，朱莉安娜的背影把小书包放在椅边；孩子不入镜，不表现冲突。', '', ['JULIANA_SIDE'], '静物缓慢侧移', '远处家居底噪', '柔暖色'),
    (6, '朱莉安娜作证：布伦丹想和她结婚、生孩子。', '两名虚构成年人在停车场两端短暂交换目光，各自保持距离，不亲密、不戏剧化。', '', ['BRENDAN_SIDE', 'JULIANA_SIDE'], '远景长焦缓慢横移', '停车场风声', '冷暖分离'),
    (6, '她称，他不想离婚分钱，也不愿失去女儿抚养权。', '关闭的笔记本电脑放在餐桌边，丈夫与年轻女性分别从画面两侧入镜，屏幕全黑无字。', '', ['BRENDAN_SIDE', 'JULIANA_SIDE'], '桌面低角度轻推', '键盘轻响、无提示音', '冷灰'),
    (6, '检方称，两人假扮克里斯汀，在 FetLife 成人兴趣网站建假账号。', '普通家庭餐桌前，布伦丹与朱莉安娜并肩操作一台笔记本电脑，轮流输入虚构成人兴趣网站账号；屏幕只有模糊色块，不出现可读文字、网站标识或品牌，两人神情专注。', '', ['BRENDAN_SIDE', 'JULIANA_SIDE'], '侧后方缓慢推近到两人肩部与笔记本电脑', '轻微键盘声、室内底噪', '冷灰与暖灯对照'),
    (6, '检方称，瑞安以为自己要和“克里斯汀”赴一场双方同意的成人角色扮演约会。', '约瑟夫的虚构背影坐在普通住宅外的车里，查看一部屏幕不可读的手机，再望向门廊；不出现可读文字或真实地址。', '', ['JOSEPH_BACK'], '车窗外侧缓慢靠近，停在肩后视角', '冬日风声、车内轻微底噪', '冷蓝灰'),
    (6, '检方称，对方叫他带刀；他以为这是约定情境的一部分。', '约瑟夫的虚构背影在家中把一只普通随身包放到门边，手机屏幕不可读；不出现刀具、武器或任何可读文字。', '', ['JOSEPH_BACK'], '从桌面空手机缓慢移到门边的背影与随身包', '室内底噪、拉链轻响', '中性冷灰'),
    (6, '控方称，计划是让瑞安看似闯入者，布伦丹再以自卫解释。', '郊区住宅门廊的远景，一名成年男子走近门口，街边普通轿车停在远处；不展示进入住宅或任何暴力，表现控方所述引诱路径。', '', ['JOSEPH_BACK'], '街角长焦缓慢推近门廊', '冬日风声、远处车流', '冷蓝灰'),
    (6, '朱莉安娜作证：她说要带女儿去动物园，实际在附近车里等候。', '清晨的弗吉尼亚郊区支路，一辆普通轿车停在树荫下；成年女性坐在驾驶座向街口观察，后座只见空儿童座椅和小背包，孩子不入镜，车身无品牌标识。', '', ['JULIANA_SIDE'], '从车外后侧缓慢靠近，保持女性侧脸与后座同框', '冬日风声、远处汽车声', '冷蓝灰'),
    (6, '她作证称，约瑟夫一到，便打给在麦当劳等候的布伦丹。', '无标识快餐店停车场，一名成年男子独自在普通轿车内等候；他低头看屏幕不可读的手机，再抬头观察入口，不出现店名、品牌或文字。', '', ['BRENDAN_SIDE'], '挡风玻璃外缓慢推近男子侧影与手机', '停车场环境声、手机轻微振动', '阴天冷灰'),
    (6, '她作证称，布伦丹回家后，两人把女儿留在地下室，再上楼。', '普通住宅的地下室楼梯口，两名成年人从背后经过，把儿童背包留在楼梯下方，确认孩子留在室内后转身上楼；孩子不露脸、不呈现危险。', '', ['BRENDAN_SIDE', 'JULIANA_SIDE'], '从楼梯下方平稳跟拍两人转身上楼', '轻脚步声、家中环境底噪', '冷暖克制'),
    (6, '警方调查十九个月；朱莉安娜先被捕，布伦丹二零二四年被起诉。', '通用调查办公室内，两名便装调查员对照无字文件夹讨论，桌边检察官安静聆听；不出现徽章、可读文字或真实机构标识。', '', ['DETECTIVE_SIDE', 'PROSECUTOR_SIDE'], '从无字文件夹平稳横移至三人侧影', '纸页轻响、室内底噪', '冷灰'),
    (6, '二零二四年十月，朱莉安娜认过失杀人罪，并同意配合作证。', '通用法院认罪听证中，成年女性被告站在辩护律师旁，女法官在高处听取答辩；桌上无字文件，不出现徽章、真实法庭标识或囚服。', '', ['JULIANA_SIDE', 'DEFENSE_SIDE', 'JUDGE_SIDE'], '远景缓慢推近被告与法官', '法庭空调声、纸页声', '中性冷灰'),
    (6, '审判中，她作证称布伦丹不是临时救妻，而是按计划行动。', '通用法庭证人席，一名成年女性正在作证，桌上只有无字文件；检辩席虚化，表现庭审证词而非案发现场，不出现徽章或真实标识。', '', ['JULIANA_SIDE', 'JUDGE_SIDE'], '侧面中景缓慢推进到证人席', '法庭空调声、纸页声', '冷灰'),
    (6, '她还作证称，两人把现场布置成瑞安袭击妻子的样子。', '通用法庭证人席，成年女性互惠生虚构演员克制作证，检方律师在侧聆听；不出现可读文件、徽章或真实标识。', '', ['JULIANA_SIDE', 'PROSECUTOR_SIDE'], '正侧面中景缓慢推近，主体保持自然', '法庭底噪、翻页声', '中性冷灰'),
    (6, '布伦丹作证称，回家后才发现妻子遇险；他称开枪是为保护她。', '通用法庭上，成年男性被告在证人席克制陈述，律师坐在一旁，陪审席虚化；不出现枪械、伤害、可读文件或真实法庭标识。', '', ['BRENDAN_SIDE', 'DEFENSE_SIDE'], '侧面中景缓慢推近被告证人席', '法庭底噪、纸页声', '中性冷灰'),
    (6, '他承认婚外情，却否认与朱莉安娜预谋杀人。', '通用法庭内，成年男性被告在证人席陈述，检方与辩方分坐两侧；镜头停留在克制的庭审交流，不出现文字或真实标识。', '', ['BRENDAN_SIDE', 'PROSECUTOR_SIDE', 'DEFENSE_SIDE'], '平稳横移，依次带过被告与双方律师', '法庭混响、翻页声', '冷暖对照'),
    (6, '辩方质疑朱莉安娜的合作证词，也质疑警方调查。', '通用法庭内，辩护律师站立质询证人席上的成年女性，检察官在另一侧聆听；不出现警徽、真实标识或可读文件。', '', ['DEFENSE_SIDE', 'JULIANA_SIDE', 'PROSECUTOR_SIDE'], '从辩护桌平稳横移至证人席', '法庭混响、纸页声', '冷灰与暖木色'),
    (6, '案发时，夫妇年幼的女儿也在家；检方另控危害儿童罪。', '通用法庭内，检察官在女法官面前陈述，辩护席安静聆听，桌上只有无字文件；不出现孩子、真实标识或可读文字。', '', ['PROSECUTOR_SIDE', 'JUDGE_SIDE', 'DEFENSE_SIDE'], '从辩护席侧面缓慢推近法官与检察官', '法庭空调声、纸页轻响', '冷灰与暖木色'),
    (6, '二零二六年二月二日，陪审团裁定两项加重谋杀及危害儿童罪成立。', '通用法庭中景，女法官宣读裁决，陪审席坐着多名成年人，男被告站在辩护桌旁；无真实法院标志、无可读文件文字。', '', ['JUDGE_SIDE', 'BRENDAN_SIDE', 'DEFENSE_SIDE'], '从陪审席后方缓慢推向法官与被告', '法庭空调声、纸页翻动', '深木色与冷光'),
    (6, '二零二六年二月十三日，朱莉安娜获刑十年。', '通用法庭判刑场景，成年女性被告坐在辩护桌旁，女法官宣读刑期，律师和旁听席成年人在背景中保持安静；无囚服、铁栏或可读文字。', '', ['JULIANA_SIDE', 'JUDGE_SIDE', 'DEFENSE_SIDE'], '侧面中景缓慢推近女性被告与法官', '法庭底噪、纸页声', '中性冷灰'),
    (6, '同年六月五日，布伦丹获无假释终身监禁；检方称约瑟夫是被引来顶罪的陌生人。', '通用法庭判刑场景，成年男性被告在辩护桌前听取无假释终身刑判决，女法官居中，旁听席坐着多名成年人；画面克制，无真实标识或可读文字。', '', ['BRENDAN_SIDE', 'JUDGE_SIDE', 'FAMILY_PAIR'], '从旁听席缓慢横移至被告与法官', '法庭混响、纸页合拢声', '深冷色收束'),
]

# 章节边界（start 秒, end 秒, 章名）。章节按解说节奏切分；章内镜头自动归章。
CHAPTER_BOUNDS = [
    (0, 30, "案发与人物关系"),
    (30, 60, "人物关系与控方所述动机"),
    (60, 90, "假身份如何引来约瑟夫"),
    (90, 120, "案发当日与两种说法"),
    (120, 150, "证词冲突与辩方抗辩"),
    (150, 180, "陪审团裁决与判刑"),
]

SEED_OVERRIDES: dict[int, int] = {
    # 个别镜头人工重新抽样时登记：3: 20261020。
}
AUTO_RETRY_SEEDS_PATH = HERE / "qa" / "auto-retry-seeds.json"

# 钩子大字（白字黑边、居中偏下 MarginV=275、每条严格 2 秒）。已填写本片钩子；
HOOKS = [
    {"id": "H1", "start": 0.0, "end": 2.0, "text": "假约会引出双命案", "style": "big_white_black_outline"},
    {"id": "H2", "start": 20.0, "end": 22.0, "text": "丈夫·妻子·互惠生", "style": "big_white_black_outline"},
    {"id": "H3", "start": 60.0, "end": 62.0, "text": "婚外情与抚养权", "style": "big_white_black_outline"},
    {"id": "H4", "start": 72.0, "end": 74.0, "text": "假账号引来陌生人", "style": "big_white_black_outline"},
    {"id": "H5", "start": 90.0, "end": 92.0, "text": "假约会是嫁祸计划", "style": "big_white_black_outline"},
    {"id": "H6", "start": 150.0, "end": 152.0, "text": "辩方否认预谋", "style": "big_white_black_outline"},
    {"id": "H7", "start": 120.0, "end": 122.0, "text": "两套说法正面冲突", "style": "big_white_black_outline"},
    {"id": "H8", "start": 162.0, "end": 164.0, "text": "陪审团裁定有罪", "style": "big_white_black_outline"},
    {"id": "H9", "start": 174.0, "end": 176.0, "text": "终身监禁不得假释", "style": "big_white_black_outline"},
]

# 金色注释（MarginV=200，只补可核实事实/时间线/术语）。已填写可核实注释；
EXPLAINERS = [
    {"start": 2.1, "end": 4.8, "text": "二零二三年二月二十四日：案发", "color": "gold"},
    {"start": 32.1, "end": 34.8, "text": "关系：丈夫、妻子、家庭互惠生", "color": "gold"},
    {"start": 62.1, "end": 64.8, "text": "控方称：婚外情后计划除掉妻子", "color": "gold"},
    {"start": 74.1, "end": 76.8, "text": "FetLife：成人兴趣社交网站", "color": "gold"},
    {"start": 80.1, "end": 82.8, "text": "约瑟夫以为双方同意，赴成人角色扮演约会", "color": "gold"},
    {"start": 92.1, "end": 94.8, "text": "检方称：假账号用来引诱并嫁祸约瑟夫", "color": "gold"},
    {"start": 146.1, "end": 148.8, "text": "布伦丹：承认婚外情，否认预谋", "color": "gold"},
    {"start": 152.1, "end": 154.8, "text": "辩方：质疑合作证人和警方调查", "color": "gold"},
]

HIGHLIGHT_PHRASES = ["婚外情", "女儿抚养权", "假账号", "替罪羊", "否认预谋", "不得假释"]


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def build() -> dict:
    retry_seeds = json.loads(AUTO_RETRY_SEEDS_PATH.read_text(encoding="utf-8")) if AUTO_RETRY_SEEDS_PATH.is_file() else {}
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
            "seed": SEED_OVERRIDES.get(index, retry_seeds.get(sid, 20260101 + index)),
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
        "end_title": "BANFIELD双尸案",
        "end_subtitle": "维吉尼亚 · 二零二三至二零二六",
        "title_start": 174.6,
        "title_end": 179.5,
        "cover_text": "他称在救妻，陪审团为何判罪",
        "cover_concept": "使用本片已生成视频截图；明确标注 AI 动画情景复原。",
        "publish_title": "丈夫称赶回家救妻，陪审团为何判他双重谋杀？｜Banfield双尸案",
        "hashtags": ["#ChristineBanfield", "#JosephRyan", "#Banfield案", "#真实案件", "#庭审纪实", "#AI动画情景复原"],
        "caption_policy": {
            "regular": "白字黑边，底部居中安全区（MarginV=62），逐镜与旁白逐句同步；关键词金色高亮并放大",
            "hook": "白字黑边，大号字幕，居中偏下（MarginV=275），每条停留2秒，不挡主体",
            "explainer": "金色小字，画面中间偏下（MarginV=200），只补充可核实事实，帮助读者看懂",
            "end_title": "只在最后一镜由后期添加标题文字，AI源片禁止自绘文字",
        },
    }

    fact_check = {
        "status": "官方定罪公告与多家主流庭审/判刑报道交叉核对；未独立取得完整庭审记录，证词逐条归因",
        "as_of": "2026-12-05",
        "legal_note": "布伦丹·班菲尔德于2026-02-02被陪审团裁定有罪；2026-06-05判终身监禁且不得假释。判刑报道刊发日可为6月6日，不能混作定罪日。朱莉安娜·佩雷斯·马加良斯于2024-10-29对约瑟夫之死认manslaughter，2026-02-13判10年。被告在庭审/判刑时仍否认责任；当前如公开后续上诉状态须另行核实。",
        "sources": [
            {"publisher": "Fairfax County Commonwealth's Attorney", "date": "2026-02-02", "url": "https://www.fairfaxcounty.gov/commonwealthattorney/brendan-banfield-convicted-killing-wife-stranger-au-pair-murder", "supports": "陪审团定罪日期、罪名、官方控方理论"},
            {"publisher": "NBC News", "date": "2026-01-29", "url": "https://www.nbcnews.com/news/us-news/brendan-banfield-testifies-au-pair-double-murder-rcna256496", "supports": "布伦丹在庭审中的自我辩护说法；明确为被告证词"},
            {"publisher": "CNN", "date": "2026-06-05", "url": "https://www.cnn.com/2026/06/05/us/brendan-banfield-murders-sentencing-virginia", "supports": "判刑日期、终身监禁且不得假释、家属陈述与被告维持无罪说法"},
            {"publisher": "NBC News", "date": "2026-06-05", "url": "https://www.nbcnews.com/news/us-news/brendan-banfield-double-murder-au-pair-sentence-rcna344137", "supports": "终身监禁判决、被告上诉权、Magalhaes合作证词与判刑"},
            {"publisher": "Fairfax County Commonwealth's Attorney", "date": "2026-02-13", "url": "https://www.fairfaxcounty.gov/commonwealthattorney/sites/commonwealthattorney/files/Assets/press%20releases%20master/JPM%20Sentencing%202.13.26.pdf", "supports": "Magalhaes的manslaughter认罪、合作与十年刑期"},
            {"publisher": "ABC News", "date": "2026-02-02", "url": "https://abcnews.com/US/brendan-banfield-double-murder-trial-verdict-reached-man/story?id=129707348", "supports": "检方所述婚外情动机、Magalhaes证词中的财产/抚养权理由、Banfield否认预谋及陪审团裁决"},
            {"publisher": "CNN", "date": "2026-02-13", "url": "https://www.cnn.com/2026/02/13/us/au-pair-sentencing-brendan-banfield", "supports": "Magalhaes的合作证词、认罪与十年刑期"},
        ],
        "editorial_cautions": [
            "不得把布伦丹‘拼死救妻’说成事实；始终标为其庭上说法，并并置控方指控及陪审团裁决。",
            "2026-02-02是定罪日；2026-06-05是判刑日，部分6月6日报道日期不应混淆。",
            "婚外情、想除掉妻子、财产与抚养权动机，均须归因于检方理论或Magalhaes证词；Banfield否认预谋，不能写成已独立证实的事实。",
            "Ryan是检方所述计划中的受骗目标与替罪羊，不称为旧同伙或知情者；‘灭口’若使用必须说明这是控方的嫁祸理论。",
            "所有真实人物用原创虚构演员式画面，不仿真肖像；幼女不露脸、不呈现受伤或冲突。",
            "不展示暴力过程、遗体、血迹、枪械、露骨性内容或真实网络账号/地址。",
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
            "description": voice.get("description", "等待用户试听并选择普通话旁白音色。"),
            "language": "zh-CN", "target_characters_per_second": 4.2,
            "alignment": "一镜一句，一镜一条TTS与一条字幕；只在确有必要时加速，不慢放",
        },
        "chapters": chapters, "shots": shots,
        "reference_images": ref_images,
        "reference_revision": revision,
        "reference_designs": {
            "characters": ["C01", "C02", "C03", "C04", "C06", "C07", "C08", "C09", "C10"],
            "scenes": [],
            "props": [],
            "note": "九张已批准的人物参考图用于角色一致性；住宅、街道和通用法庭按每镜提示词生成，孩子不露脸也不作为视频角色。",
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
        "二零二三年，Christine Banfield 与 Joseph Ryan 在同一处住宅遇害。丈夫 Brendan Banfield 称自己赶回家救妻；检方指控他与家庭互惠生策划并伪装现场，陪审团于二零二六年二月裁定他多项重罪成立。画面为 AI 动画情景复原，非真实影像；双方说法与判决口径见 FACT_CHECK.md。",
        "", "## 提问读者一句话", "", "当证词彼此矛盾时，你会先看哪类证据？", "",
        "## 话题", "", " ".join(presentation["hashtags"]), "",
        "## 片尾", f"{presentation['end_title']}｜{presentation['end_subtitle']}",
    ]) + "\n"
    (HERE / "抖音发布文案.md").write_text(publish, encoding="utf-8")
    print(f"WROTE {len(shots)} shots / {cursor}s / {len(chapters)} chapters / narration chars={sum(len(s['narration']) for s in shots)}")
    return project


if __name__ == "__main__":
    build()
