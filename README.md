# DevOps Three-Tier Platform

A hands-on DevOps portfolio lab: a small web application delivered through Docker, CI/CD, security checks, Terraform, Kubernetes, Helm, Argo CD, Prometheus and Grafana.

> **Important:** This is a starter project. It is not evidence that you have run every integration. Work through the phases, verify each one on your own machine, and only then mark it complete on your resume.

## 1. What you are building

The application is a task tracker with three runtime parts:

- **Web:** Nginx serves a small HTML/JavaScript page and reverse-proxies `/api` requests.
- **API:** Flask exposes REST endpoints, health checks and Prometheus metrics.
- **Database:** PostgreSQL stores tasks.

The delivery workflow adds GitHub Actions or Jenkins, dependency and static security checks, Trivy, a container registry, Terraform AWS foundations, Kubernetes, Helm, Argo CD and monitoring.

```mermaid
flowchart LR
    B[Browser] --> N[Nginx]
    N --> UI[Static web UI]
    N --> API[Flask API]
    API --> DB[(PostgreSQL)]
    API -->|/metrics| P[Prometheus]
    P --> G[Grafana]
```

See [`docs/architecture.md`](docs/architecture.md) for the complete delivery diagram.

## 2. Project folder guide

| Folder / file | What it is for |
|---|---|
| `app/` | Flask API, database initialization and unit tests |
| `web/`, `nginx/` | Frontend page and reverse-proxy configuration |
| `compose.yaml` | Local web + API + PostgreSQL stack |
| `.github/workflows/ci.yml` | GitHub Actions tests, security scans, build and GHCR publish |
| `Jenkinsfile` | Jenkins declarative pipeline example |
| `infra/terraform/` | AWS VPC, subnet, restricted security group, optional EC2 and ECR |
| `k8s/base/` | Plain Kubernetes YAML examples |
| `helm/devops-platform/` | Reusable Helm chart for API and PostgreSQL |
| `argocd/` | Argo CD Application definition |
| `monitoring/` | Prometheus and Grafana local monitoring setup |
| `docs/` | Architecture, roadmap, troubleshooting and interview preparation |

## 3. Prerequisites

For the first phase, install only:

1. Git
2. Visual Studio Code
3. Docker Desktop for Windows (use the WSL 2 backend where supported)
4. Python 3.12 or later (only needed to run tests directly on Windows)

For later phases, install `kind`, `kubectl`, Helm and Terraform. You do **not** need an AWS account to complete the Docker, CI, Kubernetes, Helm, Argo CD and monitoring labs locally.

Useful official installation pages:

- Docker Desktop: https://docs.docker.com/desktop/setup/install/windows-install/
- Docker with WSL 2: https://docs.docker.com/desktop/features/wsl/
- kubectl on Windows: https://kubernetes.io/docs/tasks/tools/install-kubectl-windows/
- kind quick start: https://kind.sigs.k8s.io/docs/user/quick-start/
- Helm installation: https://helm.sh/docs/intro/install/
- Terraform installation: https://developer.hashicorp.com/terraform/install

After installing Docker Desktop, start it and wait until it reports that the engine is running. Open a **new PowerShell** window and verify:

```powershell
git --version
docker version
docker compose version
python --version
```

If `docker version` cannot contact the daemon, Docker Desktop is not ready yet.

## 4. Phase 1 - Run it locally with Docker Compose

Open PowerShell in this repository folder.

```powershell
docker compose up --build -d
docker compose ps
docker compose logs -f --tail=100
```

Open this URL in your browser:

**http://localhost:8080**

Add two tasks, mark one as done, and delete one. The browser sends requests to Nginx; Nginx forwards API calls to Flask; Flask reads and writes PostgreSQL.

Check the API directly:

```powershell
Invoke-RestMethod http://localhost:8080/healthz
Invoke-RestMethod http://localhost:8080/readyz
Invoke-RestMethod http://localhost:8080/api/tasks
```

Create a task from PowerShell:

```powershell
$body = @{ title = "Practise Docker health checks" } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://localhost:8080/api/tasks -ContentType "application/json" -Body $body
```

Useful Docker commands to practise:

```powershell
docker compose ps
docker compose logs api
docker compose logs database
docker compose exec api sh
docker compose restart api
docker compose down
```

`docker compose down` removes containers and the default network but retains the named PostgreSQL volume. **Do not use `docker compose down -v` until you intentionally want to delete the saved task data.**

