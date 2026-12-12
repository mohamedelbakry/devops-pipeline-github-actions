# CI/CD pipeline for a containerised app

A GitHub Actions pipeline that lints the code, runs the tests, builds the Docker
image and publishes it to the GitHub Container Registry. The application is the
same small notes API as my other repository; it is here so the pipeline has
something real to build and test.

## The pipeline

```
push / pull request
        |
        +--> lint    ruff check, ruff format --check
        |
        +--> test    pytest on Python 3.11 and 3.12 (matrix, fail-fast off)
        |
        +--> build   docker buildx build
                     push to ghcr.io only on main, tags and manual runs
```

All of it is in `.github/workflows/ci.yml`.

## What each job does

**lint** installs the pinned dev requirements and runs `ruff check` plus
`ruff format --check`. A style failure fails the run before any image is built.

**test** runs `pytest` on Python 3.11 and 3.12 in parallel. `fail-fast: false`
means one broken version still shows the result for the other, which saves a
round trip when a dependency breaks on one version only.

**build** runs only when lint and test pass (`needs: [lint, test]`). It sets up
Buildx, logs in to `ghcr.io` with the built-in `GITHUB_TOKEN`, derives tags with
`docker/metadata-action`, and pushes with GitHub Actions layer caching
(`cache-from` / `cache-to: type=gha`), so a rebuild after a small code change
reuses the layers it can.

Tags produced: branch name, pull request ref, semantic version for `v*` tags,
and a short commit SHA. The commit SHA tag is the one to deploy from, because it
never moves.

## Choices worth pointing at

- `permissions: contents: read` at the top, and `packages: write` only on the
  build job. Every other job runs with read-only access.
- The registry login is skipped for pull requests, and `push` is `false` there,
  so a PR from a fork builds the image without being able to publish it.
- `concurrency` cancels a superseded run on the same branch, which stops a
  queue of stale builds from holding the runners.
- `cache: pip` on `setup-python` keeps dependency installs short.
- Nothing secret is stored in the repository. The registry credential is the
  workflow's own `GITHUB_TOKEN`.

## Run the same checks locally

```bash
python -m venv .venv && source .venv/bin/activate
make install
make check          # ruff check, ruff format --check, pytest
make docker-build   # docker build -t notes-api:local .
```

## Layout

```
app.py                     the notes API under test
tests/test_app.py          pytest cases
Dockerfile                 multi-stage build the pipeline publishes
.github/workflows/ci.yml   the pipeline
Makefile                   local equivalent of the pipeline steps
```
