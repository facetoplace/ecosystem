![FaceToPlace Ecosystem MCP — One gateway for travel, eSIM, VPN and shopping](docs/assets/cover.png)

<p align="center">
  <a href="README.md">English</a> · <a href="README.ru.md">Русский</a> · <a href="README.zh-CN.md">简体中文</a>
</p>

# FaceToPlace Ecosystem MCP

[Architecture](docs/architecture.md) · [Add a provider](docs/providers.md) · [Roadmap](docs/roadmap.md) · [Contribute](CONTRIBUTING.md)

**Where should we go tonight?**

Maybe you’re meeting friends in your own neighborhood. Maybe it’s your first evening in Tokyo. Either way, [FaceToPlace](https://facetoplace.app/) is about discovering places and finding people to share them with.

**Ecosystem MCP** brings that search into the conversation with your AI assistant. Ask for a quiet café near the station, then compare eSIM plans for the rest of your trip. Your assistant only needs one MCP connection.

## Quick start

Add a remote MCP server to your client. Select **Streamable HTTP** and paste this URL:

```text
https://facetoplace.app/eco
```

Use `/eco` for the full gateway. `/mcp` connects only to FaceToPlace. After connecting, call `tools/list` and use the returned names and input schemas. The catalog depends on the deployment and your permissions.

### Try it with your agent

> I’m going to Japan for a week. Compare eSIM plans for 5 GB. If shopping search is available, find a USB-C travel charger in Japan and show me the links. Don’t buy anything.

The agent can use `unity_list_plans` for data plans and `marketplace_search` for chargers if both are listed. If only Unity is available, it can still compare plans and explain why it skipped shopping.

## Services and access

Each service keeps its own accounts, balances and data. The gateway checks what you have access to before passing a request along.

| Service | What you can do | Access |
| --- | --- | --- |
| FaceToPlace | Explore places and travel tools under their original names | Public discovery; sign in for account tools |
| Unity · `unity_*` | Compare eSIM plans, check orders and usage | Public catalog; sign in for personal data |
| VPNBOX · `vpnbox_*` | Check plans and connection status | MVSE identity required |
| [Marketplace](https://github.com/facetoplace/marketplace-mcp) · `marketplace_*` | Search products across regions | Optional, public and read-only; some results open in a browser |
| Gateway · `ecosystem_contribution_policy` | Read a project’s contribution rules | Read-only, participating projects only |

Public tools need no account. Personal actions require an Ecosystem bearer credential. Use the supported authorization flow and [account settings](https://facetoplace.app/account/) to manage access. A FaceToPlace-only key is not an Ecosystem key. Never paste tokens, QR codes or session data into chat. Ask for confirmation before any purchase or account change.

## Contribute through an agent

When advertised, call `ecosystem_contribution_policy` with `{"project":"ecosystem"}` or `{"project":"marketplace"}`. This reads a policy, not a permission to publish. Neron checks the public repository and its manifest before proposing a draft PR. Branch publication and PR creation require separate approvals. See [contribution rules](CONTRIBUTING.md).

**Building your own MCP server?** Start with one public, read-only tool. The [provider guide](docs/providers.md) walks through registering `search` as `books_search`, testing access and rolling back.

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
