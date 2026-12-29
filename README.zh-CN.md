# FaceToPlace Ecosystem MCP

[English](README.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

通过一个 MCP 连接访问多个独立项目。网关汇总工具列表、检查权限，并将请求转发给对应的服务。各项目的账号、余额和数据库保持独立。

## 连接智能体

将 **`https://facetoplace.app/eco`** 添加为 Streamable HTTP MCP 服务。`/mcp` 仅用于 FaceToPlace。首先调用 `tools/list`，根据实际部署版本和账号权限获取可用工具及其参数格式。

| 项目 | 工具名称 | 访问权限 |
| --- | --- | --- |
| FaceToPlace | 保留原名 | 公开搜索及账号操作 |
| Unity | `unity_*` | 公开目录；个人操作需要账号 |
| VPNBOX | `vpnbox_*` | 需要 MVSE 身份 |
| [Marketplace](https://github.com/facetoplace/marketplace-mcp) | `marketplace_*` | 可选的只读搜索；部分结果为浏览器链接 |
| 网关 | `ecosystem_contribution_policy` | 只读查询参与项目的贡献规则 |

使用公开工具无需注册。个人操作需要 Ecosystem Bearer 凭据。请通过授权流程和[账号设置](https://facetoplace.app/account/)管理访问权限。仅限 FaceToPlace 的密钥不能用于 Ecosystem。请勿在聊天中发送令牌、二维码或会话信息。购买或修改账号前请单独确认。

## 通过智能体贡献代码

如果工具可用，请使用 `{"project":"ecosystem"}` 或 `{"project":"marketplace"}` 调用 `ecosystem_contribution_policy`。查询规则不等于授权发布。Neron 会先检查仓库是否公开以及贡献清单是否一致，再提议创建草稿 PR。推送分支和创建 PR 需要分别确认。参见[贡献指南](CONTRIBUTING.md)。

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
