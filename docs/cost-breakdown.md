# Cost breakdown

**Result:** The whole project cost **€0.07 for November 2026 so far** (portal, 27 Nov), with a forecast of about €0.08 for the month. Almost all of it is Azure OpenAI tokens. Everything else rounds to zero.

## What it actually cost

Source: Cost Management → Cost analysis, resource view, scope `rg-ai-support-agent`, month to date (27 Nov 2026).

| Resource | Type | Month to date |
|---|---|---|
| `aoai-aisupport-ezlyci` | Azure OpenAI (Cognitive Services) | **€0.07** |
| `staisupportezlyci` | Storage account (Table Storage, function files) | < €0.01 |
| `kv-aisupport-mzexo` | Key Vault | < €0.01 |
| `func-aisupport-ezlyci` | Function App (Flex Consumption) | €0.00 |
| **Total** | | **€0.07** |

The other resource group in the subscription, `defaultresourcegroup-neu`, is created automatically by Azure, is not part of this project, and shows €0.00.

**Caveats:**
- Cost data lags by up to about a day, so today's ticket runs may not be fully included. Treat €0.07 as a floor, not a final figure.
- The count of model calls behind this figure was not measured, so the per-ticket figure below comes from measured tokens times list price, not from the bill.
- The project is small enough that the free monthly grants (Functions) and minimum charges (Storage, Key Vault) hide most of the cost structure. The figures below describe what would matter at volume.

## Why each service costs what it does

| Service | Billing model | Why it is near zero here |
|---|---|---|
| Azure OpenAI | Per token, input and output (`gpt-5.4-mini`, GlobalStandard) | Test batches of a few dozen tickets on a handful of days, and the deployment is capped at 10K tokens/minute |
| Functions (Flex Consumption) | Per execution and memory time, with a free monthly grant | Well inside the grant |
| Table Storage | Per GB stored and per transaction, both tiny | A few dozen rows, a few hundred transactions |
| Key Vault | Per operation | Provisioned in Week 1. No code reads secrets now |
| Microsoft Graph | Free | Read-only lookups with application permissions |
| Dashboard | None | Static page opened from disk, fed by an export |

## Estimate at scale

**Published price** (Azure OpenAI pricing page, GPT-5.4 mini, Global): input $0.75 per 1M tokens, cached input $0.08, output $4.50. Data Zone (EU processing) is slightly higher: input $0.83, output $4.95.

**Measured tokens per ticket** (from `scripts/compare_models.py`, 12 tickets x 3 runs on the `triage` deployment, 27 Nov 2026): 620 input tokens and 99.5 output tokens on average. The earlier estimate (850 in, 150 to 300 out) was too high.

| | Input cost | Output cost | Per ticket |
|---|---|---|---|
| Global list price (GPT-5.4 mini) | $0.00047 | $0.00045 | about **$0.0009** |
| Data Zone list price (EU processing) | $0.00051 | $0.00049 | about **$0.0010** |

| Volume | Tickets per month | Model cost per month (USD, at the measured tokens) |
|---|---|---|
| Lab (today) | a few hundred in total | well under $3 (observed: €0.07) |
| 100 tickets/day | 3,000 | about $3 |
| 1,000 tickets/day | 30,000 | about $27 to $30 |

The token counts are measured; the dollar figures still apply published list prices to them, so they are a calculation, not a billed amount. Output tokens include hidden reasoning tokens.

Convert to EUR at the current rate. Prices are the published list prices and change, so re-check the pricing page before quoting them.

Model tokens are the only line that scales meaningfully. Functions, storage and Graph stay in the single digits or free at 1,000 tickets a day, and the dashboard hosting choice (Week 5) is the one decision that could add a fixed monthly cost.

## Levers if the bill ever mattered

- **Prompt caching.** The system prompt is identical on every call, so cached input ($0.08 per 1M against $0.75) would cut the input side sharply.
- **A smaller model.** `gpt-5.4-nano` on `DataZoneStandard` is the planned comparison (accuracy, latency, cost and EU processing in one test).
- **Trim the prompt and cap reasoning.** `max_completion_tokens` is already capped at 1,500, and the deployment is capped at 10K tokens/minute, which also limits a runaway loop.
- **Batch pricing** is about half price, but triage is interactive, so it only suits non-urgent backfills.
- **Data Zone costs about 10% more** than Global. That is the price of EU data residency for real customer data.

## Cost controls in place

- One resource group, one-command teardown: `az group delete --name rg-ai-support-agent --yes --no-wait`
- US$10/month budget (`budget-ai-support-agent`, billing-account scope) with alerts at 50% and 90% actual and 100% forecast. Alerts verified in the portal (27 Nov 2026) with an email recipient and no action group. Budgets alert but do not cap spending.
- Model deployment capped at 10K tokens per minute.
- A cost check at the end of each session (Cost Management → Cost analysis).

## To cross-check against the bill

In the portal, open `aoai-aisupport-ezlyci` → Monitoring → Metrics. Add **Azure OpenAI Requests** and **Processed Inference Tokens** (split by token type) for the month. Divide tokens by requests and compare with the 620 in / about 100 out measured by the script.

## What a real deployment would add

- A paid dashboard host plus a read-only API, if a live dashboard is wanted (Week 5, price to be checked in the portal).
- Log Analytics or Application Insights for monitoring (not enabled here, to avoid ingestion costs).
- Queued audit writes (a storage queue or Service Bus).
- An evaluation set that is run on every prompt or model change.
- EU data-zone processing for real customer data.
