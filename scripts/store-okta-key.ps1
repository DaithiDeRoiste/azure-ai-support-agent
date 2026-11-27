<#
.SYNOPSIS
  Stores the Okta private JWK from the clipboard in Key Vault, without printing it.
.DESCRIPTION
  1. In Okta, generate the key (JWK view) and click Copy to clipboard.
  2. Run this script. It validates the clipboard, writes it to Key Vault as a
     secret, deletes its temp file, and prints one safe summary line.
#>
param(
    [string]$VaultName  = "kv-aisupport-mzexo",
    [string]$SecretName = "okta-private-jwk"
)
$ErrorActionPreference = "Stop"

$clip = Get-Clipboard -Raw
$jwk = $null
try { $jwk = $clip | ConvertFrom-Json -ErrorAction Stop } catch { }
if (-not ($jwk -and $jwk.kty -eq "RSA" -and $jwk.d -and $jwk.kid)) {
    Write-Host "Clipboard is not a private RSA JWK (length $($clip.Length)). Nothing stored. Copy the key in Okta again." -ForegroundColor Yellow
    return
}

$tmp = New-TemporaryFile
try {
    Set-Content -Path $tmp -Value ($jwk | ConvertTo-Json -Compress) -NoNewline -Encoding ascii
    az keyvault secret set --vault-name $VaultName --name $SecretName --file $tmp --query id -o none
    if ($LASTEXITCODE -ne 0) { throw "az keyvault secret set failed" }
}
finally {
    Remove-Item $tmp -Force -ErrorAction SilentlyContinue
}

$stored = (az keyvault secret show --vault-name $VaultName --name $SecretName --query value -o tsv) | ConvertFrom-Json
Write-Host ("Stored. kty={0} kid={1} has_private_part={2}" -f $stored.kty, $stored.kid, [bool]$stored.d) -ForegroundColor Green
Set-Clipboard -Value " "   # overwrite the clipboard so the key is not left on it
