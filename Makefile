.PHONY: install lint test security run docker-build docker-run jenkins-up jenkins-down

install:
	pip install -r requirements-dev.txt
lint:
	flake8 app tests
test:
	pytest --cov=app --cov-report=term-missing
security:
	bandit -r app
run:
	python -m app.main
docker-build:
	docker build -t cicd-mini:local .
docker-run:
	docker run --rm -p 5000:5000 cicd-mini:local
jenkins-up:
	docker compose -f docker-compose.jenkins.yml up -d --build
jenkins-down:
	docker compose -f docker-compose.jenkins.yml down
