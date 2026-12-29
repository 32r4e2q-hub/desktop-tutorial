#!/usr/bin/env python3
"""第五十一期出租车司机许业荣案参考图生成：38 张（C01–C08 人物/意象 + P01–P30 场景）。

端点（沿用第三十七期实测确认）：
    POST https://apihub.agnes-ai.com/v1/images/generations
    model: agnes-image-2.5-flash
    人物竖版 1024x1792，场景横版 1536x864（16:9）

Agent 沙箱出口封了 apihub，必须在 CI runner 上执行（workflow 的 references 模式）。

    python3 production/koh2000/build_reference.py --plan
    python3 production/koh2000/build_reference.py --generate --batch 1

铁律：提示词与 build_story.py 的 STYLE/CHARACTERS/ROWS 逐字一致；禁止任何文字。
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REF = HERE / "reference"
BASE = "https://apihub.agnes-ai.com"
MODEL = "agnes-image-2.5-flash"

REF_STYLE = '【STYLE】电影级写实动画情景复原，明确标注为非真实历史影像；35mm胶片质感、浅景深、长焦压缩，黑色电影式的冷峻悬疑犯罪纪实氛围；二零零零年新加坡热带城市：武吉巴督组屋区与多层停车场、栗树道两侧浓密树林与灌木、出租车车厢与无字车身、法医检验台与物证室、天桥与旧街巷、高等法院木质长廊、清晨住宅楼下与樟宜监狱外墙；整体压暗（平均亮度约七成以下）、绝不过曝、低饱和，冷青与灰蓝双色打底，暖琥珀光只留给清晨送女儿上学的记忆与钥匙线索特写；胶片颗粒与暗角；真实人体比例与自然皮肤纹理，二零零零年东南亚发型与衣着，人物均为虚构演员式形象、不还原任何真实人物肖像；每个镜头内部两个动作节拍，真实连续运动（呼吸、眨眼、纸页翻动、浮尘、热带雨丝、树叶摇动、车灯闪烁），慢推、慢摇、跟背影、过肩、门缝低视角、压抑的倾斜构图，禁止甩镜与无意义旋转；16:9横屏宽银幕，主体置于三分线，底部六分之一留作字幕安全区；场景必须带生活痕迹（湿落叶、空纸杯、带金属环的旧钥匙、空白记录纸、雨后台阶、老式计价器轮廓），同一场景不重复超过两镜；所有文字一律后期烧录，AI源片禁止自绘文字。'
NO_TEXT = "画面中不得出现任何文字、字母、数字、招牌、标牌、标签、水印、车牌号码。"
NO_GORE = ("画面必须干净：不出现伤口、血迹、遗体、尸体、绑缚、手铐、绳结、窒息过程、施暴动作、"
           "刺刀、刀具、枪械、任何武器、裸露、婴儿或儿童清晰正脸，也不出现新闻画面或任何文字。")

CHARACTER_PROMPTS = {
    "C01": '【C01锚点】一把带金属环的旧钥匙静物特写，静静躺在深绿湿落叶与泥土边缘，冷白侧光勾出金属轮廓，只见钥匙与叶边，不出现任何文字、手铐或人物',
    "C02": '【C02锚点】中年东亚男性出租车司机的逆光背影与握方向盘的双手局部，浅色衬衫深色长裤，只见肩线与手，不出现正脸；虚构演员式形象',
    "C03": '【C03锚点】三名成年男性乘客的模糊逆光剪影与肩线，站在出租车旁或车厢后座，只见轮廓、不出现清晰正脸；虚构演员式形象，不还原任何真实人物肖像',
    "C04": '【C04锚点】两名骑自行车的少年远去背影与车轮局部，只见背影与林荫道路，不出现儿童清晰正脸',
    "C05": '【C05锚点】白色检验手套的双手与洁净金属托盘、空白记录纸局部，动作克制专注，只见手与物，不出现面部',
    "C06": '【C06锚点】东亚男性警探的逆光背影与翻动卷宗的手部局部，深蓝衬衫，只见肩线与手，不出现正脸；虚构演员式形象',
    "C07": '【C07锚点】出租车后排与仪表台局部空镜（全部无可读文字、无车牌），方向盘与前座靠背，顶灯微光，画面中无人',
    "C08": '【C08锚点】一件叠好的小学生校服与一张无字旧照片背面静物特写，搁在木质桌角，画面中不出现任何人物面孔与可读文字',
}

SCENE_PROMPTS = {
    'P01': '湿落叶与泥土边缘，一把带金属环的旧钥匙静卧在冷白侧光里，金属边缘反出一缕微光，远处出租车尾灯在雨雾中虚化；镜头微距极缓前推，微升格',
    'P02': '清晨的武吉巴督组屋区连廊与热带树影，旧出租车缓缓驶出楼下，一束晨光斜切过湿润路面，画面中无清晰人脸；镜头长焦缓慢横移',
    'P03': '住宅楼下门廊，一件叠好的小学生校服与无字旧照片背面搁在木凳上，一道中年男性的逆光背影正要转身离开，只见肩线；镜头浅景深缓推，微升格',
    'P04': '午后组屋区路边，出租车靠边停住，三道模糊逆光剪影在车旁停留，只见轮廓与肩线，不出现清晰正脸；镜头过肩浅景深缓推',
    'P05': '栗树道两侧浓密热带树林，路面潮湿空旷，出租车尾灯渐远消失在树影间，枝叶在风中轻晃；镜头长焦缓慢后拉',
    'P06': '林荫道旁灌木边缘，两辆旧自行车斜停在路边，两名少年远去的背影与车轮渐渐清晰，只见背影不出现正脸；镜头低角度缓慢横移',
    'P07': '冷光检验台与一只洁净金属托盘，空白记录纸摊在台面，一双白色手套的手把笔轻轻放下，只见手与纸，画面干净无血；镜头俯拍极缓推近',
    'P08': '检验室高窗光斜切在空白记录纸与一支静置的笔上，窗玻璃映出模糊人影，室内浮尘缓动，画面中无遗体与血迹；镜头侧光微距横移',
    'P09': '物证室金属架与一排无字透明封存盒，一束冷光落在空白标签上，一道警探逆光背影停在架前，只见肩线与一只抚过架沿的手；镜头过肩缓推',
    'P10': '同一把带金属环钥匙的冷光微距特写，落叶与湿土在浅景深里虚化，水珠沿金属环缓缓滑落；镜头极缓推近，微升格',
    'P11': '出租车后排与仪表台空镜，计价器轮廓与后视镜在雨光里静默，所有面板均无可读文字，画面中无人；镜头固定长镜后极缓推近',
    'P12': '多层停车场 D 层空荡车位与水泥柱，远处一盏灯忽明忽暗，一辆无字出租车轮廓停在阴影里，画面中无人；镜头低角度缓慢横移',
    'P13': '停车场出口空荡的坡道与湿地面，一束车灯扫过又熄灭，栏杆缓缓落回，画面中无人；镜头长焦缓摇后定格',
    'P14': '警探办公桌上一叠装订卷宗与空白案卷袋，百叶窗光影缓慢移过纸面，一道逆光背影停在窗前，只见肩线；镜头侧面缓推',
    'P15': '夜色中的天桥轮廓与湿滑台阶，一盏路灯在雨雾里晕开，桥下街灯拉出长影，画面中无人；镜头低角度急缓交替后定格',
    'P16': '天桥栏杆与湿地面上的一只素色旧公文包静物，路灯把影子拉长，画面中不出现遗体、血迹与人物面孔；镜头微距横移',
    'P17': '检验台上一部屏幕熄灭的旧手机轮廓被置于洁净托盘中，一双白色手套的手停在托盘边缘没有触碰，只见手与物；镜头俯拍极缓推近',
    'P18': '黎明前的组屋楼道，一盏声控灯亮起，三道模糊逆光背影分别出现在不同门边，只见轮廓不出现正脸；镜头门内低视角缓推',
    'P19': '物证桌上分两列排开的空白封存盒轮廓与一串素色金属环静物，无可读标签、无约束器具；警探的手停在桌边逐一比对；镜头俯拍缓推',
    'P20': '两只洁净托盘并排，一只盛着与首镜相同的带金属环钥匙，另一只盛着空白比对卡，冷白侧光把两盘分成明暗两半；镜头微距缓推，微升格',
    'P21': '两张素色卷宗并排摊在暗桌上，一张是空白人物轮廓页，一张是空白地点图，一束高窗光斜切过两页纸，画面中无人；镜头俯拍缓推',
    'P22': '夜间街角旧地图与一只空钱包轮廓搁在木桌上，地图无可读文字，一道逆光背影俯身指向空白处，只见肩线与手；镜头过肩浅景深缓推',
    'P23': '雨夜车窗内景，方向盘与前座靠背在路灯下明暗分明，车窗外流动的树影掠过玻璃，画面中无人；镜头缓慢横移，微升格',
    'P24': '高等法院木质长廊与高背椅，百叶窗把光切成横条，三道模糊逆光背影分坐长桌两侧，只见轮廓不出现正脸；镜头侧面缓推',
    'P25': '法院走廊尽头厚重的木门缓缓合拢，一束高窗冷光收窄成细线，长椅上留着一份合拢的卷宗，画面中无人；镜头长焦缓拉',
    'P26': '黎明前樟宜监狱高墙与铁门轮廓，冷白路灯下湿地面映出细长光影，画面中无人；镜头长焦固定后极缓拉远',
    'P27': '清晨住宅楼下门廊，叠好的小学生校服与无字旧照片背面静静搁在木凳上，一束暖晨光落在衣角，画面中无人；镜头浅景深缓推，微升格',
    'P28': '物证室窗边，带金属环的钥匙静静躺在洁净托盘里，暮色渐暗，一道警探逆光背影在窗前转身，只见肩线；镜头过肩缓推，微升格',
    'P29': '清晨空荡的出租车停靠在湿路边，前座靠背上留着一件叠好的浅色衬衫，车窗映出树影与天光，画面中无人；镜头极缓拉远，微升格',
    'P30': '带金属环的钥匙特写被一双布满细纹的手轻轻合拢在掌心，窗外天光渐暗，画面渐淡出黑屏；只见手与钥匙，不出现面部；镜头极缓拉远后淡出',
}

ALL = {**CHARACTER_PROMPTS, **SCENE_PROMPTS}

def build_prompt(asset_id: str) -> str:
    aspect = "竖版9:16人物肖像构图" if asset_id.startswith("C") else "16:9横版场景构图"
    return f"{ALL[asset_id]}。{aspect}。{REF_STYLE}{NO_TEXT}{NO_GORE}"


def api(path: str, key: str, payload: dict | None = None, method: str = "POST") -> tuple[int, dict | str]:
    data = json.dumps(payload).encode() if payload else None
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={"Authorization": f"Bearer {key}",
                                          "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            raw = r.read().decode("utf-8", "replace")
            try:
                return r.status, json.loads(raw)
            except ValueError:
                return r.status, raw
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001
        return 0, f"{type(e).__name__}: {e}"


def generate_one(asset_id: str, key: str) -> bytes:
    size = "1024x1792" if asset_id.startswith("C") else "1536x864"
    payload = {"model": MODEL, "prompt": build_prompt(asset_id), "n": 1, "size": size}
    code, body = api("/v1/images/generations", key, payload)
    if code != 200 or not isinstance(body, dict):
        raise RuntimeError(f"HTTP {code}: {str(body)[:300]}")
    item = (body.get("data") or [{}])[0]
    if item.get("b64_json"):
        return base64.b64decode(item["b64_json"])
    url = item.get("url")
    if not url:
        raise RuntimeError(f"响应里既无 b64 也无 url: {str(body)[:300]}")
    with urllib.request.urlopen(url, timeout=180) as r:
        return r.read()


def main() -> int:
    ap = argparse.ArgumentParser(description="第五十一期出租车司机许业荣案参考图生成")
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--generate", action="store_true")
    ap.add_argument("--batch", type=int, default=0)
    ap.add_argument("--only", default="")
    ap.add_argument("--force", action="store_true",
                    help="重新生成 --only 指定的图，即使文件已存在")
    args = ap.parse_args()

    if args.plan or not args.generate:
        for i in ALL:
            print(f"\n[{i}]\n{build_prompt(i)}")
        print(f"\n共 {len(ALL)} 张（人物/意象 8 + 场景 30）")
        return 0

    key = os.environ.get("AGNES_API_KEY", "").strip()
    if not key:
        raise SystemExit("缺少 AGNES_API_KEY")

    if args.only:
        ids = [x.strip() for x in args.only.split(",") if x.strip() in ALL]
        if not args.force:
            print("NOTE: --only 已指定具体资产，默认按 --force 重画", flush=True)
            args.force = True
    elif args.batch:
        lo = (args.batch - 1) * 10
        ids = list(ALL)[lo:lo + 10]
    else:
        ids = [i for i in ALL if not (REF / f"{i}.png").is_file()]

    REF.mkdir(parents=True, exist_ok=True)
    ok, bad = [], []
    for asset_id in ids:
        dest = REF / f"{asset_id}.png"
        if dest.is_file() and dest.stat().st_size > 30000 and not args.force:
            print(f"SKIP {asset_id}（已存在；要重画请加 --force）", flush=True)
            ok.append(asset_id)
            continue
        try:
            print(f"GEN {asset_id} …", flush=True)
            data = generate_one(asset_id, key)
            if len(data) < 20000:
                raise RuntimeError(f"图片过小 {len(data)} 字节")
            dest.write_bytes(data)
            print(f"  OK {asset_id} {len(data)/1024:.0f} KB sha256={hashlib.sha256(data).hexdigest()[:16]}", flush=True)
            ok.append(asset_id)
        except Exception as exc:  # noqa: BLE001
            print(f"  FAIL {asset_id}: {exc}", flush=True)
            bad.append(asset_id)
        time.sleep(2)

    print(f"\nDONE ok={len(ok)} fail={len(bad)}", flush=True)
    if bad:
        print("失败：" + ",".join(bad), flush=True)
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
