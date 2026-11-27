# Shared helpers for the cloud scripts (dot-source this file).
$script:FunctionApp  = "func-aisupport-ezlyci"
$script:ResourceGroup = "rg-ai-support-agent"

function Get-CloudEndpoint {
    $hostName = az functionapp show -n $script:FunctionApp -g $script:ResourceGroup --query defaultHostName -o tsv
    $key      = az functionapp keys list -n $script:FunctionApp -g $script:ResourceGroup --query functionKeys.default -o tsv
    if (-not $hostName -or -not $key) { throw "Could not read the Function App host or key. Are you logged in (az login)?" }
    [pscustomobject]@{ Base = "https://$hostName/api"; Key = $key }
}

function Invoke-CloudPost($Url, $Body) {
    try {
        Invoke-RestMethod -Method Post -Uri $Url -ContentType "application/json" -Body ($Body | ConvertTo-Json -Depth 6)
    }
    catch {
        $status = $_.Exception.Response.StatusCode.value__
        Write-Host "HTTP $status" -ForegroundColor Yellow
        if ($_.ErrorDetails.Message) { $_.ErrorDetails.Message } else { $_.Exception.Message }
    }
}
