<#
.SYNOPSIS  Creates the "AI Support Approver API" app registration and switches the Function App to Entra-token approvals.
.DESCRIPTION
  Creates (or reuses) a single-tenant app registration that exposes the scope Approvals.Decide and
  the app role Approver, pre-authorises the Azure CLI so `az account get-access-token` works without a
  consent prompt, requires assignment (only assigned users can get a token), assigns the Approver role
  to -ApproverUpn, and sets ENTRA_TENANT_ID, APPROVER_API_CLIENT_ID and APPROVER_AUTH=entra on the app.
  Nothing secret is created: there is no client secret and no key. Safe to re-run.
  Without -ApproverUpn the role goes to the user you are signed in to az as (guests included).
.EXAMPLE   .\scripts\setup-approver-auth.ps1 -WhatIf
.EXAMPLE   .\scripts\setup-approver-auth.ps1
.EXAMPLE   .\scripts\setup-approver-auth.ps1 -ApproverUpn someone@yourtenant.onmicrosoft.com
#>
[CmdletBinding(SupportsShouldProcess)]
param(
    [string]$ApproverUpn,
    [string]$DisplayName = "AI Support Approver API"
)
. (Join-Path $PSScriptRoot "_cloud.ps1")
$ErrorActionPreference = "Stop"

$azCliAppId = "04b07795-8ddb-461a-bbee-02f9e1bf7b46"   # Microsoft's public Azure CLI client id
$graph = "https://graph.microsoft.com/v1.0"

function Invoke-Graph([string]$Method, [string]$Path, $Body = $null) {
    $args2 = @("rest", "--method", $Method, "--url", "$graph$Path", "--only-show-errors")
    $tmp = $null
    if ($null -ne $Body) {
        $tmp = New-TemporaryFile
        ($Body | ConvertTo-Json -Depth 8) | Set-Content $tmp -Encoding ascii
        $args2 += @("--headers", "Content-Type=application/json", "--body", "@$tmp")
    }
    try {
        $out = & az @args2
        if ($LASTEXITCODE -ne 0) { throw "Graph $Method $Path failed" }
    }
    finally { if ($tmp) { Remove-Item $tmp -Force -ErrorAction SilentlyContinue } }
    if ($out) { return (($out -join "`n") | ConvertFrom-Json) }
}

$tenant = az account show --query tenantId -o tsv
if (-not $tenant) { throw "Not logged in. Run: az login" }

# 1. The app registration ------------------------------------------------------------------
$filter = [uri]::EscapeDataString("displayName eq '$DisplayName'")
$found = Invoke-Graph GET "/applications?`$filter=$filter"
$app = $found.value | Select-Object -First 1

if ($app) {
    "Reusing app registration '$DisplayName' ($($app.appId))."
    $scopeId = $app.api.oauth2PermissionScopes | Where-Object { $_.value -eq "Approvals.Decide" } | Select-Object -First 1 -ExpandProperty id
    $roleId  = $app.appRoles | Where-Object { $_.value -eq "Approver" } | Select-Object -First 1 -ExpandProperty id
    if (-not $scopeId -or -not $roleId) { throw "The existing app is missing the scope or role. Delete it in the portal and re-run." }
}
else {
    $scopeId = [guid]::NewGuid().ToString()
    $roleId  = [guid]::NewGuid().ToString()
    $api = @{
        requestedAccessTokenVersion = 2
        oauth2PermissionScopes = @(@{
            id = $scopeId; value = "Approvals.Decide"; type = "User"; isEnabled = $true
            adminConsentDisplayName = "Approve or deny MFA resets"
            adminConsentDescription = "Lets the signed-in user approve or deny pending MFA reset requests."
            userConsentDisplayName  = "Approve or deny MFA resets"
            userConsentDescription  = "Lets this app approve or deny pending MFA reset requests for you."
        })
    }
    $roles = @(@{
        id = $roleId; allowedMemberTypes = @("User"); displayName = "Approver"; value = "Approver"; isEnabled = $true
        description = "May approve or deny pending MFA reset requests."
    })
    if ($PSCmdlet.ShouldProcess($DisplayName, "Create app registration")) {
        $app = Invoke-Graph POST "/applications" @{ displayName = $DisplayName; signInAudience = "AzureADMyOrg"; api = $api; appRoles = $roles }
        # The identifier URI needs the new appId, so it is a second step; the CLI is pre-authorised for the scope.
        $api.preAuthorizedApplications = @(@{ appId = $azCliAppId; delegatedPermissionIds = @($scopeId) })
        Invoke-Graph PATCH "/applications/$($app.id)" @{ identifierUris = @("api://$($app.appId)"); api = $api } | Out-Null
        "Created app registration ($($app.appId))."
    }
    else { return }
}

