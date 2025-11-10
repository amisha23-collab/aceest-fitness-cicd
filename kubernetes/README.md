# Kubernetes Deployment Strategies

This directory contains Kubernetes manifests for deploying the ACEest Fitness application using various deployment strategies.

## Prerequisites

- Kubernetes cluster (Minikube, GKE, EKS, or AKS)
- kubectl configured to access your cluster
- Istio installed (for A/B Testing and Shadow deployments)

## Directory Structure

```
kubernetes/
├── namespace.yaml              # Namespace definition
├── deployment.yaml             # Basic deployment
├── service.yaml                # Basic service
├── blue-green/                 # Blue-Green deployment
│   ├── deployment-blue.yaml
│   ├── deployment-green.yaml
│   ├── service.yaml
│   └── deploy.sh
├── canary/                     # Canary release
│   ├── deployment-stable.yaml
│   ├── deployment-canary.yaml
│   ├── service.yaml
│   └── deploy.sh
├── rolling/                    # Rolling update
│   ├── deployment.yaml
│   ├── service.yaml
│   └── deploy.sh
├── ab-testing/                 # A/B testing with Istio
│   ├── deployment-v1.yaml
│   ├── deployment-v2.yaml
│   └── virtualservice.yaml
└── shadow/                     # Shadow deployment with Istio
    ├── deployment-production.yaml
    ├── deployment-shadow.yaml
    └── virtualservice.yaml
```

## Deployment Strategies

### 1. Basic Deployment

Simple Kubernetes deployment with rolling update strategy.

**Deploy:**
```bash
kubectl apply -f namespace.yaml
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml
```

**Verify:**
```bash
kubectl get pods -n aceest-fitness
kubectl get svc -n aceest-fitness
```

### 2. Blue-Green Deployment

Zero-downtime deployment with instant rollback capability.

**Features:**
- Two identical production environments (Blue and Green)
- Instant traffic switch between environments
- Easy rollback by switching service selector
- No downtime during deployment

**Deploy:**
```bash
cd blue-green/
kubectl apply -f deployment-blue.yaml
kubectl apply -f deployment-green.yaml
kubectl apply -f service.yaml

# Run deployment script
./deploy.sh <new-version> <current-color>
# Example: ./deploy.sh 1.3.0 blue
```

**Switch Traffic:**
```bash
# Switch to green
kubectl patch service aceest-fitness-bluegreen \
  -n aceest-fitness \
  -p '{"spec":{"selector":{"version":"green"}}}'

# Switch to blue
kubectl patch service aceest-fitness-bluegreen \
  -n aceest-fitness \
  -p '{"spec":{"selector":{"version":"blue"}}}'
```

**Rollback:**
```bash
# Simply switch service back to previous color
kubectl patch service aceest-fitness-bluegreen \
  -n aceest-fitness \
  -p '{"spec":{"selector":{"version":"blue"}}}'
```

### 3. Canary Release

Gradual rollout to a subset of users for risk mitigation.

**Features:**
- Progressive traffic shifting (10% → 25% → 50% → 100%)
- Monitor metrics before full rollout
- Easy rollback at any stage
- Minimal blast radius if issues occur

**Deploy:**
```bash
cd canary/
kubectl apply -f deployment-stable.yaml
kubectl apply -f deployment-canary.yaml
kubectl apply -f service.yaml

# Start with 10% canary traffic
./deploy.sh <new-version> 10
```

**Promote Canary:**
```bash
# Increase to 25%
kubectl scale deployment/aceest-fitness-canary --replicas=3 -n aceest-fitness
kubectl scale deployment/aceest-fitness-stable --replicas=7 -n aceest-fitness

# Increase to 50%
kubectl scale deployment/aceest-fitness-canary --replicas=5 -n aceest-fitness
kubectl scale deployment/aceest-fitness-stable --replicas=5 -n aceest-fitness

# Complete rollout (100%)
kubectl set image deployment/aceest-fitness-stable \
  aceest-fitness=docker.io/aceestfitness/aceest-fitness:latest \
  -n aceest-fitness
kubectl scale deployment/aceest-fitness-stable --replicas=10 -n aceest-fitness
kubectl scale deployment/aceest-fitness-canary --replicas=0 -n aceest-fitness
```

**Rollback:**
```bash
kubectl scale deployment/aceest-fitness-canary --replicas=0 -n aceest-fitness
kubectl scale deployment/aceest-fitness-stable --replicas=10 -n aceest-fitness
```

### 4. Rolling Update

Progressive pod replacement with configurable pace.

**Features:**
- Gradual replacement of old pods with new ones
- Configurable maxSurge and maxUnavailable
- Automatic rollback on failure
- Built-in Kubernetes strategy

**Deploy:**
```bash
cd rolling/
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml

# Update to new version
./deploy.sh <new-version>
```

**Monitor Rollout:**
```bash
kubectl rollout status deployment/aceest-fitness-rolling -n aceest-fitness
kubectl rollout history deployment/aceest-fitness-rolling -n aceest-fitness
```

