# Contributing

Start with the [roadmap](docs/roadmap.md). Search issues first and describe one reproducible behavior. For a new service, follow the [provider guide](docs/providers.md). Report security issues [privately](SECURITY.md).

1. Work on a focused branch. Document permissions, affected tools and compatibility. Keep provider business logic in the provider repository.
2. Add offline tests with temporary keys and mocked services. Cover allowed and denied requests, including direct calls without discovery. Never include account details, prompts, cookies, personal data, live responses or operating credentials.
3. Run `python -m unittest discover -s tests -v` and `git diff --check`. Update all three README versions when changing the user workflow. Describe tests actually run and any limitations in the PR.

## Ecosystem Contributions

This project opts in via [its manifest](config/ecosystem-contributions.json). For an agent-assisted change, first check `github_ecosystem_pr` with `{"project":"ecosystem"}` in Neron. Continue only on `eligible`. Use a selected public fork or the public upstream and a dedicated `ecosystem/<slug>` branch. Check all commits, authorship and the entire diff before approving a public push.

After pushing, preview with `project`, `repository` (source), `branch`, `expected_sha` and `confirm=false`. Check the destination, files, SHA and draft text. After separate explicit approval, repeat with `confirm=true` in the same chat within ten minutes. Re-preview after any change or restart. Reuse an existing PR. Never auto-merge. On `head_changed`, review the actual PR manually.

Agent submissions are limited to 30 files and the registered paths, including both sides of renames. Registry, credential handling, signing, contribution policy and release configuration changes require separate maintainer review outside this agent workflow. Human contributors can propose such changes directly for review.
