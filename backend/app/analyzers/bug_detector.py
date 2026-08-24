import re


def detect_bugs(code: str) -> list[dict]:
    findings = []
    lines = code.splitlines()

    # Variables that are explicitly initialized to zero, for example:
    # int y = 0;
    zero_variables = set()

    for line in lines:
        declaration_match = re.search(
            r"\b(?:int|long|long long|float|double|size_t)\s+(\w+)\s*=\s*0(?:\.0)?\s*;",
            line,
        )
        if declaration_match:
            zero_variables.add(declaration_match.group(1))

    # Line-based checks
    for line_number, line in enumerate(lines, start=1):
        stripped = line.strip()

        # 1. Vector/array access using .size()
        if re.search(r"\[\s*\w+\.size\(\)\s*\]", stripped):
            findings.append({
                "type": "potential_out_of_bounds",
                "severity": "high",
                "line": line_number,
                "message": (
                    "Possible out-of-bounds access: size() returns the "
                    "number of elements, while the last valid index is size() - 1."
                ),
                "evidence": stripped,
            })

        # 2. Binary-search boundary issue
        if re.search(r"\b(right|r)\s*=\s*\w+\.size\(\)\s*;", stripped):
            findings.append({
                "type": "binary_search_boundary",
                "severity": "medium",
                "line": line_number,
                "message": (
                    "Possible binary-search boundary issue: if the search "
                    "uses an inclusive right boundary, size() is one position "
                    "beyond the final valid index."
                ),
                "evidence": stripped,
            })

        # 3. Possible null-pointer dereference
        if "nullptr" in stripped and "->" in stripped:
            findings.append({
                "type": "possible_null_dereference",
                "severity": "high",
                "line": line_number,
                "message": "Possible null-pointer dereference detected.",
                "evidence": stripped,
            })

        # 4. Division/modulo by a literal zero
        if re.search(r"/\s*0\b|%\s*0\b", stripped):
            findings.append({
                "type": "division_by_zero",
                "severity": "high",
                "line": line_number,
                "message": "Division or modulo by zero detected.",
                "evidence": stripped,
            })

        # 5. Division/modulo by a variable known to be zero
        for variable in zero_variables:
            if re.search(rf"[/%%]\s*{re.escape(variable)}\b", stripped):
                findings.append({
                    "type": "division_by_zero",
                    "severity": "high",
                    "line": line_number,
                    "message": (
                        f"Possible division or modulo by zero: '{variable}' "
                        "was initialized to 0."
                    ),
                    "evidence": stripped,
                })
                break

        # 6. Suspicious assignment inside if condition
        if re.search(r"\bif\s*\([^)]*[^=!<>]=[^=][^)]*\)", stripped):
            findings.append({
                "type": "assignment_in_condition",
                "severity": "medium",
                "line": line_number,
                "message": (
                    "Possible accidental assignment inside an if condition. "
                    "Use == for comparison if an assignment was not intended."
                ),
                "evidence": stripped,
            })

        # 7. Off-by-one loop using <= with size()
        if re.search(r"\b\w+\s*<=\s*\w+\.size\(\)", stripped):
            findings.append({
                "type": "off_by_one_loop",
                "severity": "medium",
                "line": line_number,
                "message": (
                    "Possible off-by-one error: vector/array indices normally "
                    "range from 0 to size() - 1."
                ),
                "evidence": stripped,
            })

    # Block-based checks
    for index, line in enumerate(lines):
        if re.search(r"\bwhile\s*\(", line):
            block = "\n".join(lines[index:index + 10])
            condition_match = re.search(r"while\s*\((.*?)\)", line)

            if condition_match:
                condition = condition_match.group(1)
                variables = re.findall(r"\b[a-zA-Z_]\w*\b", condition)
                updated = False

                for variable in variables:
                    if re.search(
                        rf"\b{re.escape(variable)}\s*(\+\+|--|\+=|-=|(?<![=!<>])=(?!=))",
                        block,
                    ):
                        updated = True
                        break

                if not updated:
                    findings.append({
                        "type": "possible_infinite_loop",
                        "severity": "medium",
                        "line": index + 1,
                        "message": (
                            "This loop may never update a variable used "
                            "in its condition."
                        ),
                        "evidence": line.strip(),
                    })

    return findings