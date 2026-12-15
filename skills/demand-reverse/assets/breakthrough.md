# 本体对象 · Breakthrough（内容越阶）

> **一句话**：互动量相对账号自身基线出现数量级跃迁、且跃迁后维持——这是"市场投票"的时刻，也是需求证据的采集锚点。
> **归属**：`demand-reverse` 核心对象；回溯轨的主产物，跟进轨的辅助确认。

---

## ① 定义与元信息

- **对象名**：Breakthrough（内容越阶）
- **一句话定义**：账号笔记互动量相对自身基线发生 ≥5 倍的连续跃迁，并在 30 天内维持在新量级。
- **标识规范**：`user_id + trigger_note_id`（一个账号可有多次越阶，主窗口取幅度最大者）。
- **分级**：核心。

## ② 结构定义

### 字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `user_id` | string | 账号 |
| `baseline` | float | 越阶前基线 `M0`（前 10 条互动中位数） |
| `trigger_note_ids` | string[] | 触发跃迁的连续笔记（3 条或 2 条高倍） |
| `trigger_ratio` | float | 触发时相对基线的倍数 |
| `window` | object | `{start, end}`，见下 |
| `sustain` | object | `{notes, median, ok}` |
| `hits` | int | 越阶后互动 ≥5×M0 的笔记数（毕业判据用） |
| `state` | enum | `breakthrough` / `single_hit` / `none` |

### 算法（`scripts/detect-breakthrough.py`）

```
e_i = 赞 + 藏 + 评
M0  = median(e[0..9])                    # 前 10 条
触发 = 连续 3 条 e_i ≥ 5×M0
     或 连续 2 条 e_i ≥ 10×M0
维持 = 触发末条后 30 天内 ≥3 条新笔记，且中位数 ≥3×M0
窗口 = 首条触发日 − 7 天  →  末条触发日 + 30 天
单条爆 = 触发后回落到 <1.5×M0 → 不算越阶
```

### 三档结果

| 结果 | 含义 | 后续 |
|---|---|---|
| `breakthrough` | 真越阶 | 开窗口，进证据采集 |
| `single_hit` | 单条爆款，未维持 | 记录但不出需求假设 |
| `none` | 无跃迁 | 不做需求反推 |

## ③ 上游输入

账号全量笔记列表（`user_posted`），字段：`note_id`、`create_time`、`liked_count`、`collected_count`、`comments_count`。

## ④ 状态与生命周期

```
笔记列表 → 检测 → 越阶窗口 → 证据采集区（窗口 ± 缓冲）→ 报告引用 → 归档
```

- 越阶检测只需列表数据（便宜）；**证据采集才需要评论/详情**（贵），所以先检后采。

## ⑤ 变换逻辑

| 变换 | 工具 |
|---|---|
| 检测越阶 | `scripts/detect-breakthrough.py` |
| 定采集区 | 窗口 `[start, end]` |
| 数爆款 | `hits` 字段（同脚本输出） |

## ⑥ 规范与陷阱

- **累计互动偏置**：老笔记攒得久，会压低跃迁倍数——**保守**，不会造假阳性；但倍率别设低于 3×。
- **删除偏置**：老号常删失败笔记 → 基线样本缺失 → 标 `baseline_unreliable`，不硬判。
- **单条爆 ≠ 越阶**：必须维持（30 天 ≥3 条），否则只是运气。
- **刷量嫌疑**：赞藏比/评论比显著偏离同赛道 → 人工判，不自动晋升。

## ⑦ 例子

```json
{
  "user_id": "5af1b6144eacab3db38868e4",
  "state": "breakthrough",
  "baseline": 120.0,
  "trigger_note_ids": ["69c9a1...","69c9a2...","69c9a3..."],
  "trigger_ratio": 6.4,
  "window": {"start":"2026-10-01T00:00:00+08:00","end":"2026-11-07T00:00:00+08:00"},
  "sustain": {"notes": 5, "median": 720.0, "ok": true},
  "hits": 4
}
```
