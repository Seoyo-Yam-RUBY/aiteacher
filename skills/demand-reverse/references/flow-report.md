# 流程 · 出报告（flow-report）

> **输入**：`Account` 明细 + `Breakthrough` + `Hypothesis` → **输出**：`report.md` + `hypotheses.json`。
> **原则**：报告只聚合，不新增结论；事实与推断分栏。

## 命令

```
python3 scripts/render-report.py --input report.json --out report.md
```

## 报告结构（固定）

```
# <批次名> 需求反推报告
> 数据口径 / 抓取窗口 / 样本量 / 生成时间

## 一、样本与方法
   账号表：昵称 / 池位 / 状态 / 粉丝 / 越阶幅度 / 数据完整度
   方法：双轨说明（回溯测越阶，跟进测速率）

## 二、越阶结构
   每个账号：基线 M0 / 触发笔记 / 窗口 / 维持情况 / 爆款计数

## 三、需求假设
   每张卡：陈述 / 证据（含原文与 ID）/ 反例 / 置信度 / 替代方案 / 验证动作

## 四、被否掉的假设
   原因 + 为什么否

## 五、局限与待验证
   - 回溯轨测不到涨粉速度
   - 累计互动偏置
   - 置信度中低项需要访谈
```

## 纪律

- **事实/推断分栏**：越阶数据是事实，需求是假设，标题里必须区分。
- **证据原文不可省略**：每条证据带 `quote` + `source_id`。
- **反例必出现在报告里**：不能只报喜。
- **JSON 同步落盘**：`hypotheses.json` 供下游 `content-param-analysis` 直接读。

## 交付物

| 文件 | 内容 |
|---|---|
| `report.md` | 人读 |
| `hypotheses.json` | 机读（假设卡） |
| `breakthrough.json` | 越阶结构 |
| `evidence.json` | 证据池 |
