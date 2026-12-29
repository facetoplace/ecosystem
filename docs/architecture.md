# Architecture and configuration

```text
MCP client → HTTPS reverse proxy → /eco → identity check → registry policy → project MCP
                                                 └──────→ gateway contribution policy
```

`ecosystem/common.py` handles stateless Streamable HTTP and request limits. The trusted ingress must terminate TLS, strip client-supplied `x-f2p-secure` and `x-f2p-peer`, and set them itself. The supplied transport expects Host `facetoplace.app` and, if present, Origin `https://facetoplace.app`. The listener binds to loopback. A standalone deployment with another hostname must adapt both host and origin checks.

`ecosystem/connector.py` filters discovery by permissions and namespaces. A failed provider does not remove healthy catalogs. Direct calls also check the registry. The gateway does not accept caller-supplied endpoints. `ecosystem/provider.py` validates arguments and access inside a delegated provider. `ecosystem/proof.py` binds a short-lived delegation to the audience and request body; replay tracking is process-local.

## Operator configuration

Run `python -m ecosystem` only after configuring the trusted ingress, identity service and providers. `PORT` sets the loopback listener. Use external secret files, not a checkout or container image:

- `DELEGATION_KEY`: path to the gateway private Ed25519 PEM. Delegated providers receive only the public PEM path via `DELEGATION_PUBLIC_KEY`.
- `IDENTITY_URL`, `IDENTITY_KEY`, `IDENTITY_TOKEN_PREFIX`: trusted identity endpoint, service key file and accepted bearer prefix. Anonymous requests do not contact the issuer; startup still requires key files.
- `PROJECT_<NAME>_URL` and `PROJECT_<NAME>_ENABLED`: operator overrides for an uppercase project name. `0` disables a project. Review the sample registry before starting; disable unused integrations. Marketplace is opt-in.
- `ECOSYSTEM_CONTRIBUTIONS_ENABLED=0`: disable the gateway’s own contribution entry. Provider entries are separate.

The reference gateway is not a turnkey identity issuer. Do not reuse keys across environments or expose its loopback listener directly. See [provider registration](providers.md).
