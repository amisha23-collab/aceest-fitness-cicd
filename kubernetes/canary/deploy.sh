#!/bin/bash
# Canary Deployment Script for ACEest Fitness
# Gradually increases canary traffic while monitoring metrics

set -e

NAMESPACE="aceest-fitness"
NEW_VERSION=${1:-latest}
CANARY_PERCENTAGE=${2:-10}

echo "=== Canary Deployment ==="
echo "New version: $NEW_VERSION"
echo "Initial canary percentage: ${CANARY_PERCENTAGE}%"
echo ""

# Calculate replica counts (total 10 pods)
TOTAL_REPLICAS=10
CANARY_REPLICAS=$(( TOTAL_REPLICAS * CANARY_PERCENTAGE / 100 ))
STABLE_REPLICAS=$(( TOTAL_REPLICAS - CANARY_REPLICAS ))

# Ensure at least 1 canary replica
if [ $CANARY_REPLICAS -eq 0 ]; then
    CANARY_REPLICAS=1
    STABLE_REPLICAS=$(( TOTAL_REPLICAS - 1 ))
fi

echo "Stable replicas: $STABLE_REPLICAS"
echo "Canary replicas: $CANARY_REPLICAS"
echo ""

# Step 1: Deploy canary version
echo "Step 1: Deploying canary version..."
kubectl set image deployment/aceest-fitness-canary \
    aceest-fitness=docker.io/aceestfitness/aceest-fitness:${NEW_VERSION} \
    -n ${NAMESPACE}

kubectl scale deployment/aceest-fitness-canary \
    --replicas=${CANARY_REPLICAS} \
    -n ${NAMESPACE}

# Step 2: Wait for canary rollout
echo "Step 2: Waiting for canary rollout..."
kubectl rollout status deployment/aceest-fitness-canary \
    -n ${NAMESPACE} \
    --timeout=3m

# Step 3: Adjust stable deployment
echo "Step 3: Scaling stable deployment..."
kubectl scale deployment/aceest-fitness-stable \
    --replicas=${STABLE_REPLICAS} \
    -n ${NAMESPACE}

# Step 4: Monitor canary
echo "Step 4: Monitoring canary deployment..."
echo "Canary is now receiving ${CANARY_PERCENTAGE}% of traffic"
echo ""
echo "Monitor metrics and logs:"
echo "  kubectl logs -n ${NAMESPACE} -l track=canary --tail=50"
echo "  kubectl get pods -n ${NAMESPACE} -l app=aceest-fitness"
echo ""

# Step 5: Gradual rollout function
promote_canary() {
    local percentage=$1
    echo "Promoting canary to ${percentage}%..."
    
    CANARY_REPLICAS=$(( TOTAL_REPLICAS * percentage / 100 ))
    STABLE_REPLICAS=$(( TOTAL_REPLICAS - CANARY_REPLICAS ))
    
    kubectl scale deployment/aceest-fitness-canary --replicas=${CANARY_REPLICAS} -n ${NAMESPACE}
    kubectl scale deployment/aceest-fitness-stable --replicas=${STABLE_REPLICAS} -n ${NAMESPACE}
    
    echo "Canary: ${CANARY_REPLICAS} replicas (${percentage}%)"
    echo "Stable: ${STABLE_REPLICAS} replicas ($((100 - percentage))%)"
}

echo "=== Canary Deployment Options ==="
echo ""
echo "To gradually increase canary traffic:"
echo "  Promote to 25%: kubectl scale deployment/aceest-fitness-canary --replicas=3 -n ${NAMESPACE} && kubectl scale deployment/aceest-fitness-stable --replicas=7 -n ${NAMESPACE}"
echo "  Promote to 50%: kubectl scale deployment/aceest-fitness-canary --replicas=5 -n ${NAMESPACE} && kubectl scale deployment/aceest-fitness-stable --replicas=5 -n ${NAMESPACE}"
echo "  Promote to 75%: kubectl scale deployment/aceest-fitness-canary --replicas=8 -n ${NAMESPACE} && kubectl scale deployment/aceest-fitness-stable --replicas=2 -n ${NAMESPACE}"
echo ""
echo "To complete rollout (100% canary):"
echo "  kubectl set image deployment/aceest-fitness-stable aceest-fitness=docker.io/aceestfitness/aceest-fitness:${NEW_VERSION} -n ${NAMESPACE}"
echo "  kubectl scale deployment/aceest-fitness-stable --replicas=10 -n ${NAMESPACE}"
echo "  kubectl scale deployment/aceest-fitness-canary --replicas=0 -n ${NAMESPACE}"
echo ""
echo "To rollback (abort canary):"
echo "  kubectl scale deployment/aceest-fitness-canary --replicas=0 -n ${NAMESPACE}"
echo "  kubectl scale deployment/aceest-fitness-stable --replicas=10 -n ${NAMESPACE}"
