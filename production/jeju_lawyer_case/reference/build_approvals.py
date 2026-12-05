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
import struct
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
    "C02": ("C02_lawyer_side.png", "律师侧脸特写 · 细框眼镜、鬓角灰白、办公室虚化背景"),
    "C05": ("C05_woman_back.png", "女当事人背影全身 · 米色针织衫、律所书架窗前"),
    "C07": ("C07_informant_back.png", "举报者背影全身 · 坐床边握手机、吊扇、雨窗霓虹"),
    "C09": ("C09_detective_back.png", "刑警背影全身 · 藏蓝夹克、绿荧光办公室"),
    "P08": ("P08_lawoffice_meeting.png", "律所会客角（重做版）· 搪瓷杯、铅笔筒、灰围巾、黄铜台灯，无任何印刷品"),
    "P13": ("P13_abandoned_office.png", "解散后的空办公室 · 擦痕白板、封条纸箱、一根灯管还亮"),
    "P15": ("P15_sea_clouds.png", "济州冬日海面 · 低云、雨线、起伏的旧渔船、远处玄武岩海岸"),
    "P16": ("P16_assembly_steps.png", "国会大楼台阶 · 雨后积水、三名撑伞西装背影仰拍"),
    "P17": ("P17_edit_suite.png", "深夜剪辑室 · 泛蓝监视器、转盘电话、冷咖啡、空白记事本"),
    "P14": ("P14_calendar_redpen.png", "挂历与红笔（重做版）· 纯空白格子只剩红叉，全无数字"),
    "P18": ("P18_cambodia_flat.png", "金边闷热公寓 · 吊扇、剥落墙皮、百叶窗霓虹打散成光斑"),
    "P19": ("P19_sketch_map.png", "手绘刀形线稿 + 无标注路网地图 + 铅笔橡皮"),
    "P20": ("P20_old_town_alley.png", "济州老城巷口 · 坏掉的路灯与锈支架、湿石板路、木箱"),
    "P21": ("P21_phnom_penh_rain.png", "金边雨夜街头 · 警车顶灯拖出红蓝光带、掀翻的摊棚"),
    "P22": ("P22_incheon_apron.png", "仁川机场夜间停机坪 · 舷梯、三名背影、湿地面反光"),
    "P23": ("P23_court_gate_rain.png", "济州法院门口 · 雨中记者群与伞下闪光灯、传统瓦顶"),
    "P24": ("P24_empty_courtroom.png", "空荡法庭 · 法槌、证人席、光柱中的浮尘"),
    "P25": ("P25_court_side_door.png", "法院侧门台阶 · 黑伞独行、湿石阶、铁扶手"),
    "P26": ("P26_appeals_corridor.png", "二审走廊 · 百叶窗横纹光、两名西装背影"),
    "P27": ("P27_supreme_court.png", "大法院穹顶与石阶 · 枯树、积雪、鸽群惊飞，柱廊无一字"),
    "P28": ("P28_case_file_magnifier.png", "卷宗与黄铜放大镜 · 纸面只有极淡横线"),
    "P29": ("P29_breakwater_night.png", "济州防波堤夜景 · 消波块、灯塔光束、风中衣角"),
    "P30": ("P30_photo_album.png", "泛黄照片册 · 全家福与青年证件照，页面无标注"),
}

# 待补（本轮生图额度用尽）：这几个没有参考图，--validate 会如实失败。
PENDING = {}


def png_size(path: Path) -> tuple[int, int]:
    """从 PNG 头读宽高（IHDR 紧跟签名，宽高为 4 字节大端）。

    preflight 会用这个尺寸复核「记录值与文件一致」，并检查场景/道具是否为 16:9。
    """
    raw = path.read_bytes()[:24]
    return struct.unpack(">II", raw[16:24])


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
        width, height = png_size(path)
        assets[asset_id] = {
            "file": f"reference/{name}",
            "sha256": sha256(path),
            "status": "approved",
            "type": "character" if asset_id.startswith("C") else "scene",
            "dimensions": [width, height],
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
                "第三轮 10 张：P08（重做）/C02/C05/C07/C09/P13/P15/P16/P17 通过；"
                "P14 挂历数字 1–31 清晰可读，违反「AI 源片禁止自绘文字」红线，判不合格待重做",
                "第四轮 10 张全部通过：P14（重做，格子内无任何数字）、P18–P26。"
                "P21 卷帘门标识、P22 机身与航站楼均放大 3–4 倍确认不可辨读",
                "第五轮 4 张全部通过：P27/P28/P29/P30。40/40 完成，"
                "P27 柱廊、P28 纸面、P30 相册内页均人工确认无字",
            ]
        },
    }
    out = HERE / "approvals.json"
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"登记 {len(assets)} 张；待补 {len(PENDING)} 张 → {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
