<#
Exports the `tickets` and `ticketevents` tables to dashboard\data\sample-data.js
using your Azure CLI login (needs Storage Table Data Contributor/Reader on the account).
Usage:  .\scripts\export-dashboard-data.ps1 [-Days 7]
#>
param(
  [string]$Account = "staisupportezlyci",
  [int]$Days = 7
)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$out  = Join-Path $root "data\sample-data.js"
if (-not (Test-Path (Split-Path $out))) { New-Item -ItemType Directory -Path (Split-Path $out) | Out-Null }

$cutoff = (Get-Date).ToUniversalTime().AddDays(-$Days).ToString("yyyyMMdd")
function Get-Rows($table, $filter) {
  $args2 = @("storage","entity","query","--account-name",$Account,"--table-name",$table,"--auth-mode","login","-o","json")
  if ($filter) { $args2 += @("--filter",$filter) }
  $json = (az @args2) -join "`n"; $json = $json -creplace '"Timestamp"\s*:', '"_SysTimestamp":'
  if ($LASTEXITCODE -ne 0) { throw "az query failed for $table" }
  ($json | ConvertFrom-Json).items
}

$tickets = @(Get-Rows "tickets" "PartitionKey ge '$cutoff'")
Write-Host "tickets: $($tickets.Count)"
$ids = $tickets | ForEach-Object { $_.RowKey }
$events = @(Get-Rows "ticketevents" $null | Where-Object { $ids -contains $_.PartitionKey })
Write-Host "events:  $($events.Count)"

$clean = { param($r) $o = [ordered]@{}; $r.PSObject.Properties | Where-Object { $_.Name -notin "etag","_SysTimestamp" } | ForEach-Object { $o[$_.Name] = $_.Value }; $o }
$payload = [ordered]@{
  generated = "export " + (Get-Date).ToUniversalTime().ToString("s") + "Z"
  tickets   = @($tickets | Sort-Object received_at -Descending | ForEach-Object { & $clean $_ })
  events    = @($events  | Sort-Object PartitionKey, RowKey   | ForEach-Object { & $clean $_ })
}
$js = "window.DASHBOARD_DATA = " + ($payload | ConvertTo-Json -Depth 6) + ";`n"
[System.IO.File]::WriteAllText($out, $js, (New-Object System.Text.UTF8Encoding($false)))
Write-Host "Wrote $out"

