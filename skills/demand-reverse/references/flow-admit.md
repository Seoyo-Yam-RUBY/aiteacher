# 流程 · 准入（flow-admit）

> **输入**：候选账号（昵称/user_id + 手工补充字段）→ **输出**：`Account` 记录 + `T0` 快照 + 池位。
> **门**：`gate-entry`（预算与口径）先过，再跑本流程。

## 步骤

1. **解析身份**：`search_users` 拿 `user_id`；同名用简介/RED ID 甄别。
2. **补齐判定字段**：粉丝数、笔记数、近 90 天笔记数、单篇最高评论、原创占比、品牌/矩阵标记、商业化信号、媒体可得性。
   - 拿不到的字段标 `unknown`，**不得猜**；`check-account.py` 对 `unknown` 判 `fail(needs_human)`。
3. **机检**：`python3 scripts/check-account.py --input cand.json --mode track|retro`。
4. **定池**：
   - 通过且周化率 ≥5% → `follow`
   - 通过且 2%–5% → `observe`
   - 通过但无快照（首次）→ 先落 `observe`，等 T1
   - 不通过 → `none`（记录原因，不入名单）
5. **取 T0**：立刻抓一次 `user_info` 落快照，作为差分基线。
6. **落记录**：写 `roster.json`（追加），`joined_at` = 当前时间。

## 失败处置

| 失败类型 | 处置 |
|---|---|
| A 类（读不到） | 直接拒，不重试 |
| B 类（不值得） | 记 `dropped`，保留 30 天后可重试 |
| `needs_human` | 标 HUMAN，等人判 |

## 输出

```json
{"account": {...}, "admitted": true, "pool": "observe", "reasons": []}
```

## 不做

- 不在准入阶段抓评论/详情（那是证据阶段的事）；
- 不对未通过账号做"先抓一点看看"。