**Rollback:**
```bash
# Rollback to previous version
kubectl rollout undo deployment/aceest-fitness-rolling -n aceest-fitness

# Rollback to specific revision
kubectl rollout undo deployment/aceest-fitness-rolling \
  -n aceest-fitness \
  --to-revision=2
```

**Pause/Resume:**
```bash
# Pause rollout
kubectl rollout pause deployment/aceest-fitness-rolling -n aceest-fitness

# Resume rollout
kubectl rollout resume deployment/aceest-fitness-rolling -n aceest-fitness
```

### 5. A/B Testing

Traffic splitting for feature comparison and experimentation.

**Prerequisites:** Istio service mesh installed

**Features:**
- Split traffic between versions based on headers or percentage
- Route specific user segments to specific versions
- Collect metrics for comparison
- Data-driven decision making

**Deploy:**
```bash
cd ab-testing/
kubectl apply -f deployment-v1.yaml
kubectl apply -f deployment-v2.yaml
kubectl apply -f virtualservice.yaml
```

**Traffic Rules:**
- Premium users → Version B (100%)
- Regular users → 50% Version A, 50% Version B

**Test with Headers:**
```bash
# Route to Version B (premium users)
curl -H "user-type: premium" http://<service-url>/

# Route to Version A or B (50/50 split)
curl http://<service-url>/
```

**Modify Traffic Split:**
```bash
kubectl edit virtualservice aceest-fitness-ab -n aceest-fitness
# Adjust weight values in the YAML
```

### 6. Shadow Deployment

Production traffic mirroring for validation without user impact.

**Prerequisites:** Istio service mesh installed

**Features:**
- Mirror production traffic to shadow environment
- Test new version with real traffic
- No impact on user experience
- Compare responses and performance

**Deploy:**
```bash
cd shadow/
kubectl apply -f deployment-production.yaml
kubectl apply -f deployment-shadow.yaml
kubectl apply -f virtualservice.yaml
```

**How It Works:**
- 100% of traffic goes to production deployment
- 100% of traffic is mirrored to shadow deployment
- Shadow responses are discarded (not sent to users)
- Monitor shadow logs and metrics

**Monitor Shadow:**
```bash
# View shadow deployment logs
kubectl logs -n aceest-fitness -l track=shadow --tail=100 -f

# Compare with production
kubectl logs -n aceest-fitness -l track=production --tail=100 -f
```

## Common Operations

### Scale Deployment
```bash
kubectl scale deployment/<deployment-name> --replicas=5 -n aceest-fitness
```

### Update Image
```bash
kubectl set image deployment/<deployment-name> \
  aceest-fitness=docker.io/aceestfitness/aceest-fitness:<version> \
  -n aceest-fitness
```

### View Logs
```bash
kubectl logs -n aceest-fitness -l app=aceest-fitness --tail=50 -f
```

### Describe Resources
```bash
kubectl describe deployment <deployment-name> -n aceest-fitness
kubectl describe pod <pod-name> -n aceest-fitness
```

### Get Events
```bash
kubectl get events -n aceest-fitness --sort-by='.lastTimestamp'
```

### Port Forward for Testing
```bash
kubectl port-forward -n aceest-fitness svc/<service-name> 8080:80
```

## Monitoring and Observability

### Check Pod Status
```bash
kubectl get pods -n aceest-fitness -o wide
```

### Check Service Endpoints
```bash
kubectl get endpoints -n aceest-fitness
```

### Resource Usage
```bash
kubectl top pods -n aceest-fitness
kubectl top nodes
```

## Rollback Strategies

| Strategy | Rollback Method | Downtime | Complexity |
|----------|----------------|----------|------------|
| Blue-Green | Switch service selector | None | Low |
| Canary | Scale down canary to 0 | None | Low |
| Rolling | kubectl rollout undo | Minimal | Low |
| A/B Testing | Update VirtualService | None | Medium |
| Shadow | Stop shadow deployment | None (shadow only) | Low |

## Best Practices

1. **Always test in staging first**
2. **Monitor metrics during rollout**
3. **Set appropriate resource limits**
4. **Use health checks (liveness/readiness probes)**
5. **Tag images with specific versions, not just 'latest'**
6. **Keep rollback plan ready**
7. **Document deployment decisions**
8. **Use namespaces for environment isolation**

## Troubleshooting

### Pods Not Starting
```bash
kubectl describe pod <pod-name> -n aceest-fitness
kubectl logs <pod-name> -n aceest-fitness
```

### Service Not Accessible
```bash
kubectl get svc -n aceest-fitness
kubectl get endpoints -n aceest-fitness
```

### Image Pull Errors
```bash
# Check image name and tag
kubectl describe pod <pod-name> -n aceest-fitness | grep Image

# Verify image exists in registry
docker pull docker.io/aceestfitness/aceest-fitness:<version>
```

### Health Check Failures
```bash
# Check probe configuration
kubectl describe deployment <deployment-name> -n aceest-fitness

# Test health endpoint manually
kubectl port-forward <pod-name> 8080:5000 -n aceest-fitness
curl http://localhost:8080/health
```

## Additional Resources

- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [Istio Documentation](https://istio.io/latest/docs/)
- [Deployment Strategies Guide](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
