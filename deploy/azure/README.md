# 24/7 Azure Live Deployment Guide (Public Allowlisted Atlas Only)

This folder deploys the **Brazil Open Subsurface Water Atlas (`agua-brasil-aberto`)** as a lightweight, 24/7 HTTPS web application on **Azure Container Apps** (`brazilsouth`) — completely isolated from private ResonAnza storage accounts, raw 286.6 GB well-folder mirrors, and internal `Orquestra` infrastructure.

## Why Azure Container Apps
- **Zero risk to private archives:** Container copies ONLY allowlisted public files (`index.html`, `docs/`, `data/`, `figures/`, `models/`, `scripts/`).
- **24/7 availability + public-feed monitor:** Serves the interactive Atlas continuously and checks ANP / SGB SIAGAS / ANEEL availability via `/api/status` and `/health`.
- **Predictable low spend:** `0.25 vCPU / 0.5 GiB RAM` (`min-replicas 1`, `max-replicas 3`) in `brazilsouth`.

## Deploy Command (Run Outside Sandbox After Final Approval)

```bash
# 1. Verify hygiene & allowlist gate BEFORE deploying
python3 scripts/audit_release.py
python3 scripts/run_all_demos.py

# 2. Deploy to a dedicated public resource group (never mix with private data groups)
RG="resonanza-open-atlas-rg"
LOC="brazilsouth"
ENV="open-atlas-env"
APP="agua-brasil-aberto"

az group create -n "$RG" -l "$LOC"
az containerapp up \
  --name "$APP" \
  --resource-group "$RG" \
  --location "$LOC" \
  --environment "$ENV" \
  --source . \
  --dockerfile deploy/azure/Dockerfile \
  --ingress external \
  --target-port 8080 \
  --min-replicas 1 \
  --max-replicas 3
```

*Note: Never run `az` inside a restricted sandbox (it can overwrite local Azure CLI login profiles).*
