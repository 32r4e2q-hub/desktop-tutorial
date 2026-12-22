#!/usr/bin/env python3
"""逐镜首帧生成：每张图出若干候选，人工挑过才登记。

    POST https://apihub.agnes-ai.com/v1/images/generations
    model: agnes-image-2.5-flash，2K / 16:9；带参考图时走 extra_body.image

Agent 沙箱连不上 apihub，必须在 CI runner 上执行（workflow 的 references 模式）。

    python3 production/japan_locker_case/build_reference.py --plan
    python3 production/japan_locker_case/build_reference.py --generate --only P04,P05 --variants 2

候选写进 reference/candidates/<ID>_a.jpg、_b.jpg……，不会覆盖已登记的首帧；
看过以后用 approve_references.py 选定。
"""
from __future__ import annotations

import argparse
import base64
import concurrent.futures
import hashlib
import io
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REF = HERE / "reference"
CANDIDATES = REF / "candidates"
BASE = "https://apihub.agnes-ai.com"
MODEL = "agnes-image-2.5-flash"
TARGET = (1920, 1080)

LOOK = (
    "Cinematic still from a modern Japanese crime drama, photorealistic live-action film frame, 35mm film look, "
    "low-key lighting, desaturated teal-grey palette, shallow depth of field, fine film grain, natural skin texture, "
    "16:9 widescreen. One single continuous scene seen by one camera: no collage, no split screen, no border. "
    "The lower quarter of the frame stays dark and uncluttered. "
)
NO_TEXT = (
    " Restrained and respectful, no gore. Every surface, screen, tag and paper is completely blank: "
    "absolutely no text, no letters, no numbers, no signs, no logos, no watermark anywhere."
)

# 内置生图工具做的首帧（已在仓库里），这里只留画面说明，不会被 --generate 重画。
MADE_IN_WORKSPACE = {
    "C01": "人物设定：四十九岁消瘦女性，及肩黑发夹灰白，深米色旧羊毛大衣，灰毛衣，黑布包",
    "C02": "人物设定：五十多岁管理员，藏青工作服与工作帽，细边银框眼镜",
    "P01": "从漆黑的柜子里往外看，门缝里一只眼睛、两只手",
    "P02": "微距：手把空白硬币推进投币口，红灯",
    "P03": "车站通道，下层储物柜没锁，露出黄色行李箱一角，雨衣人影走远",
    "P06": "女人投币，侧头看身后",
    "P08": "女人背影站在小警署门口，一盏红灯",
    "P13": "地下储藏室，黄色行李箱，管理员关门离开",
    "P14": "从箱子里往上看，两名管理员惊住",
    "P15": "驼背老奶奶的背影，铁路边小巷，暖光",
    "P16": "白手套、浅绿毛巾、黑色有线耳机",
    "P17": "柏青哥店，刑警给老人看空白卡片",
    "P18": "监控墙前两名刑警的背影",
}

