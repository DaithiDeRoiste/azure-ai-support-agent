param(
    [string]$Url  = "http://localhost:7071/api/tickets",
    [string]$File = (Join-Path $PSScriptRoot "..\sample-tickets\tickets.json")
)

$tickets = Get-Content $File -Raw | ConvertFrom-Json

$rows = foreach ($t in $tickets) {
    $body = @{
        ticket_id       = $t.id
        requester_email = $t.requester_email
        subject         = $t.subject
        description     = $t.description
    } | ConvertTo-Json

    try {
        $r  = Invoke-RestMethod -Method Post -Uri $Url -ContentType "application/json" -Body $body
        $tr = $r.triage
        [pscustomobject]@{
            Id     = $t.id
            Cat    = $tr.category
            Urg    = $tr.urgency
            Action = $tr.recommended_action
            Conf   = $tr.confidence
            Src    = $tr.source
            CatOK  = ($tr.category -eq $t.expected_category)
            UrgOK  = ($tr.urgency -eq $t.expected_urgency)
            ActOK  = ($tr.recommended_action -eq $t.expected_action)
        }
    }
    catch {
        [pscustomobject]@{ Id = $t.id; Cat = "ERROR"; Urg = ""; Action = $_.Exception.Message; Conf = 0; Src = ""; CatOK = $false; UrgOK = $false; ActOK = $false }
    }
}

$rows | Format-Table -AutoSize

$n = @($rows).Count
"Category: {0}/{1}   Urgency: {2}/{1}   Action: {3}/{1}" -f `
    @($rows | Where-Object CatOK).Count, $n, @($rows | Where-Object UrgOK).Count, @($rows | Where-Object ActOK).Count