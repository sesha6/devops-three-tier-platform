$ErrorActionPreference = "Stop"

Write-Host "Checking required CLIs..."
foreach ($command in @("docker", "kind", "kubectl", "helm")) {
    if (-not (Get-Command $command -ErrorAction SilentlyContinue)) {
        throw "Required command '$command' is missing. Install it and reopen PowerShell."
    }
}

docker info | Out-Null
kind create cluster --name devops-lab --config scripts/kind-config.yaml
kubectl cluster-info --context kind-devops-lab
