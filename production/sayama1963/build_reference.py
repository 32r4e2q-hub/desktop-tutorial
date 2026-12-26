#!/usr/bin/env python3
"""狭山事件参考图生成：38 张（C01–C08 人物 + P01–P30 场景）。

端点（沿用第三十七期实测确认）：
    POST https://apihub.agnes-ai.com/v1/images/generations
    model: agnes-image-2.5-flash
    人物竖版 1024x1792，场景横版 1536x864（16:9）

Agent 沙箱出口封了 apihub，必须在 CI runner 上执行（workflow 的 references 模式）。

    python3 production/sayama1963/build_reference.py --plan
    python3 production/sayama1963/build_reference.py --generate --batch 1

铁律：每张提示词都带「禁止任何文字」，出现文字就等于视频里会放大成招牌。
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
    "电影级写实动画情景复原，非真实历史影像；35mm胶片质感、浅景深、长焦压缩，"
    "黑色电影式冷峻悬疑的犯罪纪实氛围；一九六三年日本昭和埼玉县狭山市：农家木造玄关与纸拉门、"
    "放学土路与稻田、茶田与麦田之间的田埂、乡村警察局与留置室、养猪场木栅、"
    "地裁法庭与木制长椅、监狱走廊与旧档案桌、阴翳的杂木林；"
    "整体压暗、绝不过曝、低饱和，冷青与灰蓝打底，暖琥珀光只留给生日记忆与线索特写；"
    "胶片颗粒与暗角；真实人体比例与自然皮肤纹理，昭和三十年代的发型与衣着；"
    "所有人物均为虚构演员式形象、不还原任何真实人物肖像，受害人与关联人只给背影/侧脸/局部、不出现清晰正脸。"
)
NO_TEXT = "画面中不得出现任何文字、字母、数字、招牌、标牌、标签、水印。"
NO_GORE = ("画面必须干净：不出现伤口、血迹、遗体、尸体、绑缚、绳结、窒息过程、施暴动作、"
           "武器、裸露、婴儿或幼童清晰正脸，也不出现任何动画角色形象。")

CHARACTER_PROMPTS = {
    "C01": '【C01锚点】十六岁东亚女学生的背影，昭和年代深色水手服与百褶裙，低马尾，背着洗旧的帆布书包，身形清瘦，站在土路或木造玄关；只见背影与肩线，不出现正脸',
    "C02": '【C02锚点】同一名女生的侧脸与肩线，细框眼镜，面部处于阴影中（不清晰可辨），低头翻书的姿态，纸拉门透出暖光',
    "C03": '【C03锚点】同一名女生的手与小臂局部：握着钢笔或书包背带，袖口素净磨白；只见手与物件，不出现面部',
    "C04": '【C04锚点】五十岁上下东亚男性（父亲）的侧影与背影，深蓝劳动夹克，肩背微驼、长期疲惫，攥着旧信封或照片站在门廊与走廊',
    "C05": '【C05锚点】同一名男性的手与小臂局部：指节粗大，攥着白色信封、车票或泛黄照片，深蓝夹克袖口；只见手，不出现面部',
    "C06": '【C06锚点】二十四岁东亚男性的逆光剪影与背影，旧工装与农场帽，只见轮廓与肩线，不出现清晰正脸；虚构演员式形象，不还原任何真实人物肖像',
    "C07": '【C07锚点】二十岁上下东亚女性（姐姐）的背影与侧影，素色家居外褂，站在夜色中的门廊或街角，不出现清晰正脸',
    "C08": '【C08锚点】老年男性的手与纸页局部：布满皱纹与老年斑，抚过泛黄旧照片与一叠信件，只见手与纸边，不出现面部',
}

SCENE_PROMPTS = {
    "P01": '空荡的旧法庭走廊：一束高窗冷光切在长椅与木门上，一份空白卷宗被轻轻合拢，一道苍老的逆光背影停在门框尽头，面孔不可辨',
    "P02": '昭和三十年代的狭山市郊：低矮木屋、稻田与远处的茶山，傍晚薄雾里一辆自行车缓缓驶过土路，纸拉门透出暖灯',
    "P03": '木造玄关：一双布鞋跨过门槛，洗旧的帆布书包搭在肩头，门外土路上一个女学生背影渐远，只见背影与肩线',
    "P04": '玄关地板上放着一只白色信封与一张学生证（纸面无可读文字），一双粗指节的手停在信封旁，纸角被穿堂风微微掀起',
    "P05": '深夜屋外的路灯下：一名年轻女性的背影攥着素色纸包站在门廊，不远处灌木丛里有模糊人影一闪，随即没入黑暗，面孔不可辨',
    "P06": '清晨的茶田与麦田之间：一条窄窄的土埂，枯草被露水压弯，远处几名警察的模糊背影守住田口，画面不展示田埂尽头与任何人体',
    "P07": '田埂旁的物证特写：一只洗旧的帆布书包带与一块素色手帕被放进纸袋，纸袋口无可读文字，周围是湿泥与茶树叶；只见物件与一只手',
    "P08": '乡村警局的桌灯下：几张空白检验表格与物证封袋（均无可读文字）摊开，一支钢笔搁在纸边，一只手按住页角',
    "P09": '清晨雾气里的养猪场木栅：泥地上一串模糊足迹通向栅门，木栏后空无一人，一只警犬的侧影停在足迹尽头',
    "P10": '昏暗的农家檐下：一盏晃动的灯泡与空荡的木凳，雨丝斜落，门帘被风掀起又落下，画面中无人',
    "P11": '养猪场外的小路：两排低矮木屋与猪圈围墙，几名工人的逆光背影扛着饲料袋走过，面孔不可辨',
    "P12": '乡村警局的一张长桌：厚厚一叠空白纸页与几支铅笔（纸面无可读文字），一双粗指节的手把纸页一张张翻过',
    "P13": '警局门口的石阶：一名年轻男性的逆光背影被夹在两名制服剪影之间缓步走入，戴着旧农场帽，面孔不可辨',
    "P14": '狭窄的审讯室：一张木桌、两把椅子、头顶一盏摇晃的裸灯，墙角一道模糊的逆光肩线，画面不出现清晰正脸',
    "P15": '深夜的留置室走廊：一格格铁门投下长条阴影，一盏灯忽明忽暗，一张纸被从门缝推到桌沿（纸面无可读文字），画面中无人',
    "P16": '旧法庭空镜：深色木质高背椅、长桌与静置的法槌，百叶窗把光切成横条，一道年轻男性的逆光背影坐在被告席，面孔不可辨',
    "P17": '法庭走廊拐角：一只手紧紧攥着卷宗袋边缘，纸袋微微褶皱，窗外天光惨白，走廊尽头空无一人；只见手与纸袋',
    "P18": '桌面上的一页空白稿纸与一支铅笔（纸面无可读文字），笔尖悬在纸上迟迟未落，旁边是半杯冷掉的茶；只见手与纸',
    "P19": '证物桌的玻璃罩下：一只旧工作手套的轮廓与素色信封并排（均无可读文字），一束侧光掠过纸面压痕；只见物件',
    "P20": '昏暗厨房的门框特写：木框缝隙里搁着一支旧钢笔，光线从门缝斜切进来照出浮尘，周围是旧碗橱与抹布；只见物件',
    "P21": '档案桌上的物证托盘：一只停摆的旧腕表与一支钢笔静静并排，一只手停在托盘边缘没有触碰；只见手与物',
    "P22": '法庭长桌：一叠装订的卷宗与木槌（纸面无可读文字），百叶窗光影缓缓移过桌面，画面中无人',
    "P23": '高级法院的长廊：高窗投下斜长的光带，一扇厚重的木门缓缓合上，一份卷宗被搁在门边长椅上；画面中无人',
    "P24": '昭和街巷的黄昏：一叠传单与标语板靠在墙角（纸面全部空白无字），一群人的逆光背影缓慢走过，面孔不可辨',
    "P25": '监狱铁门缓缓打开：门口逆光里一道清瘦的老年的背影停住，手里拎着一只旧布包，面孔不可辨',
    "P26": '阴翳的杂木林边缘：树影间一只老式放映机与空白银幕的轮廓，林间雾气缓缓流动，画面中不出现任何动画角色形象',
    "P27": '旧书桌与档案柜：一叠泛黄申请书与回执（均无可读文字）摞在台灯下，一双布满老年斑的手按住最上面一页',
    "P28": '医院走廊尽头的窗边：一床叠得整齐的旧被褥与窗台上一只空水杯，窗外天光由灰转暗，画面中无人',
    "P29": '室内桌前：一位老年女性的逆光背影俯身把一叠新文件放到旧卷宗上，纸页边角被指尖抚平，面孔不可辨',
    "P30": '旧照片与一叠泛黄信件被一双布满老年斑的手轻轻抚平，照片上只剩模糊的背影与窗外的天光，画面渐渐淡出黑屏；只见手与纸边',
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
    ap = argparse.ArgumentParser(description="第四十九期狭山事件参考图生成")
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
