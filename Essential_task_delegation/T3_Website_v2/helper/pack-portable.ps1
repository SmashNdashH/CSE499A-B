<#
.SYNOPSIS
  Package the lightweight portable helper zip (code, config, launcher, and model manifest; no weights).

.DESCRIPTION
  Produces a small zip containing only the helper server code, start-helper.cmd, get-models.ps1,
  models.manifest.json, config.json, and README.md. Model weights stay out of the zip and are fetched
  once via get-models.ps1 (or copied from USB).

.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File .\pack-portable.ps1 -OutZip .\aftermap-helper-portable.zip
#>
param(
    [string]$OutZip = (Join-Path $PSScriptRoot "aftermap-helper-portable.zip")
)

$ErrorActionPreference = "Stop"

$include = @(
    "helper.py",
    "ftg.py",
    "tiling.py",
    "report_job.py",
    "config.json",
    "start-helper.cmd",
    "get-models.ps1",
    "models.manifest.json",
    "check_grading.py",
    "README.md"
)

$stage = Join-Path ([System.IO.Path]::GetTempPath()) ("aftermap_pack_" + [Guid]::NewGuid().ToString("N").Substring(0, 8))
New-Item -ItemType Directory -Force -Path $stage | Out-Null

try {
    foreach ($name in $include) {
        $src = Join-Path $PSScriptRoot $name
        if (-not (Test-Path $src)) {
            throw "Required portable helper file missing: $src"
        }
        Copy-Item -Path $src -Destination (Join-Path $stage $name)
    }
    if (Test-Path $OutZip) { Remove-Item -Force $OutZip }
    Compress-Archive -Path (Join-Path $stage "*") -DestinationPath $OutZip -CompressionLevel Optimal
    $bytes = (Get-Item $OutZip).Length
    Write-Host "Created portable helper pack: $OutZip ($bytes bytes, $($include.Count) files, no model weights)."
} finally {
    Remove-Item -Recurse -Force $stage -ErrorAction SilentlyContinue
}
