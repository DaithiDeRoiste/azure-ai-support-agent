<#
.SYNOPSIS  Configures the Function App for real Okta MFA resets, and is the kill switch.
.DESCRIPTION
  Sets OKTA_ORG_URL, OKTA_CLIENT_ID, OKTA_PRIVATE_JWK (a Key Vault reference, resolved by the
  platform with the app's managed identity) and OKTA_RESET_ENABLED. Makes sure the app's
  identity can read the vault. -Enabled false reverts to the mocked reset immediately.
.EXAMPLE   .\scripts\set-okta-reset.ps1 -Enabled true
#>
param([Parameter(Mandatory)][ValidateSet("true", "false")][string]$Enabled)
. (Join-Path $PSScriptRoot "_cloud.ps1")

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
    @{ name = "OKTA_ORG_URL";       value = "https://integrator-9165388.okta.com"; slotSetting = $false },
    @{ name = "OKTA_CLIENT_ID";     value = "0oa1aco3m9n92eb7V698";                slotSetting = $false },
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
