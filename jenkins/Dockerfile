# Jenkins with the tools our pipeline needs: Python, Git and the Docker CLI
FROM jenkins/jenkins:lts-jdk17
USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv python3-pip git curl docker.io \
 && rm -rf /var/lib/apt/lists/*
