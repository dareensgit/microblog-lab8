// Lab 8 - CI/CD pipeline for the Flask microblog
// GitHub push -> Jenkins -> lint -> tests -> SonarQube -> quality gate -> package -> Slack

// Slack must never be the reason a build fails, so errors are caught here.
def notify(String status, String color) {
    try {
        slackSend channel: '#jenkins-notify', color: color,
                  message: "${status}: ${env.JOB_NAME} #${env.BUILD_NUMBER} (<${env.BUILD_URL}|open build>)"
    } catch (err) {
        echo "Slack notification skipped: ${err.getMessage()}"
    }
}

pipeline {
    agent any

    options {
        timestamps()
        timeout(time: 20, unit: 'MINUTES')
    }

    triggers {
        githubPush()          // GitHub webhook
        cron('H 2 * * *')     // nightly build, around 2 AM
    }

    environment {
        VENV = "${WORKSPACE}/venv"
        SONARQUBE_SERVER = 'MySonar'   // must match the name in Manage Jenkins > System
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    set -e
                    python3 -m venv "$VENV"
                    "$VENV/bin/pip" install --quiet --upgrade pip
                    "$VENV/bin/pip" install --quiet -r requirements.txt -r requirements-dev.txt
                '''
            }
        }

        stage('Lint & Static Analysis') {
            steps {
                sh '''
                    "$VENV/bin/pylint" app --exit-zero | tee pylint-report.txt
                    # bandit exits non-zero when it finds issues; keep the report either way
                    "$VENV/bin/bandit" -r app -f json -o bandit-report.json || true
                '''
            }
            post {
                always {
                    archiveArtifacts artifacts: 'pylint-report.txt, bandit-report.json', allowEmptyArchive: true
                }
            }
        }

        stage('Unit Tests') {
            steps {
                sh '"$VENV/bin/pytest" --cov=app --cov-report=xml --cov-report=term --junitxml=test-results.xml'
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: 'test-results.xml'
                    archiveArtifacts artifacts: 'coverage.xml', allowEmptyArchive: true
                }
            }
        }

        stage('SonarQube Analysis') {
            steps {
                withSonarQubeEnv("${SONARQUBE_SERVER}") {
                    sh 'sonar-scanner'
                }
            }
        }

        stage('Quality Gate') {
            steps {
                timeout(time: 5, unit: 'MINUTES') {
                    // A failed gate aborts the pipeline here
                    waitForQualityGate abortPipeline: true
                }
            }
        }

        stage('Package') {
            steps {
                sh '''
                    tar --exclude=venv --exclude=.git --exclude=.scannerwork \
                        --exclude='*.tar.gz' -czf microblog-${BUILD_NUMBER}.tar.gz app run.py requirements.txt
                '''
                archiveArtifacts artifacts: 'microblog-*.tar.gz', fingerprint: true
            }
        }
    }

    post {
        success { script { notify('SUCCESS', 'good') } }
        failure { script { notify('FAILED', 'danger') } }
    }
}
