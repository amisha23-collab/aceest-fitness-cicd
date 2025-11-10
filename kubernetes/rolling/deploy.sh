#!/bin/bash
# Rolling Update Deployment Script for ACEest Fitness

set -e

NAMESPACE="aceest-fitness"
NEW_VERSION=${1:-latest}

echo "=== Rolling Update Deployment ==="
echo "New version: $NEW_VERSION"
echo ""

# Step 1: Update deployment image
echo "Step 1: Updating deployment image..."
kubectl set image deployment/aceest-fitness-rolling \
    aceest-fitness=docker.io/aceestfitness/aceest-fitness:${NEW_VERSION} \
    -n ${NAMESPACE} \
    --record

echo "Deployment updated. Rolling update in progress..."
echo ""

# Step 2: Monitor rollout status
echo "Step 2: Monitoring rollout status..."
kubectl rollout status deployment/aceest-fitness-rolling \
    -n ${NAMESPACE} \
    --timeout=10m

# Step 3: Verify deployment
echo ""
echo "Step 3: Verifying deployment..."
kubectl get deployment aceest-fitness-rolling -n ${NAMESPACE}
kubectl get pods -n ${NAMESPACE} -l deployment-strategy=rolling

# Step 4: Check rollout history
echo ""
echo "Step 4: Rollout history..."
kubectl rollout history deployment/aceest-fitness-rolling -n ${NAMESPACE}

echo ""
echo "=== Rolling Update Complete ==="
echo "All pods have been updated to version: $NEW_VERSION"
echo ""
echo "To rollback to previous version:"
echo "  kubectl rollout undo deployment/aceest-fitness-rolling -n ${NAMESPACE}"
echo ""
echo "To rollback to specific revision:"
echo "  kubectl rollout undo deployment/aceest-fitness-rolling -n ${NAMESPACE} --to-revision=<revision-number>"
echo ""
echo "To pause rollout:"
echo "  kubectl rollout pause deployment/aceest-fitness-rolling -n ${NAMESPACE}"
echo ""
echo "To resume rollout:"
echo "  kubectl rollout resume deployment/aceest-fitness-rolling -n ${NAMESPACE}"
