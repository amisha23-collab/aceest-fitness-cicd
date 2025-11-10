#!/usr/bin/env groovy

/**
 * Jenkins Pipeline for ACEest Fitness CI/CD
 * 
 * This pipeline automates:
 * - Code checkout from Git
 * - Dependency installation
 * - Unit testing with Pytest
 * - Code quality analysis with SonarQube
 * - Docker image build and push
 * - Kubernetes deployment
 * - Automated rollback on failure
 */

pipeline {
    agent any
    
    environment {
        // Application settings
        APP_NAME = 'aceest-fitness'
        APP_VERSION = sh(script: "git describe --tags --always || echo '1.2.0'", returnStdout: true).trim()
        
        // Docker settings
        DOCKER_REGISTRY = 'docker.io'
        DOCKER_CREDENTIALS_ID = 'dockerhub-credentials'
        DOCKER_IMAGE = "${DOCKER_REGISTRY}/${env.DOCKER_USERNAME}/${APP_NAME}"
        
        // Kubernetes settings
        KUBE_NAMESPACE = 'aceest-fitness'
        KUBE_DEPLOYMENT = 'aceest-fitness-deployment'
        
        // SonarQube settings
        SONAR_PROJECT_KEY = 'aceest-fitness'
        SONAR_HOST_URL = 'http://sonarqube:9000'
        
        // Python settings
        PYTHON_VERSION = '3.11'
    }
    
    options {
        buildDiscarder(logRotator(numToKeepStr: '10'))
        timestamps()
        timeout(time: 30, unit: 'MINUTES')
        disableConcurrentBuilds()
    }
    
    stages {
        stage('Checkout') {
            steps {
                echo "=== Stage: Checkout ==="
                checkout scm
                script {
                    env.GIT_COMMIT_SHORT = sh(
                        script: "git rev-parse --short HEAD",
                        returnStdout: true
                    ).trim()
                    env.BUILD_TAG = "${APP_VERSION}-${env.GIT_COMMIT_SHORT}-${env.BUILD_NUMBER}"
                }
                echo "Build Tag: ${env.BUILD_TAG}"
            }
        }
        
        stage('Setup Environment') {
            steps {
                echo "=== Stage: Setup Environment ==="
                sh '''
                    python${PYTHON_VERSION} --version
                    python${PYTHON_VERSION} -m pip --version
                '''
            }
        }
        
        stage('Install Dependencies') {
            steps {
                echo "=== Stage: Install Dependencies ==="
                sh '''
                    python${PYTHON_VERSION} -m pip install --upgrade pip
                    python${PYTHON_VERSION} -m pip install -r requirements.txt
                '''
            }
        }
        
        stage('Run Unit Tests') {
            steps {
                echo "=== Stage: Run Unit Tests ==="
                sh '''
                    python${PYTHON_VERSION} -m pytest tests/ \
                        -v \
                        --tb=short \
                        --junitxml=test-results/junit.xml \
                        --cov=app \
                        --cov-report=xml:coverage.xml \
                        --cov-report=html:htmlcov \
                        --cov-report=term-missing
                '''
            }
            post {
                always {
                    junit 'test-results/junit.xml'
                    publishHTML([
                        allowMissing: false,
                        alwaysLinkToLastBuild: true,
                        keepAll: true,
                        reportDir: 'htmlcov',
                        reportFiles: 'index.html',
                        reportName: 'Coverage Report'
                    ])
                }
            }
        }
        
        stage('Code Quality Analysis') {
            steps {
                echo "=== Stage: Code Quality Analysis ==="
                script {
                    // SonarQube analysis
                    withSonarQubeEnv('SonarQube') {
                        sh '''
                            sonar-scanner \
                                -Dsonar.projectKey=${SONAR_PROJECT_KEY} \
                                -Dsonar.sources=app \
                                -Dsonar.tests=tests \
                                -Dsonar.python.coverage.reportPaths=coverage.xml \
                                -Dsonar.python.version=${PYTHON_VERSION} \
                                -Dsonar.host.url=${SONAR_HOST_URL}
                        '''
                    }
                }
            }
        }
        
        stage('Quality Gate') {
            steps {
                echo "=== Stage: Quality Gate ==="
                timeout(time: 5, unit: 'MINUTES') {
                    waitForQualityGate abortPipeline: true
                }
            }
        }
        
        stage('Build Docker Image') {
            steps {
                echo "=== Stage: Build Docker Image ==="
                script {
                    dockerImage = docker.build(
                        "${DOCKER_IMAGE}:${BUILD_TAG}",
                        "--build-arg VERSION=${APP_VERSION} ."
                    )
                    // Tag as latest
                    sh "docker tag ${DOCKER_IMAGE}:${BUILD_TAG} ${DOCKER_IMAGE}:latest"
                }
            }
        }
        
        stage('Push Docker Image') {
            steps {
                echo "=== Stage: Push Docker Image ==="
                script {
                    docker.withRegistry("https://${DOCKER_REGISTRY}", DOCKER_CREDENTIALS_ID) {
                        dockerImage.push("${BUILD_TAG}")
                        dockerImage.push("latest")
                    }
                }
            }
        }
        
        stage('Deploy to Kubernetes') {
            steps {
                echo "=== Stage: Deploy to Kubernetes ==="
                script {
                    // Update deployment with new image
                    sh """
                        kubectl set image deployment/${KUBE_DEPLOYMENT} \
                            ${APP_NAME}=${DOCKER_IMAGE}:${BUILD_TAG} \
                            -n ${KUBE_NAMESPACE} \
                            --record
                        
                        kubectl rollout status deployment/${KUBE_DEPLOYMENT} \
                            -n ${KUBE_NAMESPACE} \
                            --timeout=5m
                    """
                }
            }
        }
        
        stage('Verify Deployment') {
            steps {
                echo "=== Stage: Verify Deployment ==="
                script {
                    sh """
                        # Check deployment status
                        kubectl get deployment ${KUBE_DEPLOYMENT} -n ${KUBE_NAMESPACE}
                        
                        # Check pod status
                        kubectl get pods -n ${KUBE_NAMESPACE} -l app=${APP_NAME}
                        
                        # Check service
                        kubectl get service ${APP_NAME}-service -n ${KUBE_NAMESPACE}
                    """
                    
                    // Health check
                    sh """
                        SERVICE_URL=\$(kubectl get service ${APP_NAME}-service \
                            -n ${KUBE_NAMESPACE} \
                            -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
                        
                        if [ -n "\$SERVICE_URL" ]; then
                            curl -f http://\${SERVICE_URL}:5000/health || exit 1
                        else
                            echo "Service URL not available yet"
                        fi
                    """
                }
            }
        }
        
        stage('Smoke Tests') {
            steps {
                echo "=== Stage: Smoke Tests ==="
                script {
                    sh """
                        # Basic API smoke tests
                        echo "Running smoke tests..."
                        # Add your smoke test commands here
                    """
                }
            }
        }
    }
    
    post {
        success {
            echo "=== Pipeline Succeeded ==="
            script {
                // Send success notification
                echo "Deployment successful: ${APP_NAME}:${BUILD_TAG}"
            }
        }
        
        failure {
            echo "=== Pipeline Failed ==="
            script {
                // Rollback on failure
                sh """
                    echo "Rolling back deployment..."
                    kubectl rollout undo deployment/${KUBE_DEPLOYMENT} \
                        -n ${KUBE_NAMESPACE}
                    
                    kubectl rollout status deployment/${KUBE_DEPLOYMENT} \
                        -n ${KUBE_NAMESPACE} \
                        --timeout=3m
                """
                
                // Send failure notification
                echo "Deployment failed and rolled back: ${APP_NAME}:${BUILD_TAG}"
            }
        }
        
        always {
            echo "=== Cleanup ==="
            cleanWs()
        }
    }
}