### Run unit tests on Windows

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r app/requirements-dev.txt
python -m pytest -q app/tests
ruff check app
bandit -q -r app -x app/tests --skip B104
```

If PowerShell blocks venv activation, use this for the current terminal only:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 5. Phase 2 - Put the project on GitHub

First make sure Phase 1 runs locally. Then:

1. Sign in to GitHub and create a **new empty repository** named `devops-three-tier-platform`.
2. Choose Public if you are comfortable exposing the source code. Do not add a README, `.gitignore` or license during creation because these are already in this folder.
3. In PowerShell, from the project root, run:

```powershell
git init -b main
git add .
git status
git commit -m "Initial commit: DevOps three-tier platform lab"
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/devops-three-tier-platform.git
git push -u origin main
```

Replace `YOUR_GITHUB_USERNAME` with your actual GitHub username. GitHub may open a browser prompt for authentication. Never put a personal access token or password inside the remote URL or a source file.

Open the repository page and check that the folders and README are visible. The `.github/workflows/ci.yml` workflow should start automatically on the push. Open the **Actions** tab to inspect it.

### Git workflow after every change

```powershell
git status
git add .
git commit -m "Describe the change"
git push
```

For example, change the UI text, run the tests, commit it and push. That demonstrates a real code-change-to-pipeline cycle.

## 6. Phase 3 - Understand the CI/CD and security workflow

The GitHub Actions workflow is designed to run these checks in order:

1. Checkout source code.
2. Install Python dependencies.
3. Run unit tests.
4. Run Ruff linting and Bandit static checks.
5. Run `pip-audit` against Python dependencies.
6. Run a Trivy filesystem scan.
7. On pushes to `main`, build the Docker image.
8. Scan the built image with Trivy.
9. Authenticate to GHCR using the GitHub-provided token and push the image.

The image is tagged with the commit SHA (immutable traceability) and `latest` (a convenient lab tag). For a registry-based deployment, edit `helm/devops-platform/values.yaml` and set `image.repository` to `ghcr.io/YOUR_GITHUB_USERNAME/devops-three-tier-platform`. Before Argo CD can pull a GHCR image from your local cluster, make the package public in GitHub Packages or configure a Kubernetes image pull Secret. The local kind / Argo CD path instead uses `values-kind.yaml` and the image loaded into kind.

### Jenkins

`Jenkinsfile` is an alternative pipeline example. It expects Jenkins to have Python, Docker, Trivy and the required plugins/tools installed. Create a Jenkins username/password credential called `ghcr-creds` for registry publishing. Update `IMAGE_NAME` with your GHCR namespace. The optional SonarQube stages require the Jenkins SonarQube plugin, a configured server named `SonarQube`, an installed scanner and a SonarQube webhook pointing to `JENKINS_URL/sonarqube-webhook/`. Select `RUN_SONAR` when starting the pipeline to run analysis and enforce the quality gate.

For this Python sample, `pip-audit` checks Python package advisories. OWASP Dependency-Check is often added to projects with ecosystems such as Maven/Gradle; do not add a tool just to list its name on a resume. If you use SonarQube, configure a real server and a quality gate rather than only keeping `sonar-project.properties` in Git.

## 7. Phase 4 - Terraform AWS (optional)

The Terraform lab creates a VPC, one public subnet, Internet Gateway and route, an outbound-only security group, an IAM role / instance profile when optional EC2 is enabled, and an ECR repository. An EC2 instance is optional and **disabled by default**.

```powershell
cd infra/terraform
Copy-Item terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars. Keep create_ec2=false for the first run.
terraform init
terraform fmt -recursive
terraform validate
terraform plan
```

Only apply after reviewing the plan and checking AWS costs:

```powershell
terraform apply
terraform output
$ecrUri = terraform output -raw ecr_repository_url
cd ../..
.\scripts\push-to-ecr.ps1 -RepositoryUri $ecrUri -Region ap-south-1 -Tag first-run
```

The push script builds the API image, authenticates to ECR using your existing AWS CLI session and pushes the selected tag. Your AWS identity needs the appropriate ECR upload permissions. Use AWS IAM Identity Center / SSO or another approved credential method. Never commit AWS keys or real `.tfvars` files. Read [`infra/terraform/README.md`](infra/terraform/README.md) before creating resources. VPC networking, ECR storage, EC2, public IPv4, EKS, NAT gateways and load balancers can have charges; destroy resources after practice.

## 8. Phase 5 - Kubernetes and Helm on a local cluster

Install these tools first: Docker Desktop, `kind`, `kubectl` and Helm. The Windows package-manager commands below are based on the official project installation pages:

```powershell
winget install -e --id Kubernetes.kind
winget install -e --id Kubernetes.kubectl
winget install -e --id Helm.Helm
```

Close and reopen PowerShell, then verify:

```powershell
kind version
kubectl version --client
helm version
```

Create a local cluster:

```powershell
kind create cluster --name devops-lab --config scripts/kind-config.yaml
kubectl cluster-info --context kind-devops-lab
```

Build the API image and load it into the kind node (so the lab does not need a public registry image):

```powershell
docker build -t devops-three-tier-platform:local ./app
kind load docker-image devops-three-tier-platform:local --name devops-lab
```

Create a namespace and a **local-only** database Secret. Use the same password in both values:

```powershell
kubectl create namespace devops-lab
$labPassword = "replace-this-local-password"
$databaseUrl = "postgresql://appuser:$labPassword@postgres:5432/appdb"
kubectl create secret generic devops-platform-db -n devops-lab `
  --from-literal=POSTGRES_PASSWORD=$labPassword `
  --from-literal=DATABASE_URL=$databaseUrl
