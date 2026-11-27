<#
.SYNOPSIS
  Tidies Key Vault after the Okta key setup: disables old versions of the key secret and removes
  the Week 1 smoke-test secret.
.DESCRIPTION
  Safe by construction:
    * It first checks that the CURRENT version of the secret is a valid private RSA JWK and aborts
      without changing anything if it is not.
    * Old versions are disabled, not deleted (reversible).
    * `smoke-test` is deleted into soft-delete (recoverable for the vault's retention period).
  Supports -WhatIf and -Confirm.
.EXAMPLE
  .\scripts\cleanup-keyvault.ps1 -WhatIf     # show what would change
  .\scripts\cleanup-keyvault.ps1             # do it (asks before each change with -Confirm)
#>
[CmdletBinding(SupportsShouldProcess = $true, ConfirmImpact = "Medium")]
param(
    [string]$VaultName    = "kv-aisupport-mzexo",
    [string]$SecretName   = "okta-private-jwk",
    [string]$LegacySecret = "smoke-test"
)
$ErrorActionPreference = "Stop"

# 1. The current version must be a real key, otherwise stop.
$raw = az keyvault secret show --vault-name $VaultName --name $SecretName --query value -o tsv
$jwk = $null
try { $jwk = $raw | ConvertFrom-Json -ErrorAction Stop } catch { }
if (-not ($jwk -and $jwk.kty -eq "RSA" -and $jwk.d -and $jwk.kid)) {
    throw "The current version of '$SecretName' is not a private RSA JWK. Nothing was changed."
}
Write-Host "Current version holds a valid key (kid $($jwk.kid)). Keeping it."

# 2. Disable every other enabled version.
# Windows PowerShell 5.1: assign ConvertFrom-Json output to a variable first, otherwise a JSON array
# travels down the pipeline as ONE object and counts and filters go wrong.
$parsed   = az keyvault secret list-versions --vault-name $VaultName --name $SecretName -o json | ConvertFrom-Json
$versions = @($parsed)
$current  = az keyvault secret show --vault-name $VaultName --name $SecretName --query id -o tsv
$old = $versions | Where-Object { $_.id -ne $current -and $_.attributes.enabled }
Write-Host ("{0} version(s) in total, {1} old and still enabled." -f $versions.Count, @($old).Count)
foreach ($v in $old) {
    if ($PSCmdlet.ShouldProcess($v.id, "Disable old secret version")) {
        az keyvault secret set-attributes --id $v.id --enabled false -o none
        if ($LASTEXITCODE -ne 0) { throw "Could not disable $($v.id)" }
    }
}

# 3. Remove the Week 1 smoke-test secret (soft delete).
$exists = $true
try { az keyvault secret show --vault-name $VaultName --name $LegacySecret --query id -o none 2>$null; if ($LASTEXITCODE -ne 0) { $exists = $false } } catch { $exists = $false }
if ($exists) {
    if ($PSCmdlet.ShouldProcess("$VaultName/$LegacySecret", "Delete secret (soft delete)")) {
        az keyvault secret delete --vault-name $VaultName --name $LegacySecret -o none
        if ($LASTEXITCODE -ne 0) { throw "Could not delete $LegacySecret" }
    }
} else {
    Write-Host "No '$LegacySecret' secret found."
}

# 4. Summary
$parsedAfter = az keyvault secret list-versions --vault-name $VaultName --name $SecretName -o json | ConvertFrom-Json
$after = @($parsedAfter)
Write-Host ("Versions of '{0}': {1} in total, {2} enabled" -f $SecretName, $after.Count, @($after | Where-Object { $_.attributes.enabled }).Count)
