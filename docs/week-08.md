# Week 8: prove who the approver is

**Goal.** Replace "the approver is whoever the request says" with "the approver is whoever Entra says". Week 7 left this as the weakest point: the function key authorised the call and the approver's name was trusted from the body.

## What was built

| Piece | What it does |
|---|---|
| `functions/entra_auth.py` | Validates an Entra access token and returns the approver's name and object ID, or a refusal code. |
| `functions/function_app.py` | The decision route reads `Authorization: Bearer ...`; `APPROVER_AUTH` selects `entra` (default) or the legacy `body` mode. |
| `functions/approval_flow.py` | Compares the verified object ID with the requester's Entra ID before claiming the approval. Records the object ID in the audit event. |
| `scripts/setup-approver-auth.ps1` | Creates the `AI Support Approver API` app registration, scope, `Approver` role and assignment, and sets the Function App settings. Supports `-WhatIf`; re-runnable. |
| `scripts/decide-approval.ps1` | Gets a token for the signed-in `az` user and sends it. No name to type. |
| Tests | `test_entra_auth.py`, `tokens.py`, and ten new route tests. 207 passing (was 165). |

## What the service checks, in order

1. The header is a well-formed `Bearer` token under 8 KB.
2. The signature verifies against our tenant's published keys, RS256 only.
3. `exp`, `nbf`, `iat`, `iss`, `aud` and `sub` are present; the token is in date (60 seconds of clock skew allowed).
4. Audience is this API; issuer and `tid` are our tenant.
5. The token has `scp`, so it is a signed-in person and not an app-only token.
6. The `roles` claim contains `Approver`.
7. The object ID is not the requester's, looked up in Entra by object ID rather than by name.

Failures return 401 (not authenticated), 403 (authenticated but not allowed), or 503 (could not validate or not configured). No response or log line contains the token.

## Decisions worth saying out loud

- **Fail closed on configuration.** If the tenant or client ID is missing or malformed the endpoint returns 503. It never falls back to trusting a name. The old behaviour needs an explicit `APPROVER_AUTH=body`.
- **Algorithm is pinned.** The code never reads the algorithm from the token header, which closes the `none` and HS256-with-public-key attacks. Both have tests.
- **Self-approval is checked before the approval is claimed.** A refused attempt leaves the approval pending for a real approver.
- **No new secret.** The app registration has no client secret. The Azure CLI is pre-authorised for the scope, so a signed-in approver gets a token without a consent prompt.

## Tests

- 32 token tests and 10 route tests added. They sign tokens with a throwaway key, so nothing reaches Microsoft.
- **Mutation checks: 14 of 14 deliberate breaks were caught.** The breaks were: no audience check, algorithm taken from the header, no role check, no `scp` check, no tenant check, no issuer check, unconfigured treated as open, default mode `body`, a body name overriding the token, no object-ID self-check, object ID not audited, unknown mode treated as open, `exp` not required, and a huge clock skew.

## Run it

```powershell
# 1. Preview, then create the app registration and switch the Function App over
#    (the Approver role goes to the user you are signed in to az as; add -ApproverUpn to pick someone else)
.\scripts\setup-approver-auth.ps1 -WhatIf
.\scripts\setup-approver-auth.ps1

# 2. Deploy the new code, then a ticket and a decision
func azure functionapp publish func-aisupport-ezlyci
.\scripts\send-ticket.ps1 ...
.\scripts\decide-approval.ps1 -TicketId <id> -Decision approve
```

## Verification (live, 30 Nov 2026, ticket `entra-demo-1`)

- [x] A decision with only the function key and no token returns 401 `missing_token`, and the ticket stays `pending_approval`.
- [ ] A signed-in user without the `Approver` role cannot obtain a token, or gets 403 `not_an_approver`. *(Not tried live: only one account is assigned. Covered by unit tests.)*
- [x] An approver with the role approves: 200 `executed`, with the approver taken from the token (`davidmichaelroche@gmail.com`, a guest account in the lab tenant). *(Okta System Log not re-checked for this run.)*
- [x] The `101_approved` audit event contains the approver's object ID alongside the name.
- [x] Replaying the same decision returns 409 `already_decided`.

## Known limits

- A token is valid for about an hour. Conditional Access (compliant device, MFA) on the API would narrow that window.
- The approver must have an account in this tenant. A guest (here a personal Microsoft account invited into the lab tenant) works because its token is issued for the tenant; a token from any other tenant is refused by the issuer and tenant checks.
- Approvers still find pending requests by polling; there is no Teams or email notification.

## Getting the repo ready to be public

- No secrets are tracked, and none appear anywhere in the git history (searched for private keys, keys in URLs, storage keys, SAS signatures and tokens). The only key-shaped text is a dummy value in a unit test.
- The Okta org URL and service-app client ID were hard-coded in two scripts. They now come from parameters (`set-okta-reset.ps1 -OrgUrl ... -ClientId ...`) or environment variables (`okta_smoke_test.py`). They are not secrets (the app authenticates with a private key held only in Key Vault), but a public repo does not need to name the org. They still appear in older commits.
- Lab account names (`*.test@` addresses on the lab tenant's domains) remain in the sample tickets, tests and dashboard snapshot. They are throwaway accounts. Anyone who wants to run the project replaces them with their own.
- The Function App is reachable at a public hostname, but every route needs the function key, and the approval route also needs an Entra token with the `Approver` role.
