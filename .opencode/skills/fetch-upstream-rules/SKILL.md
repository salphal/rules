---
name: fetch-upstream-rules
description: "抓取上游仓库中的全部规则集名称与来源(仓库、分支、路径、URL、格式), 写入本地 upstream-rules.json, 供用户挑选要同步的规则。用户说「获取上游规则名」「刷新规则目录」「看看上游有哪些规则」「列出上游规则来源」时使用。"
disable-model-invocation: false
---

# 获取上游规则目录

运行脚本生成 `upstream-rules.json`:

```sh
python3 .opencode/skills/fetch-upstream-rules/scripts/fetch_catalog.py
```

可选参数:

- `--source <id>`: 只抓取指定来源, 可重复(如 `--source blackmatrix7 --source erwanjun`)
- `--output <file>`: 自定义输出路径(默认仓库根目录 `upstream-rules.json`)

## 覆盖的来源

- `blackmatrix7`: `blackmatrix7/ios_rule_script` 的 `rule/Surge/**/*.list`(Surge 格式, 可直接同步)
- `erwanjun`: `erwanjun/surge-claude-rules` 的 `Surge/*.list`(Surge 格式, 可直接同步)
- `loyalsoldier-clash`: `Loyalsoldier/clash-rules` release 分支 `*.txt`(Clash rule provider)
- `loyalsoldier-v2ray`: `Loyalsoldier/v2ray-rules-dat` 最新 release 的 `.txt` 资产
- `metacubex`: `MetaCubeX/meta-rules-dat` meta 分支 `geo/geosite/*.list` 与 `geo/geoip/*.list`
- `v2fly-domain-list`: `v2fly/domain-list-community` 的 `data/*`

GitHub API 限流时可设置环境变量 `GITHUB_TOKEN` 或 `GH_TOKEN`。

## 输出格式

`upstream-rules.json` 包含:

- `generated_at`: 生成时间(UTC)
- `sources`: 每个来源的仓库、分支、格式、数量; 抓取失败时带 `error`
- `rules`: 规则名数组, 每项含:
  - `name`: 规则集名称
  - `source`: 来源 id
  - `format`: `surge` / `clash-rule-provider` / `meta-rules-list` / `v2fly-domain-list` 等
  - `path`: 上游路径
  - `url`: 上游原始文件地址
  - `syncable`: 是否与当前仓库同为 Surge 格式可直接同步
  - `local_path`: 当前仓库已有对应文件时给出相对路径

## 使用方式

1. 运行脚本刷新本地目录。
2. 读取 `upstream-rules.json`, 按 `source` / `name` 汇总给用户挑选, 或按用户指定的规则名过滤展示。
3. 用户选定要同步的规则后, 用 `sync-upstream-rules` skill(`--rule <Name>`)执行对比和同步。只有 `syncable` 为 `true` 的来源可直接覆盖, 其他格式需要先转换。

生成或刷新目录后不要自动提交; 用户要求提交时再按仓库规则提交。
