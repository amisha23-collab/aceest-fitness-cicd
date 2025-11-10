# SonarQube Integration Guide

This document provides instructions for setting up and integrating SonarQube for static code analysis and quality gates in the ACEest Fitness CI/CD pipeline.

## Overview

SonarQube provides continuous inspection of code quality through:
- **Static Code Analysis**: Detects bugs, vulnerabilities, and code smells
- **Code Coverage**: Tracks test coverage metrics
- **Quality Gates**: Enforces quality standards before deployment
- **Technical Debt**: Measures and tracks code maintainability

## Prerequisites

- SonarQube Server 9.0+ installed and running
- SonarQube Scanner CLI installed
- Jenkins with SonarQube plugin
- Python 3.11+

## SonarQube Server Setup

### 1. Install SonarQube (Docker)

```bash
docker run -d --name sonarqube \
  -p 9000:9000 \
  -e SONAR_ES_BOOTSTRAP_CHECKS_DISABLE=true \
  sonarqube:latest
```

Access SonarQube at `http://localhost:9000`
- Default credentials: admin/admin
- Change password on first login

### 2. Create Project

1. Navigate to **Projects → Create Project**
2. Project key: `aceest-fitness`
3. Display name: `ACEest Fitness & Gym Management System`
4. Click **Set Up**

### 3. Generate Authentication Token

