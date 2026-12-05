#!/usr/bin/env python3
"""第三十六期参考图生成器（在 CI runner 上跑，沙箱无 AGNES_API_KEY）。

走 generate.py 同样的 Agnes 图生接口（mode=reference, n=1），
产出 40 张 PNG 到 reference/，并写 PROGRESS.md + CONTACT_SHEET.jpg。

    python3 production/leibel_case/build_reference.py --generate --batch 1
    python3 production/leibel_case/build_reference.py --generate --only C01,C05

批准流程（必须先审图）：
    python3 production/leibel_case/build_reference.py --approve C01,C02,...   # 人工审核通过后
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REF = HERE / "reference"
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "production"))
import agnes_video as agnes  # noqa: E402

MODEL = "agnes-video-2.5-flash"

REF_STYLE = (
    "电影级写实3D动画情景复原参考图，非真实影像；35mm胶片质感、浅景深、长焦压缩，"
    "克制冷峻的犯罪纪实氛围；2016年洛杉矶西好莱坞与乌克兰基辅；"
    "整体压暗、绝不过曝、低饱和、冷蓝与琥珀双色打底，暖光只留给人物；"
    "真实人体比例与自然皮肤纹理；2015–2018年的发型与衣着；"
    "所有人物均为虚构演员式形象、不还原任何真实人物肖像。"
)
NO_TEXT = "画面中不得出现任何文字、字母、数字、招牌、标牌、标签、水印。"
NO_GORE = ("画面必须干净：不出现伤口、血迹、遗体、器官、刀刃、切割痕迹、"
           "施暴动作、裸露、婴儿或幼童。")

CHARACTER_PROMPTS = {
    "C01": "30岁东欧白人女性正面半身肖像，深褐色长卷发垂至肩下，灰绿色眼睛，浅色衬衫外搭米白针织开衫，"
           "淡妆，神情温柔但眼底有疲惫，乌克兰人特征，自然皮肤纹理与细纹，中性灰背景，柔和侧光",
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
    "P01": "清晨的公寓走廊：浅粉墙面、暗红地毯、一排紧闭的房门，尽头窗户透进一线灰白的光，"
           "走廊灯管微闪，地毯上有一道拖拽压痕，空无一人",
    "P02": "紧闭的公寓门正面：黄铜门牌（无任何字形）、门框上一圈旧贴纸残胶、门缝下不透光，"
           "暖木门板与冷灰走廊的对比",
    "P03": "基辅老公寓窗边：旧铸铁暖气片、窗台上搪瓷杯与玻璃罐干花，窗外是灰白雪景与苏联式楼群，"
           "室内暖褐光",
    "P04": "住宅玄关：一双女式平底鞋歪在门口鞋头朝里，包挂在钩上，地板未动过，"
           "暖褐门厅灯光，静得反常",
    "P05": "被撞开的公寓门：锁舌崩裂，门板上有凹痕，门内一张掀翻的床垫斜顶住，"
           "走廊冷白光从门缝切进黑暗室内，照亮飘浮的灰尘",
    "P06": "基辅夏末街景：栗树成荫的坡道、阳台晾着的白床单、无轨电车的电线，"
           "一名年轻女性背影提着布袋走上坡，暖褐与橄榄绿",
    "P07": "96年东欧办公室：绿色玻璃台灯、成堆牛皮纸卷宗、老式打字机、墙上手写表格（无字形），"
           "一名女性侧脸翻卷宗，暖黄台灯与暗部厚",
    "P08": "洛杉矶机场到达大厅：大玻璃外加州强光过曝成一片白，行李转盘，"
           "一名女性拖着两个大箱子走出闸口，强光逆光边缘发白",
    "P09": "摄影棚侧逆光：柔光箱、反光板、化妆台刷子与卷发棒、一面落地镜，"
           "镜中一名女性正在别耳环，暖白柔光背景压暗",
    "P10": "洛杉矶露台派对一角：串灯、手里端着的酒杯、烟雾在灯下成柱，"
           "远处夜景与棕榈，琥珀暖光对深蓝夜空，人群虚化成剪影",
    "P11": "多伦多北郊雪后宅邸：车道、铁门、修剪过的松篱，一辆深色轿车停在门口，"
           "车窗映出枯树，高机位，雪地惨白对深绿",
    "P12": "书房夜景：打字机、摊开速写本、贴满便签的白板（便签无字形）、墙上分镜草图（线条抽象），"
           "一盏台灯把桌面照成孤岛，冷蓝窗光",
    "P13": "极近桌面特写：一本硬壳漫画摊开，纸张泛黄，版面被虚焦与裁切只留黑白色块与分格线，"
           "无具体图像无任何文字，一只手按在书脊上，周围全黑",
    "P14": "深夜赌场外围停车场：湿柏油、霓虹反光、两名男子靠在车边抽烟，"
           "一人把筹码袋扔进后备箱，长焦压缩，霓虹冷紫对柏油黑",
    "P15": "公寓内景：地毯上反复踩出的痕迹、茶几摊开的单据（纸上无字形）、"
           "半拉的百叶窗把光切成横条，一名女性背影站在窗边，门缝视角",
    "P16": "婴儿房门口一角：只拍到半开的门、门内透出的夜灯、地上一只鞋、"
           "墙上卡通贴纸（抽象无字形），镜头停在门外不进房间，画内无人无婴儿",
    "P17": "客厅夜景：沙发上的凹陷、茶几上酒杯与打翻的烟灰缸、"
           "未关电视的蓝光映在天花板，一名男性正面半身坐在沙发边缘双手撑膝，电视蓝光对暖褐家具",
    "P18": "手机屏幕极近特写：只见未读消息条与时间被刻意虚化，无任何可读数字与文字，"
           "一只手停在屏幕上方，冷蓝屏光，周围全暗",
    "P19": "公寓楼下人行道：棕榈影子被路灯拉得极长，铁艺门、门铃面板（无标识），"
           "一名灰金短发女性抬头望着三楼亮着的窗，钠灯暖橙对夜蓝",
    "P20": "公寓地下车库与楼梯间：混凝土台阶、墙上消防管道、地下车库荧光灯管，"
           "两名制服警员背影快步上楼，手电光在墙上扫过，车库荧光冷白水泥灰",
    "P21": "空荡的法庭内部：高窗、木制法槌、旁听席深色木椅一排排空着，"
           "光柱里灰尘在动，一名法警背影站在门内，冷白高窗光暗部极黑",
    "P22": "证物台：透明证物袋并排摆放，里面折叠的床单与一只鞋（袋内无可辨内容），"
           "旁边编号牌（无数字），一双手戴手套把袋子摆正，冷白无反光背景全黑",
    "P23": "辩护席：桌面一摞卷宗与一杯水，一支笔滚到桌沿停住，"
           "一名穿深色套装的女律师侧脸低头翻页，冷灰侧光",
    "P24": "陪审团席与法槌座：木栏、麦克风、桌上的一杯水，十二把椅子空着，椅背木纹清晰，"
           "最后视线落在法槌上，冷白对深棕木",
    "P25": "宣判后的法院走廊：冷白灯管、抛光地砖倒映走远的背影，"
           "一名穿藏青西装明显发福的男性背影被法警带向走廊尽头，冷白灯管长影",
    "P26": "法官席空镜：高背椅、桌面卷宗与一副老花镜，背后墙上无字金属徽章，"
           "冷白深棕庄严",
    "P27": "法院长椅：一名灰金短发女性坐着，双手交握放在膝上，深色大衣，肩膀塌下去，"
           "侧后方视角，冷灰一束顶光",
    "P28": "基辅冬天老楼院子：积雪、栏杆上晾着的深色衣物、一扇亮着暖黄灯的窗，"
           "仰视角度，雪白对暖黄窗冷极",
    "P29": "书架横移视角：一排排书脊（无可读文字），最右边空出一个位置积着薄灰，"
           "暖褐书脊冷调暗部",
    "P30": "庭审记录本与钢笔特写：纸面写满无法辨读的手写体，一支钢笔横放，笔尖沾着墨，"
           "暖白纸面对冷灰背景",
}

ALL = {**CHARACTER_PROMPTS, **SCENE_PROMPTS}


def build_prompt(asset_id: str) -> str:
    body = ALL[asset_id]
    # 人物同一个人要有同一段锚点描述，保证跨图一致性
    aspect = "竖版9:16人物肖像构图" if asset_id.startswith("C") else "16:9横版场景构图"
    return f"{body}。{aspect}。{REF_STYLE}{NO_TEXT}{NO_GORE}"


def digest_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def submit(api_key: str, base: str, prompt: str, seed: int) -> tuple[str, dict]:
    """提交一次图生请求，返回 (video_id/task_id, 原始响应)。"""
    payload = {
        "model": MODEL, "prompt": prompt, "seconds": "6", "size": "720P",
        "aspect_ratio": "9:16" if "竖版" in prompt else "16:9",
        "mode": "reference", "n": 1, "images": [], "seed": seed,
    }
    url = base.rstrip("/") + "/v1/videos"
    result = agnes.http_json("POST", url, api_key, payload)
    if result.code >= 400:
        raise RuntimeError(f"提交失败 HTTP {result.code}: {agnes.describe_error(result.body, result.text, result.code)}")
    body = result.body or {}
    vid = body.get("video_id") or body.get("task_id") or (body.get("data") or {}).get("video_id")
    if not vid:
        raise RuntimeError(f"响应里没有 video_id: {result.text[:300]}")
    return str(vid), body


def poll(api_key: str, base: str, video_id: str, timeout: int = 900) -> dict:
    """轮询直到完成，返回含 URL 的最终响应。"""
    deadline = time.time() + timeout
    query = base.rstrip("/") + "/agnesapi?" + urllib.parse.urlencode(
        {"video_id": video_id, "model_name": MODEL})
    last = {}
    while time.time() < deadline:
        time.sleep(15)
        res = agnes.http_json("GET", query, api_key)
        last = res.body or {}
        state = str(last.get("status") or last.get("state") or "").lower()
        if state in agnes.COMPLETED_STATES:
            return last
        if state in agnes.FAILED_STATES:
            raise RuntimeError(f"任务失败: {last}")
    raise RuntimeError(f"轮询超时，最后状态: {last}")


def download(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=120) as resp:
        return resp.read()


def generate(ids: list[str], api_key: str, base: str) -> int:
    REF.mkdir(parents=True, exist_ok=True)
    ok, failed = [], []
    for asset_id in ids:
        dest = REF / f"{asset_id}.png"
        if dest.is_file() and dest.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n":
            print(f"SKIP {asset_id}: 已存在", flush=True)
            ok.append(asset_id)
            continue
        prompt = build_prompt(asset_id)
        seed = 20160526 + int(asset_id[1:]) + (0 if asset_id.startswith("C") else 100)
        try:
            print(f"SUBMIT {asset_id} seed={seed}", flush=True)
            vid, _ = submit(api_key, base, prompt, seed)
            print(f"  queued video_id={vid}", flush=True)
            final = poll(api_key, base, vid)
            url = final.get("url") or final.get("video_url") or final.get("output")
            if not url:
                raise RuntimeError(f"完成但没有 URL: {str(final)[:300]}")
            data = download(url)
            if data[:8] != b"\x89PNG\r\n\x1a\n" and data[:2] != b"\xff\xd8":
                raise RuntimeError(f"下载内容不是图片（{len(data)} 字节）")
            if data[:2] == b"\xff\xd8":
                from PIL import Image
                import io
                data_img = Image.open(io.BytesIO(data)).convert("RGB")
                buf = io.BytesIO()
                data_img.save(buf, "PNG")
                data = buf.getvalue()
            dest.write_bytes(data)
            print(f"  SAVED {dest.name} {len(data)/1024:.0f} KB sha256={digest_bytes(data)[:16]}", flush=True)
            ok.append(asset_id)
        except Exception as exc:  # noqa: BLE001
            print(f"FAIL {asset_id}: {exc}", flush=True)
            failed.append(asset_id)
        time.sleep(3)
    print(f"\nDONE ok={len(ok)} failed={len(failed)}")
    if failed:
        print("失败：", ",".join(failed))
    write_progress()
    return 0 if not failed else 1


def write_progress() -> None:
    done = sorted(p.stem for p in REF.glob("*.png"))
    lines = ["# 参考图进度", "",
             f"已完成 **{len(done)}/40**（{time.strftime('%Y-%m-%d %H:%M')}）", ""]
    for group, prefix in (("人物", "C"), ("场景", "P")):
        ids = [i for i in ALL if i.startswith(prefix)]
        lines.append(f"## {group}（{sum(1 for i in ids if i in done)}/{len(ids)}）")
        lines.append("")
        for i in ids:
            lines.append(f"- {'✅' if i in done else '⬜'} {i}　{ALL[i][:34]}…")
        lines.append("")
    (REF / "PROGRESS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def approve(ids: list[str], note: str) -> int:
    """人工审核通过后登记 sha256，写 approvals.json。"""
    path = REF / "approvals.json"
    doc = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {"assets": {}}
    from PIL import Image
    n = 0
    for asset_id in ids:
        img = REF / f"{asset_id}.png"
        if not img.is_file():
            print(f"MISS {asset_id}: 没有 PNG", flush=True)
            continue
        with Image.open(img) as im:
            w, h = im.size
        doc["assets"][asset_id] = {
            "file": f"reference/{asset_id}.png",
            "sha256": hashlib.sha256(img.read_bytes()).hexdigest(),
            "status": "approved",
            "type": "character" if asset_id.startswith("C") else "scene",
            "dimensions": [w, h],
            "note": note,
        }
        n += 1
        print(f"APPROVED {asset_id} {w}x{h}", flush=True)
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n共登记 {n} 张 → {path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="第三十六期参考图生成与批准")
    parser.add_argument("--plan", action="store_true", help="打印全部提示词")
    parser.add_argument("--generate", action="store_true", help="调用 Agnes 生成")
    parser.add_argument("--batch", type=int, default=0, help="第 N 批（每批 10 张）")
    parser.add_argument("--only", default="", help="指定 ID，逗号分隔")
    parser.add_argument("--approve", default="", help="审核通过后登记这些 ID")
    parser.add_argument("--note", default="人工审核通过", help="批准备注")
    args = parser.parse_args()

    if args.approve:
        ids = [p.strip() for p in args.approve.split(",") if p.strip()]
        return approve(ids, args.note)

    if args.plan:
        for asset_id in ALL:
            print(f"\n[{asset_id}]\n{build_prompt(asset_id)}")
        print(f"\n共 {len(ALL)} 张")
        return 0

    if not args.generate:
        done = len(list(REF.glob("*.png")))
        print(f"已完成 {done}/40。用 --generate 生成，--plan 看提示词，--approve 登记。")
        write_progress()
        return 0

    api_key = os.environ.get("AGNES_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("缺少 AGNES_API_KEY")
    base = os.environ.get("AGNES_BASE_URL", agnes.DEFAULT_BASE_URL)

    if args.only:
        ids = [p.strip() for p in args.only.split(",") if p.strip() in ALL]
    elif args.batch > 0:
        lo = (args.batch - 1) * 10
        ids = list(ALL)[lo:lo + 10]
    else:
        ids = [i for i in ALL if not (REF / f"{i}.png").is_file()]
    if not ids:
        raise SystemExit("没有要生成的项目")
    print(f"将生成 {len(ids)} 张：{ids}", flush=True)
    return generate(ids, api_key, base)


if __name__ == "__main__":
    raise SystemExit(main())
