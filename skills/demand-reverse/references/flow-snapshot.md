# 流程 · 快照（flow-snapshot）

> **输入**：已确认的账号 → **输出**：一条 `FollowerSnapshot` + 新状态。
> **前置**：`gate-followup` 已对该账号给出 yes。

## 步骤

1. **抓取**：`platform-rawdata-research` 的 `call-provider.sh` 调 `user_info`（Rnote 或 TiKHub）。
2. **落快照**：`{user_id, ts, followers, notes_total, source}`，append 到 `snapshots.jsonl`。
3. **差分**：`python3 scripts/detect-ramp.py --input acc_with_snapshots.json`。
4. **回写**：`Account.state` / `Account.pool` / `Account.followers_now`；状态变化记 `state.changed` 事件。
5. **毕业检查**：脚本输出 `graduated` → 写 `graduated` 事件，移出名单。

## 事件补采（绕过周期）

| 触发 | 动作 |
|---|---|
| 某笔记 24h 互动 ≥5× 基线 | 立即补一次快照 |
| 连续 2 条 ≥3× 基线 | 补快照 + 补评论 |
| 单窗口周化 ≥20% | 补一次快照复核 |

补采同样要写 `snapshot.taken` 事件并计入成本。

## 频率

| 池 | 间隔 |
|---|---|
| `follow` | 3 天 |
| `observe` | 14 天 |
| 加速中 | 1–2 天（用户可要求） |

## 纪律

- 快照 **append-only**，不覆盖；同一 `ts` 重复抓取保留最后成功的一条。
- 抓取失败（429/5xx）记 `snapshot.failed`，**不写占位快照**。
- 没有 T0 的账号不能算速率——先补 T0 再判。
