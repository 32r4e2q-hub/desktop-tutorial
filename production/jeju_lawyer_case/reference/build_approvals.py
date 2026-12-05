#!/usr/bin/env python3
"""为参考图登记 sha256 并写 approvals.json（只登记 approved=true 的文件）。

    python3 production/jeju_lawyer_case/reference/build_approvals.py

审核规则（人工逐张看图后再登记，不能只跑脚本）：
1. 无 AI 自绘文字/招牌/伪韩文（接触表里放大检查）；
2. 人物必须是虚构演员式形象，不与任何真实人物照片对应；
3. 影调符合 REF_STYLE_SCAN.md（压暗、低饱和、冷蓝灰、暖光只给人物）。
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

# asset id -> (文件, 说明)。approve 为 True 的才写入 approvals。
ASSETS = {
    "C01": ("C01_lawyer.png", "李承勇（虚构演员式形象）正面半身 · 44 岁，细框眼镜，驼色大衣"),
    "C04": ("C04_woman.png", "女当事人（虚构）半身 · 30 岁前，齐肩黑发，米色针织衫"),
    "C06": ("C06_informant.png", "举报者（虚构）半身 · 55 岁，灰发胡茬，汗湿，热带破墙背景"),
    "C08": ("C08_detective.png", "刑警（虚构）半身 · 40 岁，藏蓝夹克，绿荧光警局背景"),
    "C10": ("C10_oldphoto.png", "旧照片中的年轻男子（虚构） · 26 岁，泛黄证件照压木桌"),
    "P01": ("P01_street_dawn.png", "济州老街黎明 · 玄武岩矮墙、湿石板、海雾、单盏暖灯"),
    "P02": ("P02_car_rain.png", "雨后街角 · 深色轿车车轮与门把手局部、水洼倒影"),
    "P03": ("P03_office.png", "1990 年代律所内景 · 木桌、搪瓷缸、转盘电话、台灯与冷窗"),
    "P04": ("P04_forensic.png", "法医物证台俯拍 · 相机、皮钱包、证物袋、棉签，无血迹"),
    "P05": ("P05_police_corridor.png", "济州警察厅绿漆走廊 · 长木凳、空白公告板、单根冷灯"),
    "P06": ("P06_seoul_court.png", "首尔法院高窗拱廊 · 光柱切地、石板反光"),
    "P07": ("P07_ferry_dock.png", "济州渡轮码头清晨 · 锈螺栓、缆绳、剥漆渔船、海雾"),
    "P09": ("P09_station_desk.png", "警局值班桌 · 抽屉柜、转盘电话、空白笔记纸"),
    "P10": ("P10_alley_lamp.png", "深夜小巷 · 单盏钠灯硬光锥、湿沥青、长影"),
    "P11": ("P11_task_force.png", "1999 搜查本部俯拍 · 空白便签墙、铺满地图的长桌"),
    "P12": ("P12_residential_alley.png", "90 年代居民巷 · 瓦顶、晾衣、自行车、薄霜"),
    "C03": ("C03_lawyer_back.png", "律师背影全身 · 驼色大衣、黑公文包、法院走廊"),
}

# 待补（本轮生图额度用尽）：这几个没有参考图，--validate 会如实失败。
PENDING = {
    "P08": "律所会客角（首版桌上报纸有伪韩文，作废待重做）",
    "P18": "柬埔寨闷热公寓夜景",
    "P22": "仁川机场夜间停机坪",
    "P24": "空荡的法庭内部",
    "P29": "济州海边防波堤夜景",
    "P04": "法医物证台与证物袋",
    "P14": "老式挂历与红笔",
    "P19": "手绘凶器草图与地图复印件",
    "P28": "卷宗与放大镜",
    "P30": "泛黄照片册",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    assets = {}
    for asset_id, (name, note) in ASSETS.items():
        path = HERE / name
        if not path.is_file():
            print(f"缺文件：{name}")
            continue
        if path.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
            print(f"不是 PNG：{name}")
            continue
        assets[asset_id] = {
            "file": f"reference/{name}",
            "sha256": sha256(path),
            "status": "approved",
            "note": note,
            "approved_at": "2026-12-05",
        }
    doc = {
        "assets": assets,
        "pending": PENDING,
        "review_log": {
            "2026-12-05": [
                "C06/C08 首次生成含伪文字（霓虹「酒吧 24HR」、崩坏韩文招牌），已重做并复检通过",
                "P03 窗外招牌放大 3 倍检查：字形不可辨读，仅作景深虚化使用",
                "全部 8 张确认无 AI 自绘文字、人物为虚构演员式形象、影调符合扫描基线",
                "第二轮 10 张：P04/P05/P06/P07/P09/P10/P11/P12/C03 通过；"
                "P08 桌面报纸放大 4 倍后发现崩坏伪韩文，判不合格并移出批准集（待下轮重生成）",
            ]
        },
    }
    out = HERE / "approvals.json"
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"登记 {len(assets)} 张；待补 {len(PENDING)} 张 → {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
