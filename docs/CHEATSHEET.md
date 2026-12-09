# Jenkins CI/CD - End-to-End Cheat Sheet

## Terms
| Term | One-liner |
|------|-----------|
| CI | Auto build and test every commit |
| Continuous Delivery | Always releasable, a human approves production |
| Continuous Deployment | Every green build goes to production automatically |
| Jenkins | Open source automation server that runs pipelines |
| Jenkinsfile | Pipeline defined as code, stored in Git |
| Stage / Step | Stage = named phase, step = one command |
| Agent | Machine/executor that runs the pipeline |
| Artifact | File kept from a build (coverage.xml) |
| SCM polling | Jenkins checks Git on a schedule |
| Webhook | Git tells Jenkins immediately (needs a public URL) |
| Smoke test | Quick "is it alive" check after deploy |
| Rollback | Redeploy previous good version |

## Pipeline of this project
| # | Stage | Fails when |
|---|-------|-----------|
| 1 | Checkout | repo or credentials problem |
| 2 | Python env | dependency install error |
| 3 | Lint | flake8 finds problems |
| 4 | Unit tests | test fails or coverage under 80% |
| 5 | Security | bandit finds an issue |
| 6 | Docker build | Dockerfile error |
| 7 | Deploy staging | docker run fails |
| 8 | Smoke staging | /health not OK |
| 9 | Approval | nobody approves in 10 min |
| 10 | Deploy prod | /health not OK, then auto rollback |

## Jenkinsfile syntax
```groovy
pipeline {
  agent any
  triggers { pollSCM('* * * * *') }
  environment { NAME = 'value' }
  stages {
    stage('Build') {
      steps { sh 'echo hello' }
      post { always { junit 'report.xml' } }
    }
    stage('Approve') {
      steps { input message: 'Deploy?', ok: 'Yes' }
    }
  }
  post { success { echo 'ok' } failure { echo 'bad' } }
}
```
Variables: `${BUILD_NUMBER}` `${JOB_NAME}` `${WORKSPACE}`. Cron: `* * * * *` = every minute, `H/5 * * * *` = about every 5 min.

## Commands
```
docker compose -f docker-compose.jenkins.yml up -d --build   # start Jenkins
docker compose -f docker-compose.jenkins.yml down            # stop Jenkins
docker logs -f jenkins                                       # Jenkins logs
docker exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
docker ps                                                    # running containers
docker logs cicd-staging                                     # app logs
docker rm -f cicd-staging cicd-prod                          # remove deployed apps
```
Git: `git add .` `git commit -m "msg"` `git push` `git revert HEAD --no-edit` `git checkout -b name`

## URLs
Jenkins http://localhost:8080 | Staging http://localhost:5001 | Production http://localhost:5002

## Troubleshooting
| Problem | Fix |
|---------|-----|
| `docker: not found` in build | Jenkins image not rebuilt: run `up -d --build` |
| `permission denied` on docker.sock | Keep `user: root` in docker-compose.jenkins.yml |
| venv error | Image missing python3-venv: rebuild the Jenkins image |
| Cannot clone repo | Private repo: add Credentials (username + token) to the job |
| No automatic build after push | Run Build Now once so the poll trigger registers; wait 1 minute |
| Port already allocated | `docker rm -f cicd-staging cicd-prod` or stop the app using the port |
| Build stuck at Approve | Click the stage then Deploy, or Abort |
| Jenkins slow to start | First start takes 1-2 min, refresh |

## Viva quick answers
- *Why Jenkins?* Self-hosted, free, huge plugin ecosystem.
- *Why Jenkinsfile in Git?* Versioned, reviewed, reproducible pipeline.
- *Why staging first?* Catches bad releases before users see them.
- *Why approval?* Human control over production (Delivery).
- *Why rollback?* Limits downtime when a release fails.
- *Why build-number tags?* Traceable and allow exact rollback.
