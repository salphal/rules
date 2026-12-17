---
name: sync-upstream-rules
description: "从上游服务器同步当前仓库的规则文件, 对比本地与上游的 # UPDATED 时间和规则内容 diff, 只把可确认更新的 Surge 规则写回本地。用户说「同步规则」「检查规则是否最新」「更新上游规则」「对比规则 diff / 更新时间」时使用。"
disable-model-invocation: false
---

# 同步上游规则

先只读检查, 确认后再写入:

```sh
# 检查全部当前仓库规则(不写入)
python3 .opencode/skills/sync-upstream-rules/scripts/sync_rules.py --check

# 只检查指定规则
python3 .opencode/skills/sync-upstream-rules/scripts/sync_rules.py --rule OpenAI --rule Gemini

# 写入指定规则中上游更新的文件
python3 .opencode/skills/sync-upstream-rules/scripts/sync_rules.py --apply --rule OpenAI

# 写入全部上游更新的文件
python3 .opencode/skills/sync-upstream-rules/scripts/sync_rules.py --apply --all
```

常用开关:

- `--diff`: 打印内容差异的 unified diff
- `--include-same-time`: `# UPDATED` 相同但规则内容有 diff 时也写入(默认不覆盖, 避免删掉本地新增规则)
- `--force`: 即使本地 `# UPDATED` 更新也强制用上游覆盖

## 行为约定

- 上游映射来自各文件头部的 `# REPO`:
  - `blackmatrix7/ios_rule_script` -> `rule/Surge/<Dir>/<Name>.list`(其中 `Direct/Direct.list` 对应 `rule/Surge/AdGuardSDNSFilter/Direct/Direct.list`)
  - `erwanjun/surge-claude-rules` -> `Surge/<Name>.list`
  - 手工列表和无 `# REPO` 的文件跳过
  - `alphal/ios_rule_script` 目前 404, 跳过
- 先校验上游内容是否为合法 Surge 规则格式; 不合法则报告 `INVALID` 且不写入。
- 状态含义:
  - `same`: 内容完全一致
  - `upstream_newer`: 上游 `# UPDATED` 晚于本地且内容有 diff, 是默认可同步项
  - `local_newer`: 本地 `# UPDATED` 更晚, 默认不覆盖
  - `same_time_diff`: 时间相同但内容有 diff(可能是本地补充规则), 默认不覆盖, 需用户确认后加 `--include-same-time`
  - `skipped`: 无上游或上游不可访问
- 输出里的 `+N / -N / reordered / header_changed` 表示规则差异概况。
- `--apply` 必须配合 `--rule` 或 `--all`, 不允许无范围全量覆盖。

同步产生的规则改动按仓库 `AGENTS.md` 的 git 流程校验后提交。
