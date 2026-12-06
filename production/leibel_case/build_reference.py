#!/usr/bin/env python3
"""第三十六期参考图生成：40 张（C01–C10 人物 + P01–P30 场景）。

端点（2026-12-05 实测确认）：
    POST https://apihub.agnes-ai.com/v1/images/generations
    model: agnes-image-2.5-flash
    人物竖版 1024x1792，场景横版 1536x864（16:9）

Agent 这里跑不通（沙箱出口封了 apihub），必须在 CI runner 上执行。

    python3 production/leibel_case/build_reference.py --plan
    python3 production/leibel_case/build_reference.py --generate --batch 1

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
    "2016年洛杉矶西好莱坞与乌克兰基辅；整体压暗、绝不过曝、低饱和、冷蓝与琥珀双色打底，"
    "暖光只留给人物；真实人体比例与自然皮肤纹理（毛孔、法令纹、眼袋）；2015–2018年的发型与衣着；"
    "所有人物均为虚构演员式形象、不还原任何真实人物肖像。"
)
NO_TEXT = "画面中不得出现任何文字、字母、数字、招牌、标牌、标签、水印。"
NO_GORE = ("画面必须干净：不出现伤口、血迹、遗体、器官、刀刃、切割痕迹、"
           "施暴动作、裸露、婴儿或幼童。")

CHARACTER_PROMPTS = {
    "C01": "30岁东欧白人女性正面半身肖像，深褐色长卷发垂至肩下，灰绿色眼睛，浅色衬衫外搭米白针织开衫，"
           "淡妆，神情温柔但眼底有疲惫，乌克兰人特征，中性灰背景，柔和侧光",
    "C02": "同一名东欧白人女性正面半身，微笑，深褐色长卷发披肩，米白针织开衫，手里端着咖啡杯，"
           "背景是失焦的洛杉矶街景（棕榈与粉墙），暖阳侧光",
    "C03": "同一名东欧白人女性侧脸特写，深褐色长卷发，米白开衫，视线望向画外，若有所思，"
           "窗光从侧面切过，背景虚化的室内",
    "C04": "同一名东欧白人女性背影，深褐色长卷发，米白开衫与浅色长裙，瘦削的肩线，站在公寓门口，"
           "走廊暖色壁灯，粉墙与暗红地毯",
    "C05": "35岁白人男性正面半身肖像，微胖、发际线略后移的深色短发，细框眼镜，浅蓝色衬衫袖子卷起，"
           "神态阴郁、下颌绷紧，眼下有明显眼袋，加拿大裔白人特征，中性灰背景，冷侧面光",
    "C06": "同一名白人男性，坐在凌乱书桌前的正面半身，细框眼镜，浅蓝衬衫，"
           "台灯从侧面打来，脸上半明半暗，眼神偏执，背景是堆满纸张的书房",
    "C07": "同一名白人男性背影，浅蓝衬衫，细框眼镜，站在落地窗前，"
           "窗外是洛杉矶夜里的棕榈剪影与远处灯火，室内只有屏幕的冷蓝光",
    "C08": "同一名白人男性出庭形象，深藏青西装、白衬衫，比先前明显发福，细框眼镜，"
           "面无表情直视前方，法庭背景虚化，冷白顶光",
    "C09": "58岁东欧白人女性正面半身，灰金色短发，深色大衣配围巾，眼角深刻皱纹，眼睛红肿，"
           "神情焦急而倔强，手里攥着一部旧手机，公寓走廊背景",
    "C10": "同一名东欧白人女性，坐在法院长椅上，双手交握放在膝上，深色大衣，低头，肩线塌下去，"
           "法院走廊背景，冷灰顶光",
}

SCENE_PROMPTS = {
    "P01": "清晨的公寓走廊：浅粉墙面、暗红地毯、一排紧闭的房门，尽头窗户透进一线灰白的光，走廊灯管微闪，空无一人",
    "P02": "紧闭的公寓门正面：黄铜门牌（无任何字形）、门框上一圈旧贴纸残胶、门缝下不透光，暖木门板与冷灰走廊的对比",
    "P03": "基辅老公寓窗边：旧铸铁暖气片、窗台上搪瓷杯与玻璃罐干花，窗外是灰白雪景与苏联式楼群，室内暖褐光",
    "P04": "住宅玄关：一双女式平底鞋歪在门口鞋头朝里，包挂在钩上，地板未动过，暖褐门厅灯光，静得反常",
    "P05": "被撞开的公寓门：锁舌崩裂，门板上有凹痕，门内一张掀翻的床垫斜顶住，走廊冷白光从门缝切进黑暗室内，照亮飘浮的灰尘",
    "P06": "基辅夏末街景：栗树成荫的坡道、阳台晾着的白床单、无轨电车的电线，一名年轻女性背影提着布袋走上坡，单一完整画面、不平分屏、无黑边，暖褐与橄榄绿",
    "P07": "96年东欧办公室：绿色玻璃台灯、成堆牛皮纸卷宗、老式打字机、墙上手写表格（无字形），一名女性侧脸翻卷宗，暖黄台灯与暗部厚",
    "P08": "洛杉矶机场到达大厅：大玻璃外加州强光过曝成一片白，行李转盘，一名女性拖着两个大箱子走出闸口，强光逆光边缘发白",
    "P09": "摄影棚侧逆光：柔光箱、反光板、化妆台刷子与卷发棒、一面落地镜，镜中一名女性正在别耳环，暖白柔光背景压暗",
    "P10": "洛杉矶露台派对一角：串灯、手里端着的酒杯、烟雾在灯下成柱，远处夜景与棕榈，琥珀暖光对深蓝夜空，人群虚化成剪影",
    "P11": "多伦多北郊雪后宅邸：车道、铁门、修剪过的松篱，一辆深色轿车停在门口，车窗映出枯树，高机位，雪地惨白对深绿",
    "P12": "书房夜景：打字机、摊开速写本、贴满便签的白板（便签无字形）、墙上分镜草图（线条抽象），一盏台灯把桌面照成孤岛，冷蓝窗光",
    "P13": "极近桌面特写：一本硬壳漫画摊开，纸张泛黄，版面被虚焦与裁切只留黑白色块与分格线，无具体图像无任何文字，一只手按在书脊上，周围全黑",
    "P14": "深夜赌场门口的空镜：湿柏油、霓虹反光碎在积水里、旋转门透出的光带、空无一人的街道、远处一辆车的尾灯，画面中没有人物、没有汽车后备箱，长焦压缩，霓虹冷紫对柏油黑",
    "P15": "公寓内景：地毯上反复踩出的痕迹、茶几摊开的单据（纸上无字形）、半拉的百叶窗把光切成横条，一名女性背影站在窗边，门缝视角",
    "P16": "婴儿房门口一角：只拍到半开的门、门内透出的夜灯、地上一只鞋、墙上卡通贴纸（抽象无字形），镜头停在门外不进房间，画内无人无婴儿",
    "P17": "客厅夜景：沙发上的凹陷、茶几上酒杯与打翻的烟灰缸、未关电视的蓝光映在天花板，一名男性正面半身坐在沙发边缘双手撑膝，电视蓝光对暖褐家具",
    "P18": "黑暗中的手机屏幕极近特写：屏幕完全虚焦成一片冷蓝柔光与横向光带，看不到任何图标、界面或文字，一只手停在屏幕上方，冷蓝屏光",
    "P19": "公寓楼下人行道：棕榈影子被路灯拉得极长，铁艺门、门铃面板（无标识），一名灰金短发女性抬头望着三楼亮着的窗，钠灯暖橙对夜蓝",
    "P20": "公寓地下车库与楼梯间：混凝土台阶、墙上消防管道、地下车库荧光灯管，两名制服警员背影快步上楼，手电光在墙上扫过，车库荧光冷白水泥灰",
    "P21": "空荡的法庭内部：高窗、木制法槌、旁听席深色木椅一排排空着，光柱里灰尘在动，一名法警背影站在门内，冷白高窗光暗部极黑",
    "P22": "证物台：透明证物袋并排摆放，里面折叠的床单与一只鞋（袋内无可辨内容），旁边编号牌（无数字），一双手戴手套把袋子摆正，冷白无反光背景全黑",
    "P23": "辩护席：桌面一摞卷宗与一杯水，一支笔滚到桌沿停住，一名穿深色套装的女律师侧脸低头翻页，冷灰侧光",
    "P24": "陪审团席与法槌座：木栏、麦克风、桌上的一杯水，十二把椅子空着，椅背木纹清晰，最后视线落在法槌上，冷白对深棕木",
    "P25": "宣判后的法院走廊：冷白灯管、抛光地砖倒映走远的背影，一名穿藏青西装明显发福的男性背影被法警带向走廊尽头，冷白灯管长影",
    "P26": "法官席空镜：高背椅、桌面卷宗与一副老花镜，背后墙上无字金属徽章，冷白深棕庄严",
    "P27": "法院长椅：一名灰金短发女性坐着，双手交握放在膝上，深色大衣，肩膀塌下去，侧后方视角，冷灰一束顶光",
    "P28": "基辅冬天老楼院子：积雪、栏杆上晾着的深色衣物、一扇亮着暖黄灯的窗，院子空无一人，仰视角度，雪白对暖黄窗冷极",
    "P29": "书架横移视角：一排排书脊（无可读文字），最右边空出一个位置积着薄灰，暖褐书脊冷调暗部",
    "P30": "庭审记录本与钢笔特写：纸面写满无法辨读的手写体，一支钢笔横放，笔尖沾着墨，暖白纸面对冷灰背景",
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
