# 本体对象 · DemandEvidence（需求证据）

> **一句话**：一条可溯源、可判类型、可判独立性的需求信号——假设卡的最小砖块。
> **归属**：`demand-reverse` 核心对象；由越阶窗口内的笔记与评论抽出。

---

## ① 定义与元信息

- **对象名**：DemandEvidence（需求证据）
- **一句话定义**：一条指向"某类人未被满足的需求"的原始材料，带来源 ID、类型、强度、独立性。
- **标识规范**：`ev_<序号>`，同时保留 `note_id`/`comment_id` 作溯源锚点。
- **分级**：核心。

## ② 结构定义

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `id` | string | ✅ | `ev_001` |
| `type` | enum | ✅ | `comment` / `topic` / `hook` / `bio` / `pivot` |
| `source_id` | string | ✅ | `note_id` 或 `comment_id`，无则不合法 |
| `source_account` | string | ✅ | `user_id` |
| `quote` | string | ✅ | 原文（≤200 字） |
| `points_to` | string | ✅ | 指向哪类需求（一句话） |
| `strength` | enum | ✅ | `strong` / `medium` / `weak` |
| `independent` | bool | ✅ | 是否与已有证据来自不同账号/不同笔记 |
| `ts` | string | ✅ | 材料发布时间 |

### 五类证据

| 类型 | 来源 | 典型形态 | 默认强度 |
|---|---|---|---|
| `comment` | 评论区 | "求教程""多少钱""怎么联系" | strong |
| `topic` | 选题序列 | 连续押注同一主题 | medium |
| `hook` | 标题/开头 | "你是不是也……" | medium |
| `bio` | 简介/置顶 | "接咨询/带课/社群" | medium |
| `pivot` | 形式转向 | 图文→口播、清单→故事 | strong |

### 强度判据

- `strong`：直接表达付费/求助意图（问价、求联系、求模板）；
- `medium`：表达困惑或共鸣，但未到行动；
- `weak`：泛泛点赞式评论（"学到了"），**不得作为唯一证据**。

## ③ 上游输入

越阶窗口内笔记的 `desc`、标题、评论（一级+二级）、简介、前后形式对比。

## ④ 状态与生命周期

```
抽取 → 分类（type/strength）→ 标独立 → 入证据池 → 聚类成假设 → 报告引用
```

- 证据**只增不改**；发现分类错就新增一条修正证据，不覆盖原条。

## ⑤ 变换逻辑

| 变换 | 工具 |
|---|---|
| 抽取 | 流程层（读评论/笔记，人工或 LLM 标注） |
| 机械校验 | `scripts/check-evidence.py`（≥3 独立 + 反例 + 字段齐） |

## ⑥ 规范

- **无 ID 不入库**：拿不到 `note_id`/`comment_id` 的"印象"不算证据。
- **同源去重**：同一笔记的 5 条相似评论算 1 条独立证据。
- **反例必登记**：与假设矛盾的证据不允许丢弃，必须写进 `counterexample`。

## ⑦ 例子

```json
{
  "id": "ev_003",
  "type": "comment",
  "source_id": "cm_88213",
  "source_account": "5af1b6144eacab3db38868e4",
  "quote": "这个模板在哪买？我天天写周报快疯了",
  "points_to": "周报模板 + 省时间",
  "strength": "strong",
  "independent": true,
  "ts": "2026-10-12T21:04:00+08:00"
}
```
