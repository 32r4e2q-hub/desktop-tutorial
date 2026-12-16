#!/usr/bin/env python3
"""坡州电锯案三分钟纪录式情景复原；唯一内容源，先按公开事实制作。"""
from __future__ import annotations
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
TITLE="坡州电锯案：一场约见，三十年刑期"
BRANCH="arena/315d3a6a-desktop-tutorial"
FILM_NAME="坡州电锯案_一场约见，三十年刑期_三分钟_带声音.mp4"

# 第三十五期视觉规格：1920x1080 / 24fps / 180秒 / 30镜×6秒；冷蓝灰、低饱和、
# 35mm颗粒与浅景深、单侧光、真实生活痕迹、写实虚构人物、底部字幕安全区。
# 只借用抽象制作特征；不复用参考片或抖音短视频的画面、声音、人物造型或素材。
STYLE=(
 "【STYLE】电影级写实3D动画情景重现，韩国京畿道坡州与仁川南洞工业区，2014年前后的城市与工业边缘；"
 "克制冷峻的犯罪纪实质感，35mm细颗粒、浅景深、长焦压缩，低饱和冷蓝灰底色，平均亮度偏暗但保留暗部细节，"
 "不过曝，暖黄只用于室内台灯和人物回忆；真实人体比例与自然皮肤纹理，人物均为虚构演员式形象，"
 "受害者只出现背影、手部或远景，不生成可辨认正脸；嫌疑人只用背影/侧影，不对应真实肖像；"
 "90年代末至2014年韩国街区、普通公寓、汽车旅馆走廊、工业区巷道与朴素办公室，场景有使用痕迹、墙面轻微旧化、"
 "潮湿地面、旧灯具、线缆与无字文件夹；每镜两个连贯动作节拍，脚步、雨丝、呼吸、灯光等有真实微动；"
 "慢推、慢摇、跟背影，不甩镜；16:9横屏，人物置于三分线，底部六分之一留字幕安全区；所有文字由后期烧录，"
 "AI源片不得生成可读文字；常驻免责声明由后期添加。"
)
NEGATIVE=(
 "【NEGATIVE】卡通，动漫，夸张表情，网红脸，真实人物肖像，真实姓名，可读文字，字幕，水印，标牌，"
 "过曝，过饱和，强烈韩剧滤镜，血腥，伤口，血液，遗体，尸体，肢解画面，行凶过程，武器使用特写，"
 "性行为，性化服装，羞辱受害者，精神疾病标签，畸形手指，多余肢体，脸部崩坏，低清晰度，画面闪烁，"
 "风格突变，竖屏，黑边，拼版，静态图加推拉，幻灯片，误导性新闻字幕。"
)

CHARACTERS={
 "VICTIM_BACK":"【C01锚点】虚构的五十岁韩国男性普通市民，中等身材，短黑发略有灰白，朴素深色外套与衬衫；只拍背影、手部或远景，不出现可辨识正脸，不还原真实受害者。",
 "SUSPECT_BACK":"【C02锚点】虚构的三十多岁韩国女性，普通身材，深色外套、低调发型；仅背影或不可辨侧影，不性感化、不还原真实嫌疑人肖像，不强调外貌。",
 "DETECTIVE":"【C03锚点】虚构的四十岁韩国男性刑警，短发、普通面容、深色便装外套，神情专注克制；侧脸或背影为主，不对应真实警员。",
 "REPORTER":"【C04锚点】虚构的三十多岁韩国电视调查记者，朴素深色衬衫，短发，侧脸或背影，桌前查看纸本资料，不还原真实媒体人。",
}
CHARACTER_SEEDS={"VICTIM_BACK":20140501,"SUSPECT_BACK":20140502,"DETECTIVE":20140503,"REPORTER":20140504}
CHARACTER_REFERENCE_IDS={"VICTIM_BACK":"C01","SUSPECT_BACK":"C02","DETECTIVE":"C03","REPORTER":"C04"}

