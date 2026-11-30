# Real MFA reset in Okta, behind a human approval

Status: built and verified in the cloud on 27 Nov 2026 (see [week-07.md](week-07.md)). Replaces the mocked `mfa_reset_flag`.

## Goal
When triage recommends `mfa_reset_flag` and every existing gate passes, the agent does not reset anything. It records a pending approval. A named human approves, and only then does the agent call Okta to reset that user's factors. The model suggests, code gates, a human approves, code re-checks and executes.

## Flow
1. Ticket arrives, triage recommends `mfa_reset_flag`.
2. Router runs the existing gates (confidence, valid email, protected names, user exists and enabled, not privileged).
3. New: the user must also exist in Okta and be a member of the Okta group `AI-Agent-Resettable`. Otherwise escalate.
4. Router writes a row in the `approvals` table and returns status `pending_approval`. No Okta write happens.
5. Approver calls `POST /api/approvals/{ticket_id}/approve` (or `/deny`).
6. The approve handler re-runs the gates fresh, checks the approval has not expired and has not been used, then calls Okta `reset_factors`.
7. Audit events `approval_requested`, `approved` or `denied`, `executed` or `execution_failed` are written to `ticketevents`.

## Rules that must hold
- The approver cannot be the requester.
- Approval is single use (compare-and-swap on the row ETag, so a double click cannot reset twice).
- Approval expires after 4 hours.
- Gates are re-checked at execution time, not trusted from request time.
- Any exception while executing fails closed and is audited. No retry loop on a write.
- Okta can only act on members of `AI-Agent-Resettable` (enforced by Okta, not just by our code).
- Ticket text never reaches the Okta call. Only the verified user ID does.

## Okta side (least privilege)
- Group `AI-Agent-Resettable`: lab test users only. Never admins.
- OAuth 2.0 service app `ai-support-agent` (API Services), client authentication `private_key_jwt`, scopes `okta.users.read` and `okta.users.manage`.
- The app is assigned the Help Desk Administrator role scoped to the group `AI-Agent-Resettable` only, so Okta itself refuses to act on anyone else.
- The private key (JWK) lives only in Key Vault as `okta-private-jwk`, read at runtime by the Function's managed identity. The org URL and client ID are app settings (not secrets).
- The function exchanges a short-lived signed assertion for a short-lived access token on each execution. No long-lived credential exists.

### Why not an SSWS API token (tried first)
A token inherits the privileges of the admin who creates it, and the scoped Help Desk role cannot create tokens at all (no Security menu). Tokens also expire after 30 days without use, which fails silently on a lab that is idle for a month. Okta recommends OAuth 2.0 over SSWS.

## Data
`approvals` table: PK = ticket ID, RK = `approval`. Fields: `okta_user_id`, `target_login`, `action`, `status` (pending, approved, denied, executed, failed, expired), `requested_utc`, `expires_utc`, `approver`, `decided_utc`.

## Build order
1. Okta console setup and a manual API test (no code).
2. `okta.py` client (JWT assertion, token exchange, lookup, reset) with unit tests (fakes).
3. `approvals.py` store with unit tests.
4. Router change: `pending_approval` path and the Okta group gate.
5. Approve/deny endpoints and tests (self-approval, expiry, replay, privileged-after-request).
6. Cloud test end to end with alice.fed, then document and update the dashboard (new outcome `pending_approval`).

## Known limits to document
- Approver identity: v1 used a function key plus a name in the request. Week 8 replaced the name with a validated Entra token and the `Approver` app role (decision 16, `docs/week-08.md`).
- A reset removes factors only. The user must re-enrol Okta Verify at next sign-in, so the runbook must say how that is handled safely.
