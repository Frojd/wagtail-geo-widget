# Contributing

## General
- This project uses git flow, any pull request should be based on the `develop` branch
- Commits should follow the recommendations mentioned at https://cbea.ms/git-commit/ (TLDR; Use present tense)

## Requirements
- docker
- [uv](https://docs.astral.sh/uv/) (for linting and dependency locking)
- A working Google Maps API Key

## Instruction
- Run `docker-compose up`
- Open [http://localhost:8085](http://localhost:8085)

## Testing
- Make sure you perform interface testing by going through the page models from `tests` and make sure they all behave as expected in the Wagtail interface
- Run the test suite with coverage, CI fails if coverage drops below `fail_under` in `pyproject.toml`:
    ```
    docker-compose run --rm web coverage run -m pytest
    docker-compose run --rm web coverage report
    ```
- Run the Django system checks, CI fails on warnings:
    ```
    docker-compose run --rm web python manage.py check --fail-level WARNING
    ```

## Commiting
- Make sure your code is formatted and linted using ruff, run `make format_code` to fix and `make lint` to check
- Update `CHANGELOG.md` with your changes

## Updating tool versions
- Package metadata, dependencies and lint tools (ruff, zizmor) live in `pyproject.toml` and are locked in `uv.lock`, run `make lock` after changing them
- The uv version used in CI is set in the `astral-sh/setup-uv` steps in `.github/workflows/`, keep the `uv_build` range in `pyproject.toml` in line with it

## Releasing
- Bump `version` in `pyproject.toml`