# duration, narration, visual beat, design refs, character roles, camera, sound, grade
ROWS=[
 (6,"二零一四年，一只行李箱，让坡州命案进入公众视线。","仁川南洞工业区附近的窄巷，清晨雾气未散，墙边有一只封闭旧旅行箱；工人从画面远处停步，举手拨打电话；完全不展示箱内或遗体。","P01+P02",[],"低机位缓推","远处货车、电话按键、潮湿巷道回声","冷蓝灰、低饱和、局部路灯暖点"),
 (6,"五月三十一日早晨，警方接到工业区巷道的报警。","清晨厂区外巷，工人背影从安全距离指向地面，警车灯光在湿墙上反射；镜头贴地横移，只拍封闭箱体和警戒线外的鞋步。","P01+C03",["DETECTIVE"],"贴地横移","远处机器低鸣、警笛渐近","阴天冷灰、暗部留细节"),
 (6,"最初，死者身份与年龄都还没有确认。","警局临时工作桌上放着无字物证袋、空白记录夹和指纹卡轮廓；戴手套的调查员翻看文件；不展示敏感生物材料。","P07+P15+C03",["DETECTIVE"],"桌面俯拍后缓推","纸张翻动、铅笔轻敲","冷绿荧光灯、不过曝"),
 (6,"指纹核对后，警方确认受害者是一名五十岁男子。","指纹比对设备旁，调查员把两张无可读信息的卡片并排，停顿后合上档案；镜头落在空白姓名栏，不生成文字。","P07+C03",["DETECTIVE"],"微距缓推","扫描器轻响、纸夹合拢","冷蓝灰、侧光"),
 (6,"他几天前失联；发现地点与坡州案发地相隔两座城。","桌上展开无标注的京畿道示意地图，手指从坡州缓慢移向仁川；镜头俯拍跟随，不出现错误地名或道路文字。","P14+P07",[],"俯拍横移","纸地图摩擦声、低沉环境音","冷灰底色、暖色仅作路线点光"),
 (6,"警方后来确认，他的家人前一天已经报了失联。","普通韩国公寓客厅，家属只以背影坐在桌边，墙钟走动，电话无人接听；不展示真实家庭或私人照片。","P03+C01",["VICTIM_BACK"],"过肩缓推","挂钟、电话振铃后停止","室内暖灯与窗外冷光"),
 (6,"时间回到五月二十六日，一次网络聊天促成见面。","2014年前后的手机轮廓置于桌面，屏幕保持模糊无字；一只手放下手机，窗外阴雨；镜头由屏幕反射移到背影。","P03+P15",[],"侧向缓摇","雨声、手机轻振","低饱和冷蓝，屏幕不过亮"),
 (6,"受害者与一名三十多岁女子，在坡州一间旅馆碰面。","坡州郊区汽车旅馆外观，雨后停车位；两名虚构人物隔着距离从画面两侧进入，只拍远景与背影，不表现亲密或冲突。","P04+C01+C02",["VICTIM_BACK","SUSPECT_BACK"],"长焦缓推","雨滴、远处车辆驶过","冷蓝灰，门廊微暖"),
 (6,"会面之后发生的事，警方通过证据与监控逐步还原。","空置旅馆走廊，走廊灯一盏接一盏亮起；镜头缓慢推进到关闭的房门，门不打开，不出现室内犯罪场面。","P05",[],"稳定器缓推","空调低鸣、脚步回声","冷白灯与深色阴影"),
 (6,"警方调看沿线监控，开始追查离开旅馆的车辆。","旧式监控工作台，屏幕只显示抽象灰阶街景与车辆轮廓，不显示可读时间戳、车牌或真实影像；调查员按下暂停键。","P06+C03",["DETECTIVE"],"过肩推近","录像机按键、静电轻响","冷灰、低照度"),
 (6,"五月三十一日发现遗体后，调查方向迅速收拢。","调查室里数名虚构警员围着无字地图，桌上摆着车道草图与照片背面；镜头从门口缓慢移入，避免真实证物特写。","P07+C03",["DETECTIVE"],"门口缓移","椅子轻响、低声讨论","冷绿灯、压低高光"),
 (6,"警方把一辆车与弃置现场周边的监控画面对上。","分屏式监控感构图但不是拼版：单一宽画面中，一台旧显示器播放模糊车辆侧影，调查员在纸上圈出轮廓，不出现车牌。","P06+C03",["DETECTIVE"],"缓慢横移","笔划纸声、显示器嗡鸣","冷蓝、对比克制"),
 (6,"六月一日，一名三十多岁女子被捕，案件转入正式侦办。","公寓楼外的清晨，制服警员与虚构女性背影从门口走向停靠车辆；不出现手铐或正脸，不表现逮捕冲突。","P10+C02+C03",["SUSPECT_BACK","DETECTIVE"],"远景跟拍","车门轻合、清晨鸟声","冷灰晨光"),
 (6,"警方进一步查到，案后有人使用受害者信用卡购物。","首饰店柜台只呈现玻璃柜、无字收据与刷卡终端；一只手递卡，店员手停在键盘上；不展示购买金额文字。","P08+C02",["SUSPECT_BACK"],"柜台侧拍缓推","刷卡提示音、店内钟声","冷色店光，金属只微微反光"),
 (6,"这让调查人员把金钱因素，列入案件动机判断。","警局桌面，信用卡消费凭据以模糊无字纸张表示，旁边是时间线与两座城市的地图；调查员把材料放在一起。","P07+P14+C03",["DETECTIVE"],"俯拍合拢","纸张叠放声","冷蓝灰、聚焦桌面"),
 (6,"女子称自己遭到强迫，行为是为了自卫。","调查室隔着磨砂玻璃拍摄一名女子背影坐下，桌上有水杯与关闭的录音设备；不出现逼问、冲突或可读笔录。","P10+C02",["SUSPECT_BACK"],"静稳侧拍","室内时钟、空调声","冷灰、柔和顶灯"),
 (6,"一审法院说，这一说法没有证据支持，因此不予采纳。","空荡法庭，法官席保持空白，律师席只见文件夹和一只合上的钢笔；镜头从木桌缓慢升向空座。","P12",[],"缓慢升镜","纸页轻响、空间混响","庄严冷调、木色压低饱和"),
 (6,"判决报道记载，警方认为她把遗体弃置在两处。","无字地图上标出坡州与仁川两个点，画面只用光点连接；不展示抛弃过程或遗体，镜头保持抽象。","P14",[],"地图俯拍轻推","低频脉冲、纸张摩擦","冷蓝灰、两点柔和暖光"),
 (6,"影片不重现现场，仅以封存物证表现调查。","一张干净的证物桌上摆着封闭纸盒、空白标签与手套；物件不展示使用方式，调查员在远处记录。","P07+P09+C03",["DETECTIVE"],"桌面平移","手套摩擦、铅笔记录","冷白侧光、阴影完整"),
 (6,"庭审中，检方与辩方围绕调查证据展开争辩。","法庭走廊里两组虚构法律人员擦肩而过，手持无字文件夹；镜头顺着走廊向前，不出现真实庭审影像。","P11",[],"长走廊缓推","脚步回声、远处开门声","冷蓝灰、百叶窗光纹"),
 (6,"检方曾在庭审中请求判处无期徒刑。","检察官桌面上合起的卷宗与未标注的计时器，背景是空法庭；镜头从文件侧边缓慢掠过，不生成判决文字。","P12",[],"桌面横移","纸张轻放、法庭空响","沉稳冷色"),
 (6,"二零一五年二月四日，仁川地方法院作出一审判决。","法院外台阶雨停，虚构记者站在远景记录；画面不出现真实媒体标识与新闻字幕，镜头从伞沿推向法院门。","P11+C04",["REPORTER"],"缓推","相机快门远声、雨水滴落","冷灰晨光"),
 (6,"法院判处有期徒刑三十年。","木桌上放置封面无字的判决书，镜头停在法槌旁；以纸张和法庭空间表达法律结论，不生成可读文字。","P12",[],"静稳微推","法槌一声、余音渐弱","冷白侧光"),
 (6,"案件进入最高法院审理，三十年刑期仍待终审确认。","法院走廊尽头，一名虚构律师背影拿着文件夹走向门口；门牌模糊无字；镜头低速跟随。","P11",[],"背影跟拍","脚步声、门轴轻响","冷蓝灰、柔和顶光"),
 (6,"二零一五年八月，最高法院审查上诉理由与原判。","高法院式建筑外立面以局部石柱和台阶呈现，不出现实际法院标识；一名虚构法律人员走过画面边缘。","P13",[],"低角度上摇","风声、城市远噪","冷灰石色"),
 (6,"八月七日，最高法院维持三十年刑期。","空法庭里法槌落下，镜头切到合上的文件夹与窗外静止的雨线；法庭庄严、不夸张。","P12",[],"法槌后缓推","法槌一声、雨声续入","冷白光与深木色"),
 (6,"案名常叫坡州电锯案，但发现地点也包括仁川。","抽象地图再次呈现坡州与仁川两地，路线线条后期图层预留，不让AI绘制文字；镜头从纸面拉远。","P14",[],"俯拍拉远","纸面滑动声","冷蓝灰"),
 (6,"报道提到信用卡消费，动机则按警方判断谨慎表述。","编辑桌前，记者把两份日期不同的报道并排，标题全部朝下、无可读文字；手写校对符号停在空白边栏。","P15+C04",["REPORTER"],"侧拍缓推","铅笔轻划、键盘声","暖台灯点亮纸边"),
 (6,"案件线索进入法庭，最终由法院作出判决。","空的韩国式法庭与走廊交替同一镜内缓慢移焦，最终落到一盏熄灭的台灯；保持留白。","P12",[],"缓慢移焦","室内底噪渐静","冷灰收束、低饱和"),
 (6,"如果只选一条关键证据，你会选什么？评论区聊聊。","桌上无字时间线、监控轮廓和消费凭据整齐摆放；镜头缓慢拉远，留下空白桌面作为片尾字幕空间。","P07+P06",[],"缓慢拉远","轻微纸声后静音","冷蓝灰渐暗，画面留白"),
]

