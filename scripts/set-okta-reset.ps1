<#
.SYNOPSIS  Configures the Function App for real Okta MFA resets, and is the kill switch.
.DESCRIPTION
  Sets OKTA_ORG_URL, OKTA_CLIENT_ID, OKTA_PRIVATE_JWK (a Key Vault reference, resolved by the
  platform with the app's managed identity) and OKTA_RESET_ENABLED. Makes sure the app's
  identity can read the vault. -Enabled false reverts to the mocked reset immediately.
  -OrgUrl and -ClientId are needed the first time. After that they are read back from the app's own
  settings, so the kill switch is just `-Enabled false`.
.EXAMPLE   .\scripts\set-okta-reset.ps1 -Enabled true -OrgUrl https://<org>.okta.com -ClientId <client id>
.EXAMPLE   .\scripts\set-okta-reset.ps1 -Enabled false
#>
param(
    [Parameter(Mandatory)][ValidateSet("true", "false")][string]$Enabled,
    [string]$OrgUrl,
    [string]$ClientId
)
. (Join-Path $PSScriptRoot "_cloud.ps1")

if (-not $OrgUrl -or -not $ClientId) {
    $current = az functionapp config appsettings list -n $script:FunctionApp -g $script:ResourceGroup -o json | ConvertFrom-Json
    if (-not $OrgUrl)   { $OrgUrl   = ($current | Where-Object { $_.name -eq "OKTA_ORG_URL" }   | Select-Object -First 1).value }
    if (-not $ClientId) { $ClientId = ($current | Where-Object { $_.name -eq "OKTA_CLIENT_ID" } | Select-Object -First 1).value }
}
if (-not $OrgUrl -or -not $ClientId) { throw "Pass -OrgUrl and -ClientId the first time (they are not stored in this repo)." }

$vault = "kv-aisupport-mzexo"
$principal = az functionapp identity show -n $script:FunctionApp -g $script:ResourceGroup --query principalId -o tsv
$vaultId   = az keyvault show --name $vault --query id -o tsv

$roles = (az role assignment list --assignee $principal --scope $vaultId -o json | ConvertFrom-Json)
if (-not ($roles | Where-Object { $_.roleDefinitionName -eq "Key Vault Secrets User" })) {
    "Granting Key Vault Secrets User on $vault to the Function App identity..."
    az role assignment create --assignee-object-id $principal --assignee-principal-type ServicePrincipal `
        --role "Key Vault Secrets User" --scope $vaultId -o none
    "Role propagation can take a few minutes."
}

$settings = @(
    @{ name = "OKTA_ORG_URL";       value = $OrgUrl;                               slotSetting = $false },
    @{ name = "OKTA_CLIENT_ID";     value = $ClientId;                             slotSetting = $false },
    @{ name = "OKTA_PRIVATE_JWK";   value = "@Microsoft.KeyVault(SecretUri=https://$vault.vault.azure.net/secrets/okta-private-jwk/)"; slotSetting = $false },
    @{ name = "OKTA_RESET_ENABLED"; value = $Enabled;                              slotSetting = $false }
)
$tmp = New-TemporaryFile
try {
    ConvertTo-Json $settings | Set-Content $tmp -Encoding ascii
    az functionapp config appsettings set -n $script:FunctionApp -g $script:ResourceGroup --settings "@$tmp" -o none
    if ($LASTEXITCODE -ne 0) { throw "Setting app settings failed" }
}
finally { Remove-Item $tmp -Force -ErrorAction SilentlyContinue }

"OKTA_RESET_ENABLED is now $Enabled on $($script:FunctionApp)."
