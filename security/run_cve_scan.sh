#!/usr/bin/env bash
# Run Trivy CVE scan and generate a CycloneDX SBOM for a target Docker image.
# Uses the official aquasec/trivy container so no local Trivy install is required.

set -euo pipefail

TARGET_IMAGE="${1:-nginx:1.27-alpine}"
OUT_DIR="reports"
SAFE_NAME="$(echo "${TARGET_IMAGE}" | tr '/:' '__')"

mkdir -p "${OUT_DIR}"

echo "=== Trivy CVE Scan: ${TARGET_IMAGE} ==="
docker run --rm \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v "${PWD}/${OUT_DIR}:/reports" \
  aquasec/trivy:0.58.1 image \
  --severity HIGH,CRITICAL \
  --format table \
  "${TARGET_IMAGE}"

echo "=== Saving JSON CVE Report ==="
docker run --rm \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v "${PWD}/${OUT_DIR}:/reports" \
  aquasec/trivy:0.58.1 image \
  --severity LOW,MEDIUM,HIGH,CRITICAL \
  --format json \
  --output "/reports/${SAFE_NAME}-cve.json" \
  "${TARGET_IMAGE}"

echo "=== Generating CycloneDX SBOM ==="
docker run --rm \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v "${PWD}/${OUT_DIR}:/reports" \
  aquasec/trivy:0.58.1 image \
  --format cyclonedx \
  --output "/reports/${SAFE_NAME}-sbom.json" \
  "${TARGET_IMAGE}"

echo "Done! Reports saved in ${OUT_DIR}/"
