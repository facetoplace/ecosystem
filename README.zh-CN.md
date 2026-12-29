![FaceToPlace Ecosystem MCP — 连接旅行、eSIM、VPN 和购物服务的统一网关](docs/assets/cover.png)

<p align="center">
  <a href="README.md">English</a> · <a href="README.ru.md">Русский</a> · <a href="README.zh-CN.md">简体中文</a>
</p>

# FaceToPlace Ecosystem MCP

[架构](docs/architecture.md) · [接入服务](docs/providers.md) · [路线图](docs/roadmap.md) · [参与贡献](CONTRIBUTING.md)

**今晚去哪儿玩？**

也许你正约朋友在家附近碰面，也许这是你在东京的第一个晚上。[FaceToPlace](https://facetoplace.app/) 帮你发现有趣的地方，也帮你遇见愿意一起去的人。

接入 **Ecosystem MCP** 后，你可以直接问 AI 助手：“车站附近有没有适合聊天的安静咖啡馆？” 接着在同一段对话里挑一款能用一周的 eSIM 套餐。助手只需建立一次 MCP 连接。

## 快速开始

在客户端中添加远程 MCP 服务器，选择 **Streamable HTTP**，然后输入以下地址：

```text
https://facetoplace.app/eco
```

`/eco` 连接整个生态系统，`/mcp` 仅连接 FaceToPlace。连接后先调用 `tools/list`，以返回的工具名称和参数结构为准。工具列表取决于服务器配置和你的权限。

### 试着这样问智能体

> 我要去日本一周，请比较一下 5 GB 的 eSIM 套餐。如果可以搜索商品，请在日本市场找一款 USB-C 旅行充电器，给我看看链接。不要下单。

如果工具列表中包含 `unity_list_plans` 和 `marketplace_search`，智能体可以用前者比较套餐，用后者查找充电器。如果只有 Unity 可用，智能体仍可比较套餐并解释为何跳过商品搜索。

## 服务与权限

各服务的账号、余额和数据仍然相互独立。网关会先检查你的访问权限，再将请求转给相应的服务。

| 服务 | 功能 | 访问权限 |
| --- | --- | --- |
| FaceToPlace | 搜索地点，使用保留原名的旅行工具 | 公开搜索；账号操作需登录 |
| Unity · `unity_*` | 比较 eSIM 套餐，查看订单和流量用量 | 公开目录；个人数据需登录 |
| VPNBOX · `vpnbox_*` | 查看套餐和连接状态 | 需要 MVSE 身份 |
| [Marketplace](https://github.com/facetoplace/marketplace-mcp) · `marketplace_*` | 按地区搜索商品 | 可选服务，公开只读；部分结果需在浏览器中打开 |
| 网关 · `ecosystem_contribution_policy` | 查询参与项目的贡献规则 | 只读，仅限已发布规则的项目 |

使用公开工具无需注册。个人操作需要 Ecosystem Bearer 凭据。请通过授权流程和[账号设置](https://facetoplace.app/account/)管理访问权限。仅限 FaceToPlace 的密钥不能用于 Ecosystem。请勿在聊天中发送令牌、二维码或会话信息。购买或修改账号前请单独确认。

## 通过智能体贡献代码

如果工具可用，请使用 `{"project":"ecosystem"}` 或 `{"project":"marketplace"}` 调用 `ecosystem_contribution_policy`。查询规则不等于授权发布。Neron 会先检查仓库是否公开以及贡献清单是否一致，再提议创建草稿 PR。推送分支和创建 PR 需要分别确认。参见[贡献指南](CONTRIBUTING.md)。

**正在开发自己的 MCP 服务器？** 从一个公开的只读工具开始。[接入指南](docs/providers.md)介绍了如何将 `search` 注册为 `books_search`、测试权限以及回滚配置。

## 运行离线测试

请在独立环境中使用 Python 3.12。测试无需生产密钥或在线服务。

```sh
python -m venv .venv
# Linux / macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

运行网关需要运营者配置和受信任的身份服务。[架构与配置](docs/architecture.md) · [接入第三方 MCP](docs/providers.md) · [公开路线图](docs/roadmap.md)。

[安全政策](SECURITY.md) · [MIT 许可证](LICENSE)
