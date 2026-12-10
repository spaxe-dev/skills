#!/usr/bin/env powershell
<#
  Optional: cap skill descriptions so the advertised skill list costs fewer tokens per step.

  OpenCode sends every advertised skill's ID + name + description on each model step.
  At 88 skills with rich descriptions that is ~9k tokens (prompt-cached after the first
  step, but real if your provider does not cache). This script truncates descriptions
  longer than -MaxChars at the nearest sentence/word boundary.

  Usage:
    powershell -ExecutionPolicy Bypass -File scripts\trim-descriptions.ps1 -DryRun
    powershell -ExecutionPolicy Bypass -File scripts\trim-descriptions.ps1 -MaxChars 220
    powershell -ExecutionPolicy Bypass -File scripts\trim-descriptions.ps1 -Target "$env:USERPROFILE\.config\opencode\skills"

  Trade-off: shorter descriptions trigger less reliably. Trim only what you can afford
  to lose. A better lever for most people is deleting whole categories you do not use.
#>
param(
  [string]$Target = (Join-Path $env:USERPROFILE ".config\opencode\skills"),
  [int]$MaxChars = 220,
  [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$files = Get-ChildItem $Target -Recurse -Filter SKILL.md
$before = 0; $after = 0; $changed = 0

foreach ($f in $files) {
  $text = [System.IO.File]::ReadAllText($f.FullName, [Text.Encoding]::UTF8)
  $m = [regex]::Match($text, '(?ms)^description[ \t]*:[ \t]*(?:[>|][-+0-9]*[ \t]*\r?\n)?(?<d>.*?)(?=\r?\n[a-zA-Z][\w-]*\s*:|\r?\n---)')
  if (-not $m.Success) { continue }
  $desc = ($m.Groups['d'].Value -replace '\s+', ' ').Trim()
  $before += $desc.Length
  if ($desc.Length -le $MaxChars) { $after += $desc.Length; continue }

  $cut = $desc.Substring(0, $MaxChars)
  $stop = [Math]::Max($cut.LastIndexOf('. '), $cut.LastIndexOf('; '))
  if ($stop -lt ($MaxChars * 0.6)) { $stop = $cut.LastIndexOf(' ') }
  if ($stop -lt 1) { $stop = $MaxChars }
  $new = $cut.Substring(0, $stop).TrimEnd(' ', ',', ';', '.') + '.'
  $after += $new.Length

  if (-not $DryRun) {
    $replacement = 'description: ' + $new
    $updated = $text.Substring(0, $m.Index) + $replacement + $text.Substring($m.Index + $m.Length)
    [System.IO.File]::WriteAllText($f.FullName, $updated, (New-Object Text.UTF8Encoding($false)))
  }
  $changed++
  Write-Host ("  {0,-38} {1,4} -> {2,4} chars" -f $f.Directory.Name, $desc.Length, $new.Length)
}

Write-Host ""
Write-Host ("Descriptions over {0} chars: {1}" -f $MaxChars, $changed)
Write-Host ("Total description chars: {0:N0} -> {1:N0}  (~{2:N0} -> ~{3:N0} tokens)" -f $before, $after, ($before/4), ($after/4))
if ($DryRun) { Write-Host "Dry run - nothing written." -ForegroundColor Yellow }
