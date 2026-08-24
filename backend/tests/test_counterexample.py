from app.analyzers.counterexample import generate_counterexamples


def test_counterexample_for_binary_search_boundary():
    findings = [
        {
            "type": "binary_search_boundary",
            "severity": "medium",
            "line": 3,
            "message": "Boundary issue",
            "evidence": "int right = a.size();",
        }
    ]

    result = generate_counterexamples("dummy code", findings)

    assert len(result) == 1
    assert result[0]["issue"] == "binary_search_boundary"
    assert result[0]["input"] == "[5]"
    assert result[0]["target"] == "5"


def test_counterexample_for_out_of_bounds():
    findings = [
        {
            "type": "potential_out_of_bounds",
            "severity": "high",
            "line": 5,
            "message": "Out of bounds",
            "evidence": "a[a.size()]",
        }
    ]

    result = generate_counterexamples("dummy code", findings)

    assert len(result) == 1
    assert result[0]["issue"] == "potential_out_of_bounds"
    assert result[0]["input"] == "[5]"


def test_counterexample_for_null_pointer():
    findings = [
        {
            "type": "possible_null_dereference",
            "severity": "high",
            "line": 4,
            "message": "Null pointer",
            "evidence": "ptr->value",
        }
    ]

    result = generate_counterexamples("dummy code", findings)

    assert len(result) == 1
    assert result[0]["issue"] == "possible_null_dereference"
    assert result[0]["input"] == "nullptr"


def test_counterexample_for_infinite_loop():
    findings = [
        {
            "type": "possible_infinite_loop",
            "severity": "medium",
            "line": 8,
            "message": "Possible infinite loop",
            "evidence": "while (x < 10)",
        }
    ]

    result = generate_counterexamples("dummy code", findings)

    assert len(result) == 1
    assert result[0]["issue"] == "possible_infinite_loop"


def test_no_findings_returns_empty_list():
    result = generate_counterexamples("dummy code", [])

    assert result == []