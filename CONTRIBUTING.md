# Contributing

Start with a concrete problem and a small fictional notebook that demonstrates it. Check open pull requests and the [roadmap](docs/roadmap.md) for overlap. See [architecture](docs/architecture.md) for where a change belongs.

## Development

Use Python 3.11 or newer and Git. These commands assume a POSIX shell and the repository root.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev]'
python -m unittest discover -v
python -m me check examples/household
ruff check me tests tools
ruff format --check me tests tools
mypy
```

The test suite uses only Python and Git. The optional development dependencies provide linting, formatting and type checking.

## Before every commit

Stage only the intended files, then run the following checks.

```sh
git diff --cached --check
git diff --cached
python tools/check_public.py
```

The guard scans the entire Git index. A blocked entry number refers to the corresponding one-based row of `git ls-files --stage`. Inspect it locally. Do not paste sensitive output into an issue. The guard does not scan earlier commits or commit messages. Review all outgoing commits before pushing. If something private has been committed locally, halt publication and resolve it before continuing.

## Pull requests

Keep each change independently reviewable. Include a regression test for a fix, updated examples for syntax changes and the commands used for verification. Call out changes to file access or output compatibility. Use synthetic examples throughout. Skip generated reports, cosmetic churn and unrelated refactors.

Draft pull requests are public. Automated contributions should explain their origin and wait for a maintainer to merge. A passing workflow alone does not authorize publication of a package or any private data.
