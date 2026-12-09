<#
.SYNOPSIS
  Download and SHA-256 verify the local helper's model files once while online (Future Work A9).

.DESCRIPTION
  Reads models.manifest.json next to this script, downloads each selected file into -DestDir
  (default: D:\CSE499_laptop_test), checks exact byte size and SHA-256 hash against the manifest,
  and optionally writes a matching config.json so the helper runs completely offline afterwards.

  IMPORTANT LICENCE AND ACCESS NOTES:
  - SAM 3 (facebook/sam3) stays gated under Meta's SAM Licence. This script never mirrors SAM 3.
    Each user must request access on Hugging Face and provide their own read token when prompted
    (or via $env:HF_TOKEN) so huggingface_hub caches facebook/sam3 locally.
  - Qwen2.5-VL-3B-Instruct is under the Qwen Research Licence. Verify its redistribution terms
    before mirroring 3b-c-Q4_K_M.gguf and mmproj-3b-c-f16.gguf in a public repository.

.EXAMPLE
  # Verify files already copied from a USB drive (fully offline, zero network calls):
  powershell -NoProfile -ExecutionPolicy Bypass -File .\get-models.ps1 -DestDir D:\CSE499_laptop_test -VerifyOnly

.EXAMPLE
  # Download all non-gated models and verify SHA-256 hashes (needs internet once):
  powershell -NoProfile -ExecutionPolicy Bypass -File .\get-models.ps1 -DestDir D:\AftermapModels -WriteConfig
#>
param(
    [string]$DestDir = "D:\CSE499_laptop_test",
    [string]$ManifestPath = (Join-Path $PSScriptRoot "models.manifest.json"),
    [string]$HfBaseUrl = "https://huggingface.co",
    [string[]]$Features = @("map", "runtime", "ask", "report"),
    [switch]$VerifyOnly,
    [switch]$IncludeSam3,
    [switch]$WriteConfig
)

$ErrorActionPreference = "Stop"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

if (-not (Test-Path $ManifestPath)) {
    throw "Manifest not found at $ManifestPath"
}

$manifest = Get-Content -Path $ManifestPath -Raw -Encoding UTF8 | ConvertFrom-Json
New-Item -ItemType Directory -Force -Path $DestDir | Out-Null

function Test-ModelHash {
    param([string]$Path, [long]$ExpectedBytes, [string]$ExpectedSha256)
    if (-not (Test-Path $Path)) { return @{ ok = $false; reason = "missing" } }
    $size = (Get-Item $Path).Length
    if ($ExpectedBytes -gt 0 -and $size -ne $ExpectedBytes) {
        return @{ ok = $false; reason = "size mismatch ($size vs $ExpectedBytes bytes)" }
    }
    if ($ExpectedSha256) {
        $actual = (Get-FileHash -Algorithm SHA256 -Path $Path).Hash.ToLowerInvariant()
        if ($actual -ne $ExpectedSha256.ToLowerInvariant()) {
            return @{ ok = $false; reason = "SHA-256 mismatch (got $actual)" }
        }
    }
    return @{ ok = $true; reason = "verified" }
}

$hfToken = $env:HF_TOKEN
$failures = @()
$verifiedCount = 0

Write-Host "Aftermap local helper model setup (manifest v$($manifest.manifest_version))"
Write-Host "Target folder: $DestDir"
if ($VerifyOnly) {
    Write-Host "Mode: VERIFY ONLY (offline, no downloads)"
}
Write-Host ""