# prompt 用英文：实测构图和「不出文字」都更稳。refs 是随请求附上的参考图编号。
SCENES: dict[str, dict] = {
    "C03": {"refs": [], "prompt":
        "Character reference portrait of a very thin Japanese man in his mid seventies: short white hair, deep wrinkles, "
        "gentle tired eyes, light grey stubble, worn brown knitted cardigan over a faded grey shirt. Upper body, "
        "three-quarter view, plain dark grey backdrop, one soft side light."},
    "P04": {"refs": [], "prompt":
        "Point of view from deep inside a small pitch-dark abandoned concrete storage room. A rusty steel door at the far end "
        "has just been pulled open a hand's width, and one hard blade of white daylight cuts across the dusty floor toward "
        "the camera. In the bright gap stands the backlit silhouette of a cleaning worker in a cap holding a mop bucket, "
        "frozen on the threshold. Thick dust swirls in the beam, cobwebs glow at the door frame. At the right edge, half "
        "swallowed by darkness, the vague outline of an old golf bag leaning on the wall. More than two thirds of the frame "
        "is black. Extreme high contrast."},
    "P05": {"refs": ["C01"], "prompt":
        "Rainy night in an old Tokyo backstreet beside a railway. The same thin woman as in the reference image, dark beige "
        "wool coat, black cloth bag, seen from behind and small in the frame, walks alone toward a row of dark steel coin "
        "lockers standing in a narrow passage beside a shabby building. One bare fluorescent tube above the lockers gives "
        "cold light. High above, an elevated commuter train passes with a streak of lit windows. Wet asphalt reflects soft "
        "blurred pink and red glow from out-of-focus lamps. Steam, puddles, a parked bicycle, overhead wires, deep perspective."},
    "P07": {"refs": ["C01"], "prompt":
        "Split-depth composition inside a cramped old Japanese apartment. Sharp left foreground: on a low wooden table lies one "
        "small worn locker key on a plain blank round plastic tag, lit by a weak amber lamp. Out of focus in the right background, "
        "at the end of the narrow entrance hall, the same thin woman as in the reference image, dark beige wool coat, stands "
        "outside in the cold blue corridor clutching her black cloth bag, looking back into the room in shock, while the arm of "
        "a person inside is pushing the front door shut on her. Tense domestic drama."},
    "P09": {"refs": ["C01"], "prompt":
        "Warm faded memory. A small cheap Tokyo hotel room at night. The same thin woman as in the reference image, a few years "
        "younger, wearing a loose grey sweater, sits on the carpet leaning against the side of the bed, seen in dark side "
        "profile, head lowered in silent grief, both arms holding a neatly folded flat white bath towel against her chest. "
        "The towel is folded flat like laundry. One small amber bedside lamp behind her, rain running down the window with a soft "
        "blurred pink glow outside. Everything is still. Deep shadows."},
    "P10": {"refs": ["P01"], "prompt":
        "Point of view from deep inside the same dark steel locker as in the reference image, looking out, but now the door has "
        "been swung fully open. Framed by the black square of the locker opening, two Japanese uniformed police officers in dark "
        "navy uniforms and one plain-clothes detective stand in blue dusk light and look in. One officer holds a flashlight whose "
        "beam flares toward the lens and lights the scratched metal floor. The older officer in the middle has just taken off his "
        "cap, holds it to his chest and lowers his head, grief on his face. Solemn, silent."},
    "P11": {"refs": ["C01"], "prompt":
        "Small bare police interview room. Over-the-shoulder shot from behind the same thin woman as in the reference image: "
        "shoulder-length black hair with grey streaks, dark beige wool coat, her back and one hunched shoulder dark and out of "
        "focus on the left. Across the plain table a middle-aged Japanese policewoman in a dark navy uniform has stopped "
        "writing, pen frozen above a blank sheet of paper, and looks up at her with pity in her eyes. The woman's thin hands are "
        "clenched together on the table. A cup of tea steams untouched. One cold overhead lamp, dark walls."},
    "P12": {"refs": ["P12"], "prompt":
        "Edit the reference image and keep the same camera, lockers, light, attendant and suitcase. Remove the tall "
        "person in the long dark hooded coat on the right completely and show the empty polished station floor and "
        "pillars there instead. Remove the small label on the attendant's jacket, his navy work jacket is plain. The "
        "Japanese attendant in his fifties, navy cap and thin silver glasses, crouches and drags the heavy old "
        "scratched yellow suitcase out of the open lower locker with both hands, shoulders leaning back with effort, "
        "frowning. A few tiny blurred commuters remain only in the far distance."},
    "P19": {"refs": [], "prompt":
        "Dark forensic workshop. On a turntable stands an unfinished grey clay head of an elderly Japanese woman, a facial "
        "reconstruction sculpted from a skull cast: short hair, deep wrinkles, calm closed mouth, eyes open but blank clay. One "
        "hard side light leaves half of the clay face in darkness. The hands of a forensic sculptor smooth the clay cheek with a "
        "thumb. Sculpting tools and a bowl of water on the bench. In the blurred background two detectives in dark suits stand "
        "watching in silence. Medium close-up."},
    "P20": {"refs": [], "prompt":
        "The camera is hidden inside a dark floor-level coin locker and looks out into a train station. The black "
        "inner walls of the locker fill the left, right, top and bottom edges like a picture frame. At the very "
        "bottom left, extremely close and strongly out of focus, only the rounded top corner of one old "
        "mustard-yellow suitcase standing inside this same locker. The locker door hangs half open to the right, "
        "unlocked. Through the opening: a wide empty station hall with a polished floor and pale morning light. One "
        "single distant person in a long dark hooded raincoat, seen from behind, slightly blurred, impossible to "
        "identify, walks away toward the bright exit without looking back. Nobody else, no other suitcase, no other "
        "lockers visible. Strong contrast, eerie calm."},
    "P21": {"refs": [], "prompt":
        "Back yard of an old four-storey Japanese apartment block at dusk in October. Along a low concrete annex stands a row of "
        "six identical narrow rusty steel storage-room doors, all shut. Wet dead leaves on the ground, a child's bicycle, laundry "
        "on the balconies above, one window glowing warm yellow. The last door on the right is in deep shadow. Wide shot, low "
        "camera, overcast blue dusk, lonely everyday place."},
    "P22": {"refs": ["P04"], "prompt":
        "Inside the same dark concrete storage room as in the reference image, now a tight medium close-up. A Japanese cleaning "
        "worker of about fifty-five in a grey-blue work uniform, cap and white cotton gloves stands in the doorway with white "
        "daylight behind him, a flashlight raised in one hand, a bucket in the other. The beam points past the camera to "
        "something off screen. His face is lit by the bounce of the light: eyes widening, mouth slightly open, he has just "
        "stopped breathing. Dust floats in the beam. Everything else is black."},
    "P23": {"refs": [], "prompt":
        "Inside a dark windowless concrete storage room, nobody there. One round flashlight beam falls on a grimy grey wall thick "
        "with dust. In the light, the dust leaves a faint paler clean patch in the soft vague shape of a seated person's head "
        "and shoulders, as if someone had leaned there for many years. At the foot of the wall stand one pair of old worn "
        "brown leather men's shoes placed neatly side by side, covered with dust. Dust floats in the beam. Everything outside "
        "the circle of light is black. Quiet, sad, minimal."},
    "P24": {"refs": [], "prompt":
        "Corner of an abandoned windowless concrete storage room. Only two objects, both leaning against the grimy "
        "bare wall: one old dark golf bag, and one pair of long narrow boards that look like old skis. Both are "
        "covered with a thick layer of grey dust and draped in cobwebs. The concrete floor is completely empty and "
        "dusty, with no blanket, no kettle, no furniture and nothing else. A slanting blade of cold daylight from a "
        "half-open rusty steel door cuts across them, dust floating in it. Still life, medium shot, brown-grey tones, "
        "deep shadows."},
    "P25": {"refs": ["C03"], "prompt":
        "Seen through the narrow gap of a rusty steel door. Inside a tiny windowless concrete storage room, the same thin old "
        "Japanese man as in the reference image, brown cardigan, sits on an old blanket on the floor with his back against the "
        "wall, pouring hot water from a small kettle into a cup, steam rising. One small amber battery lantern beside him is the "
        "only warm light. A golf bag and folded boards stand in the dark corner behind. He is calm, lonely, dignified. The dark "
        "door edges frame the picture on both sides."},
    "P26": {"refs": ["C03"], "prompt":
        "Close shot from inside a dark concrete storage room. The same thin old Japanese man as in the reference image, brown "
        "cardigan, stands just inside a rusty steel door and slowly pulls it shut with one wrinkled hand. A narrow strip of warm "
        "evening light from outside falls across half of his face and one eye as he takes a last look out. The rest of the "
        "frame is black. Quiet, resigned, extremely high contrast."},
    "P27": {"refs": [], "prompt":
        "Camera flat on the concrete floor inside a pitch-black storage room, facing a closed rusty steel door. The only light is "
        "a thin bright horizontal line under the door that spills a little onto the dusty floor. In that line of light the dark "
        "shadows of two passing feet of someone walking by outside. Dust floats near the floor. Almost the whole frame is black. "
        "Minimal, tense."},
    "P28": {"refs": [], "prompt":
        "Light rain at dusk in the back yard of an old Japanese apartment block. A Japanese detective of about sixty in a long grey "
        "raincoat, seen from behind, stands alone in front of one open rusty storage-room door, his hat held in one hand, head "
        "bowed. In his other hand a small bunch of white chrysanthemums. The room beyond the doorway is completely black. Wet "
        "ground reflects blue light, one warm window far above. Medium wide shot, mourning, silence."},
    "P29": {"refs": [], "prompt":
        "A long pitch-dark concrete corridor seen slightly from the side. On the wall, well apart from each other, three different "
        "closed metal doors, each under its own small overhead lamp: first a small square steel coin-locker door, second a taller "
        "grey station-locker door, third a narrow rusty storage-room door. On the floor in front of the first lies one neatly "
        "folded white towel, in front of the second stands one old scratched yellow suitcase, in front of the third one pair of "
        "worn brown leather shoes. Three separate pools of light, everything else black. Symbolic, still, symmetrical."},
    "P30": {"refs": ["P29"], "prompt":
        "Edit the reference image and keep the same dark corridor, the same camera position, the same three lamps and "
        "the same three objects on the floor. The only change: every door now stands open and warm golden light pours "
        "out of it with drifting dust. On the left, the small square steel locker stays small and square on the wall, "
        "its little door swung open, glowing inside, empty. In the middle, the tall grey door behind the yellow "
        "suitcase is swung open, glowing inside, empty. On the right, the narrow rusty door behind the brown shoes is "
        "swung open, glowing inside, empty. Nobody in the picture."},
}

