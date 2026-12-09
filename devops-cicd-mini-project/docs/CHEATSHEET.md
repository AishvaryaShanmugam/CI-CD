# DevOps CI/CD - End-to-End Cheat Sheet

## 1. DevOps lifecycle
`Plan -> Code -> Build -> Test -> Release -> Deploy -> Operate -> Monitor -> (loop)`

## 2. Terms
| Term | One-liner |
|------|-----------|
| CI | Auto build + test on every commit |
| Continuous Delivery | Every green build is *ready* to release (manual approval) |
| Continuous Deployment | Every green build is released automatically |
| Pipeline | Ordered automated stages |
| Artifact | Output of a stage (image, binary, report) |
| Registry | Storage for images (GHCR, Docker Hub, ECR) |
| IaC | Infrastructure defined in code (Terraform, Ansible) |
| Smoke test | Quick check that the app is alive after deploy |
| Rollback | Redeploy previous known-good version |

## 3. Git essentials
```bash
git init                         # new repo
git clone <url>                  # copy repo
git status                       # what changed
git add .                        # stage everything
git commit -m "feat: message"    # save snapshot
git push -u origin main          # upload
git pull                         # download + merge
git checkout -b feature/x        # new branch
git switch main                  # change branch
git merge feature/x              # merge branch
git log --oneline --graph        # history
git restore <file>               # discard changes
git revert <sha>                 # undo a commit safely
git tag v1.0.0 && git push --tags
```
Commit prefixes: `feat:` `fix:` `docs:` `chore:` `test:` `refactor:`

## 4. Branch flow
`feature branch -> Pull Request -> CI runs -> review -> merge to main -> CD runs`

## 5. GitHub Actions syntax
```yaml
name: My Pipeline
on: [push, pull_request]          # triggers
jobs:
  build:                          # job id
    runs-on: ubuntu-latest        # runner
    needs: other-job              # dependency
    if: github.ref == 'refs/heads/main'
    strategy:
      matrix: { python: ["3.11","3.12"] }
    steps:
      - uses: actions/checkout@v4 # reuse an action
      - run: echo "hello"         # shell command
      - name: With env
        env: { TOKEN: ${{ secrets.MY_SECRET }} }
        run: ./script.sh
```
Useful: `${{ github.sha }}` `${{ github.actor }}` `${{ github.ref }}` `${{ secrets.X }}`
Secrets: Repo -> Settings -> Secrets and variables -> Actions -> New secret.

## 6. Docker commands
```bash
docker build -t myapp:1.0 .            # build image
docker run -d -p 5000:5000 myapp:1.0   # run (detached, port map)
docker ps / docker ps -a               # list containers
docker logs <name>                     # logs
docker exec -it <name> sh              # shell inside
docker stop <name> && docker rm <name> # stop + remove
docker images                          # list images
docker rmi <image>                     # delete image
docker login ghcr.io                   # registry login
docker tag myapp:1.0 ghcr.io/user/myapp:1.0
docker push ghcr.io/user/myapp:1.0
docker compose up --build              # run compose stack
docker compose down
docker system prune -a                 # clean everything unused
```

## 7. Dockerfile best practices
- Pin base image version (`python:3.12-slim`)
- Multi-stage builds (small image)
- Copy requirements first (layer cache)
- Run as non-root `USER`
- Add `HEALTHCHECK`
- Use `.dockerignore`

## 8. This project - commands
```bash
make install   make lint   make test   make security   make run
docker compose up --build
curl localhost:5000/health
curl -X POST localhost:5000/api/tasks -H "Content-Type: application/json" -d '{"title":"hi"}'
```

## 9. Pipeline stages of this project
| # | Stage | Tool | Fails when |
|---|-------|------|-----------|
| 1 | Lint | flake8 | style/syntax error |
| 2 | Test | pytest + coverage | test fails or coverage < 80% |
| 3 | Security | bandit | insecure pattern found |
| 4 | Build | docker buildx | Dockerfile error |
| 5 | Publish | GHCR | not on main / no permission |
| 6 | Deploy + smoke | docker + curl | /health not 200 |

## 10. Troubleshooting
| Problem | Fix |
|---------|-----|
| Publish fails `permission denied` | Settings -> Actions -> General -> Workflow permissions -> Read and write |
| Cannot pull image | Make package public, or `docker login ghcr.io` with a PAT (`read:packages`) |
| Lint fails | `make lint` locally and fix reported lines |
| Coverage too low | Add tests in `tests/` |
| Port already in use | `docker ps`, stop old container or change `-p 5001:5000` |
| Workflow not triggering | File must be at `.github/workflows/*.yml` on the pushed branch |
| `git push` rejected | `git pull --rebase origin main` then push |

## 11. Real-world deployment options (next step)
- **VPS:** SSH action -> `docker compose pull && docker compose up -d`
- **Kubernetes:** `kubectl set image deployment/app app=<image>:<sha>`
- **Cloud:** Azure Web Apps / AWS ECS / Render / Fly.io deploy actions
- **Rollback:** redeploy the previous commit-SHA tag

## 12. Viva quick answers
- *Why CI?* Find bugs early, small frequent merges, always-releasable main.
- *Why SHA tags?* Immutable and traceable; allows exact rollback.
- *Why `needs`?* Controls order and stops wasting time after a failure.
- *Why matrix?* Test several versions in parallel.
- *Why environments?* Deployment history and approval gates.
- *Why non-root container?* Limits damage if the app is compromised.
