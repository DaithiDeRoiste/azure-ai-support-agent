# Week 4: Audit Trail, Error Handling and Retries

**Goal:** Make every ticket traceable from receipt to outcome, and make failures visible and safe.
**Result:** Every ticket now writes an ordered event history and a summary row to Table Storage, using only the Function App's managed identity. Transient failures are retried, permanent failures are recorded and surfaced, and audit problems can never break ticket handling.

## What was built

| Component | Detail |
|---|---|
| Storage access | `Storage Table Data Contributor` on the storage account for the Function App identity and for my own user (local testing). No keys or connection strings |
| `ticketevents` table | Append-only audit log. PartitionKey = ticket ID, RowKey = sequence + event name (`001_received`, `002_triaged`, `003_routed`, or `002_failed`) |
| `tickets` table | One summary row per ticket. PartitionKey = UTC date (`20261118`), RowKey = ticket ID. Built for the Week 5 dashboard queries |
| `functions/audit.py` | `AuditTrail` class with `event()` and `summary()`. Best effort: failures are logged and swallowed |
| `functions/graph.py` | Retries with exponential backoff on 429 and 5xx, honours `Retry-After`, GET only |
| `functions/triage.py` | OpenAI client with `max_retries=3` and a 30 second timeout |
| `functions/function_app.py` | Rewritten: audit events at each stage, `ticket_id` validation, failures recorded. `smoketest` endpoint removed |

## Schema

**`ticketevents`** (one row per step)

| Field | Content |
|---|---|
| PartitionKey | ticket ID |
| RowKey | `001_received`, `002_triaged`, `003_routed` (or `002_failed`) |
| event, timestamp | step name and UTC time |
| detail | JSON: the data for that step (requester and subject, triage result, router result, or the failure stage and error type) |

**`tickets`** (one row per ticket)

`received_at`, `requester_email`, `subject`, `category`, `urgency`, `triage_action`, `confidence`, `requested_resource`, `triage_source`, `executed_action`, `status`, `reason`, `duration_ms`

## Decisions

1. **Tables designed around how they're read.** Table Storage has no secondary indexes. Events are keyed by ticket for audit lookups, and summaries are keyed by day for dashboard queries. Filtering by category or requester within a day is a small partition scan, which is fine at this scale.
2. **Table Storage over Cosmos DB.** Cents instead of a larger bill, and simpler. The trade-off is weaker querying, and Cosmos goes in the "what I'd change at scale" notes.
3. **The ticket description is deliberately not stored.** Tickets contain personal data and pasted credentials. The audit trail keeps the subject, the structured results and the description length only.
4. **Audit writes are best effort.** A storage problem is logged but never fails the ticket. A compliance-grade system would choose the opposite and block on it, and that trade-off is stated here on purpose.
5. **Retries only where they help.** Transient errors (429, 5xx, timeouts) are retried with backoff. A 400 content-filter rejection or a 404 is not, because retrying cannot fix it. The OpenAI SDK's built-in retry is used instead of custom code.
6. **`ticket_id` is validated** (1 to 64 characters: letters, digits, `-`, `_`). It becomes a Table Storage key, the ID comes from untrusted input, and characters like `/` or `#` are illegal in keys.
7. **`smoketest` removed.** It was a Week 1 scaffolding endpoint and is no longer needed. The keyless design means no code path reads Key Vault secrets any more.

## Verification

| Test | Result |
|---|---|
| Local 12-ticket run | 12 summary rows. T01 history shows `received`, `triaged`, `routed` with the right data and no description |
| Cloud 12-ticket run | Row count in `tickets` for the day went from 12 to **24**, so the deployed function writes the audit trail through its managed identity |
| Failure path (OpenAI deployment name deliberately wrong, local) | Host log shows a 404 that was not retried, then a `201` writing the `failed` event and a `204` upserting the summary row. The request completed in 2.4 seconds. *(Verified from the host log. The client-side 502 and the event listing were not captured.)* |

**What the timestamps show:** on a cold first ticket, OpenAI took about 4.4 seconds and Graph about 2.2 seconds (including a token fetch). Warm tickets in the same run took 1.4 to 3.5 seconds in total. `duration_ms` is stored per ticket, so latency is a ready-made metric for the dashboard.

## Gotchas

- **`az.cmd` breaks on a closing parenthesis in an argument.** `--query "length(items)"` lost its `)`, then the batch file errored with "Failed to load python executable". The install was fine. Avoid parentheses inside `--query` and count in PowerShell instead, for example `@(az ... --query "items[].RowKey" -o tsv).Count`.
- **Table keys reject `/ \ # ?`** and the ticket ID comes from the caller, so validate it before use.
- **Duplicate ticket IDs collide.** `create_entity` raises if `001_received` already exists, which the audit wrapper catches and logs. The test runner now prefixes a run ID to every ticket ID so re-runs don't collide.
- **Table entities reject `None` values.** The summary writer converts them to empty strings.
- **The Azure SDK logs full HTTP requests at INFO level locally.** That's very noisy (headers are redacted). Setting the `azure` logger to WARNING would quiet it.
- **Local `AzureWebJobsStorage: Unhealthy` warning** is harmless for HTTP triggers, as in earlier weeks.
- **Local `DefaultAzureCredential` probes IMDS first** and then falls back to the Azure CLI login. It's expected and costs a moment.

## Cost control

- Table Storage costs are negligible at this volume.
- Budget alert: US$10/month at 50% and 90% actual plus 100% forecast. *(Verified in the portal 27 Nov 2026: `budget-ai-support-agent`, US$10/month, billing-account scope, evaluated spend $0.08 (0.78%). Alerts verified on the budget's alert page the same day: Actual 50% (US$5), Actual 90% (US$9), Forecasted 100% (US$10), email recipient set, no action group.)*

## Open items

- [x] Budget exists (verified in the portal 27 Nov 2026: US$10/month, billing-account scope)
- [x] `smoketest` returns 404 in the cloud (removed from code, redeployed and confirmed)
- [x] Unit tests with fake clients: the Week 2 urgency guardrail, the router rules, and audit failures not breaking a ticket *(done: 68 tests in `functions/tests`, 27 Nov 2026)*
- [ ] Quiet the Azure SDK's INFO-level HTTP logging
- [ ] Audit writes are synchronous. A Table Storage outage would add latency, and production would queue them. This is untested for the same reason
- [ ] Duplicate ticket IDs: decide whether to reject them (idempotency) instead of logging a collision
- [ ] Key Vault now holds only the Week 1 `smoke-test` secret. Keep it for future secrets (for example an Okta API token) or remove the secret
- [ ] Week 5: dashboard (Static Web App reading the `tickets` table through a small authenticated API)
