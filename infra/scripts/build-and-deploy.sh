#!/usr/bin/env bash
#
# Phase 2 of the deployment: build the application images from the app repo,
# push them to the ACR created by Terraform, and let Terraform roll them out
# (image + the right container command) to the Container Apps.
#
# Why two phases? On the first `terraform apply` the ACR is empty, so the apps
# boot from a public placeholder image with no custom command. This script then
# builds the real images and re-applies Terraform with the image variables set,
# so each app gets its real image AND its correct command in one consistent step.
#
# App repo layout (https://github.com/frdeange/MAFExampleHolidaysApp):
#   backend/   -> app-backend  (FastAPI, command: uvicorn api:app ... :9000)
#   frontend/  -> app-frontend (Vite dev server :5173)
#   mcps/      -> app-mcp       (ONE shared image; each MCP app picks its server
#                                via the container command set by Terraform)
#
# Usage:
#   ./build-and-deploy.sh /path/to/MAFExampleHolidaysApp [image_tag]
#
# Requirements: az CLI (logged in), terraform.
set -euo pipefail

APP_DIR="${1:?Usage: build-and-deploy.sh <app_repo_dir> [tag]}"
TAG="${2:-latest}"
INFRA_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [[ ! -d "$APP_DIR/backend" || ! -d "$APP_DIR/frontend" || ! -d "$APP_DIR/mcps" ]]; then
  echo "ERROR: '$APP_DIR' does not look like the MAFExampleHolidaysApp repo (expected backend/, frontend/, mcps/)." >&2
  exit 1
fi

echo "==> Reading ACR name from Terraform outputs"
ACR_NAME="$(terraform -chdir="$INFRA_DIR" output -raw acr_name)"

build() {
  local repo="$1" context="$2"
  echo "==> Building $repo:$TAG from $APP_DIR/$context"
  az acr build --registry "$ACR_NAME" --image "$repo:$TAG" "$APP_DIR/$context"
}

# One image per build context. The three MCP servers share the single app-mcp image.
build "app-backend"  "backend"
build "app-frontend" "frontend"
build "app-mcp"      "mcps"

echo "==> Rolling out the real images via Terraform"
terraform -chdir="$INFRA_DIR" apply -auto-approve \
  -var "backend_image=app-backend:$TAG" \
  -var "frontend_image=app-frontend:$TAG" \
  -var "mcp_image=app-mcp:$TAG"

echo "==> Done."
echo "    Frontend: $(terraform -chdir="$INFRA_DIR" output -raw frontend_url)"
echo "    Backend : $(terraform -chdir="$INFRA_DIR" output -raw backend_url)"