1. Go to **My Account → Security → Generate Tokens**
2. Token name: `jenkins-integration`
3. Type: `Global Analysis Token`
4. Click **Generate**
5. **Copy and save the token** (you won't see it again)

### 4. Configure Quality Gate

Navigate to **Quality Gates → Create**

**Quality Gate: ACEest Fitness Standards**

| Metric | Operator | Value |
|--------|----------|-------|
| Coverage | is less than | 80% |
| Duplicated Lines (%) | is greater than | 3% |
| Maintainability Rating | is worse than | A |
| Reliability Rating | is worse than | A |
| Security Rating | is worse than | A |
| Security Hotspots Reviewed | is less than | 100% |
| New Code Coverage | is less than | 80% |
| New Bugs | is greater than | 0 |
| New Vulnerabilities | is greater than | 0 |

Assign this quality gate to the `aceest-fitness` project.

## Jenkins Integration

### 1. Install SonarQube Scanner Plugin

1. Go to **Manage Jenkins → Manage Plugins**
2. Search for "SonarQube Scanner"
3. Install and restart Jenkins

### 2. Configure SonarQube Server in Jenkins

1. Navigate to **Manage Jenkins → Configure System**
2. Scroll to **SonarQube servers**
3. Click **Add SonarQube**
4. Configuration:
   - Name: `SonarQube`
   - Server URL: `http://sonarqube:9000` (or your server URL)
   - Server authentication token: Add token from credentials

### 3. Add SonarQube Token to Jenkins Credentials

1. Go to **Manage Jenkins → Manage Credentials**
2. Click **Add Credentials**
3. Kind: `Secret text`
4. Secret: Paste your SonarQube token
5. ID: `sonarqube-token`
6. Description: `SonarQube Authentication Token`

### 4. Configure SonarQube Scanner

1. Navigate to **Manage Jenkins → Global Tool Configuration**
2. Scroll to **SonarQube Scanner**
3. Click **Add SonarQube Scanner**
4. Configuration:
   - Name: `SonarQube Scanner`
   - Install automatically: Yes
   - Version: Latest

## Local Analysis

### 1. Install SonarQube Scanner

**Linux/macOS:**
```bash
wget https://binaries.sonarsource.com/Distribution/sonar-scanner-cli/sonar-scanner-cli-5.0.1.3006-linux.zip
unzip sonar-scanner-cli-5.0.1.3006-linux.zip
export PATH=$PATH:$PWD/sonar-scanner-5.0.1.3006-linux/bin
```

**Using Docker:**
```bash
docker run --rm \
  -e SONAR_HOST_URL="http://sonarqube:9000" \
  -e SONAR_LOGIN="your-token-here" \
  -v "$(pwd):/usr/src" \
  sonarsource/sonar-scanner-cli
```

### 2. Run Analysis Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Run tests with coverage
pytest tests/ --cov=app --cov-report=xml:coverage.xml

# Run SonarQube scanner
sonar-scanner \
  -Dsonar.projectKey=aceest-fitness \
  -Dsonar.sources=app \
  -Dsonar.tests=tests \
  -Dsonar.python.coverage.reportPaths=coverage.xml \
  -Dsonar.host.url=http://localhost:9000 \
  -Dsonar.login=your-token-here
```

### 3. View Results

Navigate to `http://localhost:9000/dashboard?id=aceest-fitness`

## CI/CD Pipeline Integration

The Jenkinsfile already includes SonarQube integration:

```groovy
stage('Code Quality Analysis') {
    steps {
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

stage('Quality Gate') {
    steps {
        timeout(time: 5, unit: 'MINUTES') {
            waitForQualityGate abortPipeline: true
        }
    }
}
```

## Understanding SonarQube Metrics

### Code Coverage
- **What**: Percentage of code executed by tests
- **Target**: ≥ 80%
- **How to improve**: Write more unit tests

### Maintainability Rating
- **A**: Technical debt ratio < 5%
- **B**: 6-10%
- **C**: 11-20%
- **D**: 21-50%
- **E**: > 50%

### Reliability Rating
- **A**: 0 bugs
- **B**: At least 1 minor bug
- **C**: At least 1 major bug
- **D**: At least 1 critical bug
- **E**: At least 1 blocker bug

### Security Rating
- **A**: 0 vulnerabilities
- **B**: At least 1 minor vulnerability
- **C**: At least 1 major vulnerability
- **D**: At least 1 critical vulnerability
- **E**: At least 1 blocker vulnerability

### Code Smells
Issues that affect code maintainability:
- Duplicated code
- Complex functions
- Unused variables
- Poor naming conventions

## Quality Gate Workflow

1. **Developer commits code** → Triggers Jenkins pipeline
2. **Jenkins runs tests** → Generates coverage report
3. **SonarQube analyzes code** → Checks against quality gate
4. **Quality Gate passes** → Pipeline continues to deployment
5. **Quality Gate fails** → Pipeline aborts, developer notified

## Common Issues and Solutions

### Issue: Quality Gate Fails - Low Coverage

**Solution:**
```bash
# Identify uncovered code
pytest tests/ --cov=app --cov-report=term-missing

# Write tests for uncovered lines
# Re-run analysis
```

### Issue: Too Many Code Smells

**Solution:**
- Review SonarQube dashboard for specific issues
- Refactor code to address smells
- Use linters: `pylint`, `flake8`

### Issue: Duplicated Code

**Solution:**
- Extract common code into functions
- Use inheritance or composition
- Create utility modules

### Issue: Security Vulnerabilities

**Solution:**
```bash
# Run security scan
pip install bandit
bandit -r app/ -f json -o bandit-report.json

# Review and fix vulnerabilities
# Update dependencies
pip install --upgrade -r requirements.txt
```

## Additional Code Quality Tools

### Pylint Integration

```bash
# Install pylint
pip install pylint

# Run analysis
pylint app/ --output-format=parseable > pylint-report.txt

# Configure in sonar-project.properties
sonar.python.pylint.reportPaths=pylint-report.txt
```

### Bandit Security Scanner

```bash
# Install bandit
pip install bandit

# Run security scan
bandit -r app/ -f json -o bandit-report.json

# Configure in sonar-project.properties
sonar.python.bandit.reportPaths=bandit-report.json
```

### Black Code Formatter

```bash
# Install black
pip install black

# Format code
black app/ tests/

# Check formatting
black --check app/ tests/
```

## Best Practices

1. **Run analysis on every commit**
2. **Fix issues before merging to main**
3. **Monitor quality trends over time**
4. **Set realistic quality gates**
5. **Review security hotspots regularly**
6. **Keep dependencies updated**
7. **Document exceptions to quality rules**
8. **Use SonarLint in IDE for real-time feedback**

## SonarLint IDE Integration

### VS Code
1. Install "SonarLint" extension
2. Configure connection to SonarQube server
3. Bind to project: `aceest-fitness`

### PyCharm
1. Install "SonarLint" plugin
2. Settings → Tools → SonarLint
3. Add SonarQube server connection
4. Bind project

## Monitoring and Reporting

### Quality Dashboard
- Access: `http://sonarqube:9000/dashboard?id=aceest-fitness`
- Metrics: Coverage, Bugs, Vulnerabilities, Code Smells
- Trends: Historical quality metrics

### Email Notifications
1. Configure SMTP in SonarQube
2. Set up project notifications
3. Subscribe to quality gate status changes

### Webhooks
Configure webhooks to notify external systems:
```
URL: https://jenkins.your-org.com/sonarqube-webhook/
Secret: <webhook-secret>
```

## Troubleshooting

### Scanner Fails to Connect
```bash
# Check SonarQube server status
curl http://localhost:9000/api/system/status

# Verify token
curl -u your-token: http://localhost:9000/api/authentication/validate
```

### Coverage Report Not Found
```bash
# Ensure coverage.xml exists
pytest tests/ --cov=app --cov-report=xml:coverage.xml

# Check file path in sonar-project.properties
sonar.python.coverage.reportPaths=coverage.xml
```

### Quality Gate Timeout
```bash
# Increase timeout in Jenkinsfile
timeout(time: 10, unit: 'MINUTES') {
    waitForQualityGate abortPipeline: true
}
```

## Resources

- [SonarQube Documentation](https://docs.sonarqube.org/latest/)
- [SonarQube Python Plugin](https://docs.sonarqube.org/latest/analysis/languages/python/)
- [Quality Gates](https://docs.sonarqube.org/latest/user-guide/quality-gates/)
- [SonarLint](https://www.sonarlint.org/)