ALL = {**{k: {"refs": [], "prompt": v, "workspace": True} for k, v in MADE_IN_WORKSPACE.items()}, **SCENES}
# 后面的图会拿前面的图当参考，按这个先后分批跑。
FIRST_WAVE = ["C03", "P04", "P29"]


def build_prompt(asset_id: str) -> str:
    return LOOK + SCENES[asset_id]["prompt"] + NO_TEXT


def reference_path(asset_id: str) -> Path:
    """已登记的首帧优先；还没登记时用第一张候选。"""
    for path in (REF / f"{asset_id}.jpg", CANDIDATES / f"{asset_id}_a.jpg"):
        if path.is_file():
            return path
    raise FileNotFoundError(f"{asset_id}: 还没有可用的参考图")


def data_uri(path: Path) -> str:
    return "data:image/jpeg;base64," + base64.b64encode(path.read_bytes()).decode()


def post(payload: dict, key: str) -> dict:
    req = urllib.request.Request(BASE + "/v1/images/generations", data=json.dumps(payload).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=360) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def normalise(raw: bytes) -> tuple[bytes, list[int]]:
    """居中裁成严格 16:9，缩到 1920×1080，存高质量 JPEG。"""
    from PIL import Image

    im = Image.open(io.BytesIO(raw)).convert("RGB")
    source = list(im.size)
    w, h = im.size
    if w * 9 > h * 16:
        nw = h * 16 // 9
        im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = w * 9 // 16
        im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    if im.size[0] > TARGET[0]:
        im = im.resize(TARGET, Image.LANCZOS)
    out = io.BytesIO()
    im.save(out, "JPEG", quality=94, subsampling=0, optimize=True)
    return out.getvalue(), source


