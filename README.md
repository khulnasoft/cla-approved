# CLA Approved

This repository is used by KhulnaSoft to manage Contributor License Agreement (CLA) approvals for GitHub contributions.

It works alongside the [KhulnaSoft CLA Assistant](https://github.com/khulnasoft/cla-assistant) to track and verify that contributors have signed the required CLA before their pull requests are merged.

## How it works

- Contributors open a pull request in a KhulnaSoft repository that requires a CLA.
- CLA Assistant checks whether the contributor has an approved CLA signature.
- If a signature is required, the contributor is prompted to sign the CLA.
- Once approved, the contributor's signature is recorded and the pull request check passes.

## For contributors

If you were asked to sign a CLA:

1. Follow the link posted by the CLA Assistant bot on your pull request.
2. Review the CLA terms carefully.
3. Sign in with your GitHub account and submit the required information.
4. Return to your pull request — the CLA check should update automatically.

## For maintainers

- Configure the CLA Assistant for the target organization/repository.
- Ensure the CLA gist/document used by CLA Assistant is current.
- Review signature records and CLA status from the CLA Assistant dashboard.
- Keep the pre-approved bot list up to date in [`cla-approved-bots.yml`](./cla-approved-bots.yml).

## Pre-approved bots

Some automation accounts do not need to sign a CLA. When a pull request is opened by a pre-approved bot, the CLA check should treat the account as approved automatically.

The canonical list is maintained in [`cla-approved-bots.yml`](./cla-approved-bots.yml) (human-readable) and [`cla-approved-bots.json`](./cla-approved-bots.json) (machine-readable).

Current pre-approved bots include:

- `dependabot[bot]` / `dependabot-preview[bot]`
- `renovate[bot]`
- `github-actions[bot]`
- `github-advanced-security[bot]`
- `greenkeeper[bot]`
- `snyk-bot`
- `imgbot[bot]`
- `allcontributors[bot]`
- `mergify[bot]`
- `coderabbitai[bot]`
- `khulnasoft-bot`

To request an addition, open a pull request updating `cla-approved-bots.yml` and `cla-approved-bots.json` with the bot name and reason.

### Activate the allowlist in CLA Assistant

CLA Assistant does **not** read this repository automatically. The bot names must be loaded into each linked org/repo allowlist (`allowListPattern`).

**Option A — CLA Assistant UI (quick):** in the CLA Assistant dashboard, edit the linked org/repo and add the bot logins to the allowlist field (comma-separated), e.g. `*[bot],khulnasoft-bot`.

**Option B — Sync script (self-hosted MongoDB):** run [`scripts/sync-allowlist.py`](./scripts/sync-allowlist.py) against the CLA Assistant database:

```sh
pip install pymongo
MONGODB_URI="mongodb://user:pass@host:27017/cla_assistant" \
  python3 scripts/sync-allowlist.py --org khulnasoft
```

Use `--repo owner/name` for a specific repo (repeatable). Add `--dry-run` to preview.

**Option C — GitHub Action:** configure repo variables/secrets and run the “Sync CLA bot allowlist” workflow:
- `MONGODB_URI` (secret): CLA Assistant MongoDB connection string
- `CLA_ORG` (variable): comma-separated org logins to update (e.g. `khulnasoft`)
- `CLA_REPOS` (variable): comma-separated `owner/repo` targets (optional)

## Related

- [khulnasoft/cla-assistant](https://github.com/khulnasoft/cla-assistant) — KhulnaSoft CLA Assistant deployment
- [cla-assistant/cla-assistant](https://github.com/cla-assistant/cla-assistant) — upstream CLA Assistant project

## Support

See [SUPPORT.md](./SUPPORT.md).

## Security

See [SECURITY.md](./SECURITY.md).
