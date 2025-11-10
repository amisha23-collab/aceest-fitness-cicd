# Jenkins CI/CD Setup Guide

This document provides instructions for setting up Jenkins for the ACEest Fitness CI/CD pipeline.

## Prerequisites

- Jenkins 2.400+ installed and running
- Docker installed on Jenkins server
- Kubernetes cluster access configured
- SonarQube server (optional but recommended)

## Required Jenkins Plugins

Install the following plugins through Jenkins Plugin Manager:

1. **Pipeline Plugins**
   - Pipeline
   - Pipeline: Stage View
   - Pipeline: GitHub Groovy Libraries

2. **Source Control**
   - Git
   - GitHub
   - GitHub Branch Source

3. **Build & Test**
   - Docker Pipeline
   - Kubernetes CLI
   - JUnit
   - HTML Publisher

4. **Code Quality**
   - SonarQube Scanner

5. **Notifications**
   - Email Extension
   - Slack Notification (optional)

## Jenkins Configuration Steps

### 1. Configure Global Tools

Navigate to **Manage Jenkins → Global Tool Configuration**

#### Python Installation
- Name: `Python 3.11`
- Install automatically: Yes
- Version: 3.11.x

#### SonarQube Scanner
- Name: `SonarQube Scanner`
- Install automatically: Yes
- Version: Latest

#### Docker
- Name: `Docker`
- Installation root: `/usr/bin/docker`

### 2. Configure Credentials

Navigate to **Manage Jenkins → Manage Credentials**

#### Docker Hub Credentials
- Kind: Username with password
- ID: `dockerhub-credentials`
- Username: Your Docker Hub username
- Password: Your Docker Hub password/token
- Description: Docker Hub Registry Access

#### Kubernetes Config
- Kind: Secret file
- ID: `kubeconfig`
- File: Upload your kubeconfig file
- Description: Kubernetes Cluster Access

#### GitHub Credentials (if using private repo)
- Kind: Username with password or SSH key
- ID: `github-credentials`
- Description: GitHub Repository Access

### 3. Configure SonarQube Server

Navigate to **Manage Jenkins → Configure System → SonarQube servers**

- Name: `SonarQube`
- Server URL: `http://your-sonarqube-server:9000`
- Server authentication token: Add token from SonarQube

### 4. Create Jenkins Pipeline Job

1. Click **New Item**
2. Enter name: `aceest-fitness-pipeline`
3. Select **Pipeline**
4. Click **OK**

#### Configure Pipeline

**General**
- Description: `CI/CD Pipeline for ACEest Fitness Application`
- GitHub project: `https://github.com/your-username/aceest-fitness-cicd`

**Build Triggers**
- [x] GitHub hook trigger for GITScm polling
- [x] Poll SCM: `H/5 * * * *` (every 5 minutes)

**Pipeline**
- Definition: Pipeline script from SCM
- SCM: Git
- Repository URL: `https://github.com/your-username/aceest-fitness-cicd.git`
- Credentials: Select GitHub credentials
- Branch: `*/main`
- Script Path: `Jenkinsfile`

**Advanced**
- Lightweight checkout: Enabled

### 5. Configure GitHub Webhook (Optional)

For automatic builds on push:

1. Go to your GitHub repository
2. Navigate to **Settings → Webhooks**
3. Click **Add webhook**
4. Payload URL: `http://your-jenkins-server/github-webhook/`
5. Content type: `application/json`
6. Events: `Just the push event`
7. Active: Yes

### 6. Environment Variables

Set the following environment variables in Jenkins:

Navigate to **Manage Jenkins → Configure System → Global properties → Environment variables**

| Variable | Value | Description |
|----------|-------|-------------|
| `DOCKER_USERNAME` | your-dockerhub-username | Docker Hub username |
| `KUBE_NAMESPACE` | aceest-fitness | Kubernetes namespace |
| `SONAR_HOST_URL` | http://sonarqube:9000 | SonarQube server URL |

## Pipeline Stages Overview

The Jenkinsfile defines the following stages:

1. **Checkout** - Clone repository and set build tags
2. **Setup Environment** - Verify Python and pip versions
3. **Install Dependencies** - Install Python packages
4. **Run Unit Tests** - Execute Pytest with coverage
5. **Code Quality Analysis** - Run SonarQube scanner
6. **Quality Gate** - Wait for SonarQube quality gate
7. **Build Docker Image** - Build container image
8. **Push Docker Image** - Push to Docker Hub
9. **Deploy to Kubernetes** - Update K8s deployment
10. **Verify Deployment** - Check deployment health
11. **Smoke Tests** - Run basic API tests

## Running the Pipeline

### Manual Trigger
1. Go to the pipeline job
2. Click **Build Now**
3. Monitor the build in **Stage View**

### Automatic Trigger
- Push code to GitHub (if webhook configured)
- Pipeline runs automatically on SCM poll

## Monitoring and Logs

### View Build Logs
- Click on build number → **Console Output**

### View Test Results
- Click on build number → **Test Result**

### View Coverage Report
- Click on build number → **Coverage Report**

### View SonarQube Analysis
- Click on build number → **SonarQube**

## Troubleshooting

### Build Fails at Docker Push
- Verify Docker Hub credentials are correct
- Check Docker daemon is running on Jenkins server
- Ensure Jenkins user has Docker permissions: `sudo usermod -aG docker jenkins`

### Kubernetes Deployment Fails
- Verify kubeconfig is correctly configured
- Check namespace exists: `kubectl get namespace aceest-fitness`
- Verify deployment exists: `kubectl get deployment -n aceest-fitness`

### SonarQube Quality Gate Fails
- Review SonarQube dashboard for issues
- Check code coverage meets threshold (default 80%)
- Fix code smells and bugs reported

### Tests Fail
- Review test output in Console Output
- Check test results in Test Result page
- Run tests locally: `pytest tests/ -v`

## Rollback Procedure

If deployment fails, the pipeline automatically rolls back to the previous version.

Manual rollback:
```bash
kubectl rollout undo deployment/aceest-fitness-deployment -n aceest-fitness
kubectl rollout status deployment/aceest-fitness-deployment -n aceest-fitness
```

## Best Practices

1. **Branch Strategy**
   - Use `main` branch for production
   - Use `develop` branch for staging
   - Create feature branches for development

2. **Version Tagging**
   - Tag releases with semantic versioning
   - Pipeline uses Git tags for versioning

3. **Security**
   - Never commit credentials to repository
   - Use Jenkins credentials store
   - Rotate credentials regularly

4. **Monitoring**
   - Set up email notifications for build failures
   - Monitor SonarQube quality trends
   - Review test coverage regularly

## Additional Resources

- [Jenkins Pipeline Documentation](https://www.jenkins.io/doc/book/pipeline/)
- [Docker Pipeline Plugin](https://plugins.jenkins.io/docker-workflow/)
- [Kubernetes Plugin](https://plugins.jenkins.io/kubernetes/)
- [SonarQube Scanner](https://docs.sonarqube.org/latest/analysis/scan/sonarscanner-for-jenkins/)
