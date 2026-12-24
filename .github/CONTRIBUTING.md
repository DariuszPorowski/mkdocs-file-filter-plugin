# 👥 Contributing Guide

I appreciate your interest in contributing to the project! This document outlines how to contribute to the project, including the contribution process, code style, and testing.

## 🔄️ Contribution process

To contribute, please follow these steps:

1. Fork the project repository on GitHub.
1. Create a new branch for your feature or bug fix.
1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and set up the development environment from the repository root. Development requires Python 3.12 or later. uv uses `.python-version` and creates `.venv` automatically.

    ```shell
    uv sync --locked
    uv run --locked pre-commit install
    ```

1. Make your changes and update the relevant documentation and tests. For dependency upgrades, run `uv lock --upgrade` and include `uv.lock` in your change.
1. Check the project:

    ```shell
    uv run --locked pre-commit run --all-files --hook-stage pre-push
    uv run --locked pytest
    uv run --locked mkdocs build --strict -f tests/fixtures/mkdocs.yml
    uv run --locked mkdocs build --strict -f tests/fixtures/mkdocs.plugins.yml
    uv build --no-sources
    ```

    For a local preview, run `uv run --locked mkdocs serve -f tests/fixtures/mkdocs.plugins.yml`. The `dev.sh` and `dev.ps1` scripts run the hooks, tests and package build before starting this preview.

1. Commit your changes with descriptive messages; see [Conventional Commits](https://www.conventionalcommits.org) for suggestions.
1. Push to your forked repository.
1. Create a new pull request from your fork to this project.
1. Include a description of the changes and how you tested them in the pull request.

## Releases

Local builds use the development version in `pyproject.toml`. The publish workflow sets the package version from the `vX.Y.Z` tag with `uv version --frozen` before building the wheel and source distribution. It does not commit version changes.

One-time setup: register a [GitHub Trusted Publisher](https://docs.pypi.org/trusted-publishers/adding-a-publisher/) in the project's [PyPI publishing settings](https://pypi.org/manage/project/mkdocs-file-filter-plugin/settings/publishing/). Use owner `DariuszPorowski`, repository `mkdocs-file-filter-plugin`, workflow filename `release-publish.yml`, and environment `PyPI`.

The publishing job uses GitHub OIDC instead of an API token and uploads a signed [PyPI attestation](https://docs.pypi.org/attestations/producing-attestations/) for each distribution. After publication, check the release's **Security** tab on PyPI for provenance. The GitHub release receives the same distributions plus the JSON schemas.

## 🔰 Code of Conduct

All contributors are expected to adhere to the project name code of conduct. Therefore, please review it before contributing [`Code of Conduct`](./CODE_OF_CONDUCT.md).

## 📄 License

By contributing to this project, you agree that your contributions will be licensed under the project license.

Thank you for contributing!
