"""视频上传区：规则层单测 + 页面交互 + 真实成片期望值。

两个 HTML（双文件版 index.html 与内联单文件版 video-upload.html）都要通过同一套
Node 交互检查；真实成片的元数据来自 PyAV，用来核对页面判定的期望值，不用浏览器。
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "production" / "video-upload-area"
CHECKER = ROOT / "production" / "tests" / "video_upload_area_check.js"
FILM = ROOT / "交付" / "上海冰柜藏尸案_105天_三分钟_带声音.mp4"
sys.path.insert(0, str(TOOL))


def node():
    exe = shutil.which("node")
    if not exe:
        pytest.skip("Node.js 未安装")
    return exe


def node_run(script: str, *args: str) -> str:
    result = subprocess.run([node(), "-e", script, *args], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    return result.stdout


def rules(fn: str, *args_json: str) -> object:
    payload = "[" + ",".join(args_json) + "]"
    script = (
        "const R=require(process.argv[1]);"
        f"const out=R.{fn}(...JSON.parse(process.argv[2]));"
        "process.stdout.write(JSON.stringify(out));"
    )
    out = node_run(script, str(TOOL / "media-rules.js"), payload)
    return json.loads(out)


@pytest.mark.parametrize(("bytes_", "text"), [
    (0, "0 B"),
    (999, "999 B"),
    (1000, "1.00 KB"),
    (59_550_078, "59.6 MB"),
    (9_500_000, "9.50 MB"),
    (337_500_000, "338 MB"),
])
def test_format_bytes(bytes_, text):
    assert rules("formatBytes", json.dumps(bytes_)) == text


@pytest.mark.parametrize(("seconds", "text"), [
    (0, "0:00.000"),
    (2.5, "0:02.500"),
    (65.25, "1:05.250"),
    (180, "3:00.000"),
    (3723.5, "1:02:03.500"),
])
def test_format_duration(seconds, text):
    assert rules("formatDuration", json.dumps(seconds)) == text


@pytest.mark.parametrize(("fps", "text"), [(24, "24 fps"), (23.976, "23.976 fps"), (29.97, "29.97 fps")])
def test_format_fps(fps, text):
    assert rules("formatFps", json.dumps(fps)) == text


def test_snap_fps_prefers_nearest_common_rate():
    assert rules("snapFps", "24.004") == 24
    # 23.99 离 24 只差 0.01，离 23.976 差 0.014：按就近原则归到 24
    assert rules("snapFps", "23.99") == 24
    assert rules("snapFps", "23.95") == 23.976
    assert rules("snapFps", "30.01") == 30
    assert rules("snapFps", "12.5") == 12.5


def test_bitrate_estimate():
    # 337.5 MB / 180 s = 15.0 Mbps
    assert rules("estimateMbps", "337500000", "180") == pytest.approx(15.0, abs=0.01)
    # 真实成片 59,550,078 B / 180 s ≈ 2.65 Mbps（低于 15 Mbps 红线）
    assert rules("estimateMbps", "59550078", "180") == pytest.approx(2.6467, abs=0.001)
    assert rules("estimateMbps", "0", "180") is None
    assert rules("estimateMbps", "1000", "0") is None


def assess(**meta):
    return rules("assess", json.dumps(meta))


def statuses(checks):
    return {item["id"]: item["status"] for item in checks}


def test_real_film_fails_the_bitrate_gate_but_passes_resolution():
    """仓里当前母版实测 −23.3 dB / ≈2.64 Mbps，故意保留为回归样本。"""
    checks = assess(fileName="上海冰柜藏尸案.mp4", fileSize=59_550_078, duration=180,
                    width=1920, height=1080, fps=24, hasAudio=True)
    got = statuses(checks)
    assert got["resolution"] == "pass"
    assert got["fps"] == "pass"
    assert got["audio"] == "pass"
    assert got["duration"] == "pass"
    assert got["bitrate"] == "fail", checks
    summary = rules("summarize", json.dumps(checks))
    assert summary["verdict"] == "blocked"


def test_hd_24fps_at_15mbps_is_ready():
    checks = assess(fileName="ok.mp4", fileSize=337_500_000, duration=180,
                    width=1920, height=1080, fps=24, hasAudio=True)
    got = statuses(checks)
    assert got["resolution"] == got["fps"] == got["bitrate"] == got["audio"] == got["duration"] == "pass"
    # 337.5 MB 超过 GitHub 100 MiB 单文件上限，只作参考项提示，不算失败
    assert got["size"] == "warn"
    assert rules("summarize", json.dumps(checks))["counts"]["fail"] == 0


def test_720p30_low_bitrate_is_blocked():
    checks = assess(fileName="weak.mp4", fileSize=40_000_000, duration=180,
                    width=1280, height=720, fps=30, hasAudio=False)
    got = statuses(checks)
    assert got["resolution"] == "fail"
    assert got["fps"] == "fail"
    assert got["bitrate"] == "fail"
    assert got["audio"] == "fail"


def test_vertical_video_is_flagged_and_reference_items_stay_reference():
    checks = assess(fileName="vertical.mp4", fileSize=20_000_000, duration=60,
                    width=1080, height=1920, fps=30, hasAudio=True)
    by_id = {item["id"]: item for item in checks}
    assert by_id["resolution"]["status"] == "fail"
    assert "竖版" in by_id["resolution"]["note"]
    assert by_id["duration"]["status"] == "warn" and by_id["duration"]["reference"] is True
    assert by_id["size"]["reference"] is True


def test_missing_metadata_is_unknown_not_a_fake_pass():
    checks = assess(fileName="mystery.webm", fileSize=1_000_000)
    got = statuses(checks)
    assert got["resolution"] == got["fps"] == got["bitrate"] == got["audio"] == "unknown"
    assert got["duration"] == "unknown" and got["size"] in {"pass", "unknown"}


def report_for(meta: dict, checks, when: str) -> str:
    script = (
        "const R=require(process.argv[1]);const [m,c,t]=JSON.parse(process.argv[2]);"
        "process.stdout.write(R.buildReport(m,c,t));"
    )
    payload = json.dumps([meta, checks, when])
    result = subprocess.run([node(), "-e", script, str(TOOL / "media-rules.js"), payload],
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    return result.stdout


def test_report_contains_disclaimer_and_failing_items():
    meta = {"fileName": "弱片.mp4", "fileSize": 59_550_078, "duration": 180,
            "width": 1920, "height": 1080, "fps": 24, "hasAudio": True}
    checks = assess(**meta)
    report = report_for(meta, checks, "2026-12-05 12:00:00")
    assert "# 视频预检报告" in report
    assert "弱片.mp4" in report
    assert "❌ 未达标" in report
    assert "码率（估算）" in report
    assert "2.65 Mbps" in report
    assert "不能替代" in report and "verify_master.py" in report
    assert "2026-12-05 12:00:00" in report


def test_plain_summary_is_copy_pasteable():
    meta = {"fileName": "成片.mp4", "fileSize": 337_500_000, "duration": 180,
            "width": 1920, "height": 1080, "fps": 24, "hasAudio": True}
    text = rules("plainSummary", json.dumps(meta), json.dumps(assess(**meta)))
    assert text.startswith("【视频预检】成片.mp4")
    assert "1920×1080" in text and "24 fps" in text
    assert "预检仅供参考" in text


@pytest.mark.parametrize("source", ["index.html", "video-upload.html"])
def test_page_interaction_in_fake_dom(source):
    markup = TOOL / source
    extra = [] if source == "video-upload.html" else [str(TOOL / "media-rules.js")]
    result = subprocess.run([node(), str(CHECKER), str(markup), *extra],
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "passed" in result.stdout


def test_single_file_build_is_current():
    result = subprocess.run([sys.executable, str(TOOL / "build_single.py"), "--check"],
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    single = (TOOL / "video-upload.html").read_text(encoding="utf8")
    assert 'src="media-rules.js"' not in single, "单文件版不能再外链规则脚本"
    assert "function assess(meta)" in single, "规则体必须真的内联"
    for phrase in ("视频上传区", "交付预检", "verify_master.py", "createObjectURL"):
        assert phrase in single


def test_page_makes_no_network_requests():
    """页面必须离线可用：不允许 fetch/XHR/WebSocket/远程脚本与字体。"""
    for name in ("index.html", "video-upload.html", "media-rules.js"):
        text = (TOOL / name).read_text(encoding="utf8")
        low = text.lower()
        for banned in ("fetch(", "xmlhttprequest", "websocket", "sendbeacon", "navigator.sendbeacon"):
            assert banned not in low, f"{name} 无意中引入了联网能力：{banned}"
        assert "https://" not in low.replace('xmlns="http://www.w3.org/2000/svg"', ""), \
            f"{name} 引用了远程资源"
    actions = (ROOT / ".github" / "workflows" / "ci-tests.yml").read_text(encoding="utf8")
    assert "production/tests" in actions


@pytest.mark.skipif(not FILM.is_file(), reason="本分支没有成片")
def test_film_metadata_matches_page_expectations():
    """用 PyAV 读取真实成片，核对页面对这份文件的期望判定（不需要浏览器）。"""
    av = pytest.importorskip("av")
    size = FILM.stat().st_size
    with av.open(str(FILM)) as container:
        video = container.streams.video[0]
        has_audio = any(s.type == "audio" for s in container.streams)
        duration = float(container.duration / av.time_base)
        width, height = video.width, video.height
        fps = float(video.average_rate)
    checks = assess(fileName=FILM.name, fileSize=size, duration=duration,
                    width=width, height=height, fps=fps, hasAudio=has_audio)
    got = statuses(checks)
    assert (width, height) == (1920, 1080)
    assert fps == pytest.approx(24, abs=0.01)
    assert has_audio is True
    assert got["resolution"] == got["fps"] == "pass"
    # 这份母版本来就只有 ≈2.65 Mbps：页面必须判 fail，而不是放行
    assert got["bitrate"] == "fail"
    assert rules("estimateMbps", json.dumps(size), json.dumps(duration)) == pytest.approx(
        size * 8 / duration / 1e6, rel=1e-9)