```

Check and render the Helm chart before installing it:

```powershell
helm lint ./helm/devops-platform
helm template devops-platform ./helm/devops-platform -n devops-lab -f ./helm/devops-platform/values-kind.yaml
helm upgrade --install devops-platform ./helm/devops-platform `
  -n devops-lab `
  -f ./helm/devops-platform/values-kind.yaml
```

Watch the workloads start:

```powershell
kubectl get pods,svc -n devops-lab -w
```

In another PowerShell window, forward the API Service to your laptop:

```powershell
kubectl port-forward svc/devops-platform-devops-platform -n devops-lab 8081:5000
```

Open **http://localhost:8081/healthz** or call the `/api/tasks` endpoint. Use `Ctrl+C` to stop port-forwarding.

Useful Kubernetes and Helm commands:

```powershell
kubectl get all -n devops-lab
kubectl describe pod POD_NAME -n devops-lab
kubectl logs deployment/devops-platform-devops-platform -n devops-lab
kubectl get events -n devops-lab --sort-by=.metadata.creationTimestamp
helm list -n devops-lab
helm history devops-platform -n devops-lab
helm upgrade devops-platform ./helm/devops-platform -n devops-lab -f ./helm/devops-platform/values-kind.yaml --set replicaCount=2
helm rollback devops-platform 1 -n devops-lab
```

Clean up the local lab:

```powershell
helm uninstall devops-platform -n devops-lab
kubectl delete namespace devops-lab
kind delete cluster --name devops-lab
```

The chart uses ephemeral `emptyDir` storage for PostgreSQL in the kind learning profile. Data is lost if the database Pod is recreated. For durable storage, enable `database.persistence.enabled` and configure a StorageClass supported by your cluster.

## 9. Phase 6 - Argo CD GitOps

Complete the local Helm deployment first. For GitOps, push the source to a public GitHub repository and edit `argocd/application.yaml` to replace `YOUR_GITHUB_USERNAME`.

Install Argo CD in your kind cluster:

```powershell
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl get pods -n argocd -w
```

The example Application uses `values-kind.yaml`, so it expects the local image `devops-three-tier-platform:local` to have been loaded into kind. Ensure the `devops-platform-db` Secret exists in the `devops-lab` namespace before syncing. Then:

```powershell
kubectl apply -f argocd/application.yaml
kubectl get applications -n argocd
```

Forward the Argo CD UI if you want to inspect the app:

```powershell
kubectl port-forward svc/argocd-server -n argocd 8080:443
```

Visit https://localhost:8080 (accept the local self-signed certificate warning for this lab). The initial admin password can be read from `argocd-initial-admin-secret` in the `argocd` namespace; do not reuse that password elsewhere. Change it after first login.

Now change `replicaCount` or another chart value, commit and push it. Observe Argo CD detect and reconcile the Git change. You can also manually change the live replica count and watch self-heal restore the Git-declared state.

## 10. Phase 7 - Prometheus and Grafana

Start the local monitoring overlay:

```powershell
docker compose -f compose.yaml -f monitoring/compose.monitoring.yaml up --build -d
```

- Prometheus: http://localhost:9090 (check **Status → Targets**)
- Grafana: http://localhost:3000 (username `admin`; default local-only password `local-only-change-me` unless `GRAFANA_PASSWORD` is set)
- API metrics through Nginx: http://localhost:8080/metrics

The dashboard is provisioned from `monitoring/grafana/dashboards/task-tracker-dashboard.json`. Generate requests from the browser and watch request rate and p95 latency. Change the default Grafana password before exposing this service beyond your laptop.

Stop the monitoring stack with:

```powershell
docker compose -f compose.yaml -f monitoring/compose.monitoring.yaml down
```

## 11. What to put on your resume

Only include stages you have completed and can explain. After you have run and verified the workflow, a truthful project entry could look like this:

**DevOps Three-Tier Platform | Personal Hands-on Project**

- Containerized a Flask REST API and PostgreSQL database using Docker and Docker Compose, with Nginx reverse proxying and service health checks.
- Built a CI workflow to run tests, linting, Python dependency auditing, Bandit and Trivy scans before publishing a container image.
- Provisioned AWS networking and ECR using modular Terraform; deployed the API to Kubernetes with Helm and reconciled Git-defined state using Argo CD.
- Instrumented API request count and latency metrics for Prometheus scraping and Grafana dashboards.

Delete any bullet for a tool or stage you have not personally executed. Add measured results only after measuring them.

## 12. Next learning documents

- [`docs/learning-roadmap.md`](docs/learning-roadmap.md) - phase-by-phase checklist
- [`docs/interview-notes.md`](docs/interview-notes.md) - interview answers and evidence checklist
- [`docs/troubleshooting.md`](docs/troubleshooting.md) - symptoms and first checks
- [`docs/screenshots-to-add.md`](docs/screenshots-to-add.md) - screenshots to capture from your own runs
