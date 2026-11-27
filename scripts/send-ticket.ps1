<#
.SYNOPSIS  Sends one sample ticket (by its id, e.g. T01) to the deployed agent.
.EXAMPLE   .\scripts\send-ticket.ps1 -Id T01 -TicketId okta-demo-1
#>
param(
    [Parameter(Mandatory)][string]$Id,
    [string]$TicketId = ("demo-{0}-{1}" -f $Id, (Get-Date -Format "HHmmss")),
    [string]$File = (Join-Path $PSScriptRoot "..\sample-tickets\tickets.json")
)
. (Join-Path $PSScriptRoot "_cloud.ps1")

$t = (Get-Content $File -Raw -Encoding UTF8 | ConvertFrom-Json) | Where-Object { $_.id -eq $Id }
if (-not $t) { throw "No sample ticket with id $Id" }

$ep = Get-CloudEndpoint
$r = Invoke-CloudPost "$($ep.Base)/tickets?code=$($ep.Key)" @{
    ticket_id = $TicketId; requester_email = $t.requester_email; subject = $t.subject; description = $t.description
}
"Ticket id: $TicketId"
if ($r.action_result) {
    "Triage : {0} / {1} / {2} (confidence {3})" -f $r.triage.category, $r.triage.urgency, $r.triage.recommended_action, $r.triage.confidence
    "Router : {0} -> {1}  [{2}]" -f $r.action_result.requested_action, $r.action_result.executed_action, $r.action_result.status
    "Reason : $($r.action_result.reason)"
} else { $r }