def generate_one(asset_id: str, variant: str, key: str, force: bool) -> dict:
    dest = CANDIDATES / f"{asset_id}_{variant}.jpg"
    row = {"id": asset_id, "variant": variant, "file": dest.relative_to(HERE).as_posix()}
    if dest.is_file() and not force:
        return {**row, "status": "exists"}
    extra: dict = {"response_format": "url"}
    refs = SCENES[asset_id]["refs"]
    if refs:
        extra["image"] = [data_uri(reference_path(r)) for r in refs]
    payload = {"model": MODEL, "prompt": build_prompt(asset_id), "size": "2K", "ratio": "16:9", "extra_body": extra}
    last = ""
    for attempt in range(1, 7):
        started = time.time()
        try:
            body = post(payload, key)
            item = (body.get("data") or [{}])[0]
            if item.get("b64_json"):
                raw = base64.b64decode(item["b64_json"])
            elif item.get("url"):
                with urllib.request.urlopen(item["url"], timeout=180) as r:
                    raw = r.read()
            else:
                raise RuntimeError(f"响应里既无 b64 也无 url: {str(body)[:300]}")
            data, source = normalise(raw)
            dest.write_bytes(data)
            print(f"OK   {dest.name} {source} {len(data)//1024}KB {time.time()-started:.0f}s", flush=True)
            return {**row, "status": "ok", "source_size": source, "refs": refs,
                    "sha256": hashlib.sha256(data).hexdigest(), "seconds": round(time.time() - started)}
        except urllib.error.HTTPError as exc:
            last = f"HTTP {exc.code}: {exc.read().decode('utf-8', 'replace')[:300]}"
            wait = 40 if exc.code == 429 else 15
        except Exception as exc:  # noqa: BLE001
            last, wait = f"{type(exc).__name__}: {exc}"[:300], 15
        print(f"RETRY {dest.name} #{attempt} {last}", flush=True)
        time.sleep(wait)
    print(f"FAIL {dest.name} {last}", flush=True)
    return {**row, "status": "failed", "error": last}