# 2. Its service principal, assignment required ----------------------------------------------
$spFilter = [uri]::EscapeDataString("appId eq '$($app.appId)'")
$sp = (Invoke-Graph GET "/servicePrincipals?`$filter=$spFilter").value | Select-Object -First 1
if (-not $sp) {
    if ($PSCmdlet.ShouldProcess($DisplayName, "Create service principal")) {
        $sp = Invoke-Graph POST "/servicePrincipals" @{ appId = $app.appId }
    }
}
if ($sp -and -not $sp.appRoleAssignmentRequired) {
    if ($PSCmdlet.ShouldProcess($DisplayName, "Require user assignment")) {
        Invoke-Graph PATCH "/servicePrincipals/$($sp.id)" @{ appRoleAssignmentRequired = $true } | Out-Null
    }
}

# 3. Give the approver the role ------------------------------------------------------------
if ($sp) {
    if ($ApproverUpn) { $user = Invoke-Graph GET "/users/$([uri]::EscapeDataString($ApproverUpn))?`$select=id,userPrincipalName" }
    else { $user = Invoke-Graph GET "/me?`$select=id,userPrincipalName" }
    $existing = (Invoke-Graph GET "/users/$($user.id)/appRoleAssignments").value |
        Where-Object { $_.resourceId -eq $sp.id -and $_.appRoleId -eq $roleId }
    if ($existing) { "$($user.userPrincipalName) already has the Approver role." }
    elseif ($PSCmdlet.ShouldProcess($user.userPrincipalName, "Assign the Approver role")) {
        try {
            Invoke-Graph POST "/users/$($user.id)/appRoleAssignments" @{ principalId = $user.id; resourceId = $sp.id; appRoleId = $roleId } | Out-Null
            "Assigned the Approver role to $($user.userPrincipalName)."
        }
        catch {
            Write-Warning "Could not assign the role from the CLI. In the portal: Entra ID > Enterprise applications > $DisplayName > Users and groups > Add user/group > $($user.userPrincipalName) > role Approver."
        }
    }
}

# 4. Point the Function App at it -----------------------------------------------------------
if ($PSCmdlet.ShouldProcess($script:FunctionApp, "Set ENTRA_TENANT_ID, APPROVER_API_CLIENT_ID, APPROVER_AUTH=entra")) {
    $settings = @(
        @{ name = "ENTRA_TENANT_ID";         value = $tenant;     slotSetting = $false },
        @{ name = "APPROVER_API_CLIENT_ID";  value = $app.appId;  slotSetting = $false },
        @{ name = "APPROVER_AUTH";           value = "entra";     slotSetting = $false }
    )
    $tmp = New-TemporaryFile
    try {
        ConvertTo-Json $settings | Set-Content $tmp -Encoding ascii
        az functionapp config appsettings set -n $script:FunctionApp -g $script:ResourceGroup --settings "@$tmp" -o none
        if ($LASTEXITCODE -ne 0) { throw "Setting app settings failed" }
    }
    finally { Remove-Item $tmp -Force -ErrorAction SilentlyContinue }
    "Function App now requires an Entra token with the Approver role (APPROVER_AUTH=entra)."
}
