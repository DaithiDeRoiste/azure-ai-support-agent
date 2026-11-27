# Model comparison: gpt-5.4-mini vs gpt-5.4-nano

Run on 27 Nov 2026 with `scripts/compare_models.py`. Same prompt, schema, guardrail and tickets for both; only the deployment differs. Raw per-call results: `docs/model-comparison-raw.json`.

| | `triage` (gpt-5.4-mini, GlobalStandard) | `triage-nano` (gpt-5.4-nano, DataZoneStandard) |
|---|---|---|
| Category accuracy | 100% | 100% |
| Recommended-action accuracy | 100% | 100% |
| Urgency accuracy | 89% | 63% |
| Mean confidence | 0.97 | 0.83 |
| Median latency | 1.42 s | 1.35 s |
| p95 latency | 4.36 s | 4.32 s |
| Avg tokens (in / out) | 620 / 99.5 | 620 / 103 |
| List price per 1M tokens (in / out) | $0.75 / $4.50 (Global) | $0.20 / $1.25 (Global; Data Zone not verified) |
| Cost per ticket at list price | about $0.0009 | about $0.00025 on Global; Data Zone not verified |

Scope: 12 tickets x 3 runs. Runs repeat the same inputs, so this is 12 independent samples, not 36. Treat it as a smoke test. Only fields a ticket has an expectation for are scored (T09, T11, T12 leave some open).

## What differed
- **Action and category were identical**, so the deterministic router would have taken the same path for both models on all 12 tickets.
- **Urgency is where nano slipped.** It raised T02 (password reset) and sometimes T03 (SharePoint access) from P3 to P2, and **lowered T10 (a security incident) from P1 to P2 in 2 of 3 runs**. Under-triaging a security ticket is the costly direction.
- **Confidence is lower and tighter to the 0.7 gate.** Nano sat at 0.78 to 0.86 where mini sat at 0.93 to 0.99. A slightly harder ticket could drop below 0.7 and escalate to a human more often.
- **Both models miss T04 the same way** (P2 against an expected P3), so the label or the prompt's urgency wording needs a look. It is not a model difference.
- **Latency was the same.** Nano gave no speed benefit here; the call time is dominated by something other than model size (network and the reasoning step).

## Decision
Keep `gpt-5.4-mini`. Nano saves roughly $0.0006 per ticket, about $2 a month at 100 tickets a day, and in exchange it misjudges urgency more and under-rates a security incident. The saving does not justify that. Nano is a reasonable candidate for a first-pass classifier if volume were far higher and the P1 behaviour were fixed with a better prompt or a second check.

## Caveats
- 12 tickets is too few for a statistical claim; a 50 to 100 ticket set would be needed.
- Data Zone pricing for nano was not found on the pricing page; the nano cost is the Global list price.
- Reproduce: `python scripts\compare_models.py triage triage-nano --runs 3`.
