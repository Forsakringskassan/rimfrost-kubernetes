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
  if [ -f "$pid_file" ]; then
    _pid=$(cat "$pid_file")
    if command -v setsid &>/dev/null; then
      kill -- "-$_pid" 2>/dev/null || true
    else
      pkill -P "$_pid" 2>/dev/null || true
      kill "$_pid" 2>/dev/null || true
    fi
    rm -f "$pid_file"
  fi
done

rm -f portforward_*.log || true
