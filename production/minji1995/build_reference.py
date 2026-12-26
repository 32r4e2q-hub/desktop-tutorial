#!/usr/bin/env python3
"""第五十期闵记旅馆灭门案参考图生成：38 张（C01–C08 人物 + P01–P30 场景）。

端点（沿用第三十七期实测确认）：
    POST https://apihub.agnes-ai.com/v1/images/generations
    model: agnes-image-2.5-flash
    人物竖版 1024x1792，场景横版 1536x864（16:9）

Agent 沙箱出口封了 apihub，必须在 CI runner 上执行（workflow 的 references 模式）。

    python3 production/minji1995/build_reference.py --plan
    python3 production/minji1995/build_reference.py --generate --batch 1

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

REF_STYLE = "【STYLE】电影级写实动画情景复原，明确标注为非真实历史影像；35mm胶片质感、浅景深、长焦压缩，黑色电影式的冷峻悬疑犯罪纪实氛围；一九九五年中国江南水乡小镇与皖南、上海：青石板路与白墙黛瓦、九十年代小旅馆的木门走廊与登记台、五金铺木柜台、皖南农舍窗下旧木桌与书架、上海旧写字楼玻璃门、物证室金属架与透明封存盒、冷光检验台、地方法院木质法庭与长廊、清晨旅馆门廊；整体压暗（平均亮度约七成以下）、绝不过曝、低饱和，冷青与灰蓝双色打底，暖琥珀光只留给旧书桌记忆与线索特写；胶片颗粒与暗角；真实人体比例与自然皮肤纹理，九十年代发型与衣着，人物均为虚构演员式形象、不还原任何真实人物肖像；每个镜头内部两个动作节拍，真实连续运动（呼吸、眨眼、纸页翻动、浮尘、雨丝、门帘摆动、灯光闪烁），慢推、慢摇、跟背影、过肩、门缝低视角、压抑的倾斜构图，禁止甩镜与无意义旋转；16:9横屏宽银幕，主体置于三分线，底部六分之一留作字幕安全区；场景必须带生活痕迹（旧布鞋、课桌与书包、搪瓷杯、空白登记簿、牛皮纸包、老式挂钟、雨后台阶），同一场景不重复超过两镜；所有文字一律后期烧录，AI源片禁止自绘文字。"
NO_TEXT = "画面中不得出现任何文字、字母、数字、招牌、标牌、标签、水印。"
NO_GORE = ("画面必须干净：不出现伤口、血迹、遗体、尸体、绑缚、绳结、窒息过程、施暴动作、"
           "榔头、铁锤、任何武器、裸露、婴儿或儿童清晰正脸，也不出现电视剧剧照、演员面孔或任何文字。")

CHARACTER_PROMPTS = {
    "ELDER_HANDS": "【C01锚点】老年男性的手与纸页局部：布满皱纹与老年斑，抚过泛黄卷宗、空白证书封皮与旧照片，只见手与纸边，不出现面部",
    "MAN_HANDS": "【C02锚点】中年男性的手与小臂局部：指节粗大，深蓝夹克袖口磨白，停在空抽屉边缘或旧信封旁，只见手与物件，不出现面部",
    "SUSPECT_SILHOUETTE": "【C03锚点】三十岁上下东亚男性的逆光剪影与背影，九十年代深色夹克，只见轮廓与肩线，不出现清晰正脸；虚构演员式形象，不还原任何真实人物肖像",
    "WRITER_BACK": "【C04锚点】中年东亚男性伏案写作的逆光背影与执笔手部局部，旧毛衣与袖口，只见肩线与手，不出现正脸；虚构演员式形象",
    "BUSINESS_BACK": "【C05锚点】中年东亚男性西装背影，拎素色公文包，站在玻璃门与百叶窗光影之间，面孔不可辨；虚构演员式形象",
    "GLOVE_HANDS": "【C06锚点】白色检验手套的双手与洁净托盘、空白谱系图纸局部，动作克制专注，只见手与物，不出现面部",
    "DETECTIVE_BACK": "【C07锚点】老年东亚男性（刑警）的逆光背影，深蓝旧外套，肩背微挺，站在物证架前，只见肩线与一只抚过架沿的手，不出现正脸",
    "CHILD_BACKPACK": "【C08锚点】九十年代洗旧的小学生帆布书包与一本合上的无字课本静物特写，搁在窗台或门廊木凳上，画面中不出现任何儿童或人脸",
}

SCENE_PROMPTS = {
    "P01": "旧书桌台灯下，一份空白的会员证封皮与一叠泛黄卷宗并排，一道苍老的逆光背影停在窗前，面孔不可辨；镜头长焦缓慢前推，微升格",
    "P02": "九十年代江南小镇街巷：青石板路与白墙黛瓦，老旅馆木门半掩，傍晚薄雾里一辆自行车缓缓驶过，窗内透出暖灯；镜头低角度缓慢横移",
    "P03": "老旅馆二楼走廊：两扇木门半掩，走廊尽头一盏灯忽明忽暗，地上散落一只旧布鞋与一页空白登记纸，画面中无人；镜头门缝低视角缓推",
    "P04": "二楼窗台上的静物特写：一只洗旧的小书包与合上的无字课本，旁边是半杯冷茶与一件叠好的外套，窗外天光惨白；镜头微距横移",
    "P05": "昏暗桌面与拉开的空抽屉：几枚旧硬币与一枚素圈戒指轮廓静静躺着，一双粗指节的手停在抽屉边缘没有触碰；镜头俯拍极缓推近",
    "P06": "清晨小学门口空荡的自行车棚与通向老旅馆的石板路，晨雾里一个背书包的少年背影渐远，只见背影、不出现正脸；镜头长焦缓摇",
    "P07": "旅馆登记台上一页空白登记簿与两支圆珠笔，台灯下两道模糊的逆光肩线在柜台前停留，面孔不可辨；镜头过肩浅景深",
    "P08": "九十年代小镇五金铺的木柜台：一只牛皮纸包与一卷素绳被推到柜台边，老板背身转身整理货架，不展示任何金属器具；镜头低角度缓推",
    "P09": "空荡的旅馆前厅与老式挂钟，墙上空白无字的告示栏，玻璃门映出模糊街影，画面中无人；镜头固定长镜后极缓推近",
    "P10": "入夜后的小镇巷口：一扇扇木门相继合拢，檐下灯泡昏黄，雨后石板映出微光，行人背影匆匆；镜头手持缓摇后定格",
    "P11": "皖南农舍窗下的旧木桌：一叠稿纸与一盏老式台灯，一个中年男性的逆光背影伏案书写，只见肩线与执笔的手；镜头侧光缓推",
    "P12": "旧书架与桌面上一排素色书脊（全部无可读文字），一双布满老年斑的手把新印的纸页轻轻码齐，窗外日光斜照浮尘；镜头俯拍缓推",
    "P13": "一张空白的证书封皮与淡淡烫金压痕（无可读文字）搁在木桌上，一束侧光掠过纸面，一双老手停在边缘；镜头微距缓推",
    "P14": "上海旧写字楼的玻璃门与百叶窗光影：一道西装背影走进电梯间，手中拎着素色公文包，面孔不可辨；镜头长焦缓慢前推",
    "P15": "两张旧木椅分置长桌两端，窗外的雨把玻璃模糊，桌上一部老式电话静默，画面中无人；镜头固定长镜缓拉",
    "P16": "物证室的金属架与一排透明物证盒（全部无字标签），一束冷白顶光落在几只素色纸封袋上，空气浮尘缓动；镜头缓慢前推",
    "P17": "检验台灯下，戴着白色手套的双手用镊子把几枚烟蒂轮廓放入洁净托盘，只见手与物，不出现面部；镜头微距横移",
    "P18": "冷光下的检验台与一叠空白谱系图（无可读文字），一支笔沿虚线缓缓划过，窗玻璃映出模糊人影；镜头俯拍缓推",
    "P19": "清晨的皖南县城小区楼下：一辆警车停在树荫里，单元门轻轻合上，斑驳树影掠过墙面，无人正脸；镜头长焦固定",
    "P20": "黎明前的住宅楼道：一盏声控灯亮起，一道逆光背影在门边停住，走廊尽头空无一人，面孔不可辨；镜头门内低视角缓推",
    "P21": "旧法典书脊与摊开的空白法条页（无可读文字），一束高窗光斜切在纸面，一只手停在页边没有翻动；镜头俯拍缓推",
    "P22": "庄重的会议室长桌与一叠装订卷宗（无可读文字），百叶窗光影缓慢移过桌面，画面中无人；镜头侧面缓慢前推",
    "P23": "旧法庭高背椅、长桌与静置的法槌，百叶窗把光切成横条，两道逆光背影分坐两侧，面孔不可辨；镜头侧面缓推",
    "P24": "法庭桌面上两只素色证书封皮（无可读文字）与一叠卷宗并排，一束冷光落在纸缘，一只手停在证书旁；镜头微距横移",
    "P25": "法院走廊尽头厚重的木门缓缓合拢，一束高窗冷光收窄成细线，长椅上留着一份合拢的卷宗，画面中无人；镜头长焦缓拉",
    "P26": "旧放映室里一台老式放映机与空白银幕的轮廓，光束里浮尘缓缓流动，画面中不出现任何剧照或人物；镜头缓慢后拉",
    "P27": "桌上一份摊开的空白剧本与一叠泛黄卷宗并排，纸页全部无字，一束侧光把两叠纸分成明暗两半；镜头俯拍缓推",
    "P28": "物证室窗边，一位老刑警的逆光背影望着一排封存完好的纸袋，窗外暮色渐暗，一只手轻轻抚过架沿；镜头过肩浅景深缓推，微升格",
    "P29": "清晨的老旅馆门廊，一束光穿过半掩木门落在空荡石板地上，门框边一只旧书包静静靠着，画面渐渐淡出；镜头极缓拉远，微升格",
    "P30": "一张被抚平的旧照片与一叠泛黄信件被一双布满老年斑的手轻轻合拢，窗外天光渐暗，画面渐淡出黑屏；只见手与纸边；镜头极缓拉远后淡出",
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
    ap = argparse.ArgumentParser(description="第五十期闵记旅馆灭门案参考图生成")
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
        print(f"\n共 {len(ALL)} 张（人物 8 + 场景 30）")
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
