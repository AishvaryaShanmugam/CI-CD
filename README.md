# DevOps CI/CD Mini Project (Jenkins + Docker)

A small Flask API with a **live Jenkins CI/CD pipeline** that tests, builds a Docker image,
deploys to **staging**, smoke-tests it, waits for a **manual approval**, deploys to **production**,
and **rolls back automatically** if production fails its health check.

```
GitHub push --(Jenkins polls every minute)--> Jenkins
  1 Checkout > 2 Python env > 3 Lint > 4 Tests > 5 Security > 6 Docker build
  > 7 Deploy STAGING (:5001) > 8 Smoke test > 9 APPROVAL > 10 Deploy PRODUCTION (:5002) (+ rollback)
```

## Project structure
```
Jenkinsfile                  # THE PIPELINE (declarative Jenkins pipeline)
jenkins/Dockerfile           # Jenkins image + Python + Git + Docker CLI
docker-compose.jenkins.yml   # Starts Jenkins on http://localhost:8080
app/main.py                  # Flask application
tests/test_app.py            # Unit tests
Dockerfile                   # App image (multi-stage, non-root, healthcheck)
docs/JENKINS_SETUP.md        # Step-by-step setup and live demo
docs/PIPELINE_EXPLAINED.md   # Every stage explained
docs/CHEATSHEET.md           # End-to-end cheat sheet
```

## Quick start (details in docs/JENKINS_SETUP.md)
```
docker compose -f docker-compose.jenkins.yml up -d --build
docker exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```
Open http://localhost:8080, create a Pipeline job from SCM pointing at your repo, click Build Now.

## Endpoints
| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Message and version (= Jenkins build number) |
| GET | `/health` | Health check |
| GET/POST | `/api/tasks` | List / add tasks |

## Report checklist
- [ ] Screenshot of Jenkins Stage View, all green
- [ ] Screenshot of the approval prompt
- [ ] Staging (:5001) and production (:5002) in the browser
- [ ] Screenshot of a failed build (broken test) and the fix
- [ ] Explanation of each stage (docs/PIPELINE_EXPLAINED.md)
