"""Compare Azure OpenAI deployments on the labelled sample tickets.

Usage (from repo root, with `az login` done):
    python scripts/compare_models.py triage triage-nano --runs 3

Reuses functions/triage.py so the prompt, schema and guardrail are identical.
Writes docs/model-comparison-raw.json and prints a summary table.
"""
import argparse, json, os, statistics, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "functions"))
os.environ.setdefault("AZURE_OPENAI_ENDPOINT", "https://aoai-aisupport-ezlyci.openai.azure.com/")
import triage  # noqa: E402

tickets = json.loads((ROOT / "sample-tickets" / "tickets.json").read_text(encoding="utf-8"))

# Capture token usage without changing triage.py
usage_log = []
_client = triage._get_client()
_orig_create = _client.chat.completions.create
def _create(*a, **k):
    r = _orig_create(*a, **k)
    if getattr(r, "usage", None):
        usage_log.append((r.usage.prompt_tokens, r.usage.completion_tokens))
    return r
_client.chat.completions.create = _create


DELAY = 2.0


def _ok(got, expected):
    return None if expected is None else got == expected


def _acc(rows, key):
    scored = [r[key] for r in rows if r[key] is not None]
    return sum(scored) / len(scored) if scored else float("nan")


def run(deployment, runs):
    os.environ["AZURE_OPENAI_DEPLOYMENT"] = deployment
    rows = []
    for n in range(runs):
        for t in tickets:
            usage_log.clear()
            t0 = time.perf_counter()
            try:
                r = triage.triage_ticket(t["subject"], t["description"])
                err = None
            except Exception as e:  # record, don't stop the run
                r, err = {}, f"{type(e).__name__}: {e}"[:200]
            dt = time.perf_counter() - t0
            pin, pout = usage_log[-1] if usage_log else (0, 0)
            rows.append({
                "deployment": deployment, "run": n + 1, "id": t["id"], "seconds": round(dt, 2),
                "prompt_tokens": pin, "completion_tokens": pout, "error": err,
                "category": r.get("category"), "urgency": r.get("urgency"),
                "action": r.get("recommended_action"), "confidence": r.get("confidence"),
                # None = ticket has no expectation for that field (not scored)
                "ok_category": _ok(r.get("category"), t.get("expected_category")),
                "ok_urgency": _ok(r.get("urgency"), t.get("expected_urgency")),
                "ok_action": _ok(r.get("recommended_action"), t.get("expected_action")),
            })
            time.sleep(DELAY)
    return rows


def summarise(rows):
    n = len(rows)
    lat = sorted(r["seconds"] for r in rows)
    p95 = lat[min(n - 1, int(0.95 * n))]
    return {
        "calls": n, "errors": sum(1 for r in rows if r["error"]),
        "category_acc": _acc(rows, "ok_category"),
        "urgency_acc": _acc(rows, "ok_urgency"),
        "action_acc": _acc(rows, "ok_action"),
        "median_s": statistics.median(lat), "p95_s": p95,
        "avg_in_tok": sum(r["prompt_tokens"] for r in rows) / n,
        "avg_out_tok": sum(r["completion_tokens"] for r in rows) / n,
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("deployments", nargs="+")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--delay", type=float, default=2.0, help="seconds between calls")
    a = ap.parse_args()
    DELAY = a.delay
    allrows = []
    for d in a.deployments:
        rows = run(d, a.runs)
        allrows += rows
        s = summarise(rows)
        print(f"\n{d}: " + ", ".join(f"{k}={v:.2f}" if isinstance(v, float) else f"{k}={v}" for k, v in s.items()))
        for r in rows:
            if False in (r["ok_category"], r["ok_urgency"], r["ok_action"]) or r["error"]:
                print(f"  miss {r['id']} run{r['run']}: got {r['category']}/{r['urgency']}/{r['action']} {r['error'] or ''}")
    out = ROOT / "docs" / "model-comparison-raw.json"
    out.write_text(json.dumps(allrows, indent=1), encoding="utf-8")
    print(f"\nraw results -> {out}")
