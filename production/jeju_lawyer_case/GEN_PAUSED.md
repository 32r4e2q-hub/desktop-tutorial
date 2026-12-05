# 出片暂停说明

## 当前状态（2026-12-05 06:55 UTC）

**25 / 30 镜已拿到 Agnes 任务 ID**，任务在 provider 队列里渲染，0 镜完成。

## 为什么跑不完

| 事实 | 数值 |
|---|---|
| 今日视频配额 | 已用完，降速到 **1 请求 / 5 分钟** |
| 剩余待建任务 | 5 镜 × 5 分钟 = 25 分钟 |
| 但 `prequeue_tasks` 是**串行**的 | 全部提交完才进轮询阶段 |
| workflow 限时 | 300 分钟 |
| 实际渲染时长 | 未知（首次轮询至今 60 分钟无完成） |

提交阶段本身就吃掉 2.5 小时，再叠加渲染，**必然触发 300 分钟超时**。

## 资产没有浪费

25 个 `task_xxx` ID 已写进 `results.json` 并提交到分支。下一轮重跑时
`prequeue_tasks` 会看到 `video_id` 就 `continue`，**不会重复提交、不重复扣配额**，
直接进入轮询。

## 下一轮怎么做

1. 等配额重置（明天）
2. 触发 `{"mode":"clips","workers":2}`：会自动 resume 25 个已有任务 + 新建剩 5 个
3. 若仍超时，改用 `--retrieve-completed` 分批取回，只轮询不新建

## 本轮修掉的真实 bug

1. `preflight.py` 把 `reference_designs` 的字典项当字符串 set() → TypeError 崩溃
2. `build_approvals.py` 缺 `type`/`dimensions` → preflight 无法复核 16:9
3. `P24` 是 1408×768 不是 16:9 → 裁成 1365×768
4. `reference_designs` 只登记 19/40 → preflight 假绿
5. `revision.txt` 指向旧提交 → CI 取到裁切前 P24，sha 失配
6. 钩子 6 个（每 30 秒）→ 改为仓库惯例 9 个 + CTA
