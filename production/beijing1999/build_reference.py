#!/usr/bin/env python3
"""逐镜首帧生成：每张图出若干候选，人工挑过才登记。

    POST https://apihub.agnes-ai.com/v1/images/generations
    model: agnes-image-2.5-flash，2K / 16:9；带参考图时走 extra_body.image

Agent 沙箱连不上 apihub，必须在 CI runner 上执行（workflow 的 references 模式）。

    python3 production/beijing1999/build_reference.py --plan
    python3 production/beijing1999/build_reference.py --generate --only P04,P05 --variants 2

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
    "Cinematic still from a modern Chinese crime drama, photorealistic live-action film frame, 35mm film look, "
    "low-key lighting, desaturated teal-grey palette, shallow depth of field, fine film grain, natural skin texture, "
    "16:9 widescreen. One single continuous scene seen by one camera: no collage, no split screen, no border. "
    "The lower quarter of the frame stays dark and uncluttered. "
)
NO_TEXT = (
    " Restrained and respectful, no gore. Every surface, screen, tag and paper is completely blank: "
    "absolutely no text, no letters, no numbers, no signs, no logos, no watermark anywhere."
)

# 内置生图工具做的首帧（已在仓库里），这里只留画面说明，不会被 --generate 重画。
MADE_IN_WORKSPACE: dict[str, str] = {}

# prompt 用英文：实测构图和「不出文字」都更稳。refs 是随请求附上的参考图编号。
SCENES: dict[str, dict] = {
    "C01": {"refs": [], "prompt":
        "Character reference portrait of a nineteen-year-old Chinese girl: shoulder-length straight black hair, "
        "cream-colored trench coat, small shoulder bag, bright alert eyes. Upper body, three-quarter view, "
        "plain dark grey backdrop, one soft side light."},
    "C02": {"refs": [], "prompt":
        "Character reference portrait of a Chinese woman in her early fifties: bobbed greying black hair, dark padded "
        "jacket, anxious but stubborn eyes. Upper body, three-quarter view, plain dark grey backdrop, one soft side light."},
    "C03": {"refs": [], "prompt":
        "Character reference portrait of a Chinese construction worker in his mid thirties: sun-darkened skin, short "
        "black hair, dusty dark-blue work jacket, shifty avoiding eyes. Upper body, three-quarter view, plain dark grey "
        "backdrop, one soft side light."},
    "C04": {"refs": [], "prompt":
        "Character reference portrait of a Chinese detective around forty: short black hair, dark casual jacket, tired "
        "focused eyes. Upper body, three-quarter view, plain dark grey backdrop, one soft side light."},
    "P01": {"refs": [], "prompt":
        "Deep inside a sealed concrete basement storeroom, a hand-held flashlight beam cuts the dark and lands on a "
        "motionless dark shape in the corner behind pipes; dust floats in the beam; rough cement walls and overhead "
        "pipes; more than two thirds of the frame black."},
    "P02": {"refs": [], "prompt":
        "Night outside a large Chinese railway station square around 1999, the lit entrance ramp of an underground "
        "garage glowing white, a taxi passing with motion blur, sparse travellers with bags, cold autumn night, "
        "overhead wires, deep perspective."},
    "P03": {"refs": ["C01"], "prompt":
        "Inside a concrete underground parking garage, the same nineteen-year-old Chinese girl as in the reference image "
        "steps out of a beige sedan and locks it, small shoulder bag in hand, cold white ceiling light pooling on the "
        "cement floor, rows of pillars."},
    "P04": {"refs": ["C01"], "prompt":
        "Night sidewalk, the same girl as in the reference image seen from behind in her cream trench coat walking "
        "toward an office building with lit glass doors, street lamps stretching her shadow long on the pavement."},
    "P05": {"refs": [], "prompt":
        "Inside a parking attendant's booth at night, seen over the shoulder of a uniformed guard in silhouette looking "
        "out the window; through the glass a small figure with a shoulder bag crosses the parking court; desk lamp warm "
        "glow on the glass."},
    "P06": {"refs": ["C02"], "prompt":
        "A plain bedroom in grey morning light, the same Chinese mother as in the reference image in a dark jacket "
        "touches the neat empty bedsheet, her hand frozen mid-air above it, untouched pillow, quiet grief."},
    "P07": {"refs": ["C02"], "prompt":
        "In the morning lobby of an office building, the same mother as in the reference image grips her bag strap while "
        "the receptionist behind the desk shakes her head, wall clock, people passing through the revolving door blurred."},
    "P08": {"refs": ["C02", "C04"], "prompt":
        "At a police station counter under harsh fluorescent light, the same detective as in the reference image flips "
        "open a blank registration ledger, pen resting beside it; on the other side the mother's hands are twisted "
        "together; cold white light."},
    "P09": {"refs": [], "prompt":
        "Close-up of a street bulletin board, one weather-curled poster showing only a girl's photograph with completely "
        "blank paper around it, rusted pins, pedestrians blurring past in the background."},
    "P10": {"refs": ["C04"], "prompt":
        "In a cold police archive room, the same detective as in the reference image pulls a kraft cardboard file box "
        "from a shelf of identical boxes, fingers brushing off thin dust, fluorescent hum, narrow aisle."},
    "P11": {"refs": [], "prompt":
        "Daytime outside a glass-curtain-wall office building, crowds passing through revolving doors, autumn sunlight "
        "patches moving on the ground, everyone walking fast, anonymity."},
    "P12": {"refs": ["C02"], "prompt":
        "Overhead shot of a family dining table, a clean empty bowl with a pair of chopsticks laid neatly on top, the "
        "same mother's hands straightening the bowl again, steam rising from a dish nearby, warm home light."},
    "P13": {"refs": ["C04"], "prompt":
        "Deep in an archive aisle, the same detective as in the reference image slides a kraft file box back onto the "
        "shelf and squares it flush, endless rows of identical boxes, one cold light at the far end."},
    "P14": {"refs": [], "prompt":
        "At the rusted steel door of a sealed warehouse, a man's back in work clothes holds a flashlight as he pulls the "
        "long-stiff door open a hand's width, a blade of light cutting into the pitch dark, dust swirling in the beam."},
    "P15": {"refs": [], "prompt":
        "Handheld flashlight point of view inside the sealed basement: the beam settles on a motionless dark shape in the "
        "corner behind pipes, dust suspended, more than two thirds of the frame black, extreme high contrast."},
    "P16": {"refs": [], "prompt":
        "Cold forensic lamp on the concrete floor: an open kraft paper bag with a few cosmetics spilled beside it and "
        "the corner of a yellowed newspaper poking out of the bag; completely blank print; high angle close-up."},
    "P17": {"refs": ["C02"], "prompt":
        "On a bright identification table, a sealed evidence bag under the light; in the blurred background the same "
        "mother as in the reference image covers her face with both hands; cold white light, shallow focus."},
    "P18": {"refs": [], "prompt":
        "Beside a forensic light box, a completely blank report form lies open with a pen resting on the signature line, "
        "a doctor's silhouette pausing at the glowing panel, cold light against dark room."},
    "P19": {"refs": ["C03"], "prompt":
        "Inside an unfinished underground construction floor around 1999, three workers in dusty dark-blue jackets "
        "squat in a row eating from bowls, one of them the same worker as in the reference image, bare pipes overhead, "
        "one yellow work lamp, scaffolding and cement bags."},
    "P20": {"refs": ["C04"], "prompt":
        "In a small night guard room, the same detective as in the reference image listens as an elderly gatekeeper in "
        "a cap gestures outward with his hand, yellow desk lamp, black window."},
    "P21": {"refs": ["C03", "C04"], "prompt":
        "In a bare interrogation room under cold light, the same worker as in the reference image stands leaning both "
        "hands on the table, across from the same detective who stays seated and unmoved, an enamel cup steaming."},
    "P22": {"refs": ["C04", "C03"], "prompt":
        "Another corner of the interrogation room: the same detective writes in a notebook, pen scratching, across the "
        "table the same worker sits head bowed, two silhouettes, cold fluorescent light."},
    "P23": {"refs": [], "prompt":
        "Morning at the stone steps of a procuratorate building, a dark leather briefcase carried up the steps, the "
        "national emblem only a backlit outline above the door, cold dawn light."},
    "P24": {"refs": [], "prompt":
        "A long detention-centre corridor with high barred windows, an empty stretcher bed wheeled toward the far end, "
        "an iron door closing, floor striped with cold light and shadow."},
    "P25": {"refs": ["C03"], "prompt":
        "In a courtroom, two men in dark clothes stand side by side at the defendants' dock seen from behind, one of "
        "them the same worker as in the reference image, judge's bench blurred beyond, cold grey light from high "
        "windows on their shoulders."},
    "P26": {"refs": [], "prompt":
        "Close-up of the judge's bench: three uneven stacks of interview transcripts side by side, a gavel resting "
        "beside them, a hand with glasses resting on the top stack, cold grey desk light."},
    "P27": {"refs": [], "prompt":
        "Close-up of a gavel striking its block, papers lifting slightly from the impact, backlit silhouette only, "
        "blurred gallery behind, cold grey courtroom light."},
    "P28": {"refs": [], "prompt":
        "Outside a high court gate in cold morning light, a police car driving down the ramp away from the camera, "
        "long shadows across the stone steps, closed gates, flag pole swaying."},
    "P29": {"refs": ["C03"], "prompt":
        "From inside the courthouse doorway looking out into glaring sun: the backs of two men descending the steps "
        "merge into a backlit crowd of silhouettes, one of them the same worker as in the reference image, lens flare."},
    "P30": {"refs": ["C01"], "prompt":
        "Late night on the empty sidewalk below an office tower, the same girl as in the reference image seen far away "
        "from behind in her cream trench coat walking alone, street lamps dropping pools of orange light one after one, "
        "darkness at the end of the road."},
}

FIRST_WAVE = ["C01", "C03", "P15"]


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
