pipeline {
    agent any

    environment {
        IMAGE_NAME = 'ghcr.io/YOUR_GITHUB_USERNAME/devops-three-tier-platform'
        IMAGE_TAG  = "${BUILD_NUMBER}"
    }

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    parameters {
        booleanParam(name: 'RUN_SONAR', defaultValue: false, description: 'Run SonarQube analysis and enforce its quality gate when configured')
    }

    stages {
        stage('Checkout') {
            steps { checkout scm }
        }

        stage('Install Python dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --upgrade pip
                    pip install -r app/requirements-dev.txt
                '''
            }
        }

        stage('Unit tests') {
            steps {
                sh 'mkdir -p reports && . .venv/bin/activate && pytest -q --junitxml=reports/junit.xml app/tests'
            }
            post { always { junit allowEmptyResults: true, testResults: 'reports/junit.xml' } }
        }

        stage('Dependency audit') {
            steps { sh '. .venv/bin/activate && pip-audit -r app/requirements.txt' }
        }

        stage('Static security analysis') {
            steps { sh '. .venv/bin/activate && bandit -q -r app -x app/tests --skip B104' }
        }

        stage('SonarQube analysis - optional') {
            when { expression { return params.RUN_SONAR } }
            steps {
                withSonarQubeEnv('SonarQube') {
                    sh 'sonar-scanner'
                }
            }
        }

        stage('SonarQube quality gate - optional') {
            when { expression { return params.RUN_SONAR } }
            steps {
                timeout(time: 5, unit: 'MINUTES') {
                    waitForQualityGate abortPipeline: true
                }
            }
        }

        stage('Filesystem scan') {
            steps { sh 'trivy fs --exit-code 1 --severity HIGH,CRITICAL .' }
        }

        stage('Build image') {
            steps {
                sh 'docker build -t ${IMAGE_NAME}:${IMAGE_TAG} -t ${IMAGE_NAME}:latest ./app'
            }
        }

        stage('Image scan') {
            steps { sh 'trivy image --exit-code 1 --severity HIGH,CRITICAL ${IMAGE_NAME}:${IMAGE_TAG}' }
        }

        stage('Push image - main branch only') {
            when { branch 'main' }
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'ghcr-creds',
                    usernameVariable: 'REGISTRY_USER',
                    passwordVariable: 'REGISTRY_TOKEN'
                )]) {
                    sh '''
                        echo "$REGISTRY_TOKEN" | docker login ghcr.io -u "$REGISTRY_USER" --password-stdin
                        docker push ${IMAGE_NAME}:${IMAGE_TAG}
                        docker push ${IMAGE_NAME}:latest
                        docker logout ghcr.io
                    '''
                }
            }
        }
    }

    post {
        always { sh 'docker image prune -f || true' }
    }
}
