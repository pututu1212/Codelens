from app.analyzers.bug_detector import detect_bugs
from app.analyzers.complexity import estimate_complexity
from app.analyzers.counterexample import generate_counterexamples


def test_detects_out_of_bounds_access():
    code = """
    int getValue(vector<int>& a) {
        return a[a.size()];
    }
    """

    findings = detect_bugs(code)

    assert any(
        finding["type"] == "potential_out_of_bounds"
        for finding in findings
    )


def test_detects_binary_search_boundary():
    code = """
    int search(vector<int>& a, int target) {
        int r = a.size();
        return r;
    }
    """

    findings = detect_bugs(code)

    assert any(
        finding["type"] == "binary_search_boundary"
        for finding in findings
    )


def test_complexity_detects_linear_loop():
    code = """
    int sum(vector<int>& a) {
        int total = 0;

        for (int x : a) {
            total += x;
        }

        return total;
    }
    """

    result = estimate_complexity(code)

    assert result["time"] == "O(n)"


def test_counterexample_generated():
    findings = [
        {
            "type": "potential_out_of_bounds",
            "severity": "high",
            "line": 3,
            "message": "Potential out-of-bounds access.",
            "evidence": "a[a.size()]",
        }
    ]

    examples = generate_counterexamples("", findings)

    assert len(examples) == 1
    assert examples[0]["issue"] == "potential_out_of_bounds"