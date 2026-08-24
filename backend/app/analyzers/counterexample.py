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
                    "Using index 1 would be outside the valid range "
                    "because the vector contains only one element."
                ),
            })

        elif issue_type == "binary_search_boundary":
            examples.append({
                "issue": issue_type,
                "input": "[5]",
                "target": "5",
                "expected": "Return index 0",
                "risk": (
                    "An inclusive right boundary initialized with size() "
                    "can point one position beyond the final valid element."
                ),
            })

        elif issue_type == "possible_null_dereference":
            examples.append({
                "issue": issue_type,
                "input": "nullptr",
                "target": "pointer->value",
                "expected": "Handle the null pointer safely",
                "risk": (
                    "Dereferencing nullptr can cause a runtime crash."
                ),
            })

        elif issue_type == "possible_infinite_loop":
            examples.append({
                "issue": issue_type,
                "input": "Any input reaching the loop",
                "target": "Loop condition remains true",
                "expected": "Loop eventually terminates",
                "risk": (
                    "If the loop control variable never changes, "
                    "the program may never exit the loop."
                ),
            })

    return examples