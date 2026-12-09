# Pipeline Explained - Every Step in Detail

File: `.github/workflows/pipeline.yml`

## Big picture

```
 developer ──push/PR──> GitHub
                          │
   ┌──────────────── CI (Continuous Integration) ────────────────┐
   │ 1 Lint ─> 2 Test (py3.11, py3.12) ┐                          │
   │        └> 3 Security scan ────────┴─> 4 Docker build        │
   └──────────────────────────────────────────────────────────────┘
                          │ only on push to main
   ┌──────────────── CD (Continuous Delivery) ───────────────────┐
   │ 5 Publish image to GHCR ─> 6 Deploy to staging + smoke test │
   └──────────────────────────────────────────────────────────────┘
```

**CI** = automatically verify every change (does it build, is it clean, do tests pass).
**CD** = automatically package and deliver a verified change to an environment.

## Section 0 - Triggers, permissions, env

| Block | Meaning |
|-------|---------|
| `on.push.branches: [main]` | Run when code lands on main (CI + CD) |
| `on.pull_request` | Run when a PR targets main (CI only, safe for review) |
| `workflow_dispatch` | Adds a manual **Run workflow** button |
| `permissions` | Gives the auto-generated `GITHUB_TOKEN` only what it needs (principle of least privilege). `packages: write` lets us push to GHCR |
| `env` | Shared variables (registry host and image name) |

## Stage 1 - Lint
- **Why:** Catch syntax errors, unused imports, bad style in seconds, before spending time on tests.
- **How:** `actions/checkout` downloads code -> `setup-python` installs Python (with pip cache) -> install dev deps -> `flake8 app tests`.
- **Fails when:** a style/syntax rule is broken (config in `.flake8`).
- **Fix locally:** `make lint`

## Stage 2 - Test (matrix)
- **Why:** Prove behaviour is correct and did not regress.
- **Matrix strategy:** The same job runs in parallel for Python 3.11 and 3.12 - proves the app works on multiple versions.
- **Coverage gate:** `--cov-fail-under=80` fails the build if less than 80% of the code is tested.
- **Artifact:** `coverage.xml` is uploaded and can be downloaded from the run page.
- **Needs:** `needs: lint` - runs only if lint passed (saves compute).
- **Fix locally:** `make test`

## Stage 3 - Security scan (SAST)
- **Why:** Find insecure code patterns (hardcoded passwords, unsafe `eval`, etc.) early - this is the "shift-left security" / DevSecOps idea.
- **Tool:** Bandit scans Python source.
- **Runs in parallel with Stage 2** (both only need lint).
- **Fix locally:** `make security`

## Stage 4 - Docker build
- **Why:** Prove the application can be packaged. A broken Dockerfile should fail on a PR, not after merge.
- **`push: false`:** builds only, does not publish.
- **Layer cache** (`type=gha`): reuses unchanged layers, making builds much faster.
- **Needs:** `[test, security]` - waits for both.
- **Dockerfile highlights:** multi-stage build (small image), non-root user (security), `HEALTHCHECK`, build-arg `APP_VERSION`.

## Stage 5 - Publish (CD)
- **Condition:** `if: github.event_name == 'push' && github.ref == 'refs/heads/main'` - never runs for PRs or other branches.
- **Login:** `docker/login-action` with the built-in `GITHUB_TOKEN` (no secrets to create).
- **Lowercase step:** Docker image names must be lowercase, GitHub usernames may not be.
- **Tags:** `latest` (moving pointer) and `<commit SHA>` (immutable, enables rollback and traceability).
- **Output:** passes the image name to the next job (`outputs`).

## Stage 6 - Deploy to staging + smoke test (CD)
- **Environment `staging`:** gives a deployment history in GitHub and supports **required reviewers** (manual approval).
- **Deploy:** pulls the exact image published in Stage 5 (by commit SHA) and starts it.
- **Smoke test:** polls `/health` up to 15 times. If it never returns 200 the job fails and prints container logs.
- **Cleanup:** `if: always()` removes the container even on failure.
- **Real-world note:** here staging is the runner itself. In production you replace the "Run the published image" step with `ssh` + `docker compose pull && up -d`, or `kubectl set image`, or a cloud deploy action.

## Key concepts used (viva questions)

| Concept | Where |
|---------|-------|
| Trigger / event | `on:` |
| Job, step, runner | `jobs`, `steps`, `runs-on` |
| Dependency between jobs | `needs` |
| Matrix build | Stage 2 |
| Artifact | Stage 2 upload |
| Caching | pip cache, Docker layer cache |
| Conditional execution | `if:` in Stage 5 |
| Secrets | `secrets.GITHUB_TOKEN` |
| Container registry | GHCR |
| Immutable tags | commit SHA tag |
| Environments / approval gates | Stage 6 |
| Smoke test | Stage 6 |
| Shift-left security | Stage 3 |
