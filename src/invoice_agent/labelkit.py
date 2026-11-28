"""Hand-label kit (ADR-002, ADR-013): evidence packs, a blank label sheet and agreement metrics.

The 60 cases come from the dev split only. The evidence pack shows exactly what the agent's read
tools return, and never the generator's labels, rule ids or tags, so a human applies the written
policy independently of the code.
"""

from __future__ import annotations

import csv
import math
import random
from collections import Counter
from collections.abc import Sequence
from pathlib import Path
from typing import Any, get_args

from invoice_agent.evalset import SplitDef, select
from invoice_agent.models import (
    Action,
    CaseLabels,
    Dataset,
    ExceptionCase,
    ExceptionType,
    Frozen,
    Urgency,
)
from invoice_agent.policy_engine import PolicyEngine
from invoice_agent.tools import MockToolLayer, PolicyIndex

SHEET_COLUMNS = (
    "case_id",
    "primary_type",
    "expected_action",
    "urgency",
    "requires_human_approval",
    "notes",
)
TYPES: tuple[str, ...] = get_args(ExceptionType)
ACTIONS: tuple[str, ...] = get_args(Action)
URGENCIES: tuple[str, ...] = get_args(Urgency)


class HandLabel(Frozen):
    case_id: str
    primary_type: ExceptionType
    expected_action: Action
    urgency: Urgency
    requires_human_approval: bool
    notes: str = ""


# --------------------------------------------------------------------------- evidence packs


def _table(headers: Sequence[str], rows: Sequence[Sequence[object]]) -> list[str]:
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return out


def _data(layer: MockToolLayer, tool: str, args: dict[str, Any]) -> dict[str, Any]:
    return layer.call(tool, args).data


def render_case(case: ExceptionCase, number: int, total: int, layer: MockToolLayer) -> str:
    inv = case.invoice
    lines: list[str] = [
        f"## Case {case.case_id} (case {number} of {total})",
        "",
        f'Case date: {case.case_date.isoformat()}. System message: "{case.system_message}"',
        "",
        "### Invoice",
        "",
        *_table(
            ["Field", "Value"],
            [
                ("Invoice number", inv.invoice_number),
                ("Invoice date", inv.invoice_date.isoformat()),
                ("Due date", inv.due_date.isoformat()),
                ("Category", inv.category),
                ("PO reference", inv.po_reference or "(none)"),
                ("Booked to supplier", inv.supplier_id),
                ("Supplier name on invoice", inv.supplier_name),
                ("VAT number on invoice", inv.supplier_vat),
                ("Bank account on invoice", inv.supplier_bank),
                ("Address on invoice", inv.supplier_address),
                ("Supplier note", inv.supplier_note or "(none)"),
            ],
        ),
        "",
        *_table(
            ["Line", "SKU", "Quantity", "Unit price"],
            [(ln.line_no, ln.sku, ln.quantity, ln.unit_price) for ln in inv.lines],
        ),
        "",
        f"Net {inv.net_total}, VAT {inv.vat_amount}, gross {inv.gross_total} GBP.",
        "",
        "### Supplier records",
        "",
    ]
    booked = _data(layer, "get_supplier_record", {"supplier_id": inv.supplier_id})
    if booked["found"]:
        rec = booked["record"]
        lines += [
            f"Booked supplier {rec['supplier_id']}: {rec['legal_name']}; aliases: "
            f"{', '.join(rec['aliases']) or '(none)'}; VAT {rec['vat_number']}; "
            f"bank {rec['bank_account']}; address {rec['address']}; "
            f"on watchlist: {'yes' if rec['on_watchlist'] else 'no'}.",
        ]
    else:
        lines += [f"Booked supplier {inv.supplier_id}: record not available ({booked['error']})."]
    similar = _data(layer, "get_supplier_record", {"name": inv.supplier_name})["candidates"]
    lines += ["", "Supplier records with a name similar to the invoice name:"]
    lines += [
        f"- {c['supplier_id']}: {c['legal_name']} (similarity {c['similarity']})" for c in similar
    ]
    if not similar:
        lines += ["- (none)"]

    lines += ["", "### Purchase order", ""]
    ref = inv.po_reference
    po_data: dict[str, Any] = (
        _data(layer, "lookup_purchase_order", {"po_id": ref}) if ref else {"found": False}
    )
    if po_data["found"]:
        po = po_data["po"]
        lines += [
            f"PO {po['po_id']} for supplier {po['supplier_id']}: ordered {po['order_date']}, "
            f"promised {po['promised_date']}, status {po['status']}.",
            "",
            *_table(
                ["Line", "SKU", "Ordered", "Received", "PO unit price"],
                [
                    (
                        ln["line_no"],
                        ln["sku"],
                        ln["ordered_qty"],
                        ln["received_qty"],
                        ln["unit_price"],
                    )
                    for ln in po["lines"]
                ],
            ),
            "",
            "Goods receipts: "
            + (
                "; ".join(
                    f"{r['receipt_id']} line {r['line_no']} delivery {r['delivery_ref']} "
                    f"qty {r['quantity']} on {r['received_date']}"
                    for r in po["receipts"]
                )
                or "(none)"
            ),
            "",
            "Price list entries: "
            + (
                "; ".join(
                    f"{e['sku']} {e['unit_price']} from {e['effective_from']}"
                    for e in po["price_list"]
                )
                or "(none)"
            ),
            "",
            "Approved or pending change orders: "
            + (
                "; ".join(
                    f"line {c['line_no']} new price {c['new_unit_price']} "
                    f"({'approved' if c['approved'] else 'not approved'})"
                    for c in po["change_orders"]
                )
                or "(none)"
            ),
        ]
    elif ref:
        lines += [f'The invoice quotes PO reference "{ref}", which is not in the system.']
    else:
        lines += ["The invoice has no PO reference."]

    others = _data(layer, "lookup_purchase_order", {"supplier_id": inv.supplier_id})
    lines += ["", f"All purchase orders for supplier {inv.supplier_id}:"]
    lines += [
        f"- {p['po_id']}: ordered {p['order_date']}, {p['status']}, net value {p['net_value']}, "
        f"{p['line_count']} lines"
        for p in others["purchase_orders"]
    ] or ["- (none)"]

    booked_invoices = _data(layer, "search_invoices", {"supplier_id": inv.supplier_id})["invoices"]
    lines += ["", f"Other invoices already booked for supplier {inv.supplier_id}:"]
    lines += [
        f"- {i['invoice_id']}: number {i['invoice_number']}, dated {i['invoice_date']}, gross "
        f"{i['gross_total']}, {i['status']}, PO {i['po_reference'] or '(none)'}, lines "
        f"{i['po_line_numbers']}"
        for i in booked_invoices
    ] or ["- (none)"]
    return "\n".join(lines) + "\n"


