#!/bin/bash
# Docker build script for ACEest Fitness application

set -e

VERSION=${1:-1.2.0}
DOCKER_REGISTRY=${2:-docker.io}
DOCKER_USERNAME=${3:-aceestfitness}

IMAGE_NAME="aceest-fitness"
FULL_IMAGE="${DOCKER_REGISTRY}/${DOCKER_USERNAME}/${IMAGE_NAME}"

echo "Building Docker image: ${IMAGE_NAME}:${VERSION}"

# Build the image
docker build -t ${IMAGE_NAME}:${VERSION} \
             -t ${IMAGE_NAME}:latest \
             -t ${FULL_IMAGE}:${VERSION} \
             -t ${FULL_IMAGE}:latest \
             .

echo "Docker image built successfully!"
echo "Local tags:"
echo "  - ${IMAGE_NAME}:${VERSION}"
echo "  - ${IMAGE_NAME}:latest"
echo "Registry tags (for push):"
echo "  - ${FULL_IMAGE}:${VERSION}"
echo "  - ${FULL_IMAGE}:latest"

echo ""
echo "To push to registry, run:"
echo "  docker push ${FULL_IMAGE}:${VERSION}"
echo "  docker push ${FULL_IMAGE}:latest"
