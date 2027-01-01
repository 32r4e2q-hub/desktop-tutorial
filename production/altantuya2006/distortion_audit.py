#!/usr/bin/env python3
"""第55期严格畸变审查 + 不合格片段自动重做调度（CI 内执行，clips 模式之后）。

引擎自带 qc.py 只做灰度曝光/静止抽样，明确声明「不能可靠检测解剖畸变」。
本脚本在严格档（STRICT）下对每镜源片抽 6 帧，逐项检查：
  1. 解码/白屏/黑屏/闪烁/静止
  2. 过饱和/过曝/AI 塑料磨皮感（去 AI 味质量门）
  3. 清晰正脸（本片禁止清晰正脸与真人肖像对应）
  4. 人体比例、肤色连通域异常（多余肢体/融合手指/拉长形变）
  5. 相邻帧光流突变（时间性形变/闪烁）
  6. 镜头内硬切（相邻秒帧结构相关度过低 = 中途换景/换机位，违反单镜连续）
  7. 接触表存在性

任一硬项失败即判该镜不合格，写出 qa/auto_retry_seeds.json 与
qa/auto_retry_variants.json；build_story.py 读取后改变该镜 seed 与提示词强化约束，
由 workflow 调用 generate.py --clips-only --payload '{"only":"..."}' 自动重做。
宁严勿松：每镜最多 3 次重做、最多 3 轮；超限则 ESCALATE 并返回失败，绝不静默放行。

    python3 production/altantuya2006/distortion_audit.py --round 1
    # 返回码 0=全部通过；2=有不合格镜，已准备自动重做；1=超限或致命错误
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCES = ROOT / "work" / "altantuya2006" / "sources"
QA = HERE / "qa"

SAMPLE_TIMES = "fps=1，逐秒抽 6 帧（0–6 秒段）"
W, H = 480, 270
MAX_ROUNDS = 5
MAX_RETRIES_PER_SHOT = 5
# 每轮最多重做 10 镜，按失败项数量降序，控制 Agnes 额度与 429 风险
MAX_RETRIES_PER_ROUND = 10

# 严格档阈值：针对解剖畸变/画面崩坏从严；AI 味质量门用复合条件避免把暖光、正常运镜误判
THRESHOLDS = {
    "whiteout_ratio": 0.96,
    "blackout_ratio": 0.98,
    "flicker_luma_jump": 42.0,
    "flicker_frame_diff": 68.0,
    "freeze_diff": 0.35,
    "freeze_run": 3,
    "mean_saturation": 0.68,
    "high_saturation_ratio": 0.38,
    "overexposure_ratio": 0.18,
    "laplacian_var_min": 18.0,
    "skin_laplacian_var_min": 6.0,
    "skin_area_max_ratio": 0.16,
    "skin_blob_aspect_max": 5.0,
    "skin_blob_min_area": 0.015,
    "human_aspect_min": 0.22,
    "human_aspect_max": 0.85,
    "flow_p95_max": 60.0,
    "flow_mean_max": 22.0,
    # 1fps 相邻帧灰度结构相关度（去均值归一化）：正常单镜 ≥0.69，硬切 ≤0.30
    "scene_cut_ncc_min": 0.50,
}

VARIANT_BASE = (
    "重做强化约束：五指分离且手部结构自然，身体与面部轮廓准确无多余肢体，"
    "皮肤保留真实毛孔与瑕疵但不得磨皮，低饱和不过曝，无闪烁与画面突变，"
    "不出现清晰正脸，不出现任何文字与武器。"
)

# 定向修正：按实际失败项追加针对性提示词，而不是只换随机种子
VARIANT_FIXES = {
    "overexposure": (
        "定向修正过曝：大幅压低顶光与整体曝光，改暗调实用光源，"
        "纸张与光盘改为泛灰旧纸与哑光浅灰盘面，保留高光层次与暗部细节，"
        "高亮像素面积严格受控，绝不允许大片死白。"
    ),
    "ai_oversaturation": "定向修正过饱和：再降一档饱和度，以冷灰蓝纪实色调为主，禁止艳丽色块。",
    "flicker": "定向修正闪烁：锁定光源与色温，取消任何频闪灯与快速明暗切换，保持连续稳定曝光。",
    "frame_jump": "定向修正帧间突变：运镜与主体动作均放慢并连贯，禁止突然切光或瞬移。",
    "clear_front_face_forbidden": "定向修正正脸：人物只保留背影、肩线或手部局部，绝对不出现可辨识正脸。",
    "skin_blob_anatomy_distortion": "定向修正解剖异常：手部与肢体完全自然，禁止多余手指、融合与扭曲拉长。",
    "human_proportion_distortion": "定向修正人体比例：严格真实人体比例，透视自然无拉伸。",
    "ai_plastic_too_smooth": "定向修正塑料感：增加真实颗粒、细纹与微瑕疵，不要磨皮与光滑CG质感。",
    "wax_skin_no_texture": "定向修正蜡像肤质：保留毛孔、细纹与真实油光，绝不做平滑处理。",
    "temporal_morph_or_abrupt_motion": "定向修正时间性形变：运动平滑连续，禁止形变抖动与跳帧。",
    "freeze": "定向修正静止：加入真实连续微动（呼吸、纸页、光影变化），避免画面凝滞。",
    "internal_scene_cut": (
        "定向修正镜头内硬切：全片必须是同一场景、同一机位、同一光线条件下的连续单镜头，"
        "从第一帧到最后一帧不得出现剪辑点、换景、换机位、跳轴或前后两段不同场景拼接；"
        "人物动作与运镜一气呵成，首尾保持同一空间关系与同一主体。"
    ),
}


def variant_for(failures: list[str], round_no: int, attempt: int) -> str:
    fixes = []
    for key, text in VARIANT_FIXES.items():
        if any(key in f for f in failures):
            fixes.append(text)
    if not fixes:
        fixes.append("定向修正：重新取景并微偏移构图，保持同一事实内容。")
    return (
        f"{VARIANT_BASE} {' '.join(fixes)} "
        f"（严格畸变审查第{round_no}轮·定向修正第{attempt}次）"
    )


def extract_frames(path: Path) -> list[np.ndarray]:
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path),
        "-vf", f"fps=1,scale={W}:{H}:flags=area,format=rgb24",
        "-frames:v", "6", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
    ])
    size = W * H * 3
    count = len(raw) // size
    if count < 4:
        raise RuntimeError(f"抽帧不足：{count}")
    return [np.frombuffer(raw[i * size:(i + 1) * size], dtype=np.uint8).reshape(H, W, 3)
            for i in range(count)]


def skin_mask(frame: np.ndarray) -> np.ndarray:
    ycrcb = cv2.cvtColor(frame, cv2.COLOR_RGB2YCrCb)
    y, cr, cb = ycrcb[:, :, 0], ycrcb[:, :, 1], ycrcb[:, :, 2]
    # 限制亮度与 Cr-Cb 区间，排除钠灯/暖木色高光被误判为皮肤
    mask = ((y >= 60) & (y <= 215) & (cr >= 138) & (cr <= 170) &
            (cb >= 80) & (cb <= 120) & (cr.astype(np.int16) - cb.astype(np.int16) >= 28)).astype(np.uint8) * 255
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    return mask


def build_hog():
    """兼容不同 opencv-python-headless 版本；不可用时仍以其余严格项把关。"""
    desc = getattr(cv2, "HOGDescriptor", None)
    if desc is None:
        try:
            from cv2 import objdetect  # noqa: PLC0415
            desc = getattr(objdetect, "HOGDescriptor", None)
        except Exception:  # noqa: BLE001
            desc = None
    if desc is None:
        return None
    try:
        detector = desc()
        detector.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
        return detector
    except Exception:  # noqa: BLE001
        return None


def build_face_cascade():
    candidates = []
    try:
        candidates.append(str(Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"))
    except Exception:  # noqa: BLE001
        pass
    candidates += [
        "/usr/share/opencv4/haarcascades/haarcascade_frontalface_default.xml",
        "/usr/local/share/opencv4/haarcascades/haarcascade_frontalface_default.xml",
    ]
    for path in candidates:
        if Path(path).is_file():
            cascade = cv2.CascadeClassifier(path)
            if not cascade.empty():
                return cascade
    return None


def audit_shot(sid: str, story_shot: dict, hog,
               face_cascade) -> dict:
    path = SOURCES / f"{sid}.mp4"
    failures: list[str] = []
    metrics: dict = {}
    contact = QA / f"{sid}.jpg"
    if not contact.is_file() or contact.stat().st_size < 5000:
        failures.append("missing_or_tiny_contact_sheet")
    if not path.is_file():
        return {"id": sid, "passed": False, "failures": ["missing_source"] + failures, "metrics": metrics}

    try:
        frames = extract_frames(path)
    except Exception as exc:  # noqa: BLE001
        return {"id": sid, "passed": False, "failures": [f"decode_error:{type(exc).__name__}"] + failures, "metrics": metrics}

    grays = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in frames]
    laplacians = [float(cv2.Laplacian(g, cv2.CV_64F).var()) for g in grays]
    metrics["laplacian_vars"] = [round(v, 1) for v in laplacians]
    metrics["min_laplacian_var"] = round(min(laplacians), 1)
    metrics["max_laplacian_var"] = round(max(laplacians), 1)

    diffs = []
    luma_jumps = []
    flows = []
    for ga, gb in zip(grays, grays[1:]):
        diffs.append(float(np.abs(ga.astype(np.int16) - gb.astype(np.int16)).mean()))
        luma_jumps.append(abs(float(ga.mean()) - float(gb.mean())))
        flow = cv2.calcOpticalFlowFarneback(ga, gb, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        mag = np.sqrt(flow[:, :, 0] ** 2 + flow[:, :, 1] ** 2)
        flows.append((float(np.percentile(mag, 95)), float(mag.mean())))
    metrics["frame_diffs"] = [round(v, 2) for v in diffs]
    metrics["luma_jumps"] = [round(v, 2) for v in luma_jumps]
    metrics["flow_p95"] = [round(v[0], 2) for v in flows]
    metrics["flow_mean"] = [round(v[1], 2) for v in flows]

    if max(luma_jumps) > THRESHOLDS["flicker_luma_jump"]:
        failures.append("flicker_luma_jump")
    if max(diffs) > THRESHOLDS["flicker_frame_diff"]:
        failures.append("flicker_frame_diff")
    if max(f[0] for f in flows) > THRESHOLDS["flow_p95_max"] and max(f[1] for f in flows) > THRESHOLDS["flow_mean_max"]:
        failures.append("temporal_morph_or_abrupt_motion")

    # 镜头内硬切检测：相邻秒帧去均值结构相关度。单镜连续镜头 ≥0.69，硬切 ≤0.30。
    prepped = [cv2.GaussianBlur(cv2.resize(g, (64, 36), interpolation=cv2.INTER_AREA).astype(np.float32),
                                (5, 5), 0) for g in grays]
    scene_ncc = []
    for a, b in zip(prepped, prepped[1:]):
        a0 = a - float(a.mean())
        b0 = b - float(b.mean())
        denom = float(np.sqrt((a0 * a0).sum()) * np.sqrt((b0 * b0).sum())) + 1e-6
        scene_ncc.append(round(float((a0 * b0).sum() / denom), 3))
    metrics["scene_ncc"] = scene_ncc
    metrics["scene_ncc_min"] = min(scene_ncc) if scene_ncc else 1.0
    if scene_ncc and min(scene_ncc) < THRESHOLDS["scene_cut_ncc_min"]:
        failures.append("internal_scene_cut")

    run = 0
    for d in diffs:
        run = run + 1 if d < THRESHOLDS["freeze_diff"] else 0
        if run >= THRESHOLDS["freeze_run"] - 1:
            failures.append("suspected_freeze")
            break

    face_hits = 0
    skin_ratios = []
    blob_issues = 0
    human_ratio_issues = 0
    oversat_frames = 0
    overexposed_frames = 0
    wax_skin_frames = 0
    for frame, gray in zip(frames, grays):
        white = float((frame > 250).all(axis=2).mean())
        black = float((frame < 8).all(axis=2).mean())
        if white > THRESHOLDS["whiteout_ratio"]:
            failures.append("whiteout")
        if black > THRESHOLDS["blackout_ratio"]:
            failures.append("blackout")
        hsv = cv2.cvtColor(frame, cv2.COLOR_RGB2HSV)
        sat = float(hsv[:, :, 1].mean()) / 255.0
        hi_sat = float((hsv[:, :, 1] > 180).mean())
        hi_val = float((hsv[:, :, 2] > 245).mean())
        if sat > THRESHOLDS["mean_saturation"] and hi_sat > THRESHOLDS["high_saturation_ratio"]:
            oversat_frames += 1
        if hi_val > THRESHOLDS["overexposure_ratio"]:
            overexposed_frames += 1

        if face_cascade is not None:
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.08, minNeighbors=5,
                                                  minSize=(28, 28))
            if len(faces):
                face_hits += len(faces)
        sk = skin_mask(frame)
        skin_ratio = float(sk.mean() / 255.0)
        skin_ratios.append(skin_ratio)
        if skin_ratio > 0.03:
            lap = cv2.Laplacian(gray, cv2.CV_64F)
            skin_lap = float(lap[sk > 0].var())
            if skin_lap < THRESHOLDS["skin_laplacian_var_min"]:
                wax_skin_frames += 1
        if skin_ratio > THRESHOLDS["skin_area_max_ratio"]:
            blob_issues += 1
        num, labels, stats, _ = cv2.connectedComponentsWithStats(sk, connectivity=8)
        for i in range(1, num):
            x, y, w, h, area = stats[i]
            ratio = area / float(W * H)
            aspect = max(w, h) / max(1, min(w, h))
            if ratio > THRESHOLDS["skin_blob_min_area"] and aspect > THRESHOLDS["skin_blob_aspect_max"]:
                blob_issues += 1

        if hog is not None:
            rects, _ = hog.detectMultiScale(frame, winStride=(8, 8), padding=(8, 8), scale=1.05)
            for x, y, w, h in rects:
                aspect = w / max(1, h)
                if aspect < THRESHOLDS["human_aspect_min"] or aspect > THRESHOLDS["human_aspect_max"]:
                    human_ratio_issues += 1

    metrics["front_face_hits"] = face_hits
    metrics["skin_area_ratios"] = [round(v, 4) for v in skin_ratios]
    metrics["skin_blob_issues"] = blob_issues
    metrics["human_ratio_issues"] = human_ratio_issues
    metrics["oversat_frames"] = oversat_frames
    metrics["overexposed_frames"] = overexposed_frames
    metrics["wax_skin_frames"] = wax_skin_frames
    if oversat_frames >= 3:
        failures.append("ai_oversaturation")
    if overexposed_frames >= 2:
        failures.append("overexposure")
    if min(laplacians) < THRESHOLDS["laplacian_var_min"] and wax_skin_frames >= 2:
        failures.append("ai_plastic_too_smooth")
    if wax_skin_frames >= 3:
        failures.append("wax_skin_no_texture")
    if face_hits:
        failures.append("clear_front_face_forbidden")
    if blob_issues >= 2:
        failures.append("skin_blob_anatomy_distortion")
    if human_ratio_issues:
        failures.append("human_proportion_distortion")

    failures = sorted(set(failures))
    return {"id": sid, "passed": not failures, "failures": failures, "metrics": metrics}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--round", type=int, default=1)
    args = ap.parse_args()
    QA.mkdir(parents=True, exist_ok=True)
    story = json.loads((HERE / "story.json").read_text(encoding="utf-8"))
    seed_file = QA / "auto_retry_seeds.json"
    variant_file = QA / "auto_retry_variants.json"
    prev = json.loads(seed_file.read_text(encoding="utf-8")) if seed_file.is_file() else {}
    prev_variants = json.loads(variant_file.read_text(encoding="utf-8")) if variant_file.is_file() else {}
    counts = dict(prev.get("counts", {}))
    # 保留已生效镜头的 seed/variant，避免回灌参数丢失导致 story.json 与既有资产失配
    seeds: dict[str, int] = {str(k): int(v) for k, v in prev.get("seeds", {}).items()}
    variants: dict[str, str] = {str(k): str(v) for k, v in prev_variants.get("variants", {}).items()}

    hog = build_hog()
    face_cascade = build_face_cascade()
    print(f"DETECTORS hog={hog is not None} face_cascade={face_cascade is not None} cv2={cv2.__version__}", flush=True)

    results = []
    for shot in story["shots"]:
        try:
            results.append(audit_shot(shot["id"], shot, hog, face_cascade))
        except Exception as exc:  # noqa: BLE001
            # 严格档：审查器自身异常视为该镜不合格，绝不静默放行
            results.append({"id": shot["id"], "passed": False,
                            "failures": [f"audit_error:{type(exc).__name__}:{str(exc)[:160]}"],
                            "metrics": {}})
    failed_ids = [r["id"] for r in results if not r["passed"]]
    escalated_ids = [sid for sid in failed_ids if int(counts.get(sid, 0)) >= MAX_RETRIES_PER_SHOT]
    eligible = [r for r in results if not r["passed"] and r["id"] not in escalated_ids]
    # 失败项越多越优先；同分按镜号顺序，保证可复现
    eligible.sort(key=lambda r: (-len(r["failures"]), r["id"]))
    retry_ids = [r["id"] for r in eligible[:MAX_RETRIES_PER_ROUND]]
    deferred_ids = [r["id"] for r in eligible[MAX_RETRIES_PER_ROUND:]]

    by_id = {r["id"]: r for r in results}
    for idx, sid in enumerate(retry_ids, 1):
        shot = next(s for s in story["shots"] if s["id"] == sid)
        base_seed = int(shot["seed"])
        counts[sid] = int(counts.get(sid, 0)) + 1
        seeds[sid] = base_seed + 10007 * args.round + 131 * counts[sid] + idx
        variants[sid] = variant_for(by_id[sid]["failures"], args.round, counts[sid])

    report = {
        "round": args.round,
        "strictness": "STRICT",
        "detectors": {"hog_available": hog is not None, "face_cascade_available": face_cascade is not None,
                      "cv2_version": cv2.__version__},
        "thresholds": THRESHOLDS,
        "sample_times_seconds": SAMPLE_TIMES,
        "total_shots": len(results),
        "passed": len(results) - len(failed_ids),
        "failed_ids": failed_ids,
        "retry_ids": retry_ids,
        "deferred_ids": deferred_ids,
        "escalated_ids": escalated_ids,
        "retry_counts": counts,
        "shots": results,
        "limitation": "自动几何/纹理/光流审查用于严格筛选疑似畸变，不能替代人工逐镜完整播放签核。",
    }
    (QA / "distortion-audit.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [
        f"# 第55期严格畸变审查 · 第{args.round}轮（STRICT）", "",
        f"通过 **{report['passed']}/{report['total_shots']}**；不合格 {len(failed_ids)} 镜"
        f"（自动重做 {len(retry_ids)}，超限升级 {len(escalated_ids)}）。", "",
        "## 不合格明细", "",
    ]
    for r in results:
        if not r["passed"]:
            lines.append(f"- **{r['id']}**：{', '.join(r['failures'])}")
    if not failed_ids:
        lines.append("全部镜头通过严格审查（仍需人工视觉签收）。")
    lines += ["", "## 审查项", "",
              "白屏/黑屏、亮度闪烁、静止、帧间突变、过饱和、过曝、AI塑料磨皮感、"
              "清晰正脸、肤色连通域异常、人体比例、光流时间性形变、镜头内硬切（结构相关度）、接触表。"]
    (QA / "distortion-audit.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    (QA / "auto_retry_seeds.json").write_text(
        json.dumps({"round": args.round, "seeds": seeds, "counts": counts}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    (QA / "auto_retry_variants.json").write_text(
        json.dumps({"round": args.round, "variants": variants}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")

    print(f"DISTORTION_AUDIT round={args.round} passed={report['passed']}/30 "
          f"retry={','.join(retry_ids) or '-'} escalated={','.join(escalated_ids) or '-'}", flush=True)
    if escalated_ids:
        return 1
    return 2 if retry_ids else 0


if __name__ == "__main__":
    raise SystemExit(main())
