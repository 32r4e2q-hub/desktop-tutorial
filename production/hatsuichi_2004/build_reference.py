#!/usr/bin/env python3
"""第三十七期参考图生成：40 张（C01–C10 人物 + P01–P30 场景）。

端点（2026-12-05 实测确认）：
    POST https://apihub.agnes-ai.com/v1/images/generations
    model: agnes-image-2.5-flash
    人物竖版 1024x1792，场景横版 1536x864（16:9）

Agent 这里跑不通（沙箱出口封了 apihub），必须在 CI runner 上执行。

    python3 production/hatsuichi_2004/build_reference.py --plan
    python3 production/hatsuichi_2004/build_reference.py --generate --batch 1

铁律：每张提示词都带「禁止任何文字」，出现文字就等于视频里会放大成招牌（S27 踩过 4 次）。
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

REF_STYLE = (
    "电影级写实摄影，非真实影像；35mm胶片质感、浅景深、长焦压缩，克制冷峻的犯罪纪实氛围；"
    "2004年广岛县廿日市市与2018年山口县；整体压暗、绝不过曝、低饱和、冷青与暖褐双色打底，"
    "暖光只留给家里的房间与回忆；真实人体比例与自然皮肤纹理（毛孔、法令纹、老年斑）；2004年的发型与衣着；"
    "所有人物均为虚构演员式形象、不还原任何真实人物肖像。"
)
NO_TEXT = "画面中不得出现任何文字、字母、数字、招牌、标牌、标签、水印。"
NO_GORE = ("画面必须干净：不出现伤口、血迹、遗体、器官、刀刃、切割痕迹、"
           "施暴动作、裸露、婴儿或幼童。")

CHARACTER_PROMPTS = {
    # —— 被害人（化名小聪）：只给背影 / 侧影 / 局部，绝不出现正面清晰面孔
    "C01": "17岁东亚女性高中生的背影，齐肩黑发扎成低马尾，浅色短袖衬衫与深色长裤，身形清瘦，"
           "背着一个深色双肩书包，站在住宅区窄巷里，日式民居与碎石地面，中性灰背景，柔和侧光",
    "C02": "同一名17岁东亚女性从背后越过肩膀的视角，只见后脑低马尾、肩线与衣领，"
           "面部完全被头发与身体挡住、不可见，背景是日式住宅走廊，冷青调",
    "C03": "同一名17岁东亚女性的局部：一只搭在榻榻米边的手与旁边的赤脚，浅色衣料的一角，"
           "不出现面部，旧式台扇在画外投下晃动的影子，和室暖褐调",
    "C04": "72岁东亚女性的背影，短发花白，深色家常上衣与松着带子的围裙，背有些驼，"
           "站在厨房水槽前，手背有老年斑与皱纹，日式老厨房，午后斜光，暖褐调",
    "C05": "同一名72岁东亚女性坐在医院走廊长椅上，侧影，身上盖着薄毯，双手交握放在膝上，"
           "目光低垂，冷白荧光与一束顶光，背景虚化",
    "C06": "15岁东亚女性在远处小路上一路奔跑的背影，齐耳短发，浅色T恤与长裤，身形瘦小，"
           "赤脚，身后扬起一点尘土，背景是园艺店门口一排盆栽，午后强光，人物在画面中较小",
    "C07": "50岁东亚男性的侧影，花白短发，深色衬衫，面容消瘦、眼窝深陷，"
           "长期疲惫的神情，脊背挺直，站在法院门口台阶上，阴天冷白，背景虚化",
    "C08": "同一名50岁东亚男性坐在书桌前，侧后方视角，双手交握放在桌上，低头，"
           "只有一盏台灯亮着，窗外是夜里的雨，暖黄对夜蓝",
    "C09": "案发时21岁东亚男性的背影，黑色短发，深色T恤与深色长裤，中等偏壮的体型，"
           "肩部以上被画幅裁切，不出现面部，站在日式住宅的楼梯上，楼梯暗部与门口逆光",
    "C10": "同一名东亚男性的手与小臂局部：指节粗、指甲短，深色短袖袖口，"
           "手停在白色纸面上方，不出现面部，冷白台灯俯照",
}

SCENE_PROMPTS = {
    "P01": "濑户内海边的坡道俯拍：灰瓦白墙的两层民居、电线杆、停着的自行车、"
           "夏末的柏油被晒得发白，远处是海与岛的浅灰轮廓，一片白衬衫晾在阳台被风吹动，画面中空无一人，冷青对暖褐",
    "P02": "日式住宅区的窄巷：碎石地面、水泥围墙、一扇旧木门半开，"
           "院内有拖鞋与一辆自行车，巷内阴影与门口一片亮光形成对比，画面中空无一人，"
           "墙面与门牌全部空白、不挂任何招牌或标识牌",
    "P03": "和室二楼房间：榻榻米、矮桌、旧式台扇在左右摆头、半开的窗帘透进一条白光，"
           "墙上有旧挂历（无任何可读文字），画面中无人，昏暗暖褐与一道冷白",
    "P04": "日式老厨房：水槽里泡着的碗、拧过的抹布、老式电饭锅上冒一点热气、"
           "墙上挂着锅铲，午后斜光从窗子切进来，画面中无人，暖褐色调",
    "P05": "日式住宅的走廊空镜：深色木地板、通向二楼的窄楼梯、"
           "一束光从二楼落下来，灰尘在光柱里浮动，墙边摆着一双拖鞋，画面中无人，冷光柱对暗木色",
    "P06": "狭窄的木楼梯从下往上仰拍：一级级木台阶，尽头的门半开着，逆光从门缝溢出，"
           "楼梯转角处堆着纸箱，画面中无人，暗部极深",
    "P07": "从厨房通向走廊的地面：一块掉在地上的抹布、被碰歪的木椅、"
           "一双布拖鞋急急走开的虚影留在画面边缘，暖褐急转为冷青",
    "P08": "日式住宅的玄关地面：木地板、鞋柜、两双摆着的拖鞋，"
           "光线从敞开的门外斜切进来，地面有一片被逆光压暗的影子，画面中无人，逆光留白",
    "P09": "门廊空镜：布门帘被风掀起一角、墙上挂画被撞歪、地上散落着购物袋与一颗滚出的苹果，"
           "画面中无人，冷青、暗部极深",
    "P10": "住宅区小路：碎石与柏油路面、路边停着的自行车、远处园艺店门口一排盆栽"
           "和一把折叠椅，招牌完全空白无字，画面中无人，午后强光地面反光",
    "P11": "县道旁便利店的停车场：白色停车线、一辆停在角落的旧款小型摩托车（原付）、"
           "被晒得发白的柏油、远处店面的玻璃反光（无可读文字），画面中无人，白热反光与冷阴影",
    "P12": "国道夜景空镜：一排路灯向远处延伸、路肩护栏、远处的车尾灯，"
           "路口信号灯红绿转换，路面反光，画面中无人，钠灯橙对夜蓝",
    "P13": "清晨国道边的公用电话亭：湿的路肩、积水的反光、远处加油站的白棚，"
           "天色刚亮，画面中无人，青灰晨光",
    "P14": "厂区一角：堆叠的钢管、挂在栏杆上的安全帽、地面水洼映着天空，"
           "远处厂房的轮廓，画面中无人，水泥灰对天空白",
    "P15": "旧式黄铜门把的极近特写：表面有磨损与反复握持留下的暗痕，"
           "一束斜光正好落在门把上，背景全部虚化成深色，黄铜暖色在暗里",
    "P16": "工地午后：堆放的建材、脚下的水泥地、一顶安全帽放在砖堆上，"
           "远处塔吊的剪影，画面中无人，水泥灰与强日光",
    "P17": "警务室桌面俯拍：指纹采集的白色卡片、一盒印泥、一支笔、"
           "一盏台灯，纸面上没有任何可读文字与数字，画面中无人，冷白台灯",
    "P18": "鉴定室：一台显示器与键盘侧后方视角，屏幕完全过曝成一片均匀的冷蓝色块，"
           "看不到任何文字、数字或界面元素，桌面散着几份完全空白的纸张，画面中无人，冷蓝全暗",
    "P19": "县警本部门前的台阶与雨棚：清晨的湿地面、一辆停着的白色警车、栏杆的影子，"
           "门楣招牌完全空白无字，画面中无人，青灰晨光",
    "P20": "审讯室空镜：一张金属桌、对墙的一面单向镜、头顶的荧光灯管、"
           "椅背上搭着一件深色外套，画面中无人，冷白偏绿",
    "P21": "日本法庭内：木色旁听席、冷白高窗、审判台上的法槌与卷宗，"
           "所有标牌完全空白，画面中无人，从旁听席最后一排向前的视角，冷白与木褐",
    "P22": "审判席桌面特写：一柄木制法槌、摊开的卷宗（纸面不可读）、"
           "一副老花镜放在纸面上，极浅景深，冷白顶光与深棕木色",
    "P23": "医院走廊空镜：一排长椅、一辆推车、尽头的一扇窗、"
           "地面反光，墙面没有任何标识文字，画面中无人，冷白与一束顶光",
    "P24": "法庭被告席的木质栏杆与地面：木栏、地面的一道接缝、"
           "栏杆后的阴影，画面中无人，木褐与冷白顶光，极浅景深",
    "P25": "法庭旁听席一角：空长椅、扶手、一束从高窗斜切进来的光，"
           "座椅上留着一张被攥皱的纸，画面中无人，冷灰侧光",
    "P26": "日本法院门口：灰色石阶、雨棚、一块完全空白的公告板，"
           "地面有雨后的湿痕，画面中无人，阴天冷白",
    "P27": "深夜书房：一台旧电脑的显示器背对镜头、只见灰黑色机身背面与线缆，"
           "屏幕上不出现画面，一本摊开的笔记本完全空白、一支笔，"
           "一盏台灯照亮桌面一隅，窗外是雨夜的窗玻璃，画面中无人，暖黄台灯对夜蓝",
    "P28": "法院档案室：一排排灰色档案盒整齐推到顶、金属架、"
           "所有标签完全空白无字，画面中无人，灰与冷白荧光",
    "P29": "夏末的坡道空镜：与傍晚的同一处住宅区坡道，灰瓦民居与电线杆，"
           "晾衣绳上已经没有衣服只剩两个空夹子，画面中无人，黄昏暖橙对蓝影",
    "P30": "夜里的日式民居外窗：窗内亮着暖黄的灯，窗帘后有一个人的轮廓剪影，"
           "窗外是暗蓝的夜与邻家的瓦顶，画面中无人，暖窗对夜蓝",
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
    ap = argparse.ArgumentParser(description="第三十六期参考图生成")
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--generate", action="store_true")
    ap.add_argument("--batch", type=int, default=0)
    ap.add_argument("--only", default="")
    ap.add_argument("--force", action="store_true",
                    help="重新生成 --only 指定的图，即使文件已存在（审片不满意时用）")
    args = ap.parse_args()

    if args.plan or not args.generate:
        for i in ALL:
            print(f"\n[{i}]\n{build_prompt(i)}")
        print(f"\n共 {len(ALL)} 张（人物 10 + 场景 30）")
        return 0

    key = os.environ.get("AGNES_API_KEY", "").strip()
    if not key:
        raise SystemExit("缺少 AGNES_API_KEY")

    if args.only:
        ids = [x.strip() for x in args.only.split(",") if x.strip() in ALL]
        # --only 显式点名就是要重画这三五张，默认即 --force。
        # 2026-12-06 事故：--only 指到已存在的图时被 SKIP，run 绿但图没换。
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
