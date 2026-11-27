# Week 3: Action Router and Graph Integration

**Goal:** Turn a triage result into a real, safe action. The model recommends, and deterministic code decides what actually runs.
**Result:** `POST /api/tickets` now returns the triage result **and** an `action_result`. The router verifies the requester against Entra ID through Microsoft Graph, applies hard safety rules, and only then runs a handler. On the deployed function, a 12-ticket test set scores **12/12 on router outcomes** and **11/12 on triage**.

## What was built

| Component | Detail |
|---|---|
| Graph client | `functions/graph.py`: `get_user` and `get_user_groups`, minimal fields, token via `DefaultAzureCredential` (managed identity in Azure) |
| Action router | `functions/action_router.py`: validates, gates and dispatches. It never raises, and any failure becomes an escalation |
| Triage schema | New `requested_resource` field so access requests can name the resource (mapped to an allowlisted group in config) |
| Test set | `sample-tickets/tickets.json`: 12 tickets using real lab users, asserting both triage and router outcomes |
| Test runner | `scripts/run-tickets.ps1`: posts every ticket, compares to expected, prints triage and router accuracy |

## Handlers

| Action | Behaviour | Real or mocked |
|---|---|---|
| `account_lookup` | Returns display name, department, job title and group names | Real Graph |
| `group_membership_check` | Maps the requested resource to an allowlisted group and reports membership | Real Graph |
| `mfa_reset_flag`, `password_reset_flag` | Records an intent ("would reset"), changes nothing | **Mocked on purpose** |
| `send_kb_article` | Queues a suggestion | Mocked |
| `escalate_human`, `no_action` | No side effects | n/a |

## The router's rules (in order)

1. **Unknown action becomes an escalation.** Only enum values are ever dispatched, and no free text is ever executed.
2. **Content-filter hits are escalated.**
3. **Low confidence (below 0.7) is escalated.** The model's recommendation is ignored.
4. **Requester address must be a valid email.** It's validated before being used in a Graph URL, and then URL-encoded.
5. **Protected accounts are escalated by name** (`admin`, `breakglass`), regardless of domain.
6. **Requester must exist and be enabled** in Entra ID, or the ticket is escalated.
7. **Members of privileged groups (IT-Admins) are escalated.** No automated resets on admin accounts.
8. **Any exception is escalated** ("fail closed").

## Decisions

1. **The model suggests, code decides.** The model recommended `password_reset_flag` for four different tickets that the router then refused (privileged user, protected account, disabled account, unknown sender). Safety doesn't depend on the model choosing well.
2. **Never trust the ticket's identity.** `requester_email` comes from the payload and is spoofable, so the router verifies it against the directory. In production the identity would come from an authenticated channel.
3. **Privilege is defined by group membership, not just by name.** The protected-name list covers known accounts, and the privileged-group rule covers admins that nobody thought to list.
4. **Destructive actions are mocked.** Real resets would go through Okta's API or the Entra authentication-methods API, with proper identity verification. The mock records intent so the audit trail and router logic are real without risking the lab.
5. **Allowlisted resource-to-group mapping.** The model can name a resource, but the router only checks groups in its own config, so a ticket can't make it query arbitrary groups.
6. **Least privilege holds.** The managed identity still has only `User.Read.All` and `GroupMember.Read.All`, both read-only. Nothing in Week 3 needed more.
7. **Minimal data returned.** Only the fields needed (name, department, title, group names) are fetched, with `$select`.

## Test results (deployed function, managed identity)

First, seven handpicked requester cases, run locally (Azure CLI delegated token) and in the cloud (managed identity, application permissions), with identical outcomes:

| Requester | Triage suggested | Executed | Reason |
|---|---|---|---|
| `alice.fed` (federated) | mfa_reset_flag | mfa_reset_flag (mock) | Intent recorded |
| `carol.test` (not in Finance) | group_membership_check | group_membership_check | Not a member, access request needs approval |
| `bob.test` (in Finance) | group_membership_check | group_membership_check | Already a member |
| `alice.test` (IT-Admins) | password_reset_flag | escalate_human | Privileged account |
| `breakglass` | password_reset_flag | escalate_human | Protected account |
| `tim.test` (disabled) | password_reset_flag | escalate_human | Account disabled |
| `ghost@contoso.com` | password_reset_flag | escalate_human | Not found in directory |

Then the 12-ticket set on the deployed function:

| Check | Result |
|---|---|
| Router outcomes | **12/12** |
| Triage (category, urgency, action where specified) | **11/12** |

**Honest notes:**
- The one triage miss is **T04** (Bob, already in Finance, month-end reports blocked). The model said P2, and I had guessed P3. P2 is defensible for a user blocked on deadline work, and I did not change the expected value to hit 12/12.
- **T11** (disabled user): the model recommended `account_lookup`, and the router escalated anyway. That's the design working, not a coincidence.
- The router is deterministic, so 12/12 there tells me about my rules, not about model quality. The triage score is the one subject to model variance.
- Twelve tickets is a smoke test, not a benchmark.

## Gotchas

- **Local and cloud use different auth paths.** Locally, `DefaultAzureCredential` falls back to the Azure CLI login (a delegated token). In Azure it's the managed identity with application permissions. A local pass does not prove the cloud permissions work, so every change gets a cloud run too.
- **Failing closed can hide a broken integration.** If Graph breaks, every identity ticket escalates with "Routing error", which looks like plausible behaviour. A wall of identical routing-error reasons is the signal to check Graph, not the router.
- **`az ad user list` returned a blank `accountEnabled`.** Use `az rest` against Graph with `$select=accountEnabled` to get it. In PowerShell, escape `$select` as `` `$select `` or it's treated as a variable.
- **`az ad group list` has no member list.** The column I labelled "Members" was the group ID. Use `az ad group member list --group <name>`.
- **A PowerShell `>>` continuation prompt swallows pasted commands.** Ctrl+C and re-paste, and never paste terminal output back in as commands.
- **Relative paths depend on the current folder.** Use `$env:USERPROFILE\Documents\...` in scripts and instructions.
- **`memberOf` pagination:** `get_user_groups` reads only the first page. That's fine for a small lab tenant but not for production.

## Cost control

- Budget alert: US$10/month at 50% and 90% actual plus 100% forecast. *(Verified in the portal 27 Nov 2026: `budget-ai-support-agent`, US$10/month, billing-account scope, evaluated spend $0.08 (0.78%). Alerts verified on the budget's alert page the same day: Actual 50% (US$5), Actual 90% (US$9), Forecasted 100% (US$10), email recipient set, no action group.)*
- Graph calls cost nothing. The only metered service is still the Azure OpenAI deployment, capped at 10K tokens per minute.

## Open items

- [x] Budget exists (verified in the portal 27 Nov 2026: US$10/month, billing-account scope)
- [x] Unit tests: the Week 2 urgency guardrail and the router rules, using a fake Graph client (no network, no tokens) *(done: 68 tests in `functions/tests`, 27 Nov 2026)*
- [ ] Remove or lock down the `smoketest` endpoint (planned before Week 3 ended, still deployed)
- [x] Optional: replace the mocks with real calls behind an approval step *(done for the MFA reset in Okta, see [week-07.md](week-07.md); the password reset is still mocked)*
- [ ] Optional: handle `memberOf` pagination
- [ ] Week 4: audit trail in Table Storage (ticket, triage, action result and outcome per ticket), error handling and retries
