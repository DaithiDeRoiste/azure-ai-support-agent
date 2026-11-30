# Design decisions

The choices that shaped this project, why they were made, and what each one cost. Each links back to the weekly write-up where it was made. Dates are 2026.

## At a glance

| # | Decision | Chosen | Main trade-off |
|---|---|---|---|
| 1 | Service-to-service auth | Managed identity everywhere, no secrets | Granting Graph app roles needs a script, not the portal |
| 2 | Safety model | The model suggests, deterministic code decides | More code than "let the model call tools" |
| 3 | Failure posture | Fail closed to a human | Some tickets escalate that could have been automated |
| 4 | Destructive actions | Password reset mocked; MFA reset real in Okta, only after a human approves | One real action, behind more machinery |
| 5 | Model output | Strict JSON schema, enum-constrained | Taxonomy gaps show up as misfits, not free text |
| 6 | Model deployment | `gpt-5.4-mini`, GlobalStandard | Requests may be processed outside the EU |
| 7 | Ticket text | Untrusted data, defended in layers | Blunt filters can reject legitimate tickets |
| 8 | Audit store | Table Storage, tables shaped for reads | No secondary indexes, simple filters only |
| 9 | Audit durability | Best effort, never blocks a ticket | An outage can lose audit rows |
| 10 | Ticket description | Not stored | Less detail when investigating |
| 11 | Dashboard hosting | UI first, snapshot export now | Not real-time |
| 12 | Testing | Offline unit tests, checked by breaking the code | Tests don't prove model quality |
| 13 | Okta access | OAuth service app, signed key, role scoped to one group | More setup than an API token |
| 14 | Approval | Single use, expiring, different person, gates re-checked at execution | A failed approval needs a new ticket |
| 15 | Rollout | Kill switch; approval writes fail closed | One more setting to get right |

## 1. Managed identity instead of secrets (Week 1, Week 2, Week 4)

**Context.** The original plan stored an app registration client secret in Key Vault.
**Decision.** The Function App's system-assigned identity authenticates to Graph (application permissions), Azure OpenAI and Table Storage. Locally, `DefaultAzureCredential` falls back to the Azure CLI login. No API key, connection string or client secret exists in code, config or the repo.
**Trade-off.** Graph app roles can only be granted to a managed identity through the Graph API, so setup needed a script. Local and cloud also use different auth paths (a delegated CLI token versus application permissions), so a local pass does not prove the cloud permissions, and every change gets a cloud run too.
**Least privilege.** Graph is limited to `User.Read.All` and `GroupMember.Read.All`, both read-only. Storage and OpenAI roles are the narrowest that work.

## 2. The model suggests, code decides (Week 3)

**Context.** The model recommended `password_reset_flag` for four different tickets that should not have been reset: a privileged user, a protected account, a disabled account and an unknown sender.
**Decision.** The model only recommends. A deterministic router applies the gates in order: unknown action, content-filter hit, confidence below 0.7, invalid email, protected account name, requester not in the directory, requester disabled, member of a privileged group. Only then does a handler run.
**Why it matters.** Safety does not depend on the model choosing well, and it can be unit-tested without a model.
**Trade-off.** More code, and the rules need maintaining.

## 3. Fail closed (Week 2, Week 3)

Anything unexpected becomes `escalate_human`: a content-filter rejection, an unknown action, an exception in routing, a Graph outage. `route_action` never raises.
**Trade-off.** Failing closed can hide a broken integration: if Graph breaks, every identity ticket escalates with "Routing error", which looks like plausible behaviour. A wall of identical routing errors is the signal to check Graph, not the router.

## 4. Destructive actions: mocked first, one made real behind approval (Week 3, Week 7)

In Week 3 both resets recorded an intent ("would reset") and changed nothing, so the router and audit trail could be proven safely. In Week 7 the MFA reset became real, in Okta, and only after a human approves it (decisions 13 to 15). The password reset is still a mock. The dashboard shows mocked work as its own outcome ("Completed (mock)") so it is never presented as a real reset.
**Trade-off.** One real action needed a service app, a role, an approval store, an endpoint and about 100 tests. That cost is the point: the approval path is the product, not the Okta call.

## 5. Strict structured output (Week 2)

The model returns JSON validated against a schema with enums for category, urgency and action. It cannot invent a category or an action, which matters once actions trigger real calls. The first test run showed the taxonomy itself had gaps (no `security` category, no `send_kb_article` action), so those were added and the expected values revised openly, with the v1 baseline kept in the write-up.

