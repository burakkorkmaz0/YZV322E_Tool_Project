# Kubernetes (Minikube) — YZV 322E Tool Presentation

> **Course:** YZV 322E Applied Data Engineering — Spring 2026  
> **Tool category:** Docker  
> **Tool #:** 4

---

## 1. What is this tool?

**Minikube** is a tool that runs a single-node Kubernetes cluster on your local machine inside a Docker container. It gives you the full Kubernetes API — deployments, services, health probes, rolling updates, and auto-scaling — without needing a cloud provider. It is the standard way to learn and develop for Kubernetes locally.

---

## 2. Prerequisites

| Requirement | Minimum version |
|---|---|
| OS | Windows 10 / macOS 12 / Ubuntu 20.04 (64-bit) |
| Docker Desktop | 24.x (must be running) |
| Minikube | 1.33+ |
| kubectl | 1.29+ |
| Free RAM | 4 GB |

---

## 3. Installation

### 3a. Install Minikube

**Windows:**
```bash
winget install Kubernetes.minikube
winget install Kubernetes.kubectl
```

**macOS:**
```bash
brew install minikube kubectl
```

**Linux / WSL2 Ubuntu:**
```bash
curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
sudo install minikube-linux-amd64 /usr/local/bin/minikube
rm minikube-linux-amd64
```

### 3b. Clone this repository

```bash
git clone https://github.com/<your-username>/YZV322E_Ind_Project.git
cd YZV322E_Ind_Project
```

### 3c. Start Minikube

```bash
minikube start --driver=docker
```

### 3d. Point your shell to Minikube's Docker daemon

**Linux / macOS / WSL2:**
```bash
eval $(minikube docker-env)
```

**PowerShell:**
```powershell
& minikube -p minikube docker-env --shell powershell | Invoke-Expression
```

> Run this command in every new terminal session before building images.

### 3e. Fix Docker credentials (WSL2 only — one time)

```bash
sed -i '/"credsStore"/d' ~/.docker/config.json
```

### 3f. Build the application image

```bash
docker build -t etl-dashboard:latest .
```

---

## 4. Running the example

```bash
kubectl apply -f k8s/
kubectl rollout status deployment/etl-dashboard
```

Get the URL and open it in your browser:

```bash
minikube service etl-dashboard-service --url
```

---

## 5. Kubernetes Feature Demos

### Demo 1 — Load Balancing (Scaling)

Scale to 3 replicas and watch Kubernetes distribute traffic:

```bash
kubectl scale deployment etl-dashboard --replicas=3
kubectl get pods
```

Enable **Auto-refresh** on the dashboard (button in the bottom-right). The **Pod Name** field changes with every refresh — each request is served by a different pod.

---

### Demo 2 — Self-Healing

Open the dashboard and click **⚠ Crash this Pod** twice (first click arms it, second click confirms).

Watch Kubernetes detect the failure and restart the pod automatically:

```bash
kubectl get pods -w
```

Expected output:
```
NAME                             READY   STATUS    RESTARTS       AGE
etl-dashboard-xxx-aaa            1/1     Running   0              4m56s
etl-dashboard-xxx-aaa            0/1     Error     0              5m4s
etl-dashboard-xxx-aaa            0/1     Running   1 (2s ago)     5m5s
etl-dashboard-xxx-aaa            1/1     Running   1 (3s ago)     5m6s
```

The dashboard stays reachable through the other running replicas the entire time.

---

### Demo 3 — Rolling Update (Zero Downtime)

Open `k8s/deployment.yaml` and change:

```yaml
- name: APP_VERSION
  value: "v1"
```

to:

```yaml
- name: APP_VERSION
  value: "v2"
```

Apply the change:

```bash
kubectl apply -f k8s/
kubectl rollout status deployment/etl-dashboard
```

Watch pods update one by one:

```bash
kubectl get pods -w
```

The dashboard accent color and version badge switch from **blue / v1** to **green / v2** with no downtime. To roll back:

```bash
kubectl rollout undo deployment/etl-dashboard
```

---

## 6. Useful kubectl commands

```bash
kubectl get pods                                      # list pods
kubectl get pods -w                                   # watch pod changes in real time
kubectl get services                                  # list services
kubectl describe pod <pod-name>                       # full pod details
kubectl logs <pod-name>                               # pod logs
kubectl scale deployment etl-dashboard --replicas=3  # scale up/down
kubectl rollout undo deployment/etl-dashboard         # roll back to previous version
```

---

## 7. Expected output

### After `kubectl rollout status`

```
Waiting for deployment "etl-dashboard" rollout to finish: 1 of 2 updated replicas are available...
deployment "etl-dashboard" successfully rolled out
```

### After `kubectl get pods`

```
NAME                              READY   STATUS    RESTARTS   AGE
etl-dashboard-6d9f7b8c4d-k2xpq   1/1     Running   0          2m
etl-dashboard-6d9f7b8c4d-tn7lw   1/1     Running   0          2m
```

### After `curl .../health`

```json
{"pod": "etl-dashboard-6d9f7b8c4d-k2xpq", "status": "ok", "version": "v1"}
```

### After `curl .../metrics`

```json
{
  "completed": 2,
  "pending": 1,
  "pipelines": 5,
  "pod": "etl-dashboard-6d9f7b8c4d-k2xpq",
  "running": 2,
  "uptime_seconds": 142,
  "version": "v1"
}
```

---

## 8. Cleanup

```bash
kubectl delete -f k8s/
minikube stop
```

---

## 9. Repository structure

```
YZV322E_Ind_Project/
├── Dockerfile
├── .dockerignore
├── README.md
├── ai_usage.md
├── app/
│   ├── app.py                  # Flask app with /health, /metrics, /crash endpoints
│   ├── requirements.txt
│   └── templates/
│       └── index.html          # Dashboard UI (version-aware styling)
├── k8s/
│   ├── deployment.yaml         # 2 replicas, resource limits, rolling update strategy
│   └── service.yaml            # NodePort service
└── scripts/
    ├── deploy.sh
    └── cleanup.sh
```

---

## 10. AI usage disclosure

See [ai_usage.md](ai_usage.md).
