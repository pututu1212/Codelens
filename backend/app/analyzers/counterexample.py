def generate_counterexamples(
    code: str,
    findings: list[dict],
) -> list[dict]:
    examples = []

    for finding in findings:
        issue_type = finding["type"]

        if issue_type == "potential_out_of_bounds":
            examples.append({
                "issue": issue_type,
                "input": "[5]",
                "target": "5",
                "expected": "Access index 0",
                "risk": (
                    "The vector contains one element, so its only valid "
                    "index is 0. Using a.size() as the index produces 1, "
                    "which is outside the valid range."
                ),
            })

        elif issue_type == "binary_search_boundary":
            examples.append({
                "issue": issue_type,
                "input": "[5]",
                "target": "5",
                "expected": "Return index 0",
                "risk": (
                    "If the right boundary is inclusive, initializing it "
                    "with size() places it one position beyond the final "
                    "valid index. The last valid index is size() - 1."
                ),
            })

        elif issue_type == "possible_null_dereference":
            examples.append({
                "issue": issue_type,
                "input": "nullptr",
                "target": "pointer->value",
                "expected": "Handle the null pointer safely",
                "risk": (
                    "Dereferencing a null pointer can cause a runtime crash."
                ),
            })

        elif issue_type == "division_by_zero":
            examples.append({
                "issue": issue_type,
                "input": "0",
                "target": "value / 0",
                "expected": "Handle zero before division",
                "risk": (
                    "Division or modulo by zero is invalid and can cause "
                    "undefined behavior or a runtime error."
                ),
            })

        elif issue_type == "assignment_in_condition":
            examples.append({
                "issue": issue_type,
                "input": "x = 5",
                "target": "if (x = 5)",
                "expected": "Use == for comparison",
                "risk": (
                    "The assignment changes the value of x instead of "
                    "comparing it, which may make the condition behave "
                    "unexpectedly."
                ),
            })

        elif issue_type == "off_by_one_loop":
            examples.append({
                "issue": issue_type,
                "input": "[5, 10, 15]",
                "target": "i <= a.size()",
                "expected": "Use i < a.size()",
                "risk": (
                    "For a vector of size 3, valid indices are 0, 1, and 2. "
                    "Using <= allows i to become 3, which is out of bounds."
                ),
            })

        elif issue_type == "possible_infinite_loop":
            examples.append({
                "issue": issue_type,
                "input": "Any input reaching the loop",
                "target": "Loop condition remains true",
                "expected": "Loop eventually terminates",
                "risk": (
                    "If a variable used in the loop condition is never "
                    "updated, the condition may remain true indefinitely."
                ),
            })

    return examples