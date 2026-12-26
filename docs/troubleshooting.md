# Troubleshooting notes

| Symptom | First checks | Typical fix |
|---|---|---|
| `docker` is not recognized | Is Docker Desktop installed and running? Reopen the terminal. | Start Docker Desktop; enable the WSL 2 engine if using WSL. |
| Web page returns 502 | `docker compose ps` and `docker compose logs api web` | Wait for database health; inspect API logs and the readiness endpoint. |
| API cannot connect to PostgreSQL | `docker compose logs database`; inspect `DATABASE_URL` | Use service DNS name `database` in Compose, not `localhost`; verify credentials and DB health. |
| Database table is missing | Check database logs and named volume age | Init scripts run only when PostgreSQL initializes a fresh data directory. For a disposable lab only, `docker compose down -v` removes the database volume and recreates it on next start. This deletes stored tasks. |
| Unit tests cannot import `app` | Run the command from repository root and activate the correct virtual environment. | `python -m pip install -r app/requirements-dev.txt`; run `python -m pytest -q app/tests`. |
| kind Pod is `ImagePullBackOff` | `kubectl describe pod`; check image name/tag and registry visibility. | Load the local image into kind and use `values-kind.yaml`, or make the GHCR package public / configure imagePullSecrets. |
| Postgres PVC stays Pending | `kubectl get storageclass` and `kubectl describe pvc` | For kind practice keep `database.persistence.enabled=false`; for a real cluster configure a suitable StorageClass. |
| API Pod is Ready 0/1 | `kubectl describe pod`, `kubectl logs` and `kubectl get secret` | Confirm the Secret exists in the same namespace and contains the exact `DATABASE_URL` key; verify Postgres is ready. |
| HPA shows `<unknown>` CPU | Check Metrics Server and pod CPU requests. | Install / enable Metrics Server and set CPU requests; disable HPA until metrics are available. |
| ServiceMonitor is ignored | Check Prometheus Operator CRDs and ServiceMonitor selector labels. | Install kube-prometheus-stack, then set `monitoring.serviceMonitor.enabled=true` and match its release label. |
| Argo CD cannot fetch the repo | Inspect Application status and repo URL. | Correct `repoURL`, branch and chart path; configure credentials for a private repo. |