foreach ($entry in $manifest.models) {
    if ($Features -notcontains $entry.feature) { continue }

    if ($entry.gated -eq $true) {
        Write-Host "[GATED] $($entry.id) ($($entry.source_repo))" -ForegroundColor Yellow
        Write-Host "        $($entry.licence_note)"
        if ($IncludeSam3 -and -not $VerifyOnly) {
            if (-not $hfToken) {
                $sec = Read-Host "Enter your own Hugging Face read token for facebook/sam3 (hidden; Enter to skip)" -AsSecureString
                if ($sec.Length -gt 0) {
                    $hfToken = [Net.NetworkCredential]::new("", $sec).Password
                }
            }
            if ($hfToken) {
                Write-Host "        Run in your helper Python environment (cse499):"
                Write-Host "        python -c `"from huggingface_hub import snapshot_download; snapshot_download('facebook/sam3')`""
            } else {
                Write-Host "        Skipped SAM 3 download (no token entered)."
            }
        } else {
            Write-Host "        Skipped automatic download (pass -IncludeSam3 or fetch with your own HF token)."
        }
        continue
    }

    $destPath = Join-Path $DestDir $entry.target_relpath
    $destParent = Split-Path -Parent $destPath
    New-Item -ItemType Directory -Force -Path $destParent | Out-Null

    if ($entry.licence_check_required -eq $true) {
        Write-Host "[NOTE]  $($entry.id): $($entry.licence_note)" -ForegroundColor Cyan
    }

    $check = Test-ModelHash -Path $destPath -ExpectedBytes $entry.bytes -ExpectedSha256 $entry.sha256
    if ($check.ok) {
        Write-Host "[OK]    $($entry.id): already present and SHA-256 verified ($destPath)" -ForegroundColor Green
        $verifiedCount++
        continue
    }

    if ($VerifyOnly) {
        Write-Host "[FAIL]  $($entry.id): $($check.reason) ($destPath)" -ForegroundColor Red
        $failures += "$($entry.id): $($check.reason)"
        continue
    }

    # Resolve download URL
    $url = $null
    if ($entry.url) {
        $url = $entry.url
    } elseif ($entry.source_repo -and $entry.source_path) {
        $url = "$HfBaseUrl/$($entry.source_repo)/resolve/main/$($entry.source_path)"
    }
    if (-not $url) {
        Write-Host "[SKIP]  $($entry.id): no download URL configured in manifest" -ForegroundColor Yellow
        $failures += "$($entry.id): no download URL"
        continue
    }

    Write-Host "[GET]   $($entry.id) -> $destPath"
    $tmpPath = "$destPath.part"
    $headers = @{}
    if ($hfToken -and $url.StartsWith($HfBaseUrl)) {
        $headers["Authorization"] = "Bearer $hfToken"
    }
    try {
        Invoke-WebRequest -Uri $url -OutFile $tmpPath -Headers $headers -UseBasicParsing
        Move-Item -Force -Path $tmpPath -Destination $destPath
    } catch {
        if (Test-Path $tmpPath) { Remove-Item -Force $tmpPath -ErrorAction SilentlyContinue }
        Write-Host "[FAIL]  $($entry.id): download error: $($_.Exception.Message)" -ForegroundColor Red
        $failures += "$($entry.id): download failed"
        continue
    }

    $postCheck = Test-ModelHash -Path $destPath -ExpectedBytes $entry.bytes -ExpectedSha256 $entry.sha256
    if ($postCheck.ok) {
        Write-Host "[OK]    $($entry.id): downloaded and SHA-256 verified" -ForegroundColor Green
        $verifiedCount++
        if ($entry.extract_to) {
            $extractDir = Join-Path $DestDir $entry.extract_to
            New-Item -ItemType Directory -Force -Path $extractDir | Out-Null
            Expand-Archive -Path $destPath -DestinationPath $extractDir -Force
            Write-Host "        Extracted runtime archive into $extractDir"
        }
    } else {
        Write-Host "[FAIL]  $($entry.id): $($postCheck.reason); removing corrupt download" -ForegroundColor Red
        Remove-Item -Force $destPath -ErrorAction SilentlyContinue
        $failures += "$($entry.id): $($postCheck.reason)"
    }
}

if ($WriteConfig) {
    $normRoot = ($DestDir -replace "\\", "/").TrimEnd("/")
    $cfgPath = Join-Path $PSScriptRoot "config.json"
    $cfg = Get-Content -Path $cfgPath -Raw -Encoding UTF8 | ConvertFrom-Json
    $cfg.models.grader_42 = "$normRoot/t3-helper-models/grader_step9_seed42.pth"
    $cfg.models.grader_43 = "$normRoot/t3-helper-models/grader_step9_seed43.pth"
    $cfg.models.grader_44 = "$normRoot/t3-helper-models/grader_step9_seed44.pth"
    $cfg.models.calibration = "$normRoot/t3-helper-models/calibration_step9.json"
    $cfg.models.llama_server = "$normRoot/llama.cpp-b12237/bin/llama-server.exe"
    $cfg.models."3b_language" = "$normRoot/gguf/3b-c-Q4_K_M.gguf"
    $cfg.models."3b_image" = "$normRoot/gguf/mmproj-3b-c-f16.gguf"
    $cfg.models."7b_language" = "$normRoot/gguf/7b-l0s2-Q4_K_M.gguf"
    $cfg.models."7b_image" = "$normRoot/gguf/mmproj-7b-l0s2-f16.gguf"
    $cfg.report_flow.flow_python = "$normRoot/flow-venv/Scripts/python.exe"
    $cfg | ConvertTo-Json -Depth 6 | Set-Content -Path $cfgPath -Encoding UTF8
    Write-Host "`nUpdated $cfgPath to point to $normRoot"
}

Write-Host "`nSummary: $verifiedCount verified, $($failures.Count) missing/failed."
if ($failures.Count -gt 0) {
    foreach ($f in $failures) { Write-Host "  - $f" -ForegroundColor Red }
    exit 1
}
Write-Host "All selected non-gated files verified. You can now run start-helper.cmd completely offline."
