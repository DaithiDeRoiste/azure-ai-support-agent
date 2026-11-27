# Week 5: Dashboard

**Goal:** Make ticket outcomes visible at a glance, and let anyone drill from a summary number down to a single ticket's audit trail.
**Result:** A single-page dashboard (`dashboard/index.html`) reads the `tickets` and `ticketevents` tables through a one-command export and shows volumes, outcomes, escalation reasons, latency and per-ticket audit trails. It is verified against a real export of 37 tickets. **Hosting is deliberately not decided yet** (see "Open decisions").

## What was built

| Component | Detail |
|---|---|
| `dashboard/index.html` | One self-contained page, no framework or build step. KPI row, stacked bar chart per day, category / urgency / escalation-reason breakdowns, recent-tickets table with outcome filters, audit-trail dialog |
| `dashboard/data/sample-data.js` | Data file loaded by the page. Ships with synthetic data, overwritten by the export |
| `dashboard/scripts/export-dashboard-data.ps1` | Exports both tables through the Azure CLI login (`az storage entity query`, `--auth-mode login`). No keys or connection strings |

## Data contract

The page is written against the Week 4 schema and nothing else. It needs `tickets` rows (`PartitionKey` = UTC date, `RowKey` = ticket ID, `received_at`, `requester_email`, `subject`, `category`, `urgency`, `confidence`, `status`, `reason`, `duration_ms`) and `ticketevents` rows (`RowKey` = `001_received` etc., `event`, `timestamp`, `detail` as JSON).

The data layer is two functions, `loadData()` and `loadEvents()`. Over http they try `api/dashboard` and `api/events?ticket=ID` first and fall back to the data file. A live API with those two routes would make the same page live without changing the UI.

## Decisions

1. **UI first, hosting later.** The static Web Apps managed API has no managed identity, so a live dashboard that keeps the keyless design needs "bring your own Functions", which requires the paid Standard plan. Building against a fixed data contract meant that decision did not block the work.
2. **Export snapshot now, live API later.** The export is free, needs no new infrastructure and keeps the keyless rule. It costs real-time updates.
3. **Outcomes are the main encoding.** Completed, Completed (mock), Escalated and Failed answer "what did the agent do with this ticket". Mock is a separate outcome on purpose, so the dashboard never presents a mocked reset as a real one.
4. **Escalation is shown as a result, not a failure.** Most escalations are the router working as designed (privileged, protected, disabled or unknown requester), and the "why escalated" panel makes that visible.
5. **Ticket text is treated as untrusted.** Subjects and reasons come from ticket input, so every value is HTML-escaped before it is rendered.
6. **The description stays out.** The audit dialog shows only what is stored, and says so. The dashboard cannot leak what Week 4 chose not to keep.
7. **Accessible by default.** Legend with counts, a Table view of the chart, keyboard-focusable bars and rows, light and dark themes, and a layout that works at phone width. The palette was run through a colourblind-separation check. One colour (the mock-outcome green) is below 3:1 contrast on the light surface, so it is never relied on alone: the legend carries the label and counts, tooltips name each segment, and the table view exists.
8. **Synthetic data is labelled.** The pill reads "Sample data (synthetic)" until a real export replaces it, then "Exported snapshot <date>".

## Verification

| Check | Result |
|---|---|
| Synthetic data, headless browser (desktop, phone width, dark mode) | No console errors. Layout checked by screenshot, and a phone-width table overflow was found and fixed (secondary columns hidden on small screens) |
| Fresh cloud run before export | Router **12/12**, triage **11/12** (same T04 urgency miss as Week 3) |
| Real export | `tickets: 37`. The dashboard shows 37 tickets over 2 days (25 on 18 Nov, 12 on 26 Nov) |
| Numbers reconcile | 21 escalated = 12 "triage recommended human review" (4 tickets x 3 runs) + 3 each for not found, disabled, privileged. 1 failed = the Week 4 failure test |
| Audit-trail dialog on real data | **Not yet confirmed.** Verified on synthetic data only |

## Gotchas

- **A pasted placeholder returns 401.** `?code=<function key>` was sent literally. Pull the key into a variable with `az functionapp keys list` instead of typing it.
- **Downloaded scripts are blocked** ("not digitally signed"). The file carries a from-the-internet flag. `Unblock-File <script>` fixes one file without loosening the execution policy.
- **`Timestamp` vs `timestamp`.** Table Storage returns a system `Timestamp`, and the events also have a custom `timestamp`. PowerShell's JSON parser is case-insensitive and fails on the duplicate. The export renames the system one before parsing.
- **Check file locations with `Get-ChildItem -Recurse`** when a script says "not recognized". The files had been moved flat instead of into `data/` and `scripts/`.
- **Windows PowerShell reads BOM-less UTF-8 as ANSI.** Patching a file with non-ASCII characters needs `Get-Content -Encoding UTF8`.
- **The chart skips days with no tickets**, so 18 Nov and 26 Nov sit side by side. Fine for a lab, misleading for a real trend.

- **A negative CLI check at one scope is not proof of absence.** `az consumption budget list` lists only subscription-scope budgets, and this budget is at the billing-account scope, so it printed nothing and the docs were briefly corrected the wrong way. Check the portal at the billing-account scope too.

## Cost control

- The export reads two small tables, so cost is negligible. Nothing new is deployed.
- Budget alert: US$10/month at 50% and 90% actual plus 100% forecast. *(Verified in the portal 27 Nov 2026: `budget-ai-support-agent`, US$10/month, billing-account scope, evaluated spend $0.08 (0.78%). Alerts verified on the budget's alert page the same day: Actual 50% (US$5), Actual 90% (US$9), Forecasted 100% (US$10), email recipient set, no action group.)*

## Open decisions

| Option | Needs | Trade-off |
|---|---|---|
| Snapshot (current) | Nothing new | Free, keyless, simple. Not real-time |
| Live: Static Web Apps Standard + separate read-only Function App | Standard plan, a second Function App with `Storage Table Data Reader` only | Real-time, still keyless. Costs money (price not yet verified) and adds setup |

## Open items

- [x] Budget exists (verified in the portal 27 Nov 2026: US$10/month, billing-account scope)
- [x] Alert thresholds and recipient verified on the budget's alert page (27 Nov 2026)
- [ ] **Confirm the audit-trail dialog on real data** (T01 and the `failtest-` ticket)
- [ ] Check the Static Web Apps Standard price in the portal, then choose live or snapshot
- [ ] Show empty days as zero in the daily chart
- [ ] Carried over: unit tests, quieter SDK logging, duplicate ticket IDs, the Key Vault `smoke-test` secret
- [ ] Week 6: polish, `decisions.md`, architecture diagram, cost breakdown, demo
