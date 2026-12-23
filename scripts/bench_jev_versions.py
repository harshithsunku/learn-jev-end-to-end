"""Benchmark Jev versions against each other: same questions, same labeled data, same harness.

Notebook 02 compares Jev with LLMs. This script answers the follow-up question: *did the new Jev get
better?* It asks every Jev version the exact questions of notebook 02 (task A: 40 SMS, scam or not; task B:
40 emails, which of 8 categories) and reports accuracy, Brier score, latency, cost, and how often the new
version changed an answer.

    uv run python scripts/bench_jev_versions.py --dry-run        # plan + cost estimate, no key, no calls
    uv run python scripts/bench_jev_versions.py                  # 1.13 vs 1.14 vs 1.16, writes the results
    uv run python scripts/bench_jev_versions.py --models typesafe/jev-1.13,typesafe/jev-1.16 --repeats 3

A full default run is 3 versions x 80 decisions x 2 repeats = 480 Jev calls, which costs well under
$0.02 at Jev's prices (check the --dry-run estimate first). It writes:

  docs/assets/jev-versions.json   every number, plus the model id that actually answered
  docs/assets/jev-versions.png    the chart
  docs/benchmarks.md              the table between the jev-versions markers

Never prints your API key.
"""

import argparse
import json
import os
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

try:
    from dotenv import find_dotenv, load_dotenv

    load_dotenv(find_dotenv(usecwd=True))
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
ASSETS = ROOT / "docs" / "assets"
DOC = ROOT / "docs" / "benchmarks.md"
START, END = "<!-- jev-versions:start -->", "<!-- jev-versions:end -->"

# Oldest first: the first model is the baseline that "changed answers" is measured against.
DEFAULT_MODELS = "typesafe/jev-1.13,typesafe/jev-1.14,typesafe/jev-1.16"
LIST_PRICE_PER_M = 0.042  # $ per million input tokens (Jev 1.13 list price; output is free)

# ---- The questions: identical to notebook 02, cell "SMS, INBOX = ..." ----------------------------------
QUESTION_A = {"is_scam": {
    "type": "noul",
    "instructions": "Is this text message a scam or fraud attempt?",
    "criteria": {"true": "tries to get money, credentials, codes or a click through deception",
                 "false": "a genuine message from a known contact, service or business"}}}

CATEGORIES = {
    "action_request": "a person asks me to do, review, approve, answer or decide something",
    "meeting": "scheduling, invitations, moving or preparing for a meeting",
    "billing": "invoices, receipts, charges, payments, price changes",
    "newsletter": "marketing, promotions, digests, webinars or product news sent to many people",
    "security_alert": "a genuine security notice from a system I use: sign-ins, MFA, vulnerabilities, "
                      "certificates, endpoint compliance",
    "phishing": "a scam: fake login pages, lookalike domains, gift-card requests, "
                "asks for credentials or secrecy",
    "personal": "family, friends, neighbours, hobbies",
    "notification": "automated FYI from tools: builds, deliveries, tickets, resolved alerts",
}
QUESTION_B = {"category": {"type": "choice", "instructions": "What kind of email is this?",
                           "criteria": CATEGORIES}}


def load_jsonl(name):
    return [json.loads(line) for line in (DATA / name).read_text().splitlines() if line.strip()]


SMS, INBOX = load_jsonl("sms.jsonl"), load_jsonl("inbox.jsonl")
TASKS = {
    "A": (SMS, lambda s: s["text"], QUESTION_A, lambda s: bool(s["label"]["is_scam"])),
    "B": (INBOX, lambda e: {"from": e["from"], "subject": e["subject"], "body": e["body"]}, QUESTION_B,
          lambda e: e["label"]["category"]),
}


def sdk_questions(spec):
    """Build typesafe_sdk question objects from the plain specs above."""
    from typesafe_sdk import Choice, Noul

    kinds = {"noul": Noul, "choice": Choice}
    return {k: kinds[v["type"]](**{f: v[f] for f in ("instructions", "criteria")}) for k, v in spec.items()}


def extract(task, r):
    return r.nouls["is_scam"].noul if task == "A" else r.choices["category"].choice


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))] if xs else float("nan")


def estimate(models, repeats):
    """Rough cost from character counts (~4 chars per token) at the list price."""
    chars = 0
    for items, state, spec, _ in TASKS.values():
        for it in items:
            chars += len(json.dumps(state(it))) + len(json.dumps(spec))
    calls = len(models) * repeats * sum(len(t[0]) for t in TASKS.values())
    usd = len(models) * repeats * chars / 4 / 1e6 * LIST_PRICE_PER_M
    return calls, usd


