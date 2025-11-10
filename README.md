# ACEest Fitness & Gym Management System

A comprehensive CI/CD pipeline implementation for a Flask-based fitness and gym management system.

## Project Overview

This project demonstrates a complete DevOps workflow including:
- Flask REST API application
- Git version control with branching strategies
- Automated testing with Pytest
- Continuous Integration with Jenkins
- Docker containerization
- Kubernetes deployment with advanced strategies
- SonarQube code quality analysis

## Application Features

### Version 1.0.0 (Base)
- Health check endpoint
- Workout logging (add, view, delete)
- User management
- RESTful API design

## API Endpoints

### Health & Info
- `GET /health` - Health check
- `GET /` - API information

### Workouts
- `GET /api/workouts` - Get all workouts
- `POST /api/workouts` - Add new workout
- `GET /api/workouts/<id>` - Get specific workout
- `DELETE /api/workouts/<id>` - Delete workout

### Users
- `POST /api/users` - Create user
- `GET /api/users` - Get all users

## Technology Stack

- **Backend**: Flask 3.0.0
- **Testing**: Pytest 7.4.3
- **CI/CD**: Jenkins
- **Containerization**: Docker, Podman
- **Orchestration**: Kubernetes (Minikube)
- **Code Quality**: SonarQube
- **Version Control**: Git, GitHub

## Project Structure

```
aceest-fitness-cicd/
├── app/
│   └── app.py              # Main Flask application
├── tests/
│   ├── test_app.py         # Unit tests
│   └── conftest.py         # Pytest configuration
├── kubernetes/
│   ├── deployment.yaml     # Kubernetes deployment
│   ├── service.yaml        # Kubernetes service
│   ├── blue-green/         # Blue-Green deployment
│   ├── canary/             # Canary release
│   └── rolling/            # Rolling update
├── docker/
│   └── Dockerfile          # Docker image definition
├── Jenkinsfile             # Jenkins pipeline
├── sonar-project.properties # SonarQube configuration
└── requirements.txt        # Python dependencies
```

## Getting Started

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
python app/app.py

# Run tests
pytest tests/ -v
```

### Docker Build

```bash
# Build image
docker build -t aceest-fitness:1.0.0 -f docker/Dockerfile .

# Run container
docker run -p 5000:5000 aceest-fitness:1.0.0
```

### Kubernetes Deployment

```bash
# Apply deployment
kubectl apply -f kubernetes/deployment.yaml
kubectl apply -f kubernetes/service.yaml

# Check status
kubectl get pods
kubectl get services
```

## CI/CD Pipeline

The Jenkins pipeline automates:
1. Code checkout from GitHub
2. Dependency installation
3. Unit testing with Pytest
4. Code quality analysis with SonarQube
5. Docker image build and push
6. Kubernetes deployment
7. Automated rollback on failure

## Deployment Strategies

### Blue-Green Deployment
Zero-downtime deployment with instant rollback capability.

### Canary Release
Gradual rollout to subset of users for risk mitigation.

### Rolling Update
Progressive pod replacement with configurable pace.

### A/B Testing
Traffic splitting for feature comparison.

### Shadow Deployment
Production traffic mirroring for validation.

## Version History

- **v1.0.0** - Initial release with core workout tracking
- **v1.1.0** - Enhanced user management (planned)
- **v1.2.0** - Category-based workouts (planned)
- **v1.3.0** - Analytics and reporting (planned)

## Contributing

1. Create feature branch from `develop`
2. Implement changes with tests
3. Submit pull request
4. Pass CI checks and code review

## License

MIT License - Educational Project
