---
name: demand-reverse
description: |
  需求反推（小红书）——从账号的「起号过程」和「内容越阶」反推目标人群的真实需求，产出可验证的需求假设卡。
  双轨：跟进轨用 3 天快照差值测涨粉速度，判「观察 / 起号 / 加速 / 停滞」，**每个账号每周确认后才抓**；回溯轨重建已成功账号的内容越阶（测不到涨粉速度）。
  当用户说「反推需求 / 这个账号背后要什么 / 这批起号账号的需求 / 越阶点在哪 / 要不要跟进这个号 / 出需求假设」时使用。
  不做什么：不抓原始数据（归 platform-rawdata-research）、不做建图归因（归 content-param-analysis）、不拆单条文案骨架（归 copy-card）。
---

# 需求反推（demand-reverse）

> **一句话**：把「账号从普通到爆款的越阶点」当证据锚点，反推出「谁、在什么场景、因为什么痛、愿意为什么交付物付费」。
> **核心分离**：**起号 = 涨粉速度（过程，跟进轨）**；**超级个体 = 粉丝 ≥1w（状态，两轨都能判）**；**越阶 = 互动量级跃迁（内容信号，回溯轨）**。三者不可混称。

## 本体

### 概念地图

```
Approval（周确认）──决定──▶ Account（账号）
                                │ 1:N
                                ▼
                        FollowerSnapshot（快照）──差分──▶ 起号状态（观察/起号/加速/停滞/毕业）
                                │
Account ──1:N──▶ Note（笔记）──聚合──▶ Breakthrough（内容越阶）
                                │                │
                                └────1:N─────────┴──▶ DemandEvidence（需求证据）
                                                              │ N:1
                                                              ▼
                                                   DemandHypothesis（需求假设卡）
                                                              │ 1:1
                                                              ▼
                                                   ValidationPlan（验证计划）
                                                              │
                                                   DemandReport（交付物）1:N
```

### 关系规则表

| 关系 | 基数 | 约束 |
|---|---|---|
| Account → FollowerSnapshot | 1:N | 按 `ts` 升序；Δt>0；无 T0 不得判速率 |
| Account → Note | 1:N | 按 `create_time` 升序；窗口外不入 |
| Account → 起号状态 | 1:1 | 只由 `detect-ramp.py` 产出，不由人填 |
| Note → Breakthrough | N:1 | 只由 `detect-breakthrough.py` 产出 |
| Breakthrough → DemandEvidence | 1:N | 越阶窗口 ± 缓冲内的笔记/评论才可作证据 |
| DemandEvidence → DemandHypothesis | N:1 | 每条假设 ≥3 条独立证据 + ≥1 条反例 |
| DemandHypothesis → ValidationPlan | 1:1 | 不许空 |
| DemandReport → DemandHypothesis | 1:N | 报告只聚合，不新增结论 |
| Approval → Account | 1:N | 一次确认只对当轮有效，不跨周复用 |

### 对象索引清单

| 对象 | 文件 | 定义 | 分级 |
|---|---|---|---|
| Account | `assets/account.md` | 候选账号：身份、池位、状态机、毕业判据 | 核心 |
| FollowerSnapshot | `assets/snapshot.md` | 粉丝快照 + 周化速率 + 起号状态判定 | 核心 |
| Breakthrough | `assets/breakthrough.md` | 内容越阶：基线、触发、维持、窗口 | 核心 |
| DemandEvidence | `assets/demand-evidence.md` | 一条可溯源的需求证据 | 核心 |
| DemandHypothesis | `assets/demand-hypothesis.md` | 需求假设卡（含反例与置信度） | 核心 |
| 准入规则 | `assets/sampling-rules.md` | 技术门 + 研究门 + 池位 + 毕业 | 契约 |
| 阈值真源 | `assets/thresholds.json` | 全部数值阈值（唯一真源） | 资产 |

## 入口分流

| 用户信号 | 轨道 | 读 |
|---|---|---|
| 「这个号怎么起来的 / 他靠什么需求 / 已成功的号」 | 回溯 | `references/mode-retro.md` |
| 「要不要跟进 / 他是不是在起号 / 这周跟谁」 | 跟进 | `references/mode-track.md` |

不确定就问：「你是要**回溯**一个已经成功的号，还是**跟进**一个正在起号的号？」

## 铁律