## 6. Model choice and data residency (Week 2)

`gpt-4.1-mini` was only offered as provisioned throughput in North Europe, which is reserved capacity and the wrong cost model for a lab. `gpt-5.4-mini` on GlobalStandard is pay-per-token, and the deployment is named `triage` so swapping models does not change code.
**Trade-off.** GlobalStandard can process requests outside the EU. That is acceptable for synthetic tickets. For real customer data, `DataZoneStandard` (EU processing) is the right choice, and `gpt-5.4-nano` offers it in this region.
**Measured (27 Nov 2026, 12 labelled tickets x 3 runs).** Nano matched mini on category and action (100%) but scored 63% on urgency against 89%, was no faster (median 1.35 s against 1.42 s), and rated a security incident P2 instead of P1 in 2 of 3 runs. It costs about a quarter as much per ticket, which saves roughly $2 a month at 100 tickets a day, so mini stays. Details: [model-comparison.md](docs/model-comparison.md).

## 7. Ticket text is untrusted (Week 2)

Defence in depth, because no single layer is enough:
1. The platform content filter catches blatant injection (and returns a deterministic escalation instead of a 502).
2. The prompt treats ticket text as data and says urgency is decided only by impact.
3. Enum-constrained output means a manipulated ticket cannot produce a new action.
4. A code guardrail raises a P3 to P2 for security tickets or low-confidence escalations. A prompt can be argued with, but code cannot.
5. The router never executes anything derived from free text, and the resource-to-group mapping is an allowlist.
6. The dashboard HTML-escapes every ticket-derived value.

A subtle, polite injection (a message claiming to be the IT director) passed the content filter and followed "low priority" in v1. That finding drove layers 2 and 4.

## 8. Table Storage, designed around reads (Week 4)

Table Storage has no secondary indexes, so there are two tables: `ticketevents` (partition = ticket ID, append-only audit log) and `tickets` (partition = UTC day, one summary row per ticket, for dashboard queries). Cosmos DB would query better but costs more and is more than this needs.

## 9. Audit writes are best effort (Week 4)

A storage problem is logged and never fails the ticket. A compliance-grade system would choose the opposite and block on it, and that trade-off is stated here on purpose. Audit writes are also synchronous; production would queue them.

## 10. The description is not stored (Week 4)

Tickets contain personal data and sometimes pasted credentials. The audit trail keeps the subject, the structured results and the description length only. A unit test asserts the description text never reaches the tables.

## 11. Dashboard: UI first, hosting later (Week 5)

A live dashboard that keeps the keyless design needs Static Web Apps "bring your own Functions", which requires the paid Standard plan (the managed API has no managed identity). The UI was built against a fixed data contract, and a one-command export fills it with real data. A read-only API with two routes would make the same page live.
**Trade-off.** The export is free and keyless but not real-time.

## 12. Testing the safety logic (Week 6)

165 offline tests cover the guardrail, every router gate, the audit behaviour, the Okta client, the approval store and the approve/deny flow, using fake Graph, Okta, model and storage clients (no network, no tokens). To check the tests can fail, the real code was deliberately broken on purpose: four ways in Week 6 (one, loosening the guardrail threshold, was not caught at first, which exposed a missing boundary case), and in Week 7 dozens more across the Okta client, approval store, router and approval flow. Two survived at first (a too-loose assertion on an error reason, and a mutation that broke the syntax instead of the behaviour); both were fixed.
**Limit.** These tests prove the rules. They do not prove model quality: the 12-ticket set is a smoke test, not a benchmark, and urgency is the most subjective field.

## 13. Okta access: an OAuth service app, not an API token (Week 7)

The agent authenticates to Okta as an OAuth 2.0 service app using `private_key_jwt`: it signs a five-minute assertion with a private key and exchanges it for a short-lived access token (scopes `okta.users.read` and `okta.users.manage`). The app holds the Help Desk Administrator role **scoped to a single group** (`AI-Agent-Resettable`), so Okta itself returns 403 for anyone else; this was tested against a user outside the group. The private key lives only in Key Vault and reaches the Function through a Key Vault reference resolved by its managed identity.
An SSWS API token was tried first and rejected: it inherits the privileges of the admin who creates it, the scoped Help Desk role cannot create tokens at all, and tokens expire after 30 days without use, which would fail silently on a lab left idle. Okta also recommends OAuth over SSWS.
**Trade-off.** More setup (an app, a key pair, a role assignment). **Limits.** DPoP is not enabled, and the Help Desk role can do more than reset factors inside the group (for example set a password); the scope limits who, not what. A custom role with only "reset authenticators" would narrow it further.

