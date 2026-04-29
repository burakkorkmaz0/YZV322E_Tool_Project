#!/usr/bin/env bash
set -euo pipefail

echo "==> Deleting Kubernetes resources..."
kubectl delete -f k8s/ --ignore-not-found

echo "==> Stopping Minikube..."
minikube stop

echo "==> Done."
