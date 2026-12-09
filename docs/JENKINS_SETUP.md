# Jenkins Setup and Live Demo - Step by Step

Prerequisite: **Docker Desktop is installed and running**.

## Part 1 - Start Jenkins
1. Check Docker: `docker --version` then `docker ps` (no error).
2. Go to the project folder, e.g. `cd D:\Downloads\devops-cicd-mini-project`.
3. Start Jenkins (first time takes a few minutes):
   `docker compose -f docker-compose.jenkins.yml up -d --build`
4. Get the unlock password:
   `docker exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword`
5. Open http://localhost:8080, paste the password, click **Install suggested plugins**, create an admin user, **Save and Finish**.

## Part 2 - Create the pipeline job
6. Dashboard -> **New Item** -> name `cicd-mini-pipeline` -> **Pipeline** -> OK.
7. Scroll to **Pipeline** and set:
   - Definition: **Pipeline script from SCM**
   - SCM: **Git**
   - Repository URL: your GitHub repo URL (for a private repo add Credentials: username + Personal Access Token)
   - Branch Specifier: `*/main`
   - Script Path: `Jenkinsfile`
   - **Save**
8. Click **Build Now**, open build **#1**, watch **Stage View** (or Console Output).
   The pipeline pauses at **9. Approve production**.
9. Hover that stage and click **Deploy** (or Console Output -> Proceed). Build finishes green.
10. Open http://localhost:5001 (staging) and http://localhost:5002 (production). `docker ps` shows `cicd-staging` and `cicd-prod`.

## Part 3 - Make it LIVE
The Jenkinsfile contains `pollSCM('* * * * *')`: Jenkins checks GitHub every minute. It is registered after build #1.
11. Change the greeting in `app/main.py`, then `git add .`, `git commit -m "feat: new greeting"`, `git push`.
    Within about a minute build #2 starts by itself. Approve it, refresh :5002 and the new message and version appear.
12. **Break a test** (change `{"status": "ok"}` to `{"status": "bad"}` in `tests/test_app.py`), commit, push.
    The build turns red at **4. Unit tests**. Staging and production keep running the old version.
13. Fix with `git revert HEAD --no-edit` and `git push`. Build turns green.
14. **Broken release caught at staging:** in `Dockerfile` change `"gunicorn"` to `"gunicornx"`, commit, push.
    Tests pass, but **8. Smoke test staging** fails, so production is never touched. Revert and push again.

## Automatic rollback (explain)
Stage 10 saves the image currently running in production. If the new version fails its smoke test, Jenkins
starts the saved image again and marks the build failed.

## Stop and clean up
```
docker compose -f docker-compose.jenkins.yml down
docker rm -f cicd-staging cicd-prod
```
(Add `-v` to `down` to also delete Jenkins data.)
