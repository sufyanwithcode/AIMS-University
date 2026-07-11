# Deployment Guide

Step-by-step instructions for both deployment paths, plus production HTTPS and hardening.

## Prerequisites

| Tool | Local path | AWS path |
|------|-----------|----------|
| Docker + Compose v2 | ✅ | — |
| Ansible ≥ 2.14 | for remote host | — |
| Terraform ≥ 1.5 | — | ✅ |
| AWS CLI (configured) | — | ✅ |
| kubectl (+ a cluster) | for K8s | for EKS |

---

## Path 1 — AWS (Terraform)

1. Configure credentials: `aws configure`
2. (Optional) copy `terraform/terraform.tfvars.example` → `terraform.tfvars` and edit
   the region, instance type, and **lock `ssh_ingress_cidr` to your IP**.
3. Deploy:
   ```bash
   ./scripts/deploy-aws.sh
   ```
4. Terraform prints `portal_url`. Wait ~2 min for the instance to pull and start the
   container, then open it.
5. Tear down when done: `cd terraform && terraform destroy`.

### Managed Kubernetes (EKS) alternative
Create an EKS cluster (via `eksctl` or a Terraform EKS module), point `kubectl` at it,
then `kubectl apply -f kubernetes/`. The Deployment already references
`ghcr.io/sufyanwithcode/aims-university-portal` published by CI.

---

## Path 2 — Local Linux network

### Option A — Docker Compose (fastest)
```bash
./scripts/deploy-local.sh
```
Brings up two app replicas + Nginx (LB + HTTPS) + Prometheus + Grafana.

### Option B — Ansible onto a Linux host
1. Edit `ansible/inventory.ini` — set `ansible_host` and `ansible_user` for your box.
2. Run:
   ```bash
   cd ansible
   ansible-playbook playbook.yml -K
   ```
   This installs Docker, configures the **UFW firewall** (allows 22/80/443, denies the
   rest), clones the repo, generates a TLS cert, and starts the stack.

### Optional — Zabbix
```bash
docker compose -f monitoring/zabbix/docker-compose.zabbix.yml up -d
# UI: http://localhost:8081  (Admin / zabbix)
```

---

## Production HTTPS with Let's Encrypt

The local stack uses a self-signed certificate. For a real domain:

**On a VM with Nginx (Path 2 in production):**
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d aims.yourdomain.edu
```
Certbot obtains a trusted certificate and auto-configures renewal.

**On Kubernetes:** install `cert-manager` and `ingress-nginx`, create a
`ClusterIssuer` named `letsencrypt-prod`, and apply `kubernetes/04-ingress.yaml`
(already annotated for it). Replace `aims.example.edu` with your domain.

---

## Firewall (UFW) quick reference

```bash
sudo ufw status verbose          # see rules
sudo ufw allow 443/tcp           # open a port
sudo ufw deny 3000/tcp           # close Grafana to the public in prod
sudo ufw enable                  # turn it on
```

---

## Hardening checklist before real use

- Replace the demo portal auth with a real identity provider (OIDC/SAML).
- Replace sample `STUDENTS` records; never commit real personal/passport data.
- Set a strong `SECRET_KEY` (env var / K8s Secret), not the placeholder.
- Restrict Prometheus (9090) and Grafana (3000) — don't expose them publicly.
- Lock `ssh_ingress_cidr` to your IP in Terraform.
- Change the default Grafana admin password on first login.
- Use a real container registry with image scanning; pin image digests.
```
