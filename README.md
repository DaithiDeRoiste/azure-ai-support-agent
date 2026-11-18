# Azure-Hosted AI Support Agent

A scaled-down, architecturally real version of an AI-driven IT support platform, built on Azure. The agent ingests IT support tickets, triages them with Azure OpenAI, takes automated identity actions through Microsoft Graph, and records a full audit trail.

> **Status: in progress.** Week 1 (secure foundation) is complete and verified. See the roadmap below.

## What it does (target design)

1. Accepts a simulated IT ticket (JSON over HTTP)
2. Classifies and triages it with Azure OpenAI: category, urgency (P1-P3), recommended action
3. Routes to an automated action, such as a user lookup or group-membership check, via Microsoft Graph
4. Logs every event (ingest, triage, action, outcome) to Table Storage as a queryable audit trail
5. Surfaces tickets and outcomes in a lightweight dashboard

## Architecture

```
[Ticket Input / API]
        |
[Azure Function: Ingest]
        |
[Azure OpenAI: Triage & Classification]
        |
[Azure Function: Action Router]
      /        |         \
[Graph API] [Table Storage] [Mock Resolver]
                 |
        [Static Web App: Dashboard]
```

| Service | Role |
|---|---|
| Azure Functions (Python 3.11, Flex Consumption) | Serverless backend: ingest, triage, action routing |
| Azure OpenAI | Ticket classification and response drafting |
| Microsoft Entra ID + Graph API | Real identity lookups and group checks |
| Key Vault (RBAC) | Secrets management |
| Managed Identity | Credential-free service-to-service auth |
| Table Storage | Ticket log and audit trail |
| Static Web Apps | Dashboard frontend |

## Security design

- **No stored credentials.** The Function App authenticates to Key Vault and Microsoft Graph using its system-assigned managed identity. There is no client secret to store, rotate, or leak.
- **Least privilege.** Key Vault access is read-only (`Key Vault Secrets User`). Graph access is limited to `User.Read.All` and `GroupMember.Read.All` application permissions.
- **RBAC over access policies** for Key Vault authorization.
- **Cost-controlled.** Single resource group (one-command teardown) and a monthly budget alert.

## Roadmap

| Week | Focus | Status |
|---|---|---|
| 1 | Foundation: resource group, Key Vault, Function App, Managed Identity, Graph permissions, auth-chain smoke test | Done |
| 2 | Ticket ingest and Azure OpenAI triage (10-ticket test set, content-filter handling, guardrails) | Done |
| 3 | Action router and Graph integration (safety rules, real Graph lookups, mocked resets, 12-ticket test set) | Done |
| 4 | Audit trail in Table Storage, retries, failure handling | Done |
| 5 | Dashboard | Planned |
| 6 | Polish, documentation, cost breakdown, demo | Planned |

## Documentation

- [Week 1: Foundation and Architecture](docs/week-01.md): what was built, access model, decisions, and gotchas
- [Week 2: Ticket Ingest and Azure OpenAI Triage](docs/week-02.md): model choice, security findings, test results
- [Week 3: Action Router and Graph Integration](docs/week-03.md): router rules, design decisions, test results
- [Week 4: Audit Trail, Error Handling and Retries](docs/week-04.md): table schema, retry strategy, failure-path verification

## Repository layout

```
azure-ai-support-agent/
├── README.md
├── docs/
│   └── week-01.md
└── functions/          # Azure Functions app (Python)
```

Also in the repo: `sample-tickets/` (12-ticket test set) and `scripts/` (test runner). Planned additions: `decisions.md`, `architecture/`, `dashboard/`.

## Author

David Roche, IT Operations Analyst. Built as a hands-on cloud, identity, and AI-integrated IT operations project.
