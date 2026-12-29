# Add a third-party MCP

Start with one public read-only tool. Keep the service in its own repository and supply a stateless Streamable HTTP endpoint with JSON responses. The gateway requests `tools/list` and `tools/call`; it expects a single catalog page of at most 200 tools. A public search tool must declare `readOnlyHint: true` and validate its own input.

Propose an entry for operator review in [projects.json](../ecosystem/projects.json). This example is disabled and uses a reserved example hostname:

```json
{
  "name": "books",
  "enabled": false,
  "url": "https://books.example.org/mcp",
  "auth": "none",
  "tools": {"search": "public"},
  "writes": []
}
```

- Choose a unique lowercase project ID, 2–31 letters or digits starting with a letter. `ecosystem` is reserved. The default prefix makes `search` appear as `books_search`. Avoid overlapping namespaces. Never register the gateway as its own upstream.
- Use HTTPS or an operator-controlled loopback endpoint. `auth: none` sends no authorization. For delegation, register the project name as audience, verify the gateway proof and authorize again at the provider. Do not forward user bearer tokens to third parties. `bearer` and unrestricted `tools: null` are for explicitly trusted deployments only.
- `public` is anonymous. `account` requires a managing principal; `mvse` additionally requires a subject identity. List mutations in `writes` with account or MVSE access, never public. Require confirmation in the owning service.
- Test with a mock endpoint, not the example domain. Check namespace, allowed and denied direct calls, malformed inputs and provider unavailability. In staging enable only the reviewed entry, refresh discovery and verify access. Disable the entry to roll back.

## Optional public contributions

Publish `config/ecosystem-contributions.json` on the chosen base branch. Use the [gateway manifest](../config/ecosystem-contributions.json) as a template. Set `project`, `repository` (`owner/name`), numeric GitHub `repository_id`, `base`, `guide`, `checks` and `paths`. A maintainer verifies the project and copies all fields except `project` into its registry entry under `contributions`. Array order matters. Do not register private repositories.

`paths` allows exact file names or one `*` inside a file name, not nested directories. Use explicit extensions. `checks` are checklist labels, not commands: `offline_tests`, `sanitized_fixtures`, `document_limits`, `update_docs`. The gateway exposes approved metadata through `ecosystem_contribution_policy`; it never creates PRs. Neron checks current public visibility, repository ID and the matching upstream manifest. A mismatch stops publication. Remove the manifest or the registry policy to opt out. Existing public branches are not deleted.
