# Build and learning roadmap

Complete these phases in order. Do not jump to EKS or Argo CD before the local app works.

## Phase 1 - Run the application with Docker Compose

- [ ] Install Git, VS Code and Docker Desktop.
- [ ] Open a terminal in the project root.
- [ ] Run `docker compose up --build -d`.
- [ ] Open `http://localhost:8080` and create two tasks.
- [ ] Run `docker compose ps` and `docker compose logs -f`.
- [ ] Restart only the API: `docker compose restart api`; confirm the tasks remain.
- [ ] Run `docker compose down` (do not add `-v` yet); start again and confirm the database volume retained the tasks.
- [ ] Run the unit tests locally.

**Interview checkpoint:** explain the browser → Nginx → API → PostgreSQL request path, container health checks, `depends_on` readiness, named volumes and why the database has its own container.

## Phase 2 - CI and security

- [ ] Push the source to a GitHub repository.
- [ ] Open the Actions tab and confirm the test-and-scan job runs.
- [ ] Deliberately make a test fail, push it, and capture the failed pipeline.
- [ ] Correct the test and push again.
- [ ] Merge/push to `main`; confirm the image build, scan and GHCR publish steps.
- [ ] Make the GHCR package public for the simple public-cluster demo, or configure an image pull secret for a private package.
- [ ] Configure SonarQube separately if available; set `SONAR_HOST_URL` and `SONAR_TOKEN` as Jenkins/GitHub secrets rather than in code.

**Interview checkpoint:** explain why tests run before image publishing, the difference between filesystem and image scans, what a quality gate is, and why a failed security gate blocks release.

## Phase 3 - Terraform AWS (optional cloud stage)

- [ ] Configure AWS CLI with an approved profile / IAM Identity Center.
- [ ] Read `infra/terraform/README.md` and check current AWS prices.
- [ ] Run `terraform fmt`, `init`, `validate`, and `plan`.
- [ ] Inspect the plan before applying.
- [ ] Apply only when you understand the resources and possible charges.
- [ ] Capture Terraform outputs and destroy the resources after practice.

**Interview checkpoint:** explain root module vs child modules, variables, outputs, plan/apply, state, backend and why secrets must not be stored in Git.

## Phase 4 - Kubernetes and Helm locally

- [ ] Install `kind`, `kubectl` and Helm.
- [ ] Create the cluster with `scripts/create-kind.ps1`.
- [ ] Create the namespace and Kubernetes Secret (see README).
- [ ] Build the local image and load it into kind.
- [ ] Run `helm lint` and `helm template`.
- [ ] Install with Helm and check Pods, Services, events and logs.
- [ ] Port-forward the Service and create tasks.
- [ ] Change the replica count, upgrade the chart and inspect the rollout.

**Interview checkpoint:** explain Deployment vs StatefulSet, ClusterIP Service, readiness vs liveness probes, ConfigMap vs Secret, HPA prerequisites and Helm values/templates/releases.

## Phase 5 - GitOps with Argo CD

- [ ] Install Argo CD into the local cluster.
- [ ] Edit `argocd/application.yaml` with your real public GitHub repository URL.
- [ ] Apply the Application manifest.
- [ ] Change a chart value in Git and push it.
- [ ] Observe Argo CD sync the new desired state.
- [ ] Manually change a live Deployment replica count and observe self-heal.

**Interview checkpoint:** explain Git as source of truth, reconciliation loop, drift detection, auto-sync, prune, self-heal and rollback via Git history.

## Phase 6 - Monitoring

- [ ] Run the optional Compose monitoring overlay.
- [ ] Open Prometheus targets and confirm `task-tracker-api` is UP.
- [ ] Open Grafana and inspect the provisioned Task Tracker dashboard.
- [ ] Create multiple API requests and observe request rate and latency.
- [ ] Enable the Helm ServiceMonitor only after installing Prometheus Operator / kube-prometheus-stack.

**Interview checkpoint:** explain metric scraping, labels, PromQL, dashboards, alert thresholds and how you would add logs/traces in a production platform.

## Final portfolio evidence

- [ ] Add your architecture diagram and screenshots from your own runs.
- [ ] Add links to successful CI runs (and one resolved failure).
- [ ] Record versions and exact commands used.
- [ ] Write down one real issue you hit and how you fixed it.
- [ ] Update the README's status table honestly. Do not mark a stage complete until you have run it.
