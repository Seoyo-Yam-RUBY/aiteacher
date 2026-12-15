# 本体对象 · DemandHypothesis（需求假设卡）

> **一句话**：把 N 条证据收敛成一句可验证的话——"谁、在什么场景、因为什么痛、愿意为什么交付物付费"。
> **归属**：`demand-reverse` 核心产物；报告的主角，下游 `content-param-analysis` 的输入。

---

## ① 定义与元信息

- **对象名**：DemandHypothesis（需求假设卡）
- **一句话定义**：一条带证据链、反例、置信度和验证动作的需求陈述。
- **标识规范**：`hyp_<序号>`；同一批调研内唯一。
- **分级**：核心。

## ② 结构定义

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `id` | string | ✅ | `hyp_01` |
| `statement` | string | ✅ | 一句话假设（模板见下） |
| `persona` | string | ✅ | 人群（可叠加方向） |
| `scenario` | string | ✅ | 场景（精准但通用） |
| `pain` | string | ✅ | 痛点（描述性） |
| `deliverable` | string | ✅ | 交付物（他愿意为什么买单） |
| `evidence_ids` | string[] | ✅ | ≥3 条，且 ≥2 条 `independent=true` |
| `counterexample` | string | ✅ | ≥1 条反例 |
| `confidence` | enum | ✅ | `high` / `mid` / `low` |
| `confidence_reason` | string | ✅ | 为什么是这一档 |
| `alt_solutions` | string[] | ✅ | 评论区提到的替代方案（课/工具/人） |
| `validation` | string[] | ✅ | ≥1 条证实动作 + ≥1 条证伪动作 |
| `source_breakthroughs` | string[] | ✅ | 来自哪几个越阶窗口（账号+触发） |

### 假设陈述模板

```
<人群> 在 <场景> 下，因为 <痛点>，愿意为 <交付物> 付费。
```

### 置信度标定

| 档 | 条件 |
|---|---|
| `high` | ≥3 条独立 strong 证据 + 跨 ≥2 个账号复现 + 有问价/求购类原文 |
| `mid` | ≥3 条独立证据（含 ≥1 strong）+ 单账号 |
| `low` | 只有 medium/weak 证据，或反例与证据势均力敌 |

**不允许**：无证据的"我觉得"、只有点赞的"共鸣"、单条爆款的评论区（除非有 3 条独立问价）。

## ③ 上游输入

`DemandEvidence` 集合（来自一个或多个越阶窗口）、`Breakthrough` 窗口元数据。

## ④ 状态与生命周期

```
证据池 → 聚类 → 候选假设 → 过 gate-evidence → 定稿 → 报告 → 验证动作 → 回填结论
```

- 验证后结论回填为 `verified` / `refuted`（append 一条新记录，不改原卡）。

## ⑤ 变换逻辑

| 变换 | 工具 |
|---|---|
| 聚类 | 流程层（按 `points_to` 归并） |
| 机械校验 | `scripts/check-evidence.py` |
| 渲染 | `scripts/render-report.py` |

## ⑥ 规范

- **一条假设一个交付物**：不要把"模板 + 课程 + 社群"塞进一句。
- **反例必须真实**：写"没有反例"视为不合格。
- **跨账号复现才算 high**：单账号最多 `mid`。

## ⑦ 例子

```json
{
  "id": "hyp_01",
  "statement": "体制内材料岗在写季度汇报时，因为没模板、怕写错，愿意为「可直接套用的汇报模板包」付费。",
  "persona": "体制内材料岗 · 入门",
  "scenario": "写季度汇报",
  "pain": "没模板、怕政策引用出错",
  "deliverable": "汇报模板包（含范文+避坑清单）",
  "evidence_ids": ["ev_003","ev_011","ev_019"],
  "counterexample": "另一条高赞评论说单位有统一模板，不需要外部购买。",
  "confidence": "mid",
  "confidence_reason": "3 条独立证据含 2 条 strong，但只来自 1 个账号。",
  "alt_solutions": ["同事代写", "单位内网模板库"],
  "validation": ["访谈 5 名材料岗问是否买过模板", "观察同类账号模板类笔记的评论转化"],
  "source_breakthroughs": ["5af1b6...@69c9a1"]
}
```
