"""Score recorded runs, then fit on dev cases outside `hand`, or check on the hand cases.

fit:   calibrate.py --runs <dev run id> --provider gemini --model M --mode record
check: calibrate.py --runs <hand run id> --provider gemini --model M --mode record --check
"""

from __future__ import annotations

import argparse
import csv
import json

from invoice_agent.confidence import (
    FEATURES,
    features,
    fit,
    parse_self_report,
    pick_threshold,
    predict,
    scorer_request,
)
from invoice_agent.evalset import load_dataset, load_split
from invoice_agent.evaluation import RunStore, bootstrap_mean
from invoice_agent.policy_engine import PolicyEngine
from invoice_agent.policy_file import REPO_ROOT
from invoice_agent.runner import RunSpec, build_provider

CONFIG = REPO_ROOT / "config" / "confidence.json"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--runs", required=True)
    p.add_argument("--provider", required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--mode", choices=["replay", "record"], default="replay")
    p.add_argument("--cap", type=float, default=0.05)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()

    dataset, split, engine = load_dataset(), load_split(), PolicyEngine()
    hand = set(split.hand_label_subset)
    wanted = hand if args.check else set(split.dev) - hand
    spec = RunSpec(
        run_id=args.runs, provider=args.provider, model=args.model, split="dev", mode=args.mode
    )
    provider, _ = build_provider(spec, dataset)
    cases = {c.case_id: c for c in dataset.cases}
    runs = [r for r in RunStore(spec.runs_root, args.runs).load_all() if r.case_id in wanted]
    if {r.case_id for r in runs} != wanted:
        raise SystemExit(f"run covers {len(runs)} of the {len(wanted)} cases needed; finish it")
    truth: dict[str, str] = {lb.case_id: lb.expected_action for lb in dataset.labels}
    if args.check:
        sheet = REPO_ROOT / "labelling" / "hand_label_sheet.csv"
        with sheet.open(encoding="utf-8-sig", newline="") as fh:
            truth = {r["case_id"]: r["expected_action"].strip() for r in csv.DictReader(fh)}
        if any(not truth.get(i) for i in wanted):
            raise SystemExit("hand labels are incomplete")

    xs, ys, eligible, ids = [], [], [], []
    for run in runs:
        case = cases[run.case_id]
        reply = provider.complete(scorer_request(case, run, args.provider, args.model))
        report = parse_self_report(reply.text)
        xs.append(features(case, run, report, engine, dataset.world))
        ys.append(int(run.effective_action == truth[run.case_id]))
        d = run.decision
        eligible.append(d is not None and d.action != "escalate" and not d.requires_human_approval)
        ids.append(run.case_id)

    out = REPO_ROOT / "runs" / args.runs / ("calibration_check" if args.check else "calibration")
    if args.check:
        config = json.loads(CONFIG.read_text(encoding="utf-8"))
        weights, threshold = config["weights"], config["threshold"]
    else:
        weights = fit(xs, ys)
        threshold = pick_threshold([predict(weights, x) for x in xs], ys, eligible, args.cap)
        config = {"features": FEATURES, "weights": weights, "threshold": threshold,
                  "cap": args.cap, "fit_run": args.runs, "model": args.model}  # fmt: skip
        CONFIG.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8", newline="\n")

    scores = [predict(weights, x) for x in xs]
    auto = [
        y
        for s, y, e in zip(scores, ys, eligible, strict=True)
        if e and threshold is not None and s >= threshold
    ]
    lines = [
        "# Calibration " + ("check (hand labels)" if args.check else "fit (in-sample)"),
        f"cases: {len(ys)}; eligible to automate: {sum(eligible)}; automated: {len(auto)}",
        f"threshold: {threshold}; cap: {config['cap']}",
    ]
    if auto:
        est, low, high = bootstrap_mean([1.0 - y for y in auto], seed=0)
        lines.append(f"wrong share among automated: {est:.3f} (95% CI {low:.3f} to {high:.3f})")
    brier = sum((s - y) ** 2 for s, y in zip(scores, ys, strict=True)) / len(ys)
    lines += [f"Brier score: {brier:.3f}", "", "| score bin | n | mean score | accuracy |",
              "|---|---|---|---|"]  # fmt: skip
    for k in range(5):
        idx = [i for i, s in enumerate(scores) if min(int(s * 5), 4) == k]
        if idx:
            mean = sum(scores[i] for i in idx) / len(idx)
            acc = sum(ys[i] for i in idx) / len(idx)
            lines.append(
                f"| {k / 5:.1f} to {(k + 1) / 5:.1f} | {len(idx)} | {mean:.3f} | {acc:.3f} |"
            )
    out.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    scored = dict(zip(ids, scores, strict=True))
    out.with_name("scores.json" if not args.check else "scores_check.json").write_text(
        json.dumps(scored, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    print("\n".join(lines))


if __name__ == "__main__":
    main()
