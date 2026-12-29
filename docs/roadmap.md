# Public roadmap

The gateway already supports permission-filtered discovery, delegated providers and opt-in contribution policies. Hosted tools may differ. Check `tools/list` for the deployment you use.

| Priority | Help wanted | A useful first contribution |
| --- | --- | --- |
| Now | Provider onboarding | Add a runnable mock read-only service and show discovery and a denied call. |
| Now | Reliability | Test slow or unavailable providers alongside healthy catalogs. Avoid live network dependencies. |
| Next | Policy validation | Add compatibility fixtures for renamed files, withdrawn manifests and disabled providers. |
| Next | Documentation | Check the English, Russian and Chinese walkthroughs against a fresh environment. |
| Later | Integrations | Propose a public MCP with a narrow permission set, owner, maintenance plan and rollback instructions. |

See [contribution guidelines](../CONTRIBUTING.md) and the [provider guide](providers.md). No production credentials or customer data are required.
