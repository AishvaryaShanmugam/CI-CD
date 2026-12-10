# Jenkins with the tools our pipeline needs: Python, Git and the Docker CLI
FROM jenkins/jenkins:lts-jdk17
USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv python3-pip git curl \
 && rm -rf /var/lib/apt/lists/*
# Latest official Docker CLI (the Debian docker.io package is too old for new Docker Desktop engines)
COPY --from=docker:cli /usr/local/bin/docker /usr/local/bin/docker