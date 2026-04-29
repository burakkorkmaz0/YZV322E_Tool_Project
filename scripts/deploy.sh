#!/usr/bin/env bash
set -euo pipefail

echo "==> Starting Minikube..."
minikube start --driver=docker

echo "==> Pointing shell to Minikube's Docker daemon..."
eval "$(minikube docker-env)"

echo "==> Building Docker image inside Minikube..."
docker build -t etl-dashboard:latest .

echo "==> Applying Kubernetes manifests..."
kubectl apply -f k8s/

echo "==> Waiting for deployment to become ready..."
kubectl rollout status deployment/etl-dashboard

echo "==> Current pods:"
kubectl get pods

echo "==> Current services:"
kubectl get services

echo ""
echo "==> Opening service in browser..."
minikube service etl-dashboard-service
