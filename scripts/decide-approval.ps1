<#
.SYNOPSIS  Approve or deny a pending MFA reset.
.EXAMPLE   .\scripts\decide-approval.ps1 -TicketId okta-demo-1 -Approver david -Decision approve
#>
param(
    [Parameter(Mandatory)][string]$TicketId,
    [Parameter(Mandatory)][string]$Approver,
    [Parameter(Mandatory)][ValidateSet("approve", "deny")][string]$Decision
)
. (Join-Path $PSScriptRoot "_cloud.ps1")

$ep = Get-CloudEndpoint
Invoke-CloudPost "$($ep.Base)/approvals/$TicketId/decision?code=$($ep.Key)" @{ approver = $Approver; decision = $Decision }
