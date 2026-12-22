#!/usr/bin/env powershell
<#
  Verify the library (repo copy or installed copy).

  Checks:
    1. every skill has a SKILL.md
    2. skill IDs are unique, kebab-case, <= 64 chars
    3. every skill has a front-matter name + description
    4. every relative markdown link resolves
    5. no duplicate IDs between categories

  Usage:
    powershell -ExecutionPolicy Bypass -File scripts\verify.ps1
    powershell -ExecutionPolicy Bypass -File scripts\verify.ps1 -Root "$env:USERPROFILE\.config\opencode\skills"
#>
param(
  [string]$Root = (Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path))
)

$ErrorActionPreference = "Stop"
if (-not (Test-Path $Root)) { Write-Error "Root not found: $Root"; exit 2 }

$skills = Get-ChildItem $Root -Recurse -Filter SKILL.md -ErrorAction SilentlyContinue |
          Where-Object { $_.FullName -notmatch '\\node_modules\\|\\\.git\\' }

if (-not $skills) { Write-Error "No SKILL.md found under $Root"; exit 2 }

$errors = @(); $warnings = @()
$ids = @{}

foreach ($s in $skills) {
  $dir = $s.Directory
  $id = $dir.Name
  $rel = $dir.FullName.Replace((Resolve-Path $Root).Path, '').TrimStart('\')

  if ($ids.ContainsKey($id)) { $errors += "duplicate ID '$id' ($rel and $($ids[$id]))" } else { $ids[$id] = $rel }
  if ($id -notmatch '^[a-z0-9]+(-[a-z0-9]+)*$') { $errors += "ID not kebab-case: $id" }
  if ($id.Length -gt 64) { $errors += "ID longer than 64 chars: $id" }

  $text = [System.IO.File]::ReadAllText($s.FullName, [Text.Encoding]::UTF8)
  if ($text -notmatch '(?m)^name\s*:')        { $errors += "missing front-matter name: $id" }
  if ($text -notmatch '(?m)^description\s*:\s*\S') { $errors += "missing front-matter description: $id" }

  if ($text.Contains([string][char]0xFFFD)) { $warnings += "replacement character (encoding damage): $id" }

  foreach ($m in [regex]::Matches($text, '\]\((?<p>[^)#:]+\.(?:md|txt|json|csv|py|js|ts|sh|ps1|yaml|svg|png))\)')) {
    $link = $m.Groups['p'].Value
    if ($link -match '^(https?:|mailto:|/|#)') { continue }
    $resolved = [System.IO.Path]::GetFullPath((Join-Path $dir.FullName $link))
    if (-not (Test-Path $resolved)) { $errors += "broken link in ${id}: $link" }
  }
}

$byCategory = Get-ChildItem $Root -Directory | Where-Object { $_.Name -in @("3d","frontend","backend","resume-career","engineering-practices","video","unslop","pstack") }
Write-Host "Root      : $Root"
Write-Host "Skills    : $($skills.Count)"
Write-Host "Unique IDs: $($ids.Count)"
foreach ($c in $byCategory) { Write-Host ("  {0,-24} {1}" -f $c.Name, (Get-ChildItem $c.FullName -Directory | Measure-Object).Count) }
$size = (Get-ChildItem $Root -Recurse -File | Measure-Object Length -Sum).Sum
Write-Host ("Size      : {0:N1} MB in {1} files" -f ($size/1MB), (Get-ChildItem $Root -Recurse -File).Count)

if ($warnings.Count) {
  Write-Host ""
  Write-Host "Warnings ($($warnings.Count)):" -ForegroundColor Yellow
  $warnings | Select-Object -First 20 | ForEach-Object { Write-Host "  - $_" }
}

if ($errors.Count) {
  Write-Host ""
  Write-Host "ERRORS ($($errors.Count)):" -ForegroundColor Red
  $errors | Select-Object -First 40 | ForEach-Object { Write-Host "  - $_" }
  exit 1
}

Write-Host ""
Write-Host "PASS - all structural checks succeeded." -ForegroundColor Green
exit 0
