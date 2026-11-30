# Week 7 (extension): A real MFA reset, behind a human approval

**Goal:** Replace the mocked `mfa_reset_flag` with a real reset in Okta, without letting the model, a replayed request or the requester trigger it on their own.
**Result:** A ticket asking for an MFA reset now ends in `pending_approval`. A different person approves through an endpoint, the gates are re-checked, and only then does the agent call Okta once. Verified end to end in the cloud against a lab user, with the reset visible in Okta's System Log. Design: [okta-mfa-reset-design.md](okta-mfa-reset-design.md). Decisions: 13 to 15 in [decisions.md](../decisions.md).

## What was built

| Component | Detail |
|---|---|
| Okta app `ai-support-agent` | OAuth 2.0 service app (API Services), `private_key_jwt`, scopes `okta.users.read` and `okta.users.manage`, DPoP off |
| Okta role | Help Desk Administrator, scoped to the group `AI-Agent-Resettable` only (one lab user in it) |
| Key | Private JWK stored only in Key Vault (`okta-private-jwk`), reached by the Function through a Key Vault reference and its managed identity |
| `functions/okta.py` | Builds the signed assertion, exchanges it for a short-lived token (cached), `get_user` and `reset_factors`. Never logs tokens, keys or response bodies |
| `functions/approvals.py` | Approval store (`approvals` table) with the state machine and ETag compare-and-swap |
| `functions/action_router.py` | `mfa_reset_flag` now verifies the Okta account and records a pending approval. Cannot call `reset_factors` |
| `functions/approval_flow.py` | The only code that can reset: decide, re-check gates, reset once, record the outcome |
| `POST /api/approvals/{ticket}/decision` | Function-key protected. Body: `approver`, `decision` (`approve` or `deny`) |
| `OKTA_RESET_ENABLED` | Kill switch. Off (default) keeps the old mock |
| `scripts/` | `set-okta-reset.ps1` (settings and kill switch), `send-ticket.ps1`, `decide-approval.ps1`, `store-okta-key.ps1`, `okta_smoke_test.py` |
| Dashboard | New outcome "Awaiting approval" (violet, validated against the existing palette in both themes) |

## The flow

1. Triage recommends `mfa_reset_flag`.
2. Router gates: confidence, valid address, protected names, Entra user exists and is enabled, not privileged.
3. Okta gates: the account exists, is inside the app's scope, is `ACTIVE`, and its login matches the requester.
4. A pending approval is written (it expires in 4 hours). Status `pending_approval`. Nothing has changed in Okta.
5. A different person calls the decision endpoint.
6. On approve, every gate runs again, then `reset_factors` is called once. On deny, Okta is never touched.
7. The approval row, the audit events and the dashboard row are updated: `completed` (reset done), `escalated` (denied or expired) or `failed` (blocked or error).

## Verified in the cloud (27 Nov 2026)

| Step | Result |
|---|---|
| Token with the signed key | OK, exactly the two scopes granted |
| Read a user inside the group / outside it | 200 / 403 `E0000006` (Okta enforces the scope) |
| Ticket T01 (`alice.fed`, lost Okta Verify) | `mfa_reset_flag -> approval_requested [pending_approval]` |
| Approve as the requester | HTTP 403 `self_approval` |
| Approve as someone else | `executed` |
| Approve again | HTTP 409 `already_decided` |
| Okta System Log | "Reset all factors for user" and "Reset factor for user", both `SUCCESS`, actor `ai-support-agent`, target the lab user |
| Second ticket, denied | `denied` |

Tests: 165 offline (was 68). Mutation checks: every deliberate break of the new code was caught (approval store 6/6, router 8/8, approval flow 15/15, Okta client 5/5), after tightening one assertion that was too loose.

## Gotchas

- **Help Desk Administrator cannot create API tokens** (no Security menu), and an SSWS token inherits its creator's privileges and expires after 30 days without use. That is why the agent is an OAuth service app instead.
- **The key must be selected and saved on the app.** Adding a key and clicking Done is not enough: without the final Save and "Public key / Private key" selected, the token request fails with 401 `invalid_client`.
- **Okta's copied JWK is multi-line.** `Get-Clipboard` returns an array, which PowerShell splits into several arguments; `az` rejected them and printed them back, including the private fields. That key (and a second one, after a repeat) appeared in a chat and a terminal, so both were treated as compromised and replaced. Lesson: never pass a secret on a command line from the clipboard; `scripts/store-okta-key.ps1` validates it, writes it through a temp file and prints one safe line.
- **A `PROVISIONED` user has no factors to reset.** The lab user had never finished activation. The router now requires `ACTIVE`.
- **`ConvertFrom-Json` in Windows PowerShell 5.1** passes an array down the pipeline as one object; wrap the call in parentheses.
- **`defaultHostName` is empty** for this Flex Consumption app, so the helper builds the host from the app name, as the Week 5 demo already did.
- **Windows PowerShell 5.1 hides HTTP error bodies** from `Invoke-RestMethod`; the helper reads the response stream.
- **A dry run caught a bug that would have disabled the live key.** The first version of the Key Vault cleanup script mishandled a JSON array in Windows PowerShell 5.1 and listed the *current* secret version among the old ones. `-WhatIf` showed it before anything changed. The script now parses into a variable first, and it also refuses to run unless the current version validates as a private key. Lesson: destructive scripts get `-WhatIf` and a read-only plan first, and the plan is read, not skimmed.
- **Key Vault references** need the Function's identity to hold `Key Vault Secrets User` on the vault; `set-okta-reset.ps1` checks and grants it.

## Open items

- [x] Okta's System Log shows no reset event for the denied ticket (`okta-demo-2`) *(confirmed 27 Nov 2026)*.
- [x] In Okta, the app's Public keys list holds only the current key (`BSlKIkOv...`) and `svc-ai-agent` is deactivated *(confirmed 27 Nov 2026)*.
- [x] Key Vault: the two junk versions of `okta-private-jwk` (from the failed clipboard attempts, not keys) are disabled, and the Week 1 `smoke-test` secret is soft-deleted, using `scripts/cleanup-keyvault.ps1` *(27 Nov 2026; the smoke test still passes with the surviving key)*.
- [x] Approver identity: validate an Entra token and an approver role instead of trusting the name in the body *(built in Week 8, see `docs/week-08.md`)*.
- [ ] Expiry is covered by unit tests only (four hours is too long to wait live).
- [ ] The reset removes factors only. The runbook must say how the user re-enrols safely (for example in person or on a verified call).
- [ ] Narrow the Okta role to a custom one that can only reset authenticators; enable DPoP.
- [x] The architecture diagram now shows the approval path.
- [x] Dashboard data re-exported to include the new tickets (`export-dashboard-data.ps1 -Days 14`, 27 Nov 2026).
