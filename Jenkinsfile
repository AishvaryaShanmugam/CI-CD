// ============================================================
//  Declarative Jenkins pipeline: CI + CD with approval gate
//  Staging  -> http://localhost:5001
//  Production -> http://localhost:5002
// ============================================================

// Start (or replace) a container from the image built in this run
def deploy(String name, String port) {
    sh """
        docker rm -f ${name} || true
        docker run -d --name ${name} -p ${port}:5000 --restart unless-stopped ${env.IMAGE}
    """
}

// Ask the app for /health from inside the container (retry for 30 s)
def smoke(String name) {
    sh """
        for i in \$(seq 1 15); do
            if docker exec ${name} python -c "import urllib.request;urllib.request.urlopen('http://localhost:5000/health')"; then
                echo 'HEALTHY'; exit 0
            fi
            sleep 2
        done
        docker logs ${name} || true
        echo 'SMOKE TEST FAILED'; exit 1
    """
}

pipeline {
    agent any

    options {
        timestamps()
        timeout(time: 20, unit: 'MINUTES')
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    // LIVE trigger: Jenkins checks GitHub every minute and builds on new commits
    triggers {
        pollSCM('* * * * *')
    }

    environment {
        IMAGE        = "cicd-mini:${BUILD_NUMBER}"
        STAGING_PORT = '5001'
        PROD_PORT    = '5002'
    }

    stages {
        stage('1. Checkout') {
            steps {
                checkout scm
                sh 'git log -1 --oneline'
            }
        }

        stage('2. Setup Python env') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --quiet -r requirements-dev.txt
                '''
            }
        }

        stage('3. Lint') {
            steps {
                sh '. .venv/bin/activate && flake8 app tests'
            }
        }

        stage('4. Unit tests') {
            steps {
                sh '. .venv/bin/activate && pytest --junitxml=report.xml --cov=app --cov-report=xml --cov-fail-under=80'
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: 'report.xml'
                    archiveArtifacts artifacts: 'coverage.xml', allowEmptyArchive: true
                }
            }
        }

        stage('5. Security scan') {
            steps {
                sh '. .venv/bin/activate && bandit -r app'
            }
        }

        stage('6. Build Docker image') {
            steps {
                sh 'docker build --build-arg APP_VERSION=${BUILD_NUMBER} -t ${IMAGE} -t cicd-mini:latest .'
            }
        }

        stage('7. Deploy to staging') {
            steps {
                script { deploy('cicd-staging', env.STAGING_PORT) }
            }
        }

        stage('8. Smoke test staging') {
            steps {
                script { smoke('cicd-staging') }
            }
        }

        stage('9. Approve production') {
            steps {
                timeout(time: 10, unit: 'MINUTES') {
                    input message: "Staging looks good. Deploy build #${BUILD_NUMBER} to PRODUCTION?", ok: 'Deploy'
                }
            }
        }

        stage('10. Deploy to production') {
            steps {
                script {
                    // remember what is running now, so we can roll back
                    env.PREV_IMAGE = sh(
                        returnStdout: true,
                        script: "docker inspect --format '{{.Config.Image}}' cicd-prod 2>/dev/null || true"
                    ).trim()
                    deploy('cicd-prod', env.PROD_PORT)
                    try {
                        smoke('cicd-prod')
                    } catch (err) {
                        echo "Production smoke test failed - rolling back to '${env.PREV_IMAGE}'"
                        sh 'docker rm -f cicd-prod || true'
                        if (env.PREV_IMAGE) {
                            sh "docker run -d --name cicd-prod -p ${env.PROD_PORT}:5000 ${env.PREV_IMAGE}"
                        }
                        error('Production smoke test failed - rolled back')
                    }
                }
            }
        }
    }

    post {
        success {
            echo "SUCCESS  Staging: http://localhost:5001   Production: http://localhost:5002"
        }
        failure {
            echo 'FAILED - read the first red stage in Stage View / Console Output'
        }
        always {
            sh 'docker image prune -f || true'
        }
    }
}
