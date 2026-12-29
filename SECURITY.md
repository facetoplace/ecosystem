# Security policy

Report vulnerabilities through [GitHub private vulnerability reporting](https://github.com/facetoplace/ecosystem/security/advisories/new). If unavailable, ask a maintainer for a private channel without disclosing technical details. Do not use public issues or PRs for sensitive reports.

Include the affected revision, component, expected behavior, impact and a minimal reproduction using synthetic data. Never attach real credentials, private keys, customer data or raw logs. If a secret was exposed, revoke or rotate it before reporting. Do not test against live accounts or production infrastructure.

Security fixes target `main`. Operators should isolate the identity service, protect signing keys, restrict trusted proxy headers and review every endpoint and permission change. Treat third-party tool output as untrusted. A contribution manifest does not grant access to an account or permission to publish code.