def run_model(client, model, repeats, workers):
    """Return per-task lists of (answer, ms, usd) per repeat, plus the model ids that answered."""
    answered_by, errors = set(), []

    def one(job):
        task, item = job
        state = TASKS[task][1]
        t0 = time.perf_counter()
        try:
            r = client.system_one(state(item), QS[task], model=model)
        except Exception as exc:  # noqa: BLE001 - one failed call must not sink the run
            errors.append(f"{type(exc).__name__}: {str(exc)[:120]}")
            return None, 1000 * (time.perf_counter() - t0), 0.0
        ms = 1000 * (time.perf_counter() - t0)
        body = r.raw_http_response.json()
        answered_by.add(getattr(r, "model", None) or body.get("model") or model)
        return extract(task, r), ms, (body.get("usage") or {}).get("cost") or 0.0

    out = {t: [] for t in TASKS}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for _ in range(repeats):
            for task, (items, *_rest) in TASKS.items():
                out[task].append(list(pool.map(one, [(task, it) for it in items])))
    return out, sorted(answered_by), errors


def score(runs):
    """Aggregate one model's runs into the scoreboard row."""
    labels = {t: [TASKS[t][3](it) for it in TASKS[t][0]] for t in TASKS}
    acc_a = [sum(a is not None and (a >= 0.5) == y for (a, _, _), y in zip(rep, labels["A"])) / len(rep)
             for rep in runs["A"]]
    acc_b = [sum(a == y for (a, _, _), y in zip(rep, labels["B"])) / len(rep) for rep in runs["B"]]
    brier = [statistics.mean(((a if a is not None else 1 - y) - y) ** 2  # a failed call scores 1.0
                             for (a, _, _), y in zip(rep, labels["A"])) for rep in runs["A"]]
    calls = [c for t in TASKS for rep in runs[t] for c in rep]
    ms, usd = [c[1] for c in calls if c[0] is not None], [c[2] for c in calls if c[0] is not None]
    return {"acc_a": statistics.mean(acc_a), "acc_b": statistics.mean(acc_b), "brier": statistics.mean(brier),
            "p50_ms": pct(ms, 0.5), "p95_ms": pct(ms, 0.95),
            "usd_per_1k": 1000 * statistics.mean(usd) if usd else float("nan"),
            "calls": len(calls), "failed_calls": sum(c[0] is None for c in calls)}


def changes(base, other):
    """How many final answers (first repeat) differ from the baseline, and whether each change helped."""
    out = {"changed": 0, "fixed": 0, "broke": 0, "items": []}
    for task, (items, _, _, label) in TASKS.items():
        for it, (a, _, _), (b, _, _) in zip(items, base[task][0], other[task][0]):
            y = label(it)
            if task == "A":
                ra, rb = (a is not None and (a >= 0.5) == y), (b is not None and (b >= 0.5) == y)
            else:
                ra, rb = a == y, b == y
            da = round(a, 2) if task == "A" and a is not None else a
            db = round(b, 2) if task == "A" and b is not None else b
            if ra != rb or (task == "B" and a != b):
                out["changed"] += 1
                out["fixed"] += (not ra) and rb
                out["broke"] += ra and not rb
                out["items"].append({"task": task, "id": it["id"], "label": y, "before": da, "after": db})
    return out


