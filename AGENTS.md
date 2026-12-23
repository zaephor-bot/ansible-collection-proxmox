# AGENTS.md

Working notes for anyone (human or agent) changing this repository.

## Commands

All sessions run through [nox](https://nox.thea.codes/) under Python 3.13 or
newer.

| Gate | Command |
| --- | --- |
| Lint (pre-commit hooks: yamllint, ansible-lint, ruff check + format, actionlint; then changelog fragments) | `nox -s lint` |
| Test matrix (sanity per ansible-core, then unit) | `nox -s test` |
| Unit tests | `nox -s unit` |
| Sanity, one pinned ansible-core each | `nox -s sanity-2.22`, `nox -s sanity-2.21` |
| Build the artifact into `dist/` | `nox -s build` |
| Install smoke test (scratch install, `ansible-doc` resolves it) | `nox -s install-smoke` |
| Integration suite | `nox -s integration` |
| Molecule for a scenario directory | `nox -s molecule -- <scenario-dir> <command>` |

CI runs `nox -s lint`, `nox -s test`, `nox -s build`, `nox -s install-smoke`,
and `nox -s integration`; it adds nothing beyond the commands above.

## Version pins

Each version is pinned once. Linter versions, and the ansible-core the
ansible-lint hook runs on, live in `.pre-commit-config.yaml` (revisions and
`additional_dependencies`). `noxfile.py` reads that core pin back and pins
everything else it installs (`PINNED`, `CORE_MATRIX`). The nox and Python
versions CI itself runs on live in `.github/workflows/ci.yml`. Change a
version in its pinning place only.

## Payload rules

- The built artifact (`nox -s build`) must never ship `.github/`, `tests/`,
  `docs/`, or `extensions/`; `galaxy.yml` `build_ignore` keeps them out and
  the build session checks the tarball members.
- No placeholder modules, roles, or plugins: plugin directories carry
  `.gitkeep` files only until real content lands.
- No real endpoints, credentials, hostnames, or infrastructure identifiers
  anywhere in the repository; use reserved placeholders such as `example.com`.
- `changelogs/fragments/` carries one fragment per change; the first is
  `initial.yml` (a `minor_changes` entry). `antsibull-changelog lint` runs as
  part of `nox -s lint`.

## Skeleton rule

If the sibling collections `teleport`, `podman`, or `drivers` already have a
skeleton, copy their shape instead of inventing one. Absent those, this
repository defines the shape: the file layout, gates, and CI conventions
above are the reference.

## CI notes

- Every job sets `timeout-minutes` and runs on
  `vars.CI_RUNNER || 'ubuntu-latest'`.
- The integration suite needs a runner labeled `proxmox`, selected with the
  `CI_RUNNER` repository variable. On any other runner the guard job
  announces the skip and the suite job stays `skipped` - never green.
- Until a playbook exists under `tests/integration/targets/`,
  `nox -s integration` fails on purpose: an empty suite is not a pass.
- Actions are pinned to full commit SHAs; Dependabot covers the
  `github-actions` ecosystem.
- CI uses no secrets; the only permission is the top-level `contents: read`.
