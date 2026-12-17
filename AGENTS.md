# AGENTS.md

## 仓库定位

这是公开的 Surge 规则集集合: 纯数据仓库, 没有代码、构建、测试、lint 或 CI。

- 结构固定为 `<Name>/<Name>.list`, 当前 71 个文件; 新增规则集时目录名与文件名保持一致。
- 大多数文件来自 `blackmatrix7/ios_rule_script`(中国大陆/国际分流规则)。
- 自行维护的 3 个文件: `Chrome/Chrome.list`、`DeepSeek/DeepSeek.list`、`Localhost/Localhost.list`(AUTHOR alphal)。
- `Claude-Core/Claude-Core.list` 来自 `erwanjun/surge-claude-rules`。
- `ChinaCompanyIp/ChinaCompanyIp.list` 与 `ChinaDomain/ChinaDomain.list` 是无 `# NAME:` 头的手工列表, 不要照搬其他文件的头部格式覆盖它们。

## 规则格式

- 每行一条规则: `TYPE,value` 或 `TYPE,value,no-resolve`; `#` 开头为注释/元数据头。
- 现有类型: `DOMAIN`、`DOMAIN-SUFFIX`、`DOMAIN-KEYWORD`、`IP-CIDR`、`IP-CIDR6`、`IP-ASN`、`USER-AGENT`、`PROCESS-NAME`、`URL-REGEX`, 以及 `Telegram/Telegram.list` 中的复合 `OR,(...)`。
- 仓库内所有 `IP-CIDR` / `IP-CIDR6` / `IP-ASN` 规则都带 `no-resolve`, 新增 IP 规则必须保持一致。
- 保留规则顺序和上游来源头部(`# NAME` / `# AUTHOR` / `# REPO` / `# UPDATED` / 统计数字); 不要批量重排、去重或「美化」格式。
- 修改后至少做一次语法自查: 非空非注释行都应可被逗号拆分, 类型在支持列表内, IP 规则含 `no-resolve`。

## 提交

- 仓库无版本号体系, 按全局规则使用 `feat: ✨ 中文摘要` 形式的 subject。
