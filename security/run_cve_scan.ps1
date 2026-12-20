param(
    [string]$TargetImage = "nginx:1.27-alpine"
)

$ErrorActionPreference = "Stop"
$OutDir = Join-Path $PSScriptRoot "..\reports"
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$OutDirResolved = (Resolve-Path $OutDir).Path
$SafeName = $TargetImage -replace '[/:]', '_'

Write-Host "=== Trivy CVE Scan: $TargetImage ===" -ForegroundColor Cyan
docker run --rm `
    -v /var/run/docker.sock:/var/run/docker.sock:ro `
    aquasec/trivy:0.58.1 image `
    --severity HIGH,CRITICAL `
    --format table `
    $TargetImage

Write-Host "`n=== Saving JSON CVE Report ===" -ForegroundColor Cyan
docker run --rm `
    -v /var/run/docker.sock:/var/run/docker.sock:ro `
    -v "${OutDirResolved}:/reports" `
    aquasec/trivy:0.58.1 image `
    --severity LOW,MEDIUM,HIGH,CRITICAL `
    --format json `
    --output "/reports/${SafeName}-cve.json" `
    $TargetImage

Write-Host "`n=== Generating CycloneDX SBOM ===" -ForegroundColor Cyan
docker run --rm `
    -v /var/run/docker.sock:/var/run/docker.sock:ro `
    -v "${OutDirResolved}:/reports" `
    aquasec/trivy:0.58.1 image `
    --format cyclonedx `
    --output "/reports/${SafeName}-sbom.json" `
    $TargetImage

Write-Host "`nDone! Reports saved in $OutDirResolved" -ForegroundColor Green
