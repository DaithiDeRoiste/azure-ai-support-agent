# Shared helpers for the cloud scripts (dot-source this file).
$script:FunctionApp  = "func-aisupport-ezlyci"
$script:ResourceGroup = "rg-ai-support-agent"

function Get-CloudEndpoint {
    # defaultHostName comes back empty for this Flex Consumption app, so the host is built from the name.
    $hostName = "$($script:FunctionApp).azurewebsites.net"
    $key      = az functionapp keys list -n $script:FunctionApp -g $script:ResourceGroup --query functionKeys.default -o tsv
    if (-not $key) { throw "Could not read the Function App key. Are you logged in (az login)?" }
    [pscustomobject]@{ Base = "https://$hostName/api"; Key = $key }
}

function Get-ApproverToken {
    # An Entra access token for the signed-in az user, for the approver API. Never printed or logged.
    $all = az functionapp config appsettings list -n $script:FunctionApp -g $script:ResourceGroup -o json | ConvertFrom-Json
    $clientId = ($all | Where-Object { $_.name -eq "APPROVER_API_CLIENT_ID" } | Select-Object -First 1).value
    if (-not $clientId) { throw "APPROVER_API_CLIENT_ID is not set. Run scripts\setup-approver-auth.ps1 first." }
    $token = az account get-access-token --scope "api://$clientId/Approvals.Decide" --query accessToken -o tsv
    if ($LASTEXITCODE -ne 0 -or -not $token) {
        throw "Could not get an approver token. Check you are logged in as a user with the Approver role (az login)."
    }
    $token
}

function Invoke-CloudPost($Url, $Body, $Headers = @{}) {
    try {
        Invoke-RestMethod -Method Post -Uri $Url -Headers $Headers -ContentType "application/json" -Body ($Body | ConvertTo-Json -Depth 6)
    }
    catch {
        $status = $_.Exception.Response.StatusCode.value__
        Write-Host "HTTP $status" -ForegroundColor Yellow
        $text = $_.ErrorDetails.Message
        if (-not $text -and $_.Exception.Response) {
            # Windows PowerShell 5.1: read the body from the response stream
            try {
                $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
                $text = $reader.ReadToEnd()
            } catch { }
        }
        if ($text) { $text } else { $_.Exception.Message }
    }
}
