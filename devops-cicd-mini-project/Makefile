.PHONY: install lint test security run docker-build docker-run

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
