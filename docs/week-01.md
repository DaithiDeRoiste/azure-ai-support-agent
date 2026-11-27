# Week 1: Foundation and Architecture

**Goal:** A secure, authenticated Azure environment before any application logic is written.
**Result:** A Python Azure Function reads a Key Vault secret and calls Microsoft Graph using only its managed identity. No credentials are stored in code, config, or the repo.

## What was built

| Component | Detail |
|---|---|
| Resource group | `rg-ai-support-agent`, North Europe (Ireland), tagged `project`, `env`, `owner` |
| Subscription | Pay-As-You-Go (free trial previously used), in the `Hybrid Identity Lab` tenant |
| Key Vault | `kv-aisupport-mzexo`, RBAC authorization, 7-day soft-delete retention |
| Storage account | Standard_LRS, TLS 1.2 minimum, no public blob access. Backs the Function App now and the Table Storage audit log in Week 4 |
| Function App | `func-aisupport-ezlyci`, Python 3.11, Flex Consumption, system-assigned managed identity |
| Smoke-test function | `GET /api/smoketest`, function-key protected |

## Access model (least privilege)

| Principal | Scope | Role / Permission | Why |
|---|---|---|---|
| Me (admin) | Key Vault | Key Vault Secrets Officer | Write secrets during setup |
| Function App identity | Key Vault | Key Vault Secrets User | Read-only; the app never writes secrets |
| Function App identity | Microsoft Graph | `User.Read.All` (application) | Look up users |
| Function App identity | Microsoft Graph | `GroupMember.Read.All` (application) | Check group membership |

## Decisions

1. **Managed identity with Graph application permissions, not an app registration with a client secret.** Nothing to store, rotate, or leak. The original plan used a client secret in Key Vault; this is strictly better and a stronger security story. Trade-off: granting app roles to a managed identity is only possible via Graph API calls (not the portal), so it needs a script.
2. **Key Vault RBAC, not legacy access policies.** Consistent with the rest of Azure's authorization model and what current Microsoft guidance recommends.
3. **Flex Consumption plan.** Current recommended serverless option for Python; pay-per-execution with a free monthly grant, so near-zero cost at this volume.
4. **Single resource group.** The whole project can be torn down with one command:
   `az group delete --name rg-ai-support-agent --yes --no-wait`
5. **Pay-As-You-Go with a €10/month budget alert** instead of working around the free-account limit with a second Microsoft account (against the terms, and it would split the project from the lab tenant).
6. **Subscription lives in the `Hybrid Identity Lab` tenant**, so later Graph lookups run against real lab users and tie into Project 1.

## Gotchas (worth remembering)

- **Client ID vs object ID.** `az role assignment list` can display the managed identity's *client ID* (appId) in the table, while role and Graph app-role assignments use the *object ID*. Always take the ID from `az functionapp identity show --query principalId`. Use `--query "[].{principalId:principalId, role:roleDefinitionName}"` to see the real principal ID in role listings.
- **Key Vault data-plane access is separate from Owner.** Subscription Owner does not allow reading or writing secrets; an explicit data-plane role is required.
- **Free Azure account is one per customer.** If the trial was used previously, `az login` shows no subscriptions and the portal's free sign-up is blocked. Pay-As-You-Go is the route.
- **PowerShell variables don't survive a new session.** Rebuild them from Azure at the start of each session:
  ```powershell
  $rg     = "rg-ai-support-agent"
  $kvName = az keyvault list --resource-group $rg --query "[0].name" -o tsv
  $saName = az storage account list --resource-group $rg --query "[0].name" -o tsv
  $fnName = az functionapp list --resource-group $rg --query "[0].name" -o tsv
  ```
- **Don't paste Python into the terminal.** Write files with PowerShell here-strings (`@' ... '@`) and `[System.IO.File]::WriteAllText` with `UTF8Encoding($false)` to avoid a byte-order mark.
- **Role propagation takes time.** Key Vault RBAC: 2-3 minutes. Graph app-role assignments: up to ~5 minutes before tokens include them.
- **Local Python 3.12 vs Function App 3.11.** Deploy warned about the mismatch. Fix: use a Python 3.11 virtual environment locally to match production.

## Verification

Smoke-test output after deploy:

```json
{ "keyvault": "ok (secret length 5)", "graph": { "status": 200 } }
```

## Cost control

- Budget alert: US$10/month, alerts at 50% and 90% actual plus 100% forecast. *(Verified in the portal 27 Nov 2026: `budget-ai-support-agent`, US$10/month, billing-account scope, evaluated spend $0.08 (0.78%). Alerts verified on the budget's alert page the same day: Actual 50% (US$5), Actual 90% (US$9), Forecasted 100% (US$10), email recipient set, no action group.)*
- Budgets alert but do not cap spending. Check Cost Management → Cost analysis at the end of each session.

## Open items for Week 2

- [ ] Create Python 3.11 virtual environment locally
- [ ] Check Azure OpenAI availability and quota on this subscription (North Europe)
- [ ] Deploy a model (GPT-4o-mini is the cost-sensible choice for triage)
- [ ] Build ingest + triage function (category, urgency, recommended action as JSON)
- [ ] Write 10 realistic sample tickets
- [ ] Delete or lock down `smoketest` before the end of Week 2
