# Azure-Hosted AI Support Agent

A scaled-down, architecturally real version of an AI-driven IT support platform, built on Azure with Python. It ingests IT support tickets, triages them with Azure OpenAI, takes safe identity actions through Microsoft Graph, records a full audit trail, and shows the outcomes on a dashboard.

The design question this project answers: **how do you let a model act on identity systems without letting it make the security decisions?** The model suggests, and deterministic code decides.

> **Status:** The six-week build and two extensions (a real Okta MFA reset behind human approval, and approver identity proven by an Entra token) are done and verified live. Remaining work is optional (see [decisions.md](decisions.md), "What I would change at scale").

## What it does

1. Accepts a simulated IT ticket as JSON over HTTP.
2. Triages it with Azure OpenAI: category, urgency (P1 to P3), recommended action, confidence. Output is schema-constrained, with a code guardrail on urgency.
3. Routes it through a rules engine that verifies the requester in Entra ID through Microsoft Graph, then runs a handler, or escalates to a human.
4. Writes every step (received, triaged, routed or failed) to Table Storage as an audit trail.
5. Shows volumes, outcomes, escalation reasons and per-ticket audit trails on a static dashboard.

## Architecture

![Architecture: a ticket is validated, triaged by Azure OpenAI, checked by a code guardrail, then routed by deterministic gates to Graph lookups, mocked resets or a human. Every step is audited in Table Storage and a managed identity secures all calls.](docs/architecture.svg)

The boundary to notice is the dotted one: the model's output is untrusted, and everything to the right of it is deterministic code that fails closed to a human.

| Service | Role |
|---|---|
| Azure Functions (Python 3.11, Flex Consumption) | Ingest, triage, routing, audit writes |
| Azure OpenAI (`gpt-5.4-mini`, GlobalStandard) | Ticket classification with structured output |
| Microsoft Entra ID + Graph API | Real requester verification and group checks |
| Managed Identity | Credential-free auth to Graph, OpenAI and Table Storage |
| Table Storage | Audit trail (`ticketevents`) and ticket summaries (`tickets`) |
| Key Vault (RBAC) | Holds the one external credential, the Okta service app's private key. The Function reads it through a Key Vault reference, never in code |
| Okta (OAuth service app) | The real MFA reset, with an admin role scoped to one group |
| Entra app registration | Exposes the approver API: the `Approvals.Decide` scope and the `Approver` app role |
| Static HTML dashboard | Outcomes, escalation reasons, audit trails |

## Security design

- **No credentials in code, config or the repo.** Azure calls use the Function App's system-assigned managed identity (locally, the Azure CLI login). The one external credential, the Okta service app's private key, lives only in Key Vault and reaches the Function through a Key Vault reference.
- **The model suggests, code decides.** The router applies hard gates before anything runs: confidence of at least 0.7, a valid requester address, protected account names, requester exists and is enabled in Entra ID, and not a member of a privileged group. Anything else becomes a human escalation.
- **Fail closed.** Unknown actions, content-filter hits, Graph outages and exceptions all escalate to a human.
- **Ticket text is untrusted.** Platform content filter, prompt rules, enum-constrained output, a code guardrail on urgency, an allowlisted resource-to-group mapping, and HTML escaping on the dashboard.
- **Destructive actions need a human.** The MFA reset is real, in Okta, but only after a different person approves a single-use, expiring request and every gate is re-checked. The approver proves who they are with an Entra token and an `Approver` role, and cannot be the requester (checked by directory object ID). Password resets are still mocked. A kill switch reverts to mocks instantly.
- **Least privilege.** Graph is limited to `User.Read.All` and `GroupMember.Read.All` (application, read-only). Okta access is an OAuth service app whose admin role is scoped to one group, so Okta refuses anyone else.
- **Privacy.** The ticket description is deliberately not stored. The audit trail keeps the subject, structured results and the description length.
- **Cost-controlled.** One resource group (one-command teardown), a capped model deployment (10K tokens/minute) and a monthly budget alert.

Full reasoning and trade-offs: [decisions.md](decisions.md).

## Results

| Check | Result |
|---|---|
| Router outcomes, 12-ticket set on the deployed function | 12/12 |
| Triage (category, urgency, action where specified), same set | 11/12 (one defensible urgency judgement call, recorded in the docs) |
| Unit tests (offline, fake clients) | 207 passing |
| Real Okta MFA reset, end to end in the cloud | Request, self-approval refused (403), approval executed, replay refused (409), denial. The reset is confirmed in the Okta System Log. Since Week 8 the approver is read from a validated Entra token, and a call with only the function key is refused (401) |
| Cost | About €0.08 forecast for the month so far (27 Nov 2026) |

