<#
.SYNOPSIS  Approve or deny a pending MFA reset, as the user you are signed in to az with.
.DESCRIPTION
  Gets an Entra access token for the approver API and sends it with the decision. The service reads
  your identity from the token, so there is no name to type, and it refuses anyone without the
  Approver role. Use -Approver only if the Function App is still in the legacy APPROVER_AUTH=body mode.
.EXAMPLE   .\scripts\decide-approval.ps1 -TicketId demo-okta-1 -Decision approve
#>
param(
    [Parameter(Mandatory)][string]$TicketId,
    [Parameter(Mandatory)][ValidateSet("approve", "deny")][string]$Decision,
    [string]$Approver
)
. (Join-Path $PSScriptRoot "_cloud.ps1")

$ep = Get-CloudEndpoint
$url = "$($ep.Base)/approvals/$TicketId/decision?code=$($ep.Key)"
$body = @{ decision = $Decision }

if ($Approver) {
    # Legacy lab mode: the name is trusted by the service. No token is sent.
    $body.approver = $Approver
    Invoke-CloudPost $url $body
}
else {
    $token = Get-ApproverToken
    Invoke-CloudPost $url $body @{ Authorization = "Bearer $token" }
}
