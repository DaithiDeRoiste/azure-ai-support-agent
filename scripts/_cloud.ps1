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

function Invoke-CloudPost($Url, $Body) {
    try {
        Invoke-RestMethod -Method Post -Uri $Url -ContentType "application/json" -Body ($Body | ConvertTo-Json -Depth 6)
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
