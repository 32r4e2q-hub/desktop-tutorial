#!/usr/bin/env python3
"""梨花女大学生案参考图生成：38 张（C01–C08 人物 + P01–P30 场景）。

端点（沿用第三十七期实测确认）：
    POST https://apihub.agnes-ai.com/v1/images/generations
    model: agnes-image-2.5-flash
    人物竖版 1024x1792，场景横版 1536x864（16:9）

Agent 沙箱出口封了 apihub，必须在 CI runner 上执行（workflow 的 references 模式）。

    python3 production/ewha2002_case/build_reference.py --plan
    python3 production/ewha2002_case/build_reference.py --generate --batch 1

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
    "黑色电影式冷峻悬疑的犯罪纪实氛围；二零零二年韩国首尔与京畿道：法学院老楼与自习室、"
    "清晨下雨的住宅街、空荡游泳馆、旧办公室与名片、山林落叶与米袋、法庭与病房长廊；"
    "整体压暗、绝不过曝、低饱和，冷青与灰蓝打底，暖琥珀光只留给家的记忆与线索特写；"
    "胶片颗粒与暗角；真实人体比例与自然皮肤纹理，二零零二年的发型与衣着；"
    "所有人物均为虚构演员式形象、不还原任何真实人物肖像，女学生只给背影/侧脸/局部、不出现清晰正脸。"
)
NO_TEXT = "画面中不得出现任何文字、字母、数字、招牌、标牌、标签、水印。"
NO_GORE = ("画面必须干净：不出现伤口、血迹、遗体、枪支、枪口、施暴动作、裸露、"
           "婴儿或幼童清晰正脸。")

CHARACTER_PROMPTS = {
    "STUDENT_BACK": '【C01锚点】二十二岁东亚女性的背影，长直发低束，深色针织衫与浅色长裤，背着洗旧的帆布书包，身形清瘦，站在清晨的住宅门口；只见背影与肩线，不出现正脸',
    "STUDENT_SIDE": '【C02锚点】同一名女性的侧脸与肩线，细框眼镜，面部处于阴影中（不清晰可辨），低头翻书的姿态，法学院自习室暖光背景',
    "STUDENT_HANDS": '【C03锚点】同一名女性的手与小臂局部：握着钢笔或透明泳镜，指尖有淡淡墨痕，袖口磨白；只见手与物件，不出现面部',
    "FATHER": '【C04锚点】五十岁上下东亚男性，深色夹克，面容疲惫、眉头紧锁，攥着旧照片或名片的侧影与背影，长期焦虑的神情',
    "FATHER_HANDS": '【C05锚点】同一名男性的手与小臂局部：指节粗、指节发白地攥着车票、传单或照片，深色夹克袖口；只见手，不出现面部',
    "MOTHER": '【C06锚点】五十岁上下东亚女性，素色家居上衣，眼窝微红，站在门廊或窗边的侧影与背影，不出现清晰正脸',
    "AUNT_SILHOUETTE": '【C07锚点】五十多岁东亚女性的逆光背影或半张脸，深色套装，站在窗边或长廊尽头，神情难辨；仅作公开报道与终审判决中的关联人客观呈现，不作漫画化反派或真实肖像',
    "ELDER_HAND": '【C08锚点】老年男性的手：布满皱纹与老年斑，抚过一张泛黄旧照片与一叠传单，只见手与纸页边缘，不出现面部',
}

SCENE_PROMPTS = {
    "P01": '黎明前昏暗的公寓玄关：一双运动鞋跨过门槛，门在身后缓缓合拢，门缝里只露出帆布书包的背带与一截伞尖；画面中不见面孔；镜头门缝低视角，关门后静止定格',
    "P02": '首尔清晨的住宅街：雨丝斜落，旧公寓外墙与亮着的路灯，一个深色针织衫的背影撑伞快步走过，地面倒映灯影；只见背影；镜头低角度跟拍，缓慢前推',
    "P03": '玄关的暖黄灯光：一位中年男性的侧影扶着门框，一只手把伞递过去，另一只手拎着帆布书包；只见侧影与手；镜头过肩，浅景深',
    "P04": '楼道里渐远的脚步与伞尖点地的水痕，空荡的楼梯拐角只剩一盏晃动的灯，画面中无人；镜头固定长镜，楼梯灯光轻微摇曳',
    "P05": '空荡的清晨游泳馆门口：玻璃门内水面泛着微光，一排拖鞋整齐摆放，馆外雨中的伞沿滴水；画面中无人；镜头隔着雨玻璃缓慢横移',
    "P06": '游泳馆前台的空镜：登记簿摊开（纸面无可读文字）、一支笔搁在玻璃台面上，窗外雨停天亮；画面中无人；镜头从登记簿缓慢抬起到空走廊',
    "P07": '警局柜台：玻璃隔断、等候椅、值班桌上一摞空白表格，一位中年男性的背影站在柜台前；只见背影；镜头从侧后方固定缓推',
    "P08": '清晨楼前的空地：送奶车旁箱瓶碰撞，雾气里一辆旧面包车的轮廓停在路灯下，车窗漆黑；画面中无人；镜头低角度缓慢推近车影',
    "P09": '昏暗房间里的监视器屏幕：只见灰黑机身与模糊的黑白光影，一个看不清面孔的剪影贴近面包车门；一只手停在桌沿；镜头过肩缓推',
    "P10": '山林坡面：枯叶与泥土间露出一只旧米袋的一角，四周拉起警戒线，画面不展示袋内任何内容；镜头高角度缓慢下摇后定格',
    "P11": '旧办公室的桌面：台灯下摊开一张泛黄名片（纸面无任何可读文字），旁边是一只粗指节的手停在名片边缘；只见手与纸；镜头俯拍极缓推近',
    "P12": '同一张名片被翻面的特写：背面空白粗糙，手指压住纸角，旁边是半杯冷掉的咖啡；只见手与名片；镜头微距横移',
    "P13": '阴暗的储物柜前：一只手把一只细长纸盒推进柜底，盒面空白无字，画面不出现任何武器本体；只见手与纸盒；镜头柜门缝低视角',
    "P14": '警方案卷桌：几张模糊的路线图与纸页（均无可读文字），两支笔迹线在纸面交汇，一只手按住页角；只见手与纸；镜头俯拍缓推',
    "P15": '凌晨的机场出发厅：空荡的玻璃幕墙与行李传送带，两个逆光拖箱背影朝登机口走去，面孔不可辨；镜头长焦固定后缓慢拉远',
    "P16": '昏暗客厅：一部黑色电话机搁在矮柜上，旁边一盏台灯，听筒被轻轻放下，画面中无人；镜头电话机特写后急摇向阴影',
    "P17": '书架与书桌之间：一位男性侧影握着听筒，另一只手按在摊开的法学书上（书页无可读文字），神情无奈；只见侧影与手；镜头过肩浅景深',
    "P18": '窗边的逆光背影：深色套装的女性站在落地窗后，楼下街灯下一个模糊的跟踪者身影缓缓移动；只见背影与窗影；镜头缓慢后拉',
    "P19": '深夜法学院自习室：一排排空书架与长桌，台灯一盏盏亮着，女学生的侧脸在阴影里低头翻书，细框眼镜反光；只见侧脸；镜头长焦缓推',
    "P20": '空荡图书馆的地下楼梯口：水泥台阶向下没入黑暗，一束冷光斜切墙面，画面中无人；镜头门缝低视角极缓下推',
    "P21": '法院走廊：木质长椅、一扇半开的门、卷宗袋搁在椅边（无可读文字），一位中年男性的背影站在窗前；只见背影；镜头沿走廊平缓前推',
    "P22": '昏暗桌面：几只素色信封叠在一起，一只手把其中一只推向对面，对面只有一道模糊的逆光肩线；只见手与信封；镜头桌面低视角横移',
    "P23": '异国街巷：潮湿的招牌灯箱（空白无字）、摩托车流水般驶过，一个中年男性的背影把一叠传单递给路人；只见背影与手；镜头手持跟拍',
    "P24": '边境城市的夜色：车站广场的灯影、长椅上摊开的照片与车票（纸面无可读文字），一双粗指节的手按在照片边；只见手与照片；镜头俯拍缓推',
    "P25": '机场廊桥与停机坪：晨光穿过玻璃，两个被夹在中间的逆光剪影缓步前行，面孔不可辨；镜头长焦固定，缓慢横移',
    "P26": '空荡的审讯室：一张金属桌、两把椅子、一支话筒与摊开的卷宗（纸面无可读文字），画面中无人；镜头从门口缓慢推入',
    "P27": '法庭空镜：深色木质长桌、高背椅、法槌静置在桌面上，百叶窗把光切成一道道横条；画面中无人；镜头侧面缓慢前推',
    "P28": '医院VIP长廊：厚重的门、拉拢的窗帘、走廊尽头推车的轮廓，一个深色套装的逆光背影缓缓消失在转角；只见背影；镜头长焦缓推',
    "P29": '空病房的桌面：几张折叠的纸页（无可读文字）、一只手按住纸边，窗外光线由亮转暗；只见手与纸；镜头俯拍极缓拉远',
    "P30": '旧照片与一叠寻人传单被一双布满老年斑的手轻轻抚平，照片上只剩模糊的背影与窗外的天光，画面渐渐淡出黑屏；只见手与纸边；镜头极缓拉远后淡出',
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
    ap = argparse.ArgumentParser(description="第三十九期参考图生成")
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
