#!/bin/bash

set -e

# Remove the Helm release
echo "📦 Removing Helm release..."
helm uninstall rimfrost-k8s || echo "Release not found, continuing..."

echo "removing any Chart.lock"
rm -f helm-chart/Chart.lock

# Stop Minikube
echo "🛑 Stopping Minikube..."
minikube stop

for pid_file in portforward_*.pid; do
  [ -f "$pid_file" ] && { kill -- "-$(cat "$pid_file")" 2>/dev/null || true; }
  rm -f "$pid_file"
done

rm -f portforward_*.log || true
