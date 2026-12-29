# FaceToPlace Ecosystem MCP

[English](README.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

One MCP connection for tools from independent projects. The gateway combines tool discovery, checks access and routes each call to its owner. It does not combine accounts, balances or databases.

## Connect an agent

Use **`https://facetoplace.app/eco`** as a Streamable HTTP MCP server. `/mcp` is FaceToPlace alone. Start with `tools/list`: deployments and account permissions differ. Use the names and schemas you receive, not a hard-coded catalog.

| Project | Tool names | Access |
| --- | --- | --- |
| FaceToPlace | Original names | Public discovery and account tools |
| Unity | `unity_*` | Public catalog; account required for personal operations |
| VPNBOX | `vpnbox_*` | MVSE identity required |
| [Marketplace](https://github.com/facetoplace/marketplace-mcp) | `marketplace_*` | Optional read-only searches; some results are browser links |
| Gateway | `ecosystem_contribution_policy` | Read-only contribution rules for participating projects |

Public tools need no account. Personal actions require an Ecosystem bearer credential. Use the supported authorization flow and [account settings](https://facetoplace.app/account/) to manage access. A FaceToPlace-only key is not an Ecosystem key. Never paste tokens, QR codes or session data into chat. Ask for confirmation before any purchase or account change.

## Contribute through an agent

When advertised, call `ecosystem_contribution_policy` with `{"project":"ecosystem"}` or `{"project":"marketplace"}`. This reads a policy, not a permission to publish. Neron checks the public repository and its manifest before proposing a draft PR. Branch publication and PR creation require separate approvals. See [contribution rules](CONTRIBUTING.md).

## Run the offline tests

Use Python 3.12 in an isolated environment. No production credentials or live services are needed for these tests.

```sh
python -m venv .venv
# Linux / macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

The gateway itself needs operator configuration and a trusted identity service. See [architecture and configuration](docs/architecture.md), [add an MCP provider](docs/providers.md) and the [public roadmap](docs/roadmap.md).

[Security](SECURITY.md) · [MIT license](LICENSE)
