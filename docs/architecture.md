# Architecture

## Local application flow

```mermaid
flowchart LR
    U[Browser] --> N[Nginx reverse proxy]
    N --> W[Static web page]
    N --> A[Flask REST API]
    A --> P[(PostgreSQL)]
    A --> M[/metrics endpoint/]
    M --> PR[Prometheus]
    PR --> G[Grafana dashboard]
```

## Delivery flow

```mermaid
flowchart TD
    DEV[Developer pushes code] --> GH[GitHub repository]
    GH --> CI[GitHub Actions or Jenkins]
    CI --> TEST[Unit tests and lint]
    TEST --> SEC[Dependency, SAST and Trivy scans]
    SEC --> BUILD[Build container image]
    BUILD --> REG[GHCR or Amazon ECR]
    REG --> TAG[Update Helm image tag in Git]
    TAG --> ARGO[Argo CD detects Git change]
    ARGO --> K8S[Kubernetes cluster]
    K8S --> APP[Task Tracker API and PostgreSQL]
    APP --> MON[Prometheus and Grafana]
```

## What each component does

| Component | Responsibility | Evidence to capture |
|---|---|---|
| GitHub | Stores source code and desired deployment configuration | Repository overview, commit history |
| GitHub Actions / Jenkins | Runs automated tests, checks, image build and push | Successful and failed pipeline runs |
| Docker | Packages the API consistently | Built image and `docker image ls` |
| PostgreSQL | Stores tasks | Data survives an API container restart in Compose |
| Terraform | Provisions AWS VPC, subnet, routing and ECR | `terraform plan` and outputs |
| Kubernetes | Runs API and database workloads | Pods, Services, probes, rollout |
| Helm | Packages Kubernetes resources as reusable templates | `helm lint`, rendered templates, release list |
| Argo CD | Reconciles cluster state from Git | Synced/Healthy application and a drift correction |
| Prometheus | Scrapes API metrics | Targets page and PromQL query |
| Grafana | Displays application metrics | Your own dashboard screenshot |
| Trivy / pip-audit / Bandit | Finds image, filesystem, dependency and code risks | Scan output and remediation commit |
