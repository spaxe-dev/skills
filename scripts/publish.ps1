#!/usr/bin/env powershell
<#
  Create the private GitHub repo and push this library.

  Requires an authenticated GitHub CLI:
    gh auth login -h github.com

  Usage:
    powershell -ExecutionPolicy Bypass -File scripts\publish.ps1
    powershell -ExecutionPolicy Bypass -File scripts\publish.ps1 -Name my-skills -Public
#>
param(
  sstring]$Name = "opencode-skill-arsenal",
  sstring]$Description = "Curated, security-reviewed agent skills for OpenCode: 3D, frontend, backend, career and engineering practice",
  sswitch]$Public
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $repoRoot

# locate gh (winget installs to Program Files and does not refresh PATH in this process)
$gh = (Get-Command gh -ErrorAction SilentlyContinue).Source
if (-not $gh) {
  $candidate = "C:\Program Files\GitHub CLI\gh.exe"
  if (Test-Path $candidate) { $gh = $candidate } else { throw "GitHub CLI not found. Install it: winget install --id GitHub.cli" }
}

& $gh auth status 2>&1 | Out-Host
if ($LASTEXITCODE -ne 0) { throw "Not authenticated. Run: gh auth login -h github.com" }

$owner = (& $gh api user --jq .login).Trim()
Write-Host "Authenticated as: $owner"

$visibility = if ($Public) { "--public" } else { "--private" }

# create only if it does not exist yet (gh writes to stderr on 404, which trips Stop mode)
$exists = $false
try {
  & $gh repo view "$owner/$Name" --json name 1>$null 2>$null
  $exists = ($LASTEXITCODE -eq 0)
} catch {
  $exists = $false
}

if (-not $exists) {
  Write-Host "Creating $owner/$Name ($($visibility.TrimStart('-'))))..."
  & $gh repo create "$Name" $visibility --description $Description --source . --remote origin --disable-wiki
  if ($LASTEXITCODE -ne 0) { throw "gh repo create failed" }
} else {
  Write-Host "Repository already exists; ensuring remote..."
  $remotes = (& git remote) -split "`n"
  if ($remotes -notcontains "origin") {
    & git remote add origin "https://github.com/$owner/$Name.git"
  }
}

if (-not (Test-Path .git)) { throw "Not a git repository: $repoRoot" }

$branch = (& git rev-parse --abbrev-ref HEAD).Trim()
if ($branch -eq "HEAD") { & git checkout -b main; $branch = "main" }

& git add -A
& git -c user.name="$owner" -c user.email="$owner@users.noreply.github.com" commit -m "Update skill library" 2>$null | Out-Null

& git push -u origin $branch
if ($LASTEXITCODE -ne 0) { throw "Push failed" }

Write-Host ""
Write-Host "Pushed: https://github.com/$owner/$Name" -ForegroundColor Green
Write-Host "Repo visibility: $(if ($Public) { 'public' } else { 'private' })"
