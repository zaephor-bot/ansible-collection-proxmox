# zaephor.proxmox

An Ansible collection for managing Proxmox VE infrastructure.

The repository currently holds the collection skeleton only: the layout,
lint and test gates, CI, and release conventions that Proxmox VE content
will land in. No plugins or roles are distributed yet, and nothing below
should be read as a claim that any exist.

## Requirements

- ansible-core `>=2.21.0` on the controller.

## Installation

The collection is installed from git. It is not published to Ansible Galaxy,
and no Galaxy publish exists.

```console
$ ansible-galaxy collection install "git+https://github.com/zaephor-org/ansible-collection-proxmox.git,v0.1.0"
```

Tags are created by the release pipeline (see [Releases](#releases));
install any branch or commit ref with the same `,<ref>` syntax.

## Releases

The release cycle is automated; approving and merging one pull request is the
only human action in it. Merges to the default branch make the release
workflow keep exactly one open release pull request (branch `release/next`)
that bumps `version` in `galaxy.yml` and assembles `changelogs/changelog.yaml`
and `CHANGELOG.rst` from the fragments in `changelogs/fragments/` with
`antsibull-changelog release`. The next version follows the fragments since
the last tag: `major_changes` or `breaking_changes` bumps the major version,
`minor_changes` the minor version, and anything else the patch version; with
no tag yet the first release is the version `galaxy.yml` declares.

Merging that pull request is the release: the workflow tags `vX.Y.Z` on the
merge commit, builds the collection artifact with
`ansible-galaxy collection build`, and publishes a GitHub release whose notes
are the `vX.Y.Z` changelog section and whose asset is the built tarball.
Galaxy is not a distribution path; git install stays the only one.

CI does not run automatically on the release pull request: it is opened and
updated with the repository's default `GITHUB_TOKEN`, so the `ci.yml` runs it
creates start in an approval-required state and a maintainer can start them
with "Approve workflows to run". No secret-backed token is used; the release
gate is the review and merge of the pull request itself.

One-time repository setup: enable "Allow GitHub Actions to create and approve
pull requests" under Settings → Actions → General → Workflow permissions, so
the workflow can open the release pull request with `GITHUB_TOKEN`.

## Usage

Nothing is distributed yet, so there is nothing to invoke. This section will
document the content once it lands. Playbooks will target a Proxmox VE
inventory:

```yaml
---
- name: Manage Proxmox VE
  hosts: proxmox
  tasks: []
```

## Development

Sessions run through [nox](https://nox.thea.codes/) under Python 3.13 or
newer (`pip install nox`).

| Command | Gate |
| --- | --- |
| `nox -s lint` | pre-commit hooks: yamllint, ansible-lint, ruff check + format, actionlint; then changelog fragment lint |
| `nox -s test` | the whole test matrix: `ansible-test sanity` on the ansible-core matrix (current and previous release), then the unit suite |
| `nox -s unit` | pytest unit suite under `tests/unit/` |
| `nox -s sanity-2.22`, `nox -s sanity-2.21` | one `ansible-test sanity` run on a pinned ansible-core |
| `nox -s build` | `ansible-galaxy collection build` into `dist/`, plus payload checks |
| `nox -s install-smoke` | install the built artifact into a scratch path; `ansible-doc` must resolve it |
| `nox -s integration` | integration suite under `tests/integration/` |
| `nox -s molecule -- <scenario-dir> <command>` | Molecule for a role scenario (see `extensions/molecule/README.md`) |

CI runs the same sessions. The integration suite needs a runner labeled
`proxmox`, selected with the `CI_RUNNER` repository variable. On any other
runner the job stays `skipped` and a warning plus the job summary name the
missing label.

See `AGENTS.md` for the payload and skeleton rules.

## License

[MIT](LICENSE)
