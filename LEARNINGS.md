# Learnings

What broke and how it was fixed. One entry per problem, newest first.

Template:

## YYYY-MM-DD short title
- Symptom:
- Cause:
- Fix:
- Commit / run id:

## 2026-11-23 Name similarity was not symmetric
- Symptom: a generator test found two supplier names scoring above the 80 cutoff in one argument order but below it in the other.
- Cause: `difflib.SequenceMatcher.ratio()` can differ between (a, b) and (b, a), so a supplier name match could depend on which side was the invoice.
- Fix: `name_similarity` sorts the two normalised names before comparing, and a test checks symmetry over every pair in the supplier pool. The dataset was regenerated.
- Commit / run id: pending first commit of Phase 1 slice 3.

## 2026-11-23 First generated dataset made automation impossible
- Symptom: 271 of 280 invoices were above the 2,500 GBP auto-approve limit, so almost every approval needed a human and the gate would have hidden any benefit of the agent.
- Cause: uniform quantity (20 to 500) and unit price (2 to 400) per line gives invoice values in the tens of thousands.
- Fix: line values are log-uniform from 30 to 10,000 GBP. Now 79 approvals, of which 34 can be automated. A test fails if fewer than 10 can.
- Commit / run id: pending first commit of Phase 1 slice 3.

## 2026-11-22 A mutation check found an untested limit
- Symptom: changing the auto-approve limit from 2,500 to 2,400 left every engine test green.
- Cause: no test sat on that boundary.
- Fix: added a boundary test at exactly 2,500.00 and 2,500.01 GBP.
- Commit / run id: commit for the policy engine (feat: domain models and deterministic policy engine).

## 2026-11-23 Smart App Control blocked unsigned programs, twice
- Symptom: `WinError 4551: An Application Control policy has blocked this file`, first from the gitleaks hook, then from `uv run pre-commit`.
- Cause: Windows Smart App Control blocks executables it cannot verify. pre-commit compiled gitleaks from source, and pip's `pre-commit.exe` launcher is unsigned. Signed programs such as ruff, mypy, Python and Docker still ran.
- Fix: the secret scan runs in Docker (`gitleaks-docker`), and pre-commit is run as `uv run python -m pre_commit`, which needs no launcher. `git commit` hooks were never affected. Smart App Control stays on.
- Commit / run id: 455561a and the commit that follows it.

## 2026-11-23 A second issue could hide behind an approvable one
- Symptom: a test comparing the new write gate with the generator labels failed for an invoice with a supplier-name alias and a price 5% over tolerance. The label said approve; the gate said deny.
- Cause: the engine resolved a multi-issue case using only the highest-precedence issue, ignoring the price rule.
- Fix: an approval now needs every declared issue to approve (ADR-018). Added 12 masked multi-issue cases and capped the benign noise inside the tolerance.
- Commit / run id: next commit after 7813b17.

## 2026-11-23 A gate test failed because the test was wrong
- Symptom: `approve_invoice` returned `denied` where my test expected `pending_approval` for an over-limit invoice.
- Cause: the test raised the invoice price to 30.00 against a PO at 10.00, so the gate rightly denied a price 200% over tolerance.
- Fix: the scenario now changes the PO price too, so only the amount exceeds the limit.
- Commit / run id: next commit after 7813b17.

## 2026-11-23 The sheet validator counted duplicate rows as filled
- Symptom: a test that drops one case and adds a duplicate and an unexpected row still reported 60 of 60 filled.
- Cause: the progress counter counted every valid row, not every distinct expected case.
- Fix: each expected case counts once, and duplicates or unexpected ids are reported as problems.
- Commit / run id: next commit after d075d6f.
