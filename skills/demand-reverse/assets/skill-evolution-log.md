# Skill 演变日志 · demand-reverse

> 富语义 append-only；与 Skill 改动同一提交。字段：session_id / scope / anchor / update / commit / ts。

```json
{
  "session_id": "2026-12-09-demand-reverse-build",
  "scope": "新建 Skill：从小红书账号的起号过程与内容越阶反推需求，双轨（跟进/回溯），产出需求假设卡。核心决策来自与用户的三轮对齐：① 越阶点取代首条笔记时间作为锚点；② 起号=涨粉速度、超级个体=粉丝≥1w，两者分离；③ 阈值 5%/10%、3 天快照、观测周期压到 9–12 天、保留观察池；④ 毕业=1w+10 条爆款复制，毕业即移出。",
  "anchor": "用户原话：「核心是一个账户从普通变爆款的越阶点」「起号的观测是按照差值，根据涨粉速度进行合理判别」「停滞线应该是5%，加速线10%，快照周期3天」「成为超级个体且成功复制10条爆款之后就无须再跟进」",
  "update": "① 四部分结构：SKILL.md + assets(5 核心对象 + sampling-rules + thresholds + registry) + references(2 mode + 5 flow + 4 gate) + scripts(5) + temp(自测)；② 双轨分离写入铁律 1；③ 周化速率写入铁律 2；④ 周确认门 gate-followup；⑤ 毕业判据落在 account.md 与 sampling-rules.md；⑥ 阈值唯一真源 thresholds.json。",
  "commit": "pending",
  "ts": "2026-12-09T12:50:00+08:00"
}
```

```json
{
  "session_id": "2026-12-09-demand-reverse-audit",
  "scope": "按检验报告修 P1-F4（异常压制加速）与 P1-F5（早信号口径）：异常改为标记 + 回看 3 窗口；ramp 改中位判定并区分 high/low；新增 anomaly_suspect / needs_human 输出。",
  "anchor": "用户要求：P1 里最影响判断的两条（F4/F5）落地修正。",
  "update": "① detect-ramp.classify 重排：accelerate → 未成连续增速的 spike → ramp（中位）→ stagnant → observe；② thresholds 增 anomaly_lookback_windows / absolute_min_weekly_gain_small；③ snapshot.md 判定表与 account.md 状态⇄池位映射同步；④ mode-track 异常不晋升改为按 needs_human 挂起；⑤ 自测 +11 条断言（PASS 21→32）。",
  "commit": "uncommitted",
  "ts": "2026-12-09T13:20:00+08:00"
}
```

## 版本

| 版本 | 日期 | 变更 |
|---|---|---|
| 0.1.0 | 2026-12-09 | 初建：双轨、越阶锚点、周确认、毕业规则、四门五脚本 |
| 0.2.0 | 2026-12-09 | 修 F4/F5：异常改为标记、回看 3 窗口；ramp 中位判定 + high/low；自测 32 条 |
