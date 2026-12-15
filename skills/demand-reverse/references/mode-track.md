# 模式 · 跟进轨（mode-track）

> **谁触发我**：用户问「要不要跟进这个号 / 这周跟谁 / 他是不是在起号」。
> **我是什么**：用 3 天快照的差值测涨粉速度，判观察/起号/加速/停滞，毕业后移出。
> **硬约束**：**每个账号每周必须拿到显式确认才抓**；跳过也要记事件。
> **对象**：账号状态见 `assets/account.md`，速率口径见 `assets/snapshot.md`，池位与毕业见 `assets/sampling-rules.md`。

---

## 输入

| 项 | 必填 | 说明 |
|---|---|---|
| 跟进名单 | ✅ | 现有 `roster`（或本次新增的候选） |
| 本轮确认 | ✅ | 逐账号 yes/no |
| 预算 | ✅ | 见下 |

## 步骤

1. **备料**（不抓数）：生成本轮计划——每个 active 账号的上次抓取时间、距今窗口数、预计成本、是否触发事件补采。
2. **过门** `gate-followup`：逐账号确认。确认结果写 `log/demand.jsonl`：
   - `followup.confirmed {user_id, ts, round}`
   - `followup.skipped {user_id, ts, round, reason}`
3. **抓快照**（`flow-snapshot`）：只抓已确认账号的 `user_info`；观察池按 14 天、跟进池按 3 天。
4. **算状态**：`detect-ramp.py` → `state` / `pool` / `weekly_rate` / `anomaly_suspect` / `needs_human`。
5. **事件补采**：若某笔记 24h 互动 ≥5× 基线，立即补一次快照（不等周期）。
6. **毕业判定**：`粉丝 ≥1w 且 hits ≥10` → `graduated`，当轮移出，写 `graduated` 事件。
7. **回写名单**：更新 `roster.json`，报告本轮变化；`needs_human=true` 的账号先挂起，人核互动后再决定是否升级投入（快照仍按 `follow` 频率补证据）。

## 事件类型（写 `log/demand.jsonl`）

| 事件 | 载荷 |
|---|---|
| `followup.confirmed` | user_id / round / ts |
| `followup.skipped` | user_id / round / reason |
| `snapshot.taken` | user_id / followers / dt |
| `state.changed` | user_id / from / to / weekly_rate |
| `graduated` | user_id / followers / hits / ts |
| `dropped` | user_id / reason |

## 成本

| 池 | 频率 | 15 账号月成本 |
|---|---|---|
| follow（3 天） | 10 次/月 | ≈$1.5 |
| observe（14 天） | 2 次/月 | ≈$0.3 |
| 笔记列表（周） | 4 次/月 | ≈$1.8 |
| 事件补采 | 按需 | ≈$0.3 |
| **合计** | | **≈$4/月** |

## 关键纪律

- **不确认不抓**：任何"顺手先抓一下"都是违约。
- **确认不跨轮**：上周的 yes 不能当这周的 yes。
- **毕业即停**：`graduated` 后不再进入下一轮确认，数据保留为正样本。
- **异常不晋升**：`anomaly` 不进加速档；`accelerate` / `ramp` 带 `needs_human=true` 时不自动升级投入，人核互动后再定。