## 14. Approval: single use, expiring, a different person, re-checked (Week 7)

Triage can only ask for an MFA reset. The router verifies the account (Entra gates, then Okta: exists, in scope, `ACTIVE`, login matches) and records a pending approval. Nothing is reset until a different person approves through `POST /api/approvals/{ticket}/decision`.
- The approver cannot be the requester (case-insensitive).
- Approval is single use: an ETag compare-and-swap moves `pending` to `approved` exactly once, so a double click or two approvers cannot reset twice. Tested live: a second approve returns 409.
- Requests expire after four hours.
- Every gate is re-checked at execution time (Entra user still enabled and unprivileged, Okta account still the same ID and still `ACTIVE`), because a request that was safe at 09:00 may not be at 13:00.
- The reset is never retried. If the process dies between approval and execution the row stays `approved` and nothing runs again.
Only `approval_flow.py` can call `reset_factors`; the router cannot (a test spy fails if it ever does).
**Trade-off.** A request that is approved but blocked or failed is final, so the user needs a new ticket. That is deliberate: a human re-approves a fresh situation instead of the system retrying an old one.
**Limit (fixed in decision 16).** In v1 the approver's name came from the request body and the function key authorised the call, so it was trusted rather than proven.

## 15. Rollout: a kill switch, and approvals fail closed (Week 7)

`OKTA_RESET_ENABLED` defaults to off, which keeps the old mocked behaviour. One setting (`scripts\set-okta-reset.ps1 -Enabled false`) reverts the real flow instantly. Unlike audit writes (decision 9), approval writes are **not** best effort: if a request cannot be recorded, the ticket escalates to a human instead of being silently lost.

## 16. The approver is proven by an Entra token, not typed (Week 8)

The approve/deny endpoint now needs `Authorization: Bearer <Entra access token>` as well as the function key. `entra_auth.py` checks the signature against Microsoft's published keys for our tenant (RS256 only, never the algorithm named in the token), expiry and not-before, audience, issuer and tenant, that it is a signed-in person (an app-only token is refused), and that the `roles` claim holds `Approver`. The approver's name and object ID come from the token. A name in the request body is ignored.

- **Assignment is required.** The app registration only issues tokens to users assigned the `Approver` role, so a normal tenant user cannot even get one.
- **Self-approval is checked by directory object ID, before the approval is claimed.** The requester is looked up in Entra and compared with the token's `oid`, so an alias or different spelling of the same account cannot approve its own request, and a refused attempt does not use up the single-use approval.
- **Everything fails closed.** Missing or unset configuration returns 503, not "anyone may approve". An unknown `APPROVER_AUTH` value returns 503. The old behaviour is still available but only by setting `APPROVER_AUTH=body` explicitly.
- **Audit trail.** The `approved` event records the verified object ID as well as the name.
- **Nothing secret is added.** There is no client secret or key: the CLI is pre-authorised for the scope and users sign in as themselves.

**Trade-off.** Approving now needs an Entra sign-in with the right role, which is the point, but it ties the approver flow to Entra. A different identity provider would need a different validator. Tokens last about an hour, so a stolen one is usable until it expires; a token-binding or Conditional Access requirement on the API would narrow that.

## What I would change at scale

- Take the requester identity from an authenticated channel, not the payload (`requester_email` is spoofable today).
- Notify approvers (Teams or email) instead of polling, and require Conditional Access (compliant device, MFA) on the approver API.
- Real password reset, and Entra authentication-methods resets, through the same approval path.
- Narrow the Okta role to a custom one that can only reset authenticators, and enable DPoP.
- Queue audit writes, and decide whether audit is compliance-grade (blocking) or best effort.
- `DataZoneStandard` or a regional deployment for data residency.
- Handle `memberOf` pagination and larger tenants.
- Reject duplicate ticket IDs (idempotency).
- A live, read-only dashboard API with proper authentication, and Cosmos DB if query needs outgrow Table Storage.
- A larger, versioned evaluation set for triage quality instead of a 12-ticket smoke test.