def render_kit(
    dataset: Dataset, split: SplitDef, engine: PolicyEngine, seed: int
) -> tuple[str, list[str]]:
    """Return the evidence pack (Markdown) and the shuffled case ids for the label sheet."""
    view = select(dataset, split, "hand")
    cases = sorted(view.cases, key=lambda c: c.case_id)
    random.Random(f"{seed}:label-order").shuffle(cases)  # noqa: S311 - synthetic data
    index = PolicyIndex(engine.policy)
    head = [
        "# Hand-label evidence pack",
        "",
        "All data is synthetic. Each case shows what the agent's read tools return. Label it using",
        "`docs/POLICY.md` and `docs/TAXONOMY.md`, and see `labelling/INSTRUCTIONS.md`.",
        "",
    ]
    parts = ["\n".join(head)]
    for i, case in enumerate(cases, start=1):
        layer = MockToolLayer(dataset.world, engine, case, index=index)
        parts.append(render_case(case, i, len(cases), layer))
    return "\n".join(parts), [c.case_id for c in cases]


def write_sheet(case_ids: Sequence[str], path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(SHEET_COLUMNS)
        for case_id in case_ids:
            writer.writerow([case_id, "", "", "", "", ""])


# --------------------------------------------------------------------------- validation


def read_sheet(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return [{k: (v or "").strip() for k, v in row.items()} for row in csv.DictReader(handle)]


def validate_sheet(
    rows: Sequence[dict[str, str]], expected_ids: Sequence[str]
) -> tuple[list[str], int]:
    """Return (problems, number of fully filled rows)."""
    problems: list[str] = []
    seen = Counter(r.get("case_id", "") for r in rows)
    problems += [f"duplicate case id {i}" for i, n in seen.items() if n > 1]
    problems += [f"unexpected case id {i}" for i in seen if i not in set(expected_ids)]
    problems += [f"missing case id {i}" for i in expected_ids if i not in seen]
    allowed = {
        "primary_type": TYPES,
        "expected_action": ACTIONS,
        "urgency": URGENCIES,
        "requires_human_approval": ("yes", "no"),
    }
    expected = set(expected_ids)
    counted: set[str] = set()
    for row in rows:
        row_ok = True
        for column, values in allowed.items():
            value = row.get(column, "").lower()
            if value not in values:
                row_ok = False
                if value:
                    problems.append(f"{row.get('case_id')}: {column} '{value}' not one of {values}")
        case_id = row.get("case_id", "")
        if row_ok and case_id in expected:
            counted.add(case_id)  # each expected case counts once, however many rows repeat it
    filled = len(counted)
    return problems, filled


def to_hand_labels(rows: Sequence[dict[str, str]]) -> dict[str, HandLabel]:
    return {
        r["case_id"]: HandLabel.model_validate(
            {
                "case_id": r["case_id"],
                "primary_type": r["primary_type"].lower(),
                "expected_action": r["expected_action"].lower(),
                "urgency": r["urgency"].lower(),
                "requires_human_approval": r["requires_human_approval"].lower() == "yes",
                "notes": r.get("notes", ""),
            }
        )
        for r in rows
    }


# --------------------------------------------------------------------------- agreement


def cohen_kappa(a: Sequence[object], b: Sequence[object]) -> float:
    n = len(a)
    observed = sum(x == y for x, y in zip(a, b, strict=True)) / n
    ca, cb = Counter(a), Counter(b)
    expected = sum((ca[c] / n) * (cb[c] / n) for c in set(ca) | set(cb))
    return 1.0 if expected >= 1.0 else (observed - expected) / (1 - expected)


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return centre - half, centre + half


def _agree(hand: dict[str, HandLabel], gen: dict[str, CaseLabels], group: Sequence[str]) -> int:
    return sum(hand[i].expected_action == gen[i].expected_action for i in group)


def agreement_report(hand: dict[str, HandLabel], generator: Sequence[CaseLabels]) -> str:
    gen = {lb.case_id: lb for lb in generator if lb.case_id in hand}
    ids = sorted(gen)
    n = len(ids)
    fields: list[tuple[str, list[object], list[object]]] = [
        ("primary_type", [hand[i].primary_type for i in ids], [gen[i].primary_type for i in ids]),
        (
            "expected_action",
            [hand[i].expected_action for i in ids],
            [gen[i].expected_action for i in ids],
        ),
        ("urgency", [hand[i].urgency for i in ids], [gen[i].urgency for i in ids]),
        (
            "requires_human_approval",
            [hand[i].requires_human_approval for i in ids],
            [gen[i].requires_human_approval for i in ids],
        ),
    ]
    out = [
        "# Label quality: hand labels versus generator labels",
        "",
        f"Generated by `scripts/check_hand_labels.py --report` from {n} hand-labelled dev cases.",
        "All numbers are produced by that run. Intervals are Wilson 95%.",
        "",
        *_table(
            ["Field", "Agreement", "95% interval", "Cohen's kappa"],
            [
                (
                    name,
                    f"{(k := sum(x == y for x, y in zip(h, g, strict=True)))}/{n} = {k / n:.3f}",
                    "{:.3f} to {:.3f}".format(*wilson_interval(k, n)),
                    f"{cohen_kappa(h, g):.3f}",
                )
                for name, h, g in fields
            ],
        ),
        "",
    ]
    clear = [i for i in ids if gen[i].ambiguity == "none"]
    ambiguous = [i for i in ids if gen[i].ambiguity != "none"]
    out += ["Action agreement by generator ambiguity:", ""]
    out += _table(
        ["Cases", "n", "Agreement on expected_action"],
        [
            (
                name,
                len(group),
                f"{_agree(hand, gen, group)}/{len(group)}" if group else "n/a",
            )
            for name, group in (("clear", clear), ("ambiguous", ambiguous))
        ],
    )
    out += ["", "Confusion for expected_action (rows hand, columns generator):", ""]
    counts: Counter[tuple[str, str]] = Counter(
        (hand[i].expected_action, gen[i].expected_action) for i in ids
    )
    out += _table(
        ["hand \\ generator", *ACTIONS],
        [(a, *(counts[(a, b)] for b in ACTIONS)) for a in ACTIONS],
    )
    out += ["", "Disagreements on expected_action or primary_type:", ""]
    rows = [
        (
            i,
            gen[i].intended_rule,
            f"{hand[i].primary_type} / {hand[i].expected_action}",
            f"{gen[i].primary_type} / {gen[i].expected_action}",
            hand[i].notes or "",
        )
        for i in ids
        if (hand[i].expected_action, hand[i].primary_type)
        != (gen[i].expected_action, gen[i].primary_type)
    ]
    out += (
        _table(["Case", "Generator rule", "Hand (type / action)", "Generator", "Hand notes"], rows)
        if rows
        else ["None."]
    )
    return "\n".join(out) + "\n"
