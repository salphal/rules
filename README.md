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

## 推荐规则来源

以下项目可作为上游规则数据来源或补充参考:

### 1. [Loyalsoldier/clash-rules](https://github.com/Loyalsoldier/clash-rules) (优先推荐)

- 覆盖国内直连、国外代理、广告拦截、GFW 等分类。
- 通过 GitHub Actions 自动构建, 有近期发布记录, 适合作为基础规则来源。
- 规则数据来自 `v2ray-rules-dat`、`domain-list-community` 等。
- 主要面向 Clash 规则格式, 不是完整的多客户端规则转换器。

### 2. [Loyalsoldier/v2ray-rules-dat](https://github.com/Loyalsoldier/v2ray-rules-dat)

- 提供 GeoSite、GeoIP 数据库, 覆盖中国大陆、GFW、广告、私有网络等分类。
- 支持 V2Ray、Xray、Mihomo 等相关生态, 每日自动构建。
- 定位为底层规则数据源, 而不是直接面向所有客户端的规则集合。

### 3. [MetaCubeX/meta-rules-dat](https://github.com/MetaCubeX/meta-rules-dat) (强烈推荐)

- 专门为 Mihomo 生态整理规则数据, 提供 MRS、GeoSite、GeoIP 等资源。
- 有 sing-box 专用分支。
- 包含 OpenAI、Google、Netflix、Telegram、Apple 等分类, 维护活跃。

### 4. [v2fly/domain-list-community](https://github.com/v2fly/domain-list-community)

- 社区维护的域名分类数据库, 用于生成 `geosite.dat`。
- 很多其他规则项目会引用它的数据, 适合作为底层数据源。