def main() -> int:
    ap = argparse.ArgumentParser(description="逐镜首帧候选生成")
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--generate", action="store_true")
    ap.add_argument("--only", default="")
    ap.add_argument("--variants", type=int, default=2)
    ap.add_argument("--start", default="a", help="候选起始字母；补画时用 c、d……避免覆盖")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    if args.plan or not args.generate:
        for i, row in ALL.items():
            print(f"\n[{i}] refs={row['refs']}\n{row['prompt'] if row.get('workspace') else build_prompt(i)}")
        print(f"\n共 {len(ALL)} 张，其中 {len(SCENES)} 张由本脚本生成")
        return 0

    key = os.environ.get("AGNES_API_KEY", "").strip()
    if not key:
        raise SystemExit("缺少 AGNES_API_KEY")
    wanted = [x.strip() for x in args.only.split(",") if x.strip()] or list(SCENES)
    unknown = [x for x in wanted if x not in SCENES]
    if unknown:
        raise SystemExit("未知或不由本脚本生成的编号：" + ", ".join(unknown))
    letters = [chr(ord(args.start) + i) for i in range(max(1, args.variants))]
    CANDIDATES.mkdir(parents=True, exist_ok=True)

    rows = []
    waves = [[i for i in wanted if i in FIRST_WAVE], [i for i in wanted if i not in FIRST_WAVE]]
    for wave in waves:
        jobs = [(i, letter) for i in wave for letter in letters]
        if not jobs:
            continue
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
            rows += list(pool.map(lambda j: generate_one(j[0], j[1], key, args.force), jobs))
    (CANDIDATES / "log.json").write_text(json.dumps(
        {"model": MODEL, "run_id": os.getenv("GITHUB_RUN_ID"),
         "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "rows": rows},
        ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    bad = [f"{r['id']}_{r['variant']}" for r in rows if r["status"] == "failed"]
    print(f"\nDONE ok={sum(r['status'] == 'ok' for r in rows)} fail={len(bad)} {' '.join(bad)}", flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
