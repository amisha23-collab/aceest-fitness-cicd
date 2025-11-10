#!/bin/bash
# Blue-Green Deployment Script for ACEest Fitness

set -e

NAMESPACE="aceest-fitness"
NEW_VERSION=${1:-latest}
CURRENT_COLOR=${2:-blue}

# Determine target color (opposite of current)
if [ "$CURRENT_COLOR" == "blue" ]; then
    TARGET_COLOR="green"
else
    TARGET_COLOR="blue"
fi

echo "=== Blue-Green Deployment ==="
echo "Current active: $CURRENT_COLOR"
echo "Deploying to: $TARGET_COLOR"
echo "New version: $NEW_VERSION"
echo ""

# Step 1: Deploy new version to target environment
echo "Step 1: Deploying new version to $TARGET_COLOR environment..."
kubectl set image deployment/aceest-fitness-${TARGET_COLOR} \
    aceest-fitness=docker.io/aceestfitness/aceest-fitness:${NEW_VERSION} \
    -n ${NAMESPACE}

# Step 2: Wait for rollout to complete
echo "Step 2: Waiting for rollout to complete..."
kubectl rollout status deployment/aceest-fitness-${TARGET_COLOR} \
    -n ${NAMESPACE} \
    --timeout=5m

# Step 3: Verify deployment health
echo "Step 3: Verifying deployment health..."
kubectl get pods -n ${NAMESPACE} -l version=${TARGET_COLOR}

# Step 4: Run smoke tests
echo "Step 4: Running smoke tests on $TARGET_COLOR environment..."
TARGET_SERVICE="aceest-fitness-${TARGET_COLOR}"
kubectl run smoke-test-${TARGET_COLOR} \
    --image=curlimages/curl:latest \
    --rm -i --restart=Never \
    -n ${NAMESPACE} \
    -- curl -f http://${TARGET_SERVICE}/health || {
        echo "Smoke tests failed! Aborting deployment."
        exit 1
    }

echo "Smoke tests passed!"

# Step 5: Switch traffic to new version
echo "Step 5: Switching traffic to $TARGET_COLOR environment..."
kubectl patch service aceest-fitness-bluegreen \
    -n ${NAMESPACE} \
    -p "{\"spec\":{\"selector\":{\"version\":\"${TARGET_COLOR}\"}}}"

echo ""
echo "=== Deployment Complete ==="
echo "Traffic is now routed to: $TARGET_COLOR"
echo "Old version ($CURRENT_COLOR) is still running for rollback if needed"
echo ""
echo "To rollback, run:"
echo "  kubectl patch service aceest-fitness-bluegreen -n ${NAMESPACE} -p '{\"spec\":{\"selector\":{\"version\":\"${CURRENT_COLOR}\"}}}'"
echo ""
echo "To scale down old version:"
echo "  kubectl scale deployment/aceest-fitness-${CURRENT_COLOR} --replicas=0 -n ${NAMESPACE}"
