# Jenkins Pipeline Explained

File: `Jenkinsfile` (Pipeline as Code, stored in Git next to the app).

| Block | Meaning |
|-------|---------|
| `agent any` | Run on any available Jenkins executor |
| `options` | timestamps in logs, 20 min timeout, no parallel builds, keep last 10 builds |
| `triggers { pollSCM }` | Jenkins asks GitHub every minute for new commits (this makes it live) |
| `environment` | Variables: image name with the build number, staging port 5001, production port 5002 |
| `stages` | Ordered steps. Any failure stops the pipeline (red) |
| `post` | Runs after the pipeline: success/failure messages, image cleanup |

## CI stages
1. **Checkout**: `checkout scm` downloads the commit that triggered the build.
2. **Setup Python env**: creates `.venv`, installs dev dependencies.
3. **Lint** (flake8): style and syntax errors.
4. **Unit tests** (pytest): results shown in Jenkins (JUnit), coverage must be 80% or more, `coverage.xml` archived as an artifact.
5. **Security scan** (bandit): insecure code patterns (DevSecOps / shift-left).
6. **Build Docker image**: tagged with the build number (`cicd-mini:7`) and `latest`. Build number becomes `APP_VERSION`, shown at `/`.

## CD stages
7. **Deploy to staging**: replaces container `cicd-staging`, published on port 5001.
8. **Smoke test staging**: `docker exec` calls `/health` inside the container, retrying for 30 s.
9. **Approve production**: `input` step pauses the pipeline until a human clicks Deploy (Continuous *Delivery*; remove it for Continuous *Deployment*).
10. **Deploy to production**: remembers the running image, deploys the new one on port 5002, smoke tests it, and **rolls back** to the remembered image on failure.

## How Jenkins reaches Docker
`docker-compose.jenkins.yml` mounts `/var/run/docker.sock`. Jenkins runs the Docker CLI, but containers are created by your machine's Docker, so the deployed apps appear on your localhost ports.

## Viva concepts
| Concept | Where |
|---------|-------|
| Pipeline as Code | Jenkinsfile in Git |
| Declarative pipeline, stages, steps | `pipeline { stages { } }` |
| SCM polling (live trigger) | `pollSCM` |
| Artifacts and test reports | `archiveArtifacts`, `junit` |
| Quality gate | coverage 80%, lint, bandit |
| Environments | staging and production |
| Manual approval gate | `input` |
| Smoke test | stages 8 and 10 |
| Rollback | stage 10 catch block |
| Immutable image tags | build-number tags |
| Docker-outside-of-Docker | docker.sock mount |
