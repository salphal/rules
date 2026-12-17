# rules

公开的 Surge 规则集集合, 纯数据仓库, 无构建与测试流程。

## 目录结构

每个规则集一个目录, 路径固定为 `<Name>/<Name>.list`:

```text
China/China.list
Global/Global.list
Proxy/Proxy.list
...
```

规则文件为 Surge `RULE-SET` 格式, 每行一条规则:

```text
DOMAIN-SUFFIX,example.com
IP-CIDR,1.2.3.0/24,no-resolve
```

所有 IP 类规则(`IP-CIDR` / `IP-CIDR6` / `IP-ASN`)均带 `no-resolve`。

## 使用

在 Surge 配置中按需引用对应规则集, 例如:

```text
RULE-SET,https://raw.githubusercontent.com/salphal/rules/main/China/China.list,DIRECT
RULE-SET,https://raw.githubusercontent.com/salphal/rules/main/Proxy/Proxy.list,Proxy
```

## 来源与维护

- 大部分规则集来自 [blackmatrix7/ios_rule_script](https://github.com/blackmatrix7/ios_rule_script)。
- `Claude-Core/Claude-Core.list` 来自 [erwanjun/surge-claude-rules](https://github.com/erwanjun/surge-claude-rules)。
- 自行维护: `Chrome/Chrome.list`、`DeepSeek/DeepSeek.list`、`Localhost/Localhost.list`。
- 手工列表: `ChinaCompanyIp/ChinaCompanyIp.list`、`ChinaDomain/ChinaDomain.list`。
- 各文件头部保留原始 `# NAME` / `# AUTHOR` / `# REPO` / `# UPDATED` 元数据, 规则顺序与格式以文件为准。