The 12-ticket set is a smoke test, not a benchmark. The router is deterministic, so its score reflects the rules, not model quality.

## Roadmap

| Week | Focus | Status |
|---|---|---|
| 1 | Foundation: resource group, Key Vault, Function App, managed identity, Graph permissions | Done |
| 2 | Ticket ingest and Azure OpenAI triage (content-filter handling, guardrails) | Done |
| 3 | Action router and Graph integration (safety rules, real lookups, mocked resets) | Done |
| 4 | Audit trail in Table Storage, retries, failure handling | Done |
| 5 | Dashboard (UI and real-data export; live hosting deliberately left open) | Done |
| 6 | Unit tests, decisions, README, cost breakdown, architecture diagram, demo walkthrough | Done |
| 7 | Extension: real Okta MFA reset behind human approval (OAuth service app, approval store, approve/deny endpoint) | Done |
| 8 | Extension: approver identity proven by an Entra token and app role (verified live) | Done |

## Documentation

- [Design decisions](decisions.md): the choices, why, and what each one cost
- [Week 1: Foundation and Architecture](docs/week-01.md)
- [Week 2: Ticket Ingest and Azure OpenAI Triage](docs/week-02.md)
- [Week 3: Action Router and Graph Integration](docs/week-03.md)
- [Week 4: Audit Trail, Error Handling and Retries](docs/week-04.md)
- [Week 5: Dashboard](docs/week-05.md)
- [Week 7: A real MFA reset behind human approval](docs/week-07.md)
- [Week 8: Prove who the approver is](docs/week-08.md)
- [Model comparison: gpt-5.4-mini vs nano](docs/model-comparison.md): measured accuracy, latency and cost
- [Cost breakdown](docs/cost-breakdown.md): what it cost, why, and an estimate at 100 and 1,000 tickets a day
- [Demo walkthrough](docs/demo.md): seven scenes you can run or read, from a routine request to a blocked injection

## Run it

Requires Python 3.11, Azure Functions Core Tools, and an Azure CLI login with access to the resources.

```powershell
cd functions
python -m venv .venv ; .\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
pytest -q                      # offline unit tests
func start                     # needs functions/local.settings.json (git-ignored)

# in another window: post the 12 sample tickets and compare to expected results
.\scripts\run-tickets.ps1

# export the audit tables and open the dashboard
cd ..\dashboard
.\scripts\export-dashboard-data.ps1 -Days 14
start .\index.html
```

`local.settings.json` holds the OpenAI endpoint, deployment name and storage account name. It contains no secrets, but it is kept out of git anyway.

To run it against your own Azure and Okta tenants you will need to change the resource names in `scripts/_cloud.ps1` and the sample tickets, then run `scripts\set-okta-reset.ps1` (Okta settings and kill switch) and `scripts\setup-approver-auth.ps1` (approver app registration). The lab accounts in the sample data are throwaway and will not exist in your tenant.

## Repository layout

```
azure-ai-support-agent/
├── README.md
├── decisions.md
├── docs/                 # one write-up per week
├── functions/            # Azure Functions app (Python)
│   └── tests/            # offline unit tests
├── dashboard/            # static dashboard and data export script
├── sample-tickets/       # 12-ticket test set with expected results
└── scripts/              # test runner, deployment and setup helpers (PowerShell, one Python smoke test)
```

## How I built this

I built this with Claude as a pair-programming and teaching partner, which is also how my day job works. I set the design questions, ran every command and live test myself, and made the calls: which model to keep, where the safety gates sit, what to refuse. Claude drafted code and docs that I reviewed, tested and sometimes rejected. The failures along the way (a leaked key that I rotated, a cleanup script that `-WhatIf` caught before it did harm) are written up in [docs/week-07.md](docs/week-07.md). The goal was to learn Azure, identity and AI-integrated IT operations by building something real, and to show that I can use AI tools critically.

## Known limits

- Password resets and KB suggestions are mocks. The identity checks, routing and the Okta MFA reset (after approval) are real.
- The approver is identified by a validated Entra token with an `Approver` app role, not by a name in the request (decision 16). The function key is still required as a second layer. A deployment that wants no human sign-in dependency would need a different approval design.
- The requester address comes from the ticket payload and is verified against the directory. In production it would come from an authenticated channel.
- The dashboard is a snapshot from an export, not real-time. Going live needs a paid hosting plan and a read-only API (see Week 5).
- Audit writes are best effort and synchronous.
- `GlobalStandard` can process requests outside the EU. Fine for synthetic tickets, not for real customer data.

## License

MIT, see [LICENSE](LICENSE). The sample data and lab accounts are synthetic.

## Author

David Roche, IT Operations Analyst. Built as a hands-on cloud, identity and AI-integrated IT operations project.
