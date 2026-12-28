from invoice_agent.confidence import fit, parse_self_report, pick_threshold, predict


def test_threshold_maximises_automation_under_cap() -> None:
    scores, correct = [0.9, 0.8, 0.7, 0.2], [1, 1, 0, 0]
    assert pick_threshold(scores, correct, [True] * 4, 0.05) == 0.8
    assert pick_threshold(scores, [0, 0, 0, 0], [True] * 4, 0.05) is None


def test_ineligible_cases_are_ignored() -> None:
    assert pick_threshold([0.9, 0.5], [1, 0], [True, False], 0.05) == 0.9


def test_bad_self_report_means_no_confidence() -> None:
    for text in ("nonsense", '{"confidence": 7}', '{"other": 1}'):
        assert parse_self_report(text) == 0.0


def test_fit_orders_good_above_bad() -> None:
    weights = fit([[1.0], [0.9], [0.1], [0.0]], [1, 1, 0, 0])
    assert predict(weights, [1.0]) > predict(weights, [0.0])
