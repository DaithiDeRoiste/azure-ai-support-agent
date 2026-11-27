# Design decisions

The choices that shaped this project, why they were made, and what each one cost. Each links back to the weekly write-up where it was made. Dates are 2026.

## At a glance

| # | Decision | Chosen | Main trade-off |
|---|---|---|---|
| 1 | Service-to-service auth | Managed identity everywhere, no secrets | Granting Graph app roles needs a script, not the portal |
| 2 | Safety model | The model suggests, deterministic code decides | More code than "let the model call tools" |
| 3 | Failure posture | Fail closed to a human | Some tickets escalate that could have been automated |
| 4 | Destructive actions | Mocked, intent recorded | Resets are not real |
| 5 | Model output | Strict JSON schema, enum-constrained | Taxonomy gaps show up as misfits, not free text |
| 6 | Model deployment | `gpt-5.4-mini`, GlobalStandard | Requests may be processed outside the EU |
| 7 | Ticket text | Untrusted data, defended in layers | Blunt filters can reject legitimate tickets |
| 8 | Audit store | Table Storage, tables shaped for reads | No secondary indexes, simple filters only |
| 9 | Audit durability | Best effort, never blocks a ticket | An outage can lose audit rows |
| 10 | Ticket description | Not stored | Less detail when investigating |
| 11 | Dashboard hosting | UI first, snapshot export now | Not real-time |
| 12 | Testing | Offline unit tests, checked by breaking the code | Tests don't prove model quality |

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

## 4. Destructive actions are mocked (Week 3)

Password and MFA resets record an intent ("would reset") and change nothing. The audit trail and router logic are real, and nothing in the lab can be damaged. Production would call Okta or the Entra authentication-methods API behind an approval step. The dashboard shows mocked work as its own outcome ("Completed (mock)") so it is never presented as a real reset.

## 5. Strict structured output (Week 2)

The model returns JSON validated against a schema with enums for category, urgency and action. It cannot invent a category or an action, which matters once actions trigger real calls. The first test run showed the taxonomy itself had gaps (no `security` category, no `send_kb_article` action), so those were added and the expected values revised openly, with the v1 baseline kept in the write-up.

## 6. Model choice and data residency (Week 2)

`gpt-4.1-mini` was only offered as provisioned throughput in North Europe, which is reserved capacity and the wrong cost model for a lab. `gpt-5.4-mini` on GlobalStandard is pay-per-token, and the deployment is named `triage` so swapping models does not change code.
**Trade-off.** GlobalStandard can process requests outside the EU. That is acceptable for synthetic tickets. For real customer data, `DataZoneStandard` (EU processing) is the right choice, and `gpt-5.4-nano` offers it in this region, which makes a good follow-up comparison.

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

68 offline tests cover the guardrail, every router gate and the audit behaviour, using fake Graph, model and storage clients (no network, no tokens). To check the tests can fail, the real code was deliberately broken four ways; one change (loosening the guardrail threshold) was not caught at first, which exposed a missing boundary case that is now tested.
**Limit.** These tests prove the rules. They do not prove model quality: the 12-ticket set is a smoke test, not a benchmark, and urgency is the most subjective field.

## What I would change at scale

- Take the requester identity from an authenticated channel, not the payload (`requester_email` is spoofable today).
- Real resets through Okta or the Entra authentication-methods API, behind an approval step.
- Queue audit writes, and decide whether audit is compliance-grade (blocking) or best effort.
- `DataZoneStandard` or a regional deployment for data residency.
- Handle `memberOf` pagination and larger tenants.
- Reject duplicate ticket IDs (idempotency).
- A live, read-only dashboard API with proper authentication, and Cosmos DB if query needs outgrow Table Storage.
- A larger, versioned evaluation set for triage quality instead of a 12-ticket smoke test.
