# DevOps CI/CD Mini Project

A small Flask API with a **complete CI/CD pipeline** on GitHub Actions:
Lint -> Test (matrix) -> Security scan -> Docker build -> Publish to GHCR -> Deploy to staging + smoke test.

Use it as your DevOps class mini project: push it to GitHub and watch the pipeline run.

## Project structure

```
.
├── app/main.py                  # Flask application
├── tests/test_app.py            # Unit tests (pytest)
├── Dockerfile                   # Multi-stage, non-root, healthcheck
├── docker-compose.yml           # Run locally with one command
├── Makefile                     # Shortcuts: make lint / test / security
├── requirements*.txt            # Runtime and dev dependencies
├── .github/workflows/pipeline.yml   # THE CI/CD PIPELINE
└── docs/
    ├── PIPELINE_EXPLAINED.md    # Every step in detail
    └── CHEATSHEET.md            # End-to-end cheat sheet
```

## Step-by-step: from zero to a running pipeline

### Step 1 - Prerequisites
- Git installed (`git --version`)
- A GitHub account
- (Optional, for local runs) Python 3.12 and Docker

### Step 2 - Create the repository on GitHub
1. GitHub -> **New repository** -> name it `devops-cicd-mini-project`
2. Keep it **empty** (no README, no .gitignore). Click **Create**.

### Step 3 - Push this project
```bash
unzip devops-cicd-mini-project.zip
cd devops-cicd-mini-project
git init
git branch -M main
git add .
git commit -m "Initial commit: Flask app with CI/CD pipeline"
git remote add origin https://github.com/<your-username>/devops-cicd-mini-project.git
git push -u origin main
```

### Step 4 - Allow the pipeline to publish packages
GitHub repo -> **Settings -> Actions -> General -> Workflow permissions** ->
select **Read and write permissions** -> Save.

### Step 5 - Watch the pipeline
Repo -> **Actions** tab -> click the latest run **CI-CD Pipeline**.
You will see 6 stages turn green one by one.

### Step 6 - See your published Docker image
Repo home page -> right side **Packages** -> your image (tagged `latest` and the commit SHA).

### Step 7 - Run the published image anywhere
```bash
docker run -p 5000:5000 ghcr.io/<your-username>/devops-cicd-mini-project:latest
curl http://localhost:5000/health
```
(If the package is private, run `docker login ghcr.io` first, or make it public in Package settings.)

### Step 8 - Experience CI on a Pull Request
```bash
git checkout -b feature/add-endpoint
# edit app/main.py, then:
git add . && git commit -m "feat: change greeting"
git push -u origin feature/add-endpoint
```
Open a Pull Request on GitHub. Only stages 1-4 (CI) run. Merge it, and stages 5-6 (CD) run.

### Step 9 - Break the pipeline on purpose (learning exercise)
1. In `tests/test_app.py` change `assert r.status_code == 200` to `201` in `test_health`.
2. Push. The **Test** stage fails (red) and nothing gets published. This is CI protecting production.
3. Fix it and push again.

### Step 10 - Add a staging approval gate (optional exercise)
Repo -> **Settings -> Environments -> staging -> Required reviewers** -> add yourself.
The deploy job now waits for your manual approval.

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
make install
make lint
make test
make security
make run                                              # http://localhost:5000
# or with Docker:
docker compose up --build
```

## API

| Method | Path          | Description               |
|--------|---------------|---------------------------|
| GET    | `/`           | Welcome message + version |
| GET    | `/health`     | Health check              |
| GET    | `/api/tasks`  | List tasks                |
| POST   | `/api/tasks`  | Add task `{"title":"x"}`  |

## Mini project report checklist (for submission)
- [ ] Screenshot of the green pipeline run (Actions tab)
- [ ] Screenshot of a failed run + the fix
- [ ] Screenshot of the published package in GHCR
- [ ] Short explanation of each stage (use `docs/PIPELINE_EXPLAINED.md`)
- [ ] Link to your GitHub repository

## Extension ideas
- Add a real deployment (SSH to a VPS, or deploy to Render / Azure Web Apps)
- Add Trivy image vulnerability scanning
- Add Slack/Email notification on failure
- Add Dependabot (`.github/dependabot.yml`) to auto-update dependencies
- Add semantic version tags and GitHub Releases
