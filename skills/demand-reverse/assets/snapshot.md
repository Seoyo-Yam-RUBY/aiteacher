# 本体对象 · FollowerSnapshot（快照）与起号状态

> **一句话**：粉丝数是唯一能测"起号"的量；快照之间的差值给出涨粉速度，速度给出状态。
> **归属**：`demand-reverse` 核心对象；3 天（跟进池）或 14 天（观察池）一条，append-only。

---

## ① 定义与元信息

- **对象名**：FollowerSnapshot（粉丝快照）
- **一句话定义**：某一时刻的账号规模读数，是差分求速度的唯一原料。
- **标识规范**：`user_id + ts`（同一时刻只留一条）。
- **分级**：核心。

## ② 结构定义

### 字段

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `user_id` | string | ✅ | 账号 |
| `ts` | ISO8601 | ✅ | 抓取时刻（+08:00） |
| `followers` | int | ✅ | 粉丝数 |
| `notes_total` | int | ✅ | 笔记总数 |
| `source` | enum | ✅ | `rnote` / `tikhub` / `manual` |

### 周化速率（唯一口径）

```
r_week = (F_t / F_{t-1}) ^ (7 / Δt_days) − 1
gain_week = (F_t − F_{t-1}) × (7 / Δt_days)
```

**Δt=3 天时指数是 7/3，不是 1。** 不换算 = 把所有账号判成停滞。

### 判定表（阈值见 `assets/thresholds.json`）

| 状态 | 条件 | 池位 |
|---|---|---|
| `insufficient` | 快照 < 2（无法差分） | 保持原池 |
| `warming` | 窗口数 < 4，未达起号线 | `observe` |
| `observe` | 周化率 ≥2% | `observe` |
| `ramp` | 中位周化 ≥5% 且 周均增粉达标；最近 3 窗口全达标 = `high`，否则 `low`（窗口 <3 为早信号） | `follow` |
| `accelerate` | 连续 3 窗口 ≥10% 且 周均增粉达标；期间出现 ≥20% 窗口 → `confidence:low` + `needs_human` | `follow`，周期可缩到 1–2 天 |
| `stagnant` | 连续 4 窗口 <5% | `none`（移出） |
| `anomaly` | 最近 3 窗口出现 ≥20%，但未形成 ramp/accelerate（样本不足，或中位/增粉未达标） | 保持 `follow`，人工判 |
| `graduated` | 粉丝 ≥1w 且 hits ≥10 | `none`（毕业） |

**中位数**：速率取最近最多 4 个窗口的 `r_week` 中位数；**异常回看**只看最近 `anomaly_lookback_windows`（默认 3）个窗口，单窗口峰值 3 个窗口后自动出窗。

**异常是标记，不是优先状态**：连续 3 窗口的高增长先按 `accelerate` 判，输出 `anomaly_suspect:true` + `needs_human:true`；只有"峰值未形成连续增速"才落 `anomaly`。`detect-ramp.py` 读不到互动，不假装能判买粉——缺互动数据时交人工（铁律 9）。`graduated` 优先于异常复核，`anomaly_suspect` 仅作记录。

**绝对增粉门槛按量级缩放**：粉丝 ≥5000 时用 `absolute_min_weekly_gain`（默认 100/周）；<5000 时用 `max(absolute_min_weekly_gain_small, 2% × 粉丝)`（兜底 50/周）。

## ③ 上游输入

`platform-rawdata-research` 的 `user_info` 返回的粉丝数/笔记数；`source` 记录用了哪个 provider。

## ④ 状态与生命周期

```
抓取 → 落一条快照（append-only，不覆盖历史）→ 差分 → 更新 Account.state/pool
```

- 快照**不补造**：没抓到的历史时刻不得估算后写入。
- 同一 `ts` 重复抓取时保留最后一次成功响应（记录 `http_code`）。

## ⑤ 变换逻辑

| 变换 | 工具 |
|---|---|
| 抓一条快照 | `platform-rawdata-research` 的 `call-provider.sh` |
| 差分 + 判状态 | `scripts/detect-ramp.py` |
| 写回账号 | 由 `detect-ramp.py` 输出，流程层回写 |

## ⑥ 规范与陷阱

- **累计偏置**：只影响互动，不影响粉丝——粉丝数是瞬时值，无累计问题。
- **改名/隐藏**：粉丝数照常返回，但身份可能已变，记 `anomaly` 需人工复核。
- **平台限流**：TiKHub 10 QPS，Rnote 每 key/IP 限流；429 按 `Retry-After` 退避。

## ⑦ 例子

```json
[
  {"user_id":"5af1b6144eacab3db38868e4","ts":"2026-12-01T10:00:00+08:00","followers":1200,"notes_total":42,"source":"tikhub"},
  {"user_id":"5af1b6144eacab3db38868e4","ts":"2026-12-04T10:00:00+08:00","followers":1258,"notes_total":44,"source":"tikhub"},
  {"user_id":"5af1b6144eacab3db38868e4","ts":"2026-12-07T10:00:00+08:00","followers":1330,"notes_total":46,"source":"tikhub"},
  {"user_id":"5af1b6144eacab3db38868e4","ts":"2026-12-10T10:00:00+08:00","followers":1410,"notes_total":48,"source":"tikhub"}
]
```

差分后周化率约 5.6%，连续 3 窗口 → `ramp`，池位 `follow`。
