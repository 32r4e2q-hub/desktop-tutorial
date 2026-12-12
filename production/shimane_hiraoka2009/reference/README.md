# 人物、场景与道具参考图状态

## 用户已批准：角色转面

共 6 张虚构角色转面图，均在 `approvals.json` 中登记为 approved。

| ID | 文件 | 用途与限制 |
|---|---|---|
| C01 | `C01_victim_composite.png` | 被害人的非肖像视觉锚点：仅背影、衣着和肩包，不出现可辨识面部。 |
| C02 | `C02_suspect_composite.png` | 虚构男性复合形象，不做真实长相还原或“恶人化”。 |
| C03 | `C03_investigator_composite.png` | 虚构调查人员，无真实警徽、番号或制服标识。 |
| C04 | `C04_classmate_composite.png` | 虚构同学，不代言真实证词。 |
| C05 | `C05_family_composite.png` | 虚构家属，不伪造真实发言或引语。 |
| C06 | `C06_witness_composite.png` | 虚构登山者，不还原真实目击者。 |

## 用户已批准：人物＋场景合成

| ID | 文件 | 用途 |
|---|---|---|
| R01 | `R01_student_mall_exit.png` | 商场出口外夜景；被害人仅背影。 |
| R02 | `R02_man_residential_night.png` | 普通住宅室内的虚构男子背影，无犯罪行为。 |
| R04 | `R04_classmate_dorm_corridor.png` | 宿舍走廊中的虚构同学背影。 |
| R05 | `R05_family_campus_memorial.png` | 校园纪念花园中的虚构家属背影，无碑文。 |
| R06 | `R06_hiker_mountain_forest.png` | 山林中的虚构登山者背影，不呈现遗体或物证。 |

## 用户已批准：新增场景参考

原图获用户批准后，为满足生成校验，场景图统一中心裁去左右各约 21px，规范化为 1366×768（接近16:9）；用户随后确认了规范化版本。

| ID | 文件 | 用途与限制 |
|---|---|---|
| S01 | `S01_hamada_street_night.png` | 滨田普通街区夜景；无可读招牌。 |
| S02 | `S02_rural_highway_night.png` | 空旷乡间道路；不表现事故或伤亡。 |
| S03 | `S03_student_dorm_desk.png` | 普通学生宿舍桌面与空椅；无人物。 |
| S05 | `S05_garyuzan_forest_search.png` | 臥龙山雾中山路；不表现遗体、血迹或物证。 |
| S06 | `S06_investigation_room.png` | 空调查会议室；白板空白、无徽章或文书。 |
| S08 | `S08_empty_courtroom.png` | 空法庭；无徽标、旗帜或文字。 |
| S09 | `S09_prosecutor_building.png` | 地方检察机关式建筑外景；不出现标识、门牌或文字。 |

未批准的参考图不能用于 Agnes 生成。所有正式使用的 PNG 均需有 `approvals.json` 的 SHA-256 与 `reference/revision.txt` 中的不可变基础提交号。

## 拒用 / 弃用

- R03 证据室图曾含无依据的手铐道具，已删除并标记拒用，不进入故事板或生成请求。
- P01 道具候选背景有疑似标签形状，已标记拒用；镜头改用空白调查室 S06，不用该道具图。
- S04 含日历样式数字、S07 含疑似标签图样，均已弃用并从项目目录移除。
