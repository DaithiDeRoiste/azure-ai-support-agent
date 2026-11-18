param(
    [string]$Url  = "http://localhost:7071/api/tickets",
    [string]$File = (Join-Path $PSScriptRoot "..\sample-tickets\tickets.json")
)

function Match($actual, $expected) { ($null -eq $expected) -or ($actual -eq $expected) }

$tickets = Get-Content $File -Raw | ConvertFrom-Json
$runId = Get-Date -Format "yyyyMMddHHmmss"

$rows = foreach ($t in $tickets) {
    $body = @{
        ticket_id       = "$runId-$($t.id)"
        requester_email = $t.requester_email
        subject         = $t.subject
        description     = $t.description
    } | ConvertTo-Json

    $from = $t.requester_email.Split("@")[0]
    try {
        $r  = Invoke-RestMethod -Method Post -Uri $Url -ContentType "application/json" -Body $body
        $tr = $r.triage
        $ar = $r.action_result
        [pscustomobject]@{
            Id       = $t.id
            From     = $from
            Cat      = $tr.category
            Urg      = $tr.urgency
            Triage   = $tr.recommended_action
            Exec     = $ar.executed_action
            Status   = $ar.status
            TriageOK = ((Match $tr.category $t.expected_category) -and (Match $tr.urgency $t.expected_urgency) -and (Match $tr.recommended_action $t.expected_action))
            RouteOK  = ((Match $ar.executed_action $t.expected_executed) -and (Match $ar.status $t.expected_status))
        }
    }
    catch {
        [pscustomobject]@{ Id = $t.id; From = $from; Cat = "ERROR"; Urg = ""; Triage = $_.Exception.Message; Exec = ""; Status = ""; TriageOK = $false; RouteOK = $false }
    }
}

$rows | Format-Table -AutoSize

$n = @($rows).Count
"Triage matches: {0}/{1}   Router matches: {2}/{1}" -f @($rows | Where-Object TriageOK).Count, $n, @($rows | Where-Object RouteOK).Count