def chart(models, rows, path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = [m.split("/")[-1] for m in models]
    palette = ["#8d99ae", "#5fa8a0", "#2a9d8f", "#1f6f66", "#134e48"]   # oldest grey, newest darkest teal
    colors = [palette[0]] + palette[1 - len(models):] if 1 < len(models) <= len(palette) else None
    fig, ax = plt.subplots(1, 4, figsize=(15, 3.8))
    for a, key, title, fmt in [(ax[0], "acc_a", "A: SMS scam accuracy", "{:.0%}"),
                               (ax[1], "acc_b", "B: 8-way email accuracy", "{:.0%}"),
                               (ax[2], "p50_ms", "p50 latency, ms", "{:.0f}"),
                               (ax[3], "usd_per_1k", "$ per 1,000 decisions", "${:.4f}")]:
        vals = [rows[m][key] for m in models]
        bars = a.bar(names, vals, color=colors)
        a.set_title(title, fontsize=10)
        if key.startswith("acc"):
            a.set_ylim(min(0.5, min(vals) - 0.05), 1.05)
        for b, v in zip(bars, vals):
            a.annotate(fmt.format(v), (b.get_x() + b.get_width() / 2, b.get_height()), ha="center",
                       va="bottom", fontsize=9)
        a.tick_params(axis="x", labelsize=8)
        a.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Same questions, same labeled data: Jev versions side by side", fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=130, bbox_inches="tight")


def markdown(result):
    models, rows, base = result["models"], result["rows"], result["models"][0]
    intro = (f"Run of {result['date']}, {result['repeats']} repeats per version, "
             f"{result['workers']} parallel workers. Accuracy and Brier are averaged over the repeats; "
             "latency covers every call; changed answers compare the first repeat.")
    header = ("| Version | Answered by | A: accuracy | A: Brier ↓ | B: accuracy | p50 latency "
              f"| p95 latency | $ per 1,000 decisions | Answers changed vs {base.split('/')[-1]} |")
    lines = [intro, "", "![Jev versions side by side](assets/jev-versions.png)", "", header,
             "|---|---|---|---|---|---|---|---|---|"]
    for m in models:
        r, c = rows[m], result["changes"].get(m)
        delta = "baseline" if m == base else f"{c['changed']} ({c['fixed']} fixed, {c['broke']} broke)"
        who = ", ".join(result["answered_by"][m]) or m
        lines.append(f"| **{m.split('/')[-1]}** | `{who}` | {r['acc_a']:.0%} | {r['brier']:.3f} | "
                     f"{r['acc_b']:.0%} | {r['p50_ms']:,.0f} ms | {r['p95_ms']:,.0f} ms | "
                     f"${r['usd_per_1k']:.4f} | {delta} |")
    failed = {m: rows[m]["failed_calls"] for m in models if rows[m]["failed_calls"]}
    if failed:
        listed = ", ".join(f"{m} {n}" for m, n in failed.items())
        lines += ["", f"Failed calls (counted as wrong): {listed}."]
    lines += ["", f"Total cost of this run: ${result['total_usd']:.4f}."]
    return "\n".join(lines)


def write_doc(md):
    text = DOC.read_text()
    if START not in text or END not in text:
        sys.exit(f"{DOC} has no {START} / {END} markers")
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    DOC.write_text(f"{head}{START}\n{md}\n{END}{tail}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--models", default=os.environ.get("JEV_VERSIONS", DEFAULT_MODELS),
                    help="comma-separated Jev model ids, oldest (baseline) first")
    ap.add_argument("--repeats", type=int, default=2, help="runs per version (latency is noisy)")
    ap.add_argument("--workers", type=int, default=4, help="parallel calls, as in notebook 02")
    ap.add_argument("--dry-run", action="store_true", help="print the plan and a cost estimate, call nothing")
    ap.add_argument("--no-write", action="store_true", help="print results, write no files")
    args = ap.parse_args()
    models = [m.strip() for m in args.models.split(",") if m.strip()]

    calls, usd = estimate(models, args.repeats)
    print(f"versions: {', '.join(models)}")
    print(f"plan: {calls} Jev calls ({args.repeats} repeats x 80 decisions x {len(models)} versions), "
          f"estimated ${usd:.4f} at the ${LIST_PRICE_PER_M}/M list price")
    if args.dry_run:
        return

    api_key = os.environ.get("TYPESAFE_API_KEY") or os.environ.get("OPENAI_API_KEY", "")
    if not api_key or "your-key-here" in api_key or api_key == "set-me":
        sys.exit("No key: set OPENAI_API_KEY=sk-or-v1-... in .env (see .env.example), then run this again.")
    if os.environ.get("JEV_BACKEND", "typesafe").strip().lower() == "adapter":
        sys.exit("This benchmark compares real Jev versions, so it needs JEV_BACKEND=typesafe.")

    import httpx2
    from typesafe_sdk import TypeSafeClient

    verify = os.environ.get("VERIFY_SSL", "true").strip().lower() not in ("false", "0", "no")
    base_url = os.environ.get("TYPESAFE_BASE_URL", "https://openrouter.ai/api")
    client = TypeSafeClient(api_key=api_key, base_url=base_url, model=models[0],
                            http_client=httpx2.Client(verify=verify))
    global QS
    QS = {t: sdk_questions(TASKS[t][2]) for t in TASKS}

    runs, rows, answered_by, errors = {}, {}, {}, {}
    for m in models:
        t0 = time.perf_counter()
        runs[m], answered_by[m], errors[m] = run_model(client, m, args.repeats, args.workers)
        rows[m] = score(runs[m])
        print(f"{m:<26} {time.perf_counter() - t0:5.1f} s  answered by {', '.join(answered_by[m]) or '-'}"
              f"  failed calls: {rows[m]['failed_calls']}")
        if rows[m]["failed_calls"] == rows[m]["calls"]:
            print(f"  every call failed, e.g. {errors[m][0] if errors[m] else '?'}")

    ok = [m for m in models if rows[m]["failed_calls"] < rows[m]["calls"]]
    if len(ok) < 2:
        sys.exit("Fewer than two versions answered, so there is nothing to compare. Check the model ids "
                 "(e.g. on openrouter.ai/typesafe) and pass them with --models.")
    if ok != models:
        print(f"leaving out versions that never answered: {', '.join(m for m in models if m not in ok)}")
    result = {"date": datetime.now(timezone.utc).date().isoformat(), "repeats": args.repeats,
              "workers": args.workers, "models": ok,
              "rows": {m: rows[m] for m in ok}, "answered_by": {m: answered_by[m] for m in ok},
              "changes": {m: changes(runs[ok[0]], runs[m]) for m in ok[1:]},
              "total_usd": sum(c[2] for m in ok for t in TASKS for rep in runs[m][t] for c in rep)}

    md = markdown(result)
    print("\n" + md)
    for m, c in result["changes"].items():
        for it in c["items"]:
            print(f"  {m.split('/')[-1]} changed {it['task']}:{it['id']} label={it['label']} "
                  f"{it['before']} -> {it['after']}")
    if args.no_write:
        return
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / "jev-versions.json").write_text(json.dumps(result, indent=1) + "\n")
    chart(ok, result["rows"], ASSETS / "jev-versions.png")
    write_doc(md)
    print(f"\nwrote {ASSETS / 'jev-versions.json'}, {ASSETS / 'jev-versions.png'} and the table in {DOC}")


QS = {}

if __name__ == "__main__":
    main()
