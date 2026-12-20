#!/usr/bin/env python3
"""第三十八期参考图生成：38 张（C01–C08 人物 + P01–P30 场景）。

端点（沿用第三十七期实测确认）：
    POST https://apihub.agnes-ai.com/v1/images/generations
    model: agnes-image-2.5-flash
    人物竖版 1024x1792，场景横版 1536x864（16:9）

Agent 沙箱出口封了 apihub，必须在 CI runner 上执行（workflow 的 references 模式）。

    python3 production/fukuoka_ol_case/build_reference.py --plan
    python3 production/fukuoka_ol_case/build_reference.py --generate --batch 1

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
    "黑色电影式冷峻悬疑的犯罪纪实氛围；一九七九年香港九龙观塘：旧式唐楼与住宅楼、"
    "铁栅门电梯、逼仄楼梯间、潮湿后巷、雨夜货柜场、警局档案室；"
    "整体压暗、绝不过曝、低饱和，冷青与灰蓝打底，暖琥珀光只留给家的记忆与线索特写；"
    "胶片颗粒与暗角；真实人体比例与自然皮肤纹理，一九七九年的发型与衣着；"
    "所有人物均为虚构演员式形象、不还原任何真实人物肖像，儿童只给背影/侧脸/局部、不出现清晰正脸。"
)
NO_TEXT = "画面中不得出现任何文字、字母、数字、招牌、标牌、标签、水印。"
NO_GORE = ("画面必须干净：不出现伤口、血迹、遗体、器官、刀刃、切割痕迹、"
           "施暴动作、裸露、婴儿或幼童清晰正脸。")

CHARACTER_PROMPTS = {
    "C01": "十二岁东亚男孩的背影，短发，浅色衬衫与深蓝牛仔裤，身形瘦小，"
           "右手背有一小块烫伤疤，背着书包的肩带，站在旧式香港唐楼的楼梯间，"
           "中性灰背景，柔和侧光，只见背影不出现正脸",
    "C02": "八岁东亚女孩的侧脸与肩线，齐耳短发，浅色碎花上衣，"
           "面部处于阴影中不可清晰辨认，上唇与鼻子之间有一道浅浅的猫抓痕，"
           "紧紧牵着哥哥的手，旧楼走廊背景，冷青调",
    "C03": "十二岁男孩的局部特写：一只右手手背（带一小块旧烫伤疤）、"
           "一双蓝色边胶鞋、浅蓝牛仔裤的裤脚，站在铁栅门电梯门缝前，不出现面部，冷调",
    "C04": "四十岁上下东亚女性的侧脸与背影，短发，素色家居上衣，"
           "面容焦急、眼窝微红，低头叮嘱的姿态，站在旧式电梯轿厢内，暖光对冷光",
    "C05": "四十岁上下东亚男性的侧影，深色衬衫，面容消瘦、眉头紧锁，"
           "长期焦虑疲惫的神情，握着一部黑色转盘电话听筒，昏暗室内，冷光切半张脸",
    "C06": "同一名东亚男性的手与小臂局部：指节粗、指节发白地攥着话筒或一叠港元钞票，"
           "深色衬衫袖口，台灯俯照，只见手不出现面部",
    "C07": "五十岁上下东亚男性的逆光背影或半张脸，深色中山装或衬衫，"
           "站在旧楼七楼的楼梯口，神情难辨，楼梯暗部与门口逆光，只见背影或半脸",
    "C08": "耄耋老人的一双手：布满皱纹与老年斑，抚过一张泛黄的旧照片，"
           "只见手与照片边缘，不出现面部，暖黄旧照对冷调室内，极浅景深",
}

SCENE_PROMPTS = {
    "P01": "漆黑的电梯井与老旧铁栅门缓缓合拢：门缝里露出一双蓝色边的胶鞋与浅蓝牛仔裤的裤脚，"
           "一只孩子的手扶着门边，画面中空无一人，门缝低视角，冷青暗部一束顶光",
    "P02": "黄昏的香港观塘康利道：旧式唐楼与金豪阁住宅楼外墙、密布的晾衣杆与铁窗、"
           "街角亮起的路灯，天色由灰蓝转暮色，画面中空无一人，低角度仰拍，冷青对暮色暖灰",
    "P03": "旧楼二十楼的走廊：斑驳墙皮、搪瓷门牌（空白无字）、楼梯口铁栅门半开，"
           "一户人家门虚掩透出暖光，画面中无人，昏黄走廊对冷蓝楼梯间",
    "P04": "楼道转角：十二岁男孩的背影与八岁女孩的侧影并肩站着，"
           "哥哥右手背有烫疤、妹妹上唇鼻间有浅猫抓痕，两人衣着整洁，只见背影与侧脸，暖光打在侧脸背景冷",
    "P05": "电梯轿厢内：一位母亲的侧脸与背影低头叮嘱，两个孩子笑着点头的身影，"
           "只见背影与侧脸，轿厢暖光对门缝冷光，真实连续运动",
    "P06": "七楼电梯口：铁栅门敞开，两个孩子跑出的背影、回头挥手的一瞬，"
           "走廊尽头一扇半开的门，面孔在逆光里，门口逆光走廊暗",
    "P07": "二十楼的家中客厅：桌上摆着四副碗筷，挂钟指针指向十二点（无可读数字），"
           "沙发上叠着孩子的衣物，画面中无人，室内阴影一束窗光",
    "P08": "七楼C座门口：一位中年男性的逆光背影或半张脸轻轻摇头，门内昏暗，"
           "只见背影与半脸，逆光面部在阴影中",
    "P09": "黄昏到入夜的香港街景：康利道、街边游乐场、公园长椅、医院急诊走廊，"
           "一双成人的脚急促奔走推开一扇扇门，只见局部，天色由亮转暗冷调",
    "P10": "入夜的住宅楼外景：金豪阁的窗户亮起零星灯光，楼下街灯拉出长影，"
           "画面中空无一人，夜蓝暖窗零星，固定长镜",
    "P11": "昏暗的家中：一部黑色转盘电话机搁在矮柜上，电话线蜿蜒，旁边一盏台灯，"
           "画面中无人，台灯暖光对全屋暗，电话机特写",
    "P12": "父亲紧握黑色听筒的侧影，脸色由疑惑转惨白，指节收紧，只见侧脸与手，"
           "半张脸被冷光切开，轻微手持感",
    "P13": "桌面的线索特写：摊开的孩子衣物（蓝色边胶鞋、浅蓝牛仔裤）、一本空白练习册，"
           "一只手停在衣物旁，只见手与物件，暖光打在衣物四周暗",
    "P14": "父亲握听筒的手部特写，指节发白，另一只手按住桌沿，只见手与话筒，冷光暗部极深",
    "P15": "深夜的客厅：父母相对而坐的剪影，中间桌上摊着照片，话筒搁在一旁，"
           "只见剪影与桌面，一盏台灯四周全暗",
    "P16": "昏暗台灯下的一张桌子：一叠叠港元钞票被分成几摞，一双手在清点，"
           "窗外天色泛青，只见手与钞票，台灯暖黄对窗外青灰",
    "P17": "雨夜的湾仔修顿球场旁：一辆货柜车的后车斗敞开，雨打在地面溅起水花，"
           "一个塑料袋被抛进车斗的瞬间，只见手与车斗，钠灯橙对雨夜蓝",
    "P18": "雨夜转次日的光影：空荡的家中客厅，电话机静静搁着，窗帘透进白日的光，"
           "画面中无人，夜蓝转冷白，固定长镜",
    "P19": "父亲贴着听筒的侧脸，眉头越皱越紧，脸部在冷光下绷紧，只见侧脸与手，冷白侧光暗部深",
    "P20": "黄昏的怡和街后巷：狭窄的巷道、一排垃圾箱、其中一个箱盖半开，"
           "一只手把信封投入箱口，只见手与垃圾箱，巷道暗一束斜光",
    "P21": "凌晨的空巷：路灯下的垃圾箱，地面有积水倒映灯光，"
           "一个身影快步走向巷口又停住，只见背影与局部，钠灯橙对深夜蓝",
    "P22": "手电筒光柱打进垃圾箱内部：一个信封原封不动躺在里面，光柱边缘是纸箱与杂物，"
           "光柱亮四周极暗，定格在信封",
    "P23": "警局的门厅与柜台：玻璃隔断、等候的座椅、一块空白的告示板，画面中无人，冷白荧光灰调",
    "P24": "警局档案室的桌面：电话追踪板上被划掉的号码（无可读数字）、摊开的记录纸与一支笔，"
           "一只手停在纸边，只见手与纸，冷白台灯暗部",
    "P25": "金豪阁的保安室：监控屏幕背对镜头只见灰黑机身背面（无画面）、值班表（空白无字）、"
           "一盏台灯，画面中无人，冷绿屏幕光对暗",
    "P26": "空荡的地下停车场：一根根立柱、缓缓驶出的一道车影、"
           "一个逆光的男性背影站在车旁看不清脸，只见背影，倾斜构图冷灰顶灯远去",
    "P27": "警局发布会的空镜：一张长桌、几支话筒、一块空白的背景板（无可读文字），"
           "画面中无人，冷白均匀平光",
    "P28": "发布会长桌的特写：摊开的卷宗（纸面不可读）、一只按住纸页的手、"
           "话筒的阴影投在纸上，只见手与纸，冷白顶光暗角深",
    "P29": "今日的室内：一双布满皱纹与老年斑的手抚过一张泛黄的旧照片，"
           "照片里兄妹的笑脸渐渐模糊，只见手与照片边缘，暖黄旧照对冷调室内",
    "P30": "泛黄的寻人启事特写与窗外天光：一张旧启事贴在窗边，"
           "逆光里兄妹的笑脸定格后渐渐淡出，画面主体是启事与窗光，暖光褪色转黑",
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
    ap = argparse.ArgumentParser(description="第三十八期参考图生成")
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