1. **双轨分离**：回溯轨的输出只能叫「内容越阶」，**不得称「起号」**——涨粉速度平台不给历史，回溯测不到。
2. **周化**：所有速率按 7 天基准换算 `r = (F_t/F_{t-1})^(7/Δt) − 1`；不换算直接比 3 天差值 = 全部误判。
3. **不确认不抓**：跟进轨每个账号每轮必须拿到显式确认，确认事件写 `log/demand.jsonl`；**跳过也要记事件**。
4. **毕业即移出**：粉丝 ≥1w **且** 越阶后爆款 ≥10 → `graduated`，当轮移出跟进名单，数据保留为正样本。
5. **反推 ≠ 结论**：每条假设 ≥3 条独立证据 + ≥1 条反例 + 置信度；缺任一项 → 假设不成立。
6. **证据可溯源**：每条证据必须带 `note_id` 或 `comment_id`，无 ID 不入库。
7. **互动高 ≠ 需求强**：单条爆款只算「单条爆款」，必须有维持（30 天 ≥3 条）才算越阶。
8. **阈值唯一真源**：一切数值读 `assets/thresholds.json`，代码里不写死。
9. **人工介入是一等公民**：疑似买粉、身份不可追溯、审美判断，显式标 HUMAN，不静默跳过。
10. **不越界抓取**：只碰公开数据；私信、手机号、交易记录一律不抓。

## 数据落盘

状态与产物都写工作区，不写 Skill 目录：

```
<workspace>/demand-reverse/
├── roster.json          # 账号名单（含 pool/state/t0）
├── snapshots.jsonl      # 快照，append-only
├── log/demand.jsonl     # 事件日志（确认/抓取/状态变化/毕业）
└── tasks/<task_id>/     # 一次调研
    ├── breakthrough.json
    ├── evidence.json
    ├── hypotheses.json
    └── report.md
```

默认根 = 当前工作区 `demand-reverse/`；换根用参数覆盖，不要写进 Skill 目录。

## 索引

### 对象与资产（`assets/`）
| 文件 | 管什么 | 何时读 |
|---|---|---|
| `assets/account.md` | 账号对象、池位、状态机、毕业 | 准入/建名单/判定池位 |
| `assets/snapshot.md` | 快照、周化速率、起号状态 | 每次抓快照后 |
| `assets/breakthrough.md` | 越阶算法与窗口 | 回溯轨 / 证据采集前 |
| `assets/demand-evidence.md` | 证据分类与可信度 | 抽证据时 |
| `assets/demand-hypothesis.md` | 假设卡字段与判据 | 出假设时 |
| `assets/sampling-rules.md` | A/B 准入、排除、毕业 | 建名单/复核时 |
| `assets/thresholds.json` | 数值真源 | 任何判定前 |
| `assets/registry.json` | 资产登记 | 增删资产时 |
| `assets/skill-evolution-log.md` | 演变日志 | 改动本 Skill 时 |

### 流程（`references/`）
| 文件 | 管什么 |
|---|---|
| `references/mode-retro.md` | 回溯轨：已成功账号 → 越阶 → 需求 |
| `references/mode-track.md` | 跟进轨：名单 → 周确认 → 快照 → 状态 |
| `references/flow-admit.md` | 准入：过 A/B 规则、定池位、取 T0 |
| `references/flow-snapshot.md` | 快照采集与差分 |
| `references/flow-evidence.md` | 从越阶窗口抽证据 |
| `references/flow-synthesize.md` | 证据聚类 → 假设卡 |
| `references/flow-report.md` | 渲染 Markdown 报告 |

### 门（`references/gate-*`，4 扇）
| 文件 | 过门条件 |
|---|---|
| `references/gate-entry.md` | 模式 + 账号口径 + 窗口 + 预算对齐 |
| `references/gate-followup.md` | 逐账号确认后才抓；毕业判定后移出 |
| `references/gate-evidence.md` | 证据 ≥3 独立 + 反例 + 可溯源 |
| `references/gate-report.md` | 假设卡字段齐 + 置信度 + 验证计划可执行 |

### 脚本（`scripts/`）
| 脚本 | 作用 |
|---|---|
| `scripts/detect-ramp.py` | 快照 → 周化速率 → 池位/状态 |
| `scripts/detect-breakthrough.py` | 笔记互动 → 越阶窗口 + 爆款计数 |
| `scripts/check-account.py` | 准入规则机械校验 |
| `scripts/check-evidence.py` | 证据充分性机械校验 |
| `scripts/render-report.py` | 假设卡 → Markdown 报告 |

### 自测（`temp/`）
`temp/run-self-test.sh`：全部脚本的 fixture 断言，exit 0 才算完。
