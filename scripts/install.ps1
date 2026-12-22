#!/usr/bin/env powershell
<#
  Install this library into OpenCode's global skill directory.

  - Target: $env:USERPROFILE\.config\opencode\skills  (override with -Target)
  - Never overwrites an existing skill ID; reports conflicts instead.
  - Copies only; nothing inside a skill is executed.

  Usage:
    powershell -ExecutionPolicy Bypass -File scripts\install.ps1
    powershell -ExecutionPolicy Bypass -File scripts\install.ps1 -Target D:\my-skills -WhatIf
#>
param(
  [string]$Target = (Join-Path $env:USERPROFILE ".config\opencode\skills"),
  [switch]$WhatIf
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$categories = @("3d", "frontend", "backend", "resume-career", "engineering-practices", "video", "unslop", "pstack")

Write-Host "Source : $repoRoot"
Write-Host "Target : $Target"
if ($WhatIf) { Write-Host "Mode   : dry run" -ForegroundColor Yellow }

if (-not (Test-Path $Target)) {
  if ($WhatIf) { Write-Host "Would create $Target" }
  else { New-Item -ItemType Directory -Force -Path $Target | Out-Null }
}

$installed = 0; $skipped = @(); $failed = @()

foreach ($category in $categories) {
  $srcCategory = Join-Path $repoRoot $category
  if (-not (Test-Path $srcCategory)) { continue }
  foreach ($skill in Get-ChildItem $srcCategory -Directory) {
    $dest = Join-Path (Join-Path $Target $category) $skill.Name
    if (Test-Path (Join-Path $dest "SKILL.md")) { $skipped += $skill.Name; continue }
    if ($WhatIf) { Write-Host "  would install $category/$($skill.Name)"; $installed++; continue }
    try {
      New-Item -ItemType Directory -Force -Path (Join-Path $Target $category) | Out-Null
      Copy-Item $skill.FullName $dest -Recurse -Force
      $installed++
    } catch {
      $failed += "$($skill.Name): $($_.Exception.Message)"
    }
  }
}

Write-Host ""
Write-Host "Installed : $installed"
if ($skipped.Count) { Write-Host "Skipped   : $($skipped.Count) (ID already exists)" -ForegroundColor Yellow; $skipped | ForEach-Object { Write-Host "  - $_" } }
if ($failed.Count)  { Write-Host "Failed    : $($failed.Count)" -ForegroundColor Red; $failed | ForEach-Object { Write-Host "  - $_" } }

if (-not $WhatIf) {
  Write-Host ""
  Write-Host "OpenCode discovers skills from this directory automatically; config reloads live."
  Write-Host "Verify with: powershell -ExecutionPolicy Bypass -File scripts\verify.ps1"
  Write-Host "Invoke a skill explicitly with @skill-id (the directory name)."
}
