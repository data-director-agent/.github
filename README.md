# Data Director Reference Implementation GitHub Organisation

Organisation-wide defaults for the [`data-director-agent`](https://github.com/data-director-agent)
organisation on GitHub. The organisation builds a reference implementation of the Research Data
Alliance [Data Director Agentic AI Blueprint](https://www.rd-alliance.org/groups/data-director-agentic-ai-blueprint/outputs/data-director-agentic-ai-tool-blueprint/)
(<https://doi.org/10.15497/RDA00157>).

GitHub reads this repository in two ways:

- **`profile/README.md`** is shown on the [organisation's profile page](https://github.com/data-director-agent).
- **The community health files** at the root, and the issue forms in `.github/ISSUE_TEMPLATE/`, apply to every repository in the organisation that
  does not provide its own copy. A repository may add its own file to cover local detail such as
  structure, tooling and tests; where it does, read both.

It also holds the [shared checks](#shared-checks) that the organisation's repositories run in CI.

## Contents

| File | Purpose |
| --- | --- |
| [CHARTER.md](CHARTER.md) | The project's mission, scope, roles and values |
| [GOVERNANCE.md](GOVERNANCE.md) | How decisions are made, the RFC process and how the maintainer group grows |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to propose changes, the DCO sign-off and the pull request workflow |
| [AI_USAGE.md](AI_USAGE.md) | How generative AI is used to develop the project, and how that use is attributed and checked |
| [PLANNING.md](PLANNING.md) | How work is planned and tracked: the project board, issue lifecycle and two-week sprints |
| [.github/ISSUE_TEMPLATE/](.github/ISSUE_TEMPLATE/) | Default issue forms (Bug, Feature, Task) for repositories without their own |
| [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) | Expected standards of behaviour |
| [DCO.md](DCO.md) | The Developer Certificate of Origin, version 1.1 |
| [profile/README.md](profile/README.md) | The organisation profile page |
| [.github/workflows/](.github/workflows/) | The shared workflows, described below, and this repository's own CI |
| [scripts/](scripts/) | The scripts that the shared workflows and pre-commit hooks run, with their tests |

## Shared checks

A repository calls these [reusable workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows)
instead of keeping a copy of each check.

| Workflow | What it checks |
| --- | --- |
| [check-names.yml](.github/workflows/check-names.yml) | The pull request's title is a [Conventional Commit](https://www.conventionalcommits.org/), and its branch name is lower-case words joined by hyphens |
| [check-signoff.yml](.github/workflows/check-signoff.yml) | A person, and no coding agent, signs off the pull request ([DCO](DCO.md)). A problem is a warning, not a failure |
| [check-workflows.yml](.github/workflows/check-workflows.yml) | The repository's own workflows, with actionlint and zizmor |
| [check-dependencies.yml](.github/workflows/check-dependencies.yml) | The pull request adds no dependency with a known advisory of moderate severity or worse |
| [check-documents.yml](.github/workflows/check-documents.yml) | `CITATION.cff` is valid and cites everyone who wrote a commit, and every to-do marker names its issue |
| [python.yml](.github/workflows/python.yml) | Ruff, mypy, pytest, and a package that builds with valid metadata, for a project managed with uv |
| [audit-python.yml](.github/workflows/audit-python.yml) | No dependency in `uv.lock` has a known advisory. For a schedule, not for pull requests |

A new repository adopts them in one file, `.github/workflows/checks.yml`. Leave out the jobs it does not
need, and replace each `COMMIT` with the full SHA of the latest commit on this repository's `main`:

```yaml
name: Checks

on:
  pull_request:
    types: [opened, edited, reopened, synchronize]
  push:
    branches: [main]

permissions:
  contents: read

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}

jobs:
  names:
    uses: data-director-agent/.github/.github/workflows/check-names.yml@COMMIT
  signoff:
    uses: data-director-agent/.github/.github/workflows/check-signoff.yml@COMMIT
  workflows:
    uses: data-director-agent/.github/.github/workflows/check-workflows.yml@COMMIT
  dependencies:
    uses: data-director-agent/.github/.github/workflows/check-dependencies.yml@COMMIT
  documents:
    uses: data-director-agent/.github/.github/workflows/check-documents.yml@COMMIT
  python:
    uses: data-director-agent/.github/.github/workflows/python.yml@COMMIT
```

The inputs each workflow takes are at the top of its file. A change to a shared workflow reaches a
repository only when that repository moves its pin.

Two of the checks are also [pre-commit](https://pre-commit.com) hooks, defined in
[.pre-commit-hooks.yaml](.pre-commit-hooks.yaml):

```yaml
default_install_hook_types: [pre-commit, commit-msg]
repos:
  - repo: https://github.com/data-director-agent/.github
    rev: COMMIT
    hooks:
      - id: check-names
      - id: check-todos
```

To run a script by itself, from the root of the repository to check:

```sh
uv run https://raw.githubusercontent.com/data-director-agent/.github/main/scripts/check_names.py \
  --title "feat: Add a history tab" --branch "$(git branch --show-current)"
```

## Changing these files

A change here affects every repository in the organisation. Propose it by pull request, following
[CONTRIBUTING.md](CONTRIBUTING.md); it is decided by lazy consensus as described in
[GOVERNANCE.md](GOVERNANCE.md). Every pull request is signed off under the [DCO](DCO.md), as [CONTRIBUTING.md](CONTRIBUTING.md#developer-certificate-of-origin-dco) describes.