CHAPTER_BOUNDS=[(0,30,"行李箱线索"),(30,60,"失联五天"),(60,90,"监控追查"),(90,120,"证据与主张"),(120,150,"庭审与一审"),(150,180,"终审判决")]
SEED_OVERRIDES={}
# 每句旁白对应事实卡条目，便于剪辑时逐镜核对来源。
FACT_IDS={
 "S01":["F01","F02"],"S02":["F01"],"S03":["F01"],"S04":["F02"],"S05":["F01","F02"],
 "S06":["F03"],"S07":["F02","F04"],"S08":["F02","F04"],"S09":["F02","F03"],"S10":["F03"],
 "S11":["F01"],"S12":["F03"],"S13":["F03"],"S14":["F06"],"S15":["F06"],"S16":["F07"],
 "S17":["F07"],"S18":["F05"],"S19":["F05"],"S20":["F08","F11"],"S21":["F11"],
 "S22":["F08"],"S23":["F08"],"S24":["F08"],"S25":["F09"],"S26":["F09"],
 "S27":["F01","F02"],"S28":["F06"],"S29":["F08","F09"],"S30":["F01","F09"],
}
HOOKS=[
 {"id":"H1","start":0.0,"end":2.0,"text":"一只行李箱","style":"big_white_black_outline"},
 {"id":"H2","start":18.0,"end":20.0,"text":"两座城市","style":"big_white_black_outline"},
 {"id":"H3","start":36.0,"end":38.0,"text":"失联五天","style":"big_white_black_outline"},
 {"id":"H4","start":60.0,"end":62.0,"text":"网络相识","style":"big_white_black_outline"},
 {"id":"H5","start":78.0,"end":80.0,"text":"监控追车","style":"big_white_black_outline"},
 {"id":"H6","start":96.0,"end":98.0,"text":"消费记录","style":"big_white_black_outline"},
 {"id":"H7","start":114.0,"end":116.0,"text":"自卫主张","style":"big_white_black_outline"},
 {"id":"H8","start":132.0,"end":134.0,"text":"三十年刑期","style":"big_white_black_outline"},
 {"id":"H9","start":156.0,"end":158.0,"text":"证据如何说话","style":"big_white_black_outline"},
 {"id":"H10","start":168.0,"end":170.0,"text":"你怎么看？","style":"big_white_black_outline"},
]
EXPLAINERS=[
 {"start":0.0,"end":5.8,"text":"2014年5月·仁川南洞工业区","color":"gold"},
 {"start":31.0,"end":35.8,"text":"警方确认受害者为50岁男子","color":"gold"},
 {"start":121.0,"end":125.8,"text":"2015年2月4日·一审","color":"gold"},
 {"start":151.0,"end":155.8,"text":"2015年8月7日·最高法院","color":"gold"},
]
HIGHLIGHT_PHRASES=["一只行李箱","两座城市","失联五天","监控追车","消费记录","自卫主张","三十年刑期"]

