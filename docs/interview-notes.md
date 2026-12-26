# Interview preparation notes

Use this only after you have completed the corresponding hands-on phase. Replace bracketed items with what you actually observed.

## 60-second project explanation

"I built a three-tier Task Tracker application to practise an end-to-end DevOps delivery workflow. The browser gets the static page from Nginx, Nginx reverse-proxies API calls to a Flask service, and the API stores tasks in PostgreSQL. I packaged the API as a Docker image and use Docker Compose for a repeatable local environment. The CI workflow runs unit tests, linting, dependency and security checks, then builds and scans the image before publishing it to a container registry. I use Terraform for the AWS networking and ECR foundation. For Kubernetes, I package the API and database resources with Helm, and Argo CD continuously reconciles the cluster with the manifests stored in Git. Prometheus scrapes application metrics and Grafana visualizes request rate and latency."

## Questions you should be able to answer with a terminal demonstration

1. **Why use Docker Compose?** It starts the API, database and reverse proxy together and defines their network, health checks, environment and persistent volume.
2. **Why is the database a separate container?** It has a separate lifecycle and data volume; the API can be rebuilt without deleting data.
3. **What is the difference between liveness and readiness?** Liveness asks whether the process should be restarted. Readiness asks whether it should receive traffic; this API checks its PostgreSQL dependency for readiness.
4. **What does Terraform do in this project?** It declares AWS infrastructure as code. `plan` previews changes; `apply` executes them; state tracks the managed objects.
5. **Why use modules?** The root module composes reusable network and compute components. Variables change the configuration without copying resource definitions.
6. **What is the difference between Docker image scanning and filesystem scanning?** A filesystem scan looks at repository files and configuration; an image scan examines packages and layers in the built image.
7. **Why use Helm?** It packages related Kubernetes objects and exposes environment-specific settings through `values.yaml`.
8. **Why use Argo CD if Jenkins already exists?** Jenkins can build/test/publish; Argo CD handles continuous reconciliation of the desired Kubernetes state from Git.
9. **What is drift?** The live cluster differs from the desired configuration in Git. With self-heal enabled, Argo CD attempts to restore the declared state.
10. **How do you roll back?** Revert the Git commit that changed the desired chart/manifests and let Argo CD sync it. For an emergency, use a controlled Helm rollback and then reconcile Git so the two do not remain inconsistent.
11. **How do you protect secrets?** Never commit credentials. Use Kubernetes Secrets only as a lab baseline; in a real environment use a secrets manager / External Secrets, scoped IAM and encryption at rest.
12. **What happens if PostgreSQL is unavailable?** The readiness endpoint fails, so the API pod should not receive traffic; the API also returns a controlled 503 for database-dependent requests.

## Real evidence to collect

- One successful `docker compose ps` and browser view.
- One test report showing the number of tests that actually passed.
- One CI run with test, filesystem scan, image scan and publish steps.
- One Terraform plan with the resource list, plus destroy evidence.
- One `kubectl get pods,svc -n devops-lab` output.
- One `helm list -n devops-lab` and `helm history` output.
- One Argo CD Application screen showing Synced and Healthy.
- One Prometheus target view and Grafana dashboard.

Never claim a tool integration or outcome that you did not personally run and verify.
