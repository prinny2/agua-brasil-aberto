# 24/7 Azure Container Apps + Azure Maps Deployment Guide

This folder deploys the **Brazil Open Subsurface Water Atlas (`agua-brasil-aberto`)** as a lightweight, 24/7 HTTPS service on **Azure Container Apps** (`brazilsouth`) with optional **Azure Maps** basemaps proxied server-side — completely isolated from private ResonAnza storage accounts, raw 286.6 GB well-folder mirrors, and internal `Orquestra` infrastructure.

## Why Azure Container Apps + Server-Side Azure Maps Proxy
- **Zero key exposure in GitHub or browsers:** `AZURE_MAPS_KEY` lives strictly in Azure Container App secrets/env vars; `deploy/azure/server.py` proxies `/api/tiles/azure/{dark|satellite|road}/{z}/{x}/{y}.png` cleanly.
- **Zero risk to private archives:** Container copies ONLY allowlisted public files (`index.html`, `docs/`, `data/`, `figures/`, `models/`, `scripts/`).
- **Automatic fallback:** On GitHub Pages (static), the Atlas uses free API-keyless Esri Dark Gray, Satellite, and OpenStreetMap layers automatically. When deployed with `AZURE_MAPS_KEY`, it automatically upgrades the layer switcher with **Azure Maps Dark**, **Azure Maps Satellite**, and **Azure Maps Road**.

## Provision & Deploy (Run Outside Sandbox After Approval)

```bash
# 1. Verify hygiene & reproducibility gates BEFORE deploying
python3 scripts/audit_release.py
python3 scripts/run_all_demos.py

# 2. Create isolated public resource group + Azure Maps Gen2 account
RG="resonanza-open-atlas-rg"
LOC="brazilsouth"
MAPS_NAME="resonanza-open-maps"
ENV="open-atlas-env"
APP="agua-brasil-aberto"

az group create -n "$RG" -l "$LOC"
az maps account create -n "$MAPS_NAME" -g "$RG" --sku G2 --kind Gen2 --accept-terms
MAPS_KEY=$(az maps account keys list -n "$MAPS_NAME" -g "$RG" --query primaryKey -o tsv)

# 3. Deploy 24/7 Container App with server-side Azure Maps key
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
  --max-replicas 3 \
  --secrets "azure-maps-key=$MAPS_KEY" \
  --env-vars "AZURE_MAPS_KEY=secretref:azure-maps-key"
```

*Note: Never run `az` inside a restricted sandbox (it can overwrite local Azure CLI login profiles). Run from your normal logged-in terminal (`! az login` if needed).*
