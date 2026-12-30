#!/usr/bin/env python3
"""张玮凌失踪案参考图生成：38 张（C01–C08 人物 + P01–P30 场景）。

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

REF_STYLE = "电影级写实动画情景复原，明确标注为非真实历史影像；35mm胶片质感、浅景深、长焦压缩，黑色电影式的冷峻悬疑犯罪纪实氛围；二零零七年新加坡：组屋电梯轿厢与楼层指示灯、马林台组屋走廊与楼梯间、拉萨尔艺术学院夜色中的校园小径、滨海公园长椅与海岸、榜鹅郊外荒地与旧挖土工地、警方证物室与调查桌、新加坡法庭长廊与旧档案桌；整体压暗（平均亮度约七成以下）、绝不过曝、低饱和，冷青与灰蓝双色打底，暖琥珀光只留给校园记忆与线索特写；胶片颗粒与暗角；真实人体比例与自然皮肤纹理，热带夜晚的潮湿空气与霓虹反光，人物均为虚构演员式形象、不还原任何真实人物肖像；每个镜头内部两个动作节拍，真实连续运动（呼吸、眨眼、电梯门合拢、楼层数字跳动、纸页翻动、海风与树影），慢推、慢摇、跟背影、过肩、监控高角度、门缝低视角、压抑的倾斜构图，禁止甩镜与无意义旋转；16:9横屏宽银幕，主体置于三分线，底部六分之一留作字幕安全区；场景必须带生活痕迹（学生证夹、帆布包、旧手机、电梯按钮、证物封袋、档案夹、空白无字招牌），同一场景不重复超过两镜；所有文字一律后期烧录，AI源片禁止自绘文字。"
NO_TEXT = "画面中不得出现任何文字、字母、数字、招牌、标牌、标签、水印。"
NO_GORE = ("画面必须干净：不出现伤口、血迹、遗体、尸体、纸箱内物体、焚烧火焰、绑缚、绳结、窒息过程、施暴动作、武器、裸露、投币储物柜，也不出现任何动画角色形象。")

CHARACTER_PROMPTS = {
    "C01": "【C01锚点】十九岁东亚女大学生的背影，深色休闲上衣与牛仔裤，肩背帆布包，长发扎起，站在组屋走廊或校园小径；只见背影与肩线，不出现正脸",
    "C02": "【C02锚点】同一名女生的侧脸与肩线，面部处于阴影中（不清晰可辨），低头看手机或整理包带的姿态，夜色路灯昏黄",
    "C03": "【C03锚点】同一名女生的手与小臂局部：握着平板电脑或帆布包带，袖口素净；只见手与物件，不出现面部",
    "C04": "【C04锚点】五十岁上下东亚女性的侧影与背影，素色家居衫，肩背微驼、长期疲惫，攥着一张旧照片站在门廊与走廊",
    "C05": "【C05锚点】同一名女性的手与小臂局部：指尖微颤，攥着空白信纸或旧照片；只见手，不出现面部",
    "C06": "【C06锚点】二十多岁东亚男性的逆光剪影与背影，简单衬衫与长裤，只见轮廓与肩线，不出现清晰正脸；虚构演员式形象，不还原任何真实人物肖像",
    "C07": "【C07锚点】调查员的手与小臂局部：戴着薄手套，翻开透明证物袋与空白档案页；只见手与纸，不出现面部",
    "C08": "【C08锚点】年长男性的手与纸页局部：指节分明，抚过泛黄卷宗与照片边缘；只见手与纸边，不出现面部",
}

SCENE_PROMPTS = {
    "P01": "深夜组屋电梯轿厢与楼层指示灯特写：红色数字停在某一层，监控高角度下三道模糊背影踏入轿厢，金属门缓缓合拢，之后再无人走出；镜头固定监控视角微推，微升格",
    "P02": "热带黄昏的组屋区与远处校园灯影：湿热的街面映着霓虹，一辆巴士缓缓驶过，晾衣杆在晚风中轻晃；镜头低角度缓慢横移",
    "P03": "组屋木门与玄关：一双休闲鞋跨过门槛，帆布包搭在肩头，门外一个女学生背影渐远，只见背影与肩线；镜头门缝低视角缓推",
    "P04": "艺术校园夜色中的走廊：画架与空画布靠墙，暖色射灯照着几张空白作品纸，一道年轻女生背影从门廊掠过；镜头过肩浅景深缓摇",
    "P05": "组屋电梯口监控视角：三道模糊背影并肩站在轿厢内，楼层按钮的冷光照出肩线，其中两道男性轮廓微微侧身，面孔不可辨；镜头高角度缓推后定格",
    "P06": "昏暗的组屋客厅：一盏台灯照着空荡的餐桌与一把空椅，一位中年女性背影站在窗边，手里攥着旧照片，面孔不可辨；镜头长焦缓慢前推",
    "P07": "调查室的桌面：几份空白表格与一台旧显示器屏幕泛着冷光，一只手逐页翻过档案，纸面无可读文字；镜头俯拍极缓推近",
    "P08": "证物室的档案架：一格透明封袋里装着空白录像带壳与编号标签（无可读文字），一束侧光掠过塑料反光；镜头微距横移",
    "P09": "深夜组屋楼梯间：空无一人，声控灯一盏接一盏亮起又熄灭，扶手在冷光里泛白；镜头低视角沿楼梯缓推",
    "P10": "荒地挖土现场的高角度空镜：湿润的泥土与半截旧围栏，远处几顶安全帽的模糊背影，画面不展示任何人体或骸骨；镜头缓慢后拉",
    "P11": "证物柜前的一只透明空封袋与空白送检单（均无可读文字），薄手套指尖按住袋角，冷光从铁网后斜切进来；镜头微距缓推",
    "P12": "重新开启的调查室：百叶窗光影落在长桌与一叠旧卷宗上，一只手把最上面一页翻开，纸面无可读文字；镜头侧面缓推",
    "P13": "桌灯下的物证特写：一台屏幕漆黑的旧平板电脑静静搁在空白证物垫上，一只戴薄手套的手停在旁边没有触碰；镜头俯拍极缓推近",
    "P14": "调查桌上的关系线草图：几张空白卡片与细线被重新排列，一只手把其中一张推到灯下，卡片上无任何文字；镜头俯拍缓摇",
    "P15": "警局门口石阶：一名年轻男性的逆光背影被两名制服剪影夹着缓步走入，夜灯把影子拉长，面孔不可辨；镜头门内低视角固定缓拉",
    "P16": "边境夜色与机场长廊的空镜：一扇玻璃门映着远去的人影轮廓，地面灯光拉出长线，画面无人正脸；镜头长焦缓慢横移",
    "P17": "深夜组屋单位门廊：门虚掩着，门缝透出一线冷白灯光，走廊尽头空无一人，鞋尖与地面水渍可见；镜头门缝低视角缓推",
    "P18": "昏暗房间的窗边：窗帘被夜风轻轻掀起，桌上两只空玻璃杯与一只倒扣的椅子，画面不出现任何人体；镜头固定长镜后极缓推近",
    "P19": "档案桌上摊开的空白检验页与一支停摆的笔，纸面无可读文字，一只手停在纸边没有落笔；镜头俯拍缓慢拉远",
    "P20": "深夜楼梯间转角：声控灯忽明忽暗，空荡的台阶上只有一道模糊的逆光肩线一闪而过，面孔不可辨；镜头手持缓摇后定格",
    "P21": "空荡的组屋楼梯间：一只封好的素色纸箱静静靠在墙角（箱外无任何文字，箱内不可见），楼梯扶手反着冷光；镜头低角度缓推",
    "P22": "清晨无人的榜鹅郊外荒地：湿泥与翻动的土痕、几块枯木，远处高压线塔立在薄雾里，画面不见火焰与任何人体；镜头高角度缓慢横移",
    "P23": "凌晨的海岸公园：空长椅与湿漉漉的步道，一盏路灯映着海面，一只手把小物件放上椅面后收回，画面不出现清晰正脸；镜头过肩浅景深缓推",
    "P24": "夜色中的手机屏幕特写：一只手悬在暗屏上方迟迟未点下，屏幕不显示任何可读文字，背景是模糊的海岸栏杆；镜头微距缓推",
    "P25": "旧书桌与台灯：一台合上的旧平板电脑旁放着一只空白证物袋，暖光斜切过桌面浮尘，一只手停在袋口；镜头侧面缓推，微升格",
    "P26": "法庭长廊：深色木椅与百叶窗投下的横条光影，一道男性逆光背影站在门框尽头，面孔不可辨；镜头长焦缓慢前推",
    "P27": "法庭案台特写：一叠装订卷宗与静置的法槌（纸面无可读文字），百叶窗光影缓缓移过，画面无人；镜头侧面极缓横移",
    "P28": "高庭长廊：高窗投下斜长光带，一扇厚重木门缓缓合拢，一份卷宗搁在门边长椅上，画面无人；镜头沿走廊缓推",
    "P29": "调查室桌前：一张摊开的空白地图与几枚无字标记，一只手停在尚未落下的那枚上，窗外夜色沉沉；镜头俯拍缓慢拉远",
    "P30": "旧照片与一叠泛黄卷宗被年长双手轻轻抚平，照片上只剩模糊背影与窗外渐暗的天光，画面缓缓淡出黑屏；只见手与纸边；镜头极缓拉远后淡出",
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