PRESENTATION_TEXTS={
 "end_title":"坡州电锯案",
 "end_subtitle":"2014—2015 · 公开报道与判决记录",
 "cover_text":"一只行李箱\\n牵出两座城市",
 "publish_title":"坡州电锯案：一只行李箱，如何牵出跨城追查？",
 "publish_intro":("2014年韩国坡州发生的一起命案，后来因仁川发现的行李箱进入公众视野。 "
   "警方以监控、购物记录等线索追查；法院最终判处三十年有期徒刑，最高法院维持原判。 "
   "本片仅按公开报道与判决信息复原，不展示暴力过程。AI动画情景重现，非真实影像；来源见FACT_CHECK.md。"),
 "publish_question":"如果你是调查者，会先核对哪一条线索？",
 "hashtags":["#案件解说","#韩国案件","#坡州","#刑事案件","#AI情景重现"],
}

def digest(path:Path)->str:
 h=hashlib.sha256()
 with path.open("rb") as f:
  for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
 return h.hexdigest()

def build()->dict:
 cursor=0.0; shots=[]
 for i,row in enumerate(ROWS,1):
  duration,narration,visual,refs,roles,camera,sound,grade=row
  chapter=next(f"N{idx:02d}" for idx,(lo,hi,_) in enumerate(CHAPTER_BOUNDS,1) if lo<=cursor<hi)
  shots.append({"id":f"S{i:02d}","kind":"agnes","start":cursor,"duration":duration,"seconds":duration,
   "aspect":"16:9","source_size":"720P","narration_id":chapter,"narration":narration,
   "prompt":f"{visual} 真实连续运动贯穿全镜，镜头运镜：{camera}；构图保持16:9横屏，主体置于三分线，底部字幕安全区保持低干扰；不要任何文字、标签、时间戳或招牌。",
   "purpose":visual,"characters":roles,"seed":20140500+i,"camera":camera,"sound_design":sound,
   "color_grade":grade,"reference_ids":refs,"fact_ids":FACT_IDS.get(f"S{i:02d}",[]),"transition_in":"克制的短促电影转场，不改变案件事实",
   "transition_out":"同一场景保留微动，以环境声自然衔接"})
  cursor+=duration
 if len(shots)!=30 or abs(cursor-180)>1e-6: raise AssertionError(f"Expected 30×6s=180s; got {len(shots)} shots / {cursor}s")
 chapters=[]
 for i,(start,end,title) in enumerate(CHAPTER_BOUNDS,1):
  chapters.append({"id":f"N{i:02d}","title":title,"start":start,"duration":end-start,
   "text":"".join(s["narration"] for s in shots if start<=s["start"]<end)})
 approvals_path=HERE/"reference/approvals.json"
 approvals=json.loads(approvals_path.read_text(encoding="utf-8")) if approvals_path.exists() else {"assets":{}}
 refs=[]
 for aid,rec in approvals.get("assets",{}).items():
  path=HERE/rec.get("file","")
  if rec.get("status")=="approved" and path.is_file() and digest(path)==rec.get("sha256"):
   refs.append({"id":aid,**rec})
 revision_path=HERE/"reference/revision.txt"
 revision=revision_path.read_text().strip() if revision_path.exists() else ""
 voice_path=HERE/"audio/voice.json"
 voice=json.loads(voice_path.read_text()) if voice_path.exists() else {}
 design_characters=[
  {"id":"C01","subject":"虚构五十岁韩国男性受害者背影/手部参考，不出现正脸","note":"深色外套，普通市民形象，不还原真实人物"},
  {"id":"C02","subject":"虚构三十多岁韩国女性嫌疑人背影/不可辨侧影","note":"深色外套、非性化、普通身形，不还原真实人物"},
  {"id":"C03","subject":"虚构韩国刑警侧面与背影","note":"四十岁左右、深色便装、无真实警徽"},
  {"id":"C04","subject":"虚构电视调查记者桌前侧影","note":"深色便装、无媒体台标"},
 ]
 design_scenes=[
  ("P01","仁川南洞工业区清晨巷道，封闭旅行箱远景"),("P02","潮湿工业街道，警戒区域远景"),
  ("P03","普通韩国公寓客厅，家属背影"),("P04","坡州郊区汽车旅馆外观，雨后停车位"),
  ("P05","汽车旅馆走廊，关闭房门"),("P06","2014年前后的监控工作台，无可读屏幕"),
  ("P07","警局证物整理桌，空白标签与无字文件夹"),("P08","普通首饰店柜台与刷卡终端"),
  ("P09","五金店货架远景，不呈现工具使用"),("P10","韩国警局走廊与审讯室磨砂玻璃"),
  ("P11","韩国法院外走廊与台阶"),("P12","木质法庭内部，空座与法槌"),
  ("P13","韩国最高法院式建筑局部，不出现可读标识"),("P14","无文字的京畿道示意地图，坡州与仁川两点"),
  ("P15","调查记者的编辑桌与无字资料夹"),
 ]
 project={
  "title":TITLE,"film_name":FILM_NAME,"target_duration":180,"width":1920,"height":1080,"fps":24,
  "model":"agnes-video-2.5-flash","source_size":"720P","branch":BRANCH,"style_prefix":STYLE,"style_rumor_prefix":STYLE,
  "negative_prompt":NEGATIVE,"characters":CHARACTERS,"character_seeds":CHARACTER_SEEDS,
  "character_reference_ids":CHARACTER_REFERENCE_IDS,
  "narration_spec":{"voice_id":voice.get("voice_id","pending_voice_selection"),"description":voice.get("description","to be auditioned; match Episode 35's low, restrained male documentary narration"),"language":"zh-CN","target_characters_per_second":4.2,"alignment":"一镜一句，一镜一条TTS与一条字幕，旁白与镜头等长"},
  "chapters":chapters,"shots":shots,"reference_images":refs,"reference_revision":revision,
  "reference_designs":{"characters":design_characters,"scenes":[{"id":i,"subject":s} for i,s in design_scenes],"props":[],
   "note":"参考片只用于抽象风格参数，不复用任何画面或音频；新人物均为虚构示意，参考图需人工审批后登记SHA-256，再开放Agnes镜头生成。"},
  "presentation":{"onscreen_label":"AI动画情景重现·非真实影像","highlight_phrases":HIGHLIGHT_PHRASES,"hooks":HOOKS,"explainers":EXPLAINERS,
   "end_title":PRESENTATION_TEXTS["end_title"],"end_subtitle":PRESENTATION_TEXTS["end_subtitle"],"title_start":174.6,"title_end":179.5,
   "cover_text":PRESENTATION_TEXTS["cover_text"],"cover_concept":"只用本片已生成画面；不把参考片、抖音视频或真实案发图冒充本片封面。",
   "publish_title":PRESENTATION_TEXTS["publish_title"],"hashtags":PRESENTATION_TEXTS["hashtags"],
   "caption_policy":{"regular":"简体中文字幕，白字黑描边，底部居中安全区；关键词金色高亮，逐镜与旁白同步。",
    "hook":"白字黑边、大号字幕，居中偏下，每条严格2秒。","explainer":"金色小字，只补充可核实时间地点，不超过一行。",
    "end_title":"仅后期烧录，AI源片禁止自绘文字。"}},
  "sfx_only":True,"fact_check":{"status":"verified against contemporaneous Yonhap reports and Korea Times Supreme Court report; see FACT_CHECK.md","as_of":"2026-12-05",
    "legal_note":"Supreme Court upheld 30-year imprisonment on 2015-08-07; do not claim later status beyond sources.",
    "sources":[
     {"publisher":"Yonhap","date":"2014-05-31","url":"https://www.yna.co.kr/view/AKR20140531034500065","supports":"initial discovery date and uncertainty at first response"},
     {"publisher":"Yonhap","date":"2014-06-02","url":"https://www.yna.co.kr/view/AKR20140602144000065","supports":"case date, victim age, suspect arrest, locations, statement and investigation"},
     {"publisher":"Yonhap","date":"2015-02-04","url":"https://www.yna.co.kr/view/AKR20150204121400065","supports":"trial outcome and court rejection of self-defense claim"},
     {"publisher":"Yonhap","date":"2015-08-07","url":"https://www.yna.co.kr/view/AKR20150806157600004","supports":"Supreme Court final sentence"},
     {"publisher":"The Korea Times","date":"2015-08-07","url":"https://www.koreatimes.co.kr/southkorea/20150807/woman-gets-30-years-in-jail-for-murder-and-mutilation","supports":"independent English-language report of final verdict"}],
    "editorial_cautions":["Do not identify victim or suspect beyond roles; published reports use initials/family name.","Never depict violence, body, injury or dismemberment.","Distinguish the suspect's self-defense claim from the court's finding; do not diagnose mental illness.","Only use approximate suspect age '30多岁' because arrest and final coverage report different ages."]},
  "production_rules":["1920x1080/24fps/180秒，30镜×6秒，源片720P后期高质量放大。","无BGM；普通话单人低沉男声待试听选择。",
   "人脸均为虚构演员式形象；受害者仅背影/手部；嫌疑人不做可辨正脸。","全片常驻AI情景重现免责声明；所有文字后期烧录。",
   "每镜一次生成，自动重试关闭；失败先核对任务状态再做选择。","参考图审批未通过前，不调用Agnes生成视频镜头。","交付前完整播放并做画面、字幕、音频及法律事实复核。"]
 }
 (HERE/"story.json").write_text(json.dumps(project,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 lines=[f"# {TITLE}","","横屏三分钟｜1920×1080｜24fps｜180秒｜30镜×6秒｜写实动画情景重现｜无BGM。","",
  "事实来源编号对应 `FACT_CHECK.md`。AI情景重现·非真实影像；受害者不做人像呈现；不展示暴力过程。","",
  "| 镜头/时间 | 旁白 | 画面与运镜 | 参考图 | 事实卡 | 环境声 |","|---|---|---|---|---|---|"]
 for s in shots:
  t=lambda x:f"{int(x)//60:02d}:{int(x)%60:02d}"
  rows=ROWS[int(s['id'][1:])-1]
  lines.append(f"| {s['id']} / {t(s['start'])}–{t(s['start']+6)} | {s['narration']} | {s['purpose']}（{s['camera']}；{s['color_grade']}） | {s['reference_ids']} / {','.join(s['characters']) or '无角色'} | {','.join(s['fact_ids']) or '—'} | {s['sound_design']} |")
 screenplay="\n".join(lines)+"\n"
 (HERE/"screenplay.md").write_text(screenplay,encoding="utf-8")
 (HERE/"抖音脚本.md").write_text(screenplay,encoding="utf-8")
 pub="\n".join([f"# {PRESENTATION_TEXTS['publish_title']}","","## 抖音标题",PRESENTATION_TEXTS["publish_title"],"","## 介绍",PRESENTATION_TEXTS["publish_intro"],"","## 提问",PRESENTATION_TEXTS["publish_question"],"","## 话题"," ".join(PRESENTATION_TEXTS["hashtags"]),"","AI动画情景重现，非真实影像。事实依据见 FACT_CHECK.md。"])+"\n"
 (HERE/"抖音发布文案.md").write_text(pub,encoding="utf-8")
 print(f"WROTE {len(shots)} shots / {cursor}s / {len(chapters)} chapters / narration chars={sum(len(s['narration']) for s in shots)}")
 return project

if __name__=="__main__": build()
