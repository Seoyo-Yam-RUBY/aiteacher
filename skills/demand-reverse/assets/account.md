# 本体对象 · Account（账号）

> **一句话**：一个被纳入观察或跟进的小红书账号——带池位、状态机、毕业判据。
> **归属**：`demand-reverse` 的核心对象；由准入流程创建，由快照判定推进状态。

---

## ① 定义与元信息

- **对象名**：Account（账号）
- **一句话定义**：一个候选/在跟的小红书账号，承载"它现在处于哪个池、哪个阶段"的唯一状态。
- **标识规范**：`user_id`（小红书 user_id）；昵称只作展示，重名时以 user_id 为准。
- **所属上下文**：跟进名单（roster）的成员；一个账号一条记录，跨会话稳定。
- **分级**：核心（有状态机、被变换、复杂组成）。

## ② 结构定义

### 字段

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `user_id` | string | ✅ | 小红书 user_id |
| `nickname` | string | ✅ | 展示名 |
| `pool` | enum | ✅ | `observe` / `follow` / `none` |
| `state` | enum | ✅ | 见状态机；**只由 `detect-ramp.py` 写** |
| `followers_t0` | int | ✅ | 准入时首快照（基线） |
| `followers_now` | int | ✅ | 最近快照 |
| `vertical` | string | ✅ | 垂类（如"AI 办公"） |
| `content_form` | string | ✅ | 主形式（口播/图文/剧情/清单） |
| `is_brand` | bool | ✅ | 品牌/企业/门店号 |
| `is_matrix` | bool | ✅ | 矩阵号嫌疑（与同批重合 > 阈值） |
| `original_ratio` | float | ✅ | 原创占比 0–1 |
| `recent_90d_notes` | int | ✅ | 近 90 天笔记数 |
| `max_comments_one_note` | int | ✅ | 单篇最高公开评论数 |
| `has_media` | bool | ✅ | 视频直链或原图可获取 |
| `bio_has_person` | bool | ✅ | 简介有第一人称/真人痕迹 |
| `has_commercial_signal` | bool | ✅ | 简介/评论区有商业化信号 |
| `hits` | int | ✅ | 越阶后爆款条数（`detect-breakthrough.py` 产出） |
| `graduated_at` | string\|null | ✅ | 毕业时间，未毕业为 null |
| `joined_at` | string | ✅ | 入名单时间 |

### 状态机

```
candidate ──准入通过──▶ observe（观察池，14 天快照）
     │                        │ 周化率 ≥5%（1 个窗口）
     │                        ▼
     └──准入失败──▶ none    follow（跟进池，3 天快照）
                              │ ≥1w 且 hits ≥10
                              ▼
                          graduated（毕业，移出名单）
                              ▲
     停滞 4 窗口 / 弃号 ──────┴──▶ dropped（移出，数据保留）
```

### 池位与采样频率

| 池 | 进入条件 | 快照频率 | 单账号月成本 |
|---|---|---|---|
| `observe` | 周化率 2%–5% | 14 天 | ≈$0.02 |
| `follow` | 周化率 ≥5%（连续或单窗口确认） | 3 天 | ≈$0.10 |
| `none` | 停滞/异常/淘汰 | 不采 | 0 |

## ③ 上游输入

- `platform-rawdata-research` 的 `user_info`（粉丝数、笔记数、简介）与 `user_posted`（笔记列表）；
- 准入判定所需的派生字段（原创占比、矩阵重合、商业化信号）由证据抽取流程填写。

## ④ 状态与生命周期

```
创建（准入）→ 基线快照 T0 → 周期快照 → 状态推进 → 毕业/淘汰 → 归档
```

- `state` 不允许人工直填；人工只能改 `pool` 的"人工锁定"标记（`lock`，见 `assets/sampling-rules.md`）。
- 毕业账号保留全部数据，标记 `graduated_at`，不再进入周确认。

## ⑤ 变换逻辑

| 变换 | 触发 | 工具 |
|---|---|---|
| `admit` | 用户给候选账号 | `scripts/check-account.py` → 通过则建记录 |
| `snapshot` | 到期/事件触发 | `scripts/detect-ramp.py` 前先取快照 |
| `advance` | 每次快照后 | `scripts/detect-ramp.py` 写 `state`/`pool` |
| `graduate` | 毕业后 | `scripts/detect-ramp.py` 输出 `graduated` |

## ⑥ 模板与规范

- 一账号一条记录，`user_id` 唯一；重复入名单时合并，不新建。
- 毕业判定只在 `detect-ramp.py` 里做，且必须同时读 `followers` 与 `hits`。
- 状态与池位是**映射**，不是等价：

  | `state` | `pool` |
  |---|---|
  | `warming` / `observe` | `observe` |
  | `ramp` / `accelerate` / `anomaly` | `follow` |
  | `stagnant` / `graduated` | `none` |
  | `insufficient` | 保持原池（脚本输出 `keep`，流程层解释为"不改动"） |

- `anomaly_suspect` / `needs_human` 是判定输出的标记，不是账号字段；`needs_human=true` 时本轮不自动升级投入，人核互动后再定。

## ⑦ 例子

```json
{
  "user_id": "5af1b6144eacab3db38868e4",
  "nickname": "职场AI小张",
  "pool": "follow",
  "state": "ramp",
  "followers_t0": 1200,
  "followers_now": 1470,
  "vertical": "AI办公",
  "content_form": "口播",
  "is_brand": false,
  "is_matrix": false,
  "original_ratio": 0.93,
  "recent_90d_notes": 11,
  "max_comments_one_note": 86,
  "has_media": true,
  "bio_has_person": true,
  "has_commercial_signal": true,
  "hits": 0,
  "graduated_at": null,
  "joined_at": "2026-12-09T10:00:00+08:00"
}
```
