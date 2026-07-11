# AIMS University — Full DevOps Deployment

A complete, end-to-end DevOps project built around a real web application: the
**AIMS University** student portal (a Flask app). It ships with **two independent
deployment paths** and a full tooling chain — containers, orchestration, CI/CD,
configuration management, infrastructure-as-code, and monitoring.

> Student project. All content is original; **sample** student records are used —
> replace them with your own data source before any real use.

---

## Tooling covered

| Area | Tool | Where |
|------|------|-------|
| OS / runtime | **Linux** (Ubuntu) | Ansible, Terraform, Docker base image |
| Containers | **Docker** + Compose | `docker/` |
| Orchestration | **Kubernetes** | `kubernetes/` |
| CI/CD | **GitHub Actions** + **Jenkins** | `.github/workflows/`, `jenkins/` |
| Config management | **Ansible** | `ansible/` |
| Infrastructure as code | **Terraform** (AWS) | `terraform/` |
| Reverse proxy / **Load balancer** | **Nginx** | `nginx/` |
| Firewall (free) | **UFW** | `ansible/playbook.yml` |
| TLS / **HTTPS** | self-signed (local) + Let's Encrypt (prod) | `nginx/`, `kubernetes/04-ingress.yaml` |
| Metrics | **Prometheus** | `monitoring/prometheus/` |
| Dashboards | **Grafana** | `monitoring/grafana/` |
| Infra monitoring | **Zabbix** | `monitoring/zabbix/` |
| Cloud | **AWS** (VPC + EC2 + EIP) | `terraform/` |

---

## Two deployment paths

### Path 1 — Cloud (AWS)
Provision a VPC, subnet, security group and an EC2 instance with Terraform; the
instance pulls the container image (published to GHCR by CI) and runs it.
The same app also runs on **Kubernetes** — apply `kubernetes/` to an EKS cluster
for managed orchestration.

```bash
aws configure                 # set your AWS credentials
./scripts/deploy-aws.sh       # terraform init + apply
```

### Path 2 — Local (your own Linux network)
A self-contained stack on your local machine/LAN: two app replicas behind
**Nginx** acting as a **load balancer** with **HTTPS**, plus Prometheus + Grafana.
Ansible can provision a bare Linux host end-to-end (Docker + **UFW firewall** + deploy).

```bash
# Quick local run (Docker required):
./scripts/deploy-local.sh

# Or provision a remote/local Linux host with Ansible:
cd ansible && ansible-playbook playbook.yml -K
```

---

## Quick start (local, 2 minutes)

```bash
git clone https://github.com/sufyanwithcode/aims-university-devops.git
cd aims-university-devops
./scripts/deploy-local.sh
```

Then open:

- **Portal** — https://localhost (accept the self-signed certificate)
- **Prometheus** — http://localhost:9090
- **Grafana** — http://localhost:3000 (admin / admin)

Demo portal login: student ID `AIMS-2025-001`, password `demo`.

Run the app directly without Docker:

```bash
cd app
pip install -r requirements.txt
python app.py            # http://localhost:8000
```

---

## Kubernetes

```bash
kubectl apply -f kubernetes/
kubectl -n aims get pods,svc,ingress
```

Includes namespace, ConfigMap/Secret, Deployment (3 replicas, health probes,
resource limits, non-root), ClusterIP Service, TLS Ingress (cert-manager +
ingress-nginx), and a HorizontalPodAutoscaler (3→10 pods on CPU).

---

## CI/CD → GitHub

Pushing to `main` runs `.github/workflows/ci-cd.yml`: smoke tests → build image →
publish to `ghcr.io/sufyanwithcode/aims-university-portal`. No extra secrets needed
(uses the built-in `GITHUB_TOKEN`). A Jenkins equivalent lives in `jenkins/Jenkinsfile`.

Push this project to your repo:

```bash
./scripts/push-to-github.sh
```

See **[docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)** for the full step-by-step guide,
production HTTPS with Let's Encrypt, and hardening notes.

---

## Repository layout

```
aims-university-devops/
├── app/                 Flask portal (pages, /health, /metrics) + static assets
├── docker/              Dockerfile + local docker-compose stack
├── nginx/               Load balancer + TLS config + cert generator
├── kubernetes/          Namespace, config, deployment, service, ingress, HPA
├── jenkins/             Jenkins declarative pipeline
├── .github/workflows/   GitHub Actions CI/CD
├── ansible/             Local Linux provisioning (Docker + UFW + deploy)
├── terraform/           AWS infrastructure (VPC + EC2 + EIP)
├── monitoring/          Prometheus, Grafana, Zabbix
├── scripts/             deploy-local / deploy-aws / push-to-github
└── docs/                Deployment guide
```

## Notes on the brief

- **Name:** AIMS University (original content — not copied from any real university site).
- **Identity:** UK-headquartered — Global HQ in London; **22 campuses across 18 countries**
  (including Karachi, DHA). Central contact number 0317-8939754.
- **Programs:** 40 across seven schools (computing, engineering, business, medicine, law,
  sciences, arts) — see the Programs page / `SCHOOLS` in `app/app.py`.
- **Students:** a **sample directory of 1,000 records** generated in `app/app.py` (seeded, so
  it's stable), with server-side search + pagination on the dashboard. Swap in your real source;
  never commit real personal/passport data.
- **Images:** original SVG placeholders. For photos, use free-licensed sources such as
  [Unsplash](https://unsplash.com) or [Pexels](https://pexels.com) and drop them in
  `app/static/img/` — avoid copyrighted images from web searches.
