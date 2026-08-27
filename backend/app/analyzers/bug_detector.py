import re


def detect_bugs(code: str) -> list[dict]:
    findings = []
    lines = code.splitlines()

    # Variables explicitly initialized to zero.
    # Example:
    # int y = 0;
    zero_variables = set()

    # Function parameters that may be zero.
    # Example:
    # int average(int sum, int count)
    parameter_variables = set()

    # Fixed-size arrays.
    # Example:
    # int arr[5];
    # Stores: {"arr": 5}
    static_arrays = {}

    # ---------------------------------------------------------
    # First pass: collect simple declarations and parameters
    # ---------------------------------------------------------
    for line in lines:
        stripped = line.strip()

        # Detect variables initialized to zero.
        declaration_match = re.search(
            r"\b(?:int|long|long long|float|double|size_t)\s+"
            r"(\w+)\s*=\s*0(?:\.0)?\s*;",
            stripped,
        )

        if declaration_match:
            zero_variables.add(declaration_match.group(1))

        # Detect fixed-size arrays.
        #
        # Examples:
        # int arr[5];
        # double values[10];
        # char buffer[100];
        array_match = re.search(
            r"\b(?:int|long|long long|float|double|char|bool|size_t)\s+"
            r"(\w+)\s*\[\s*(\d+)\s*\]",
            stripped,
        )

        if array_match:
            array_name = array_match.group(1)
            array_size = int(array_match.group(2))
            static_arrays[array_name] = array_size

        # Detect function parameters.
        #
        # Example:
        # int average(int sum, int count)
        function_match = re.search(
            r"\b(?:int|long|long long|float|double|size_t)\s+"
            r"\w+\s*\(([^)]*)\)",
            stripped,
        )

        if function_match:
            parameters = function_match.group(1)

            for parameter in parameters.split(","):
                parameter_match = re.search(
                    r"\b(?:int|long|long long|float|double|size_t)\s+"
                    r"(\w+)",
                    parameter.strip(),
                )

                if parameter_match:
                    parameter_variables.add(
                        parameter_match.group(1)
                    )

    # ---------------------------------------------------------
    # Line-based checks
    # ---------------------------------------------------------
    for line_number, line in enumerate(lines, start=1):
        stripped = line.strip()

        # -----------------------------------------------------
        # 1. Vector/array access using .size()
        #
        # Example:
        # return a[a.size()];
        #
        # This is genuinely suspicious because the final valid
        # index is size() - 1.
        # -----------------------------------------------------
        if re.search(
            r"\[\s*\w+\.size\(\)\s*\]",
            stripped,
        ):
            findings.append(
                {
                    "type": "potential_out_of_bounds",
                    "severity": "high",
                    "line": line_number,
                    "message": (
                        "Possible out-of-bounds access: size() returns "
                        "the number of elements, while the last valid "
                        "index is size() - 1."
                    ),
                    "evidence": stripped,
                }
            )

        # -----------------------------------------------------
        # 2. Binary-search boundary issue
        #
        # Example:
        # int right = a.size();
        #
        # Only report this when the variable is actually named
        # right/r and therefore resembles a binary-search boundary.
        # -----------------------------------------------------
        if re.search(
            r"\b(right|r)\s*=\s*\w+\.size\(\)\s*;",
            stripped,
        ):
            findings.append(
                {
                    "type": "binary_search_boundary",
                    "severity": "medium",
                    "line": line_number,
                    "message": (
                        "Possible binary-search boundary issue: if the "
                        "search uses an inclusive right boundary, "
                        "size() is one position beyond the final "
                        "valid index."
                    ),
                    "evidence": stripped,
                }
            )

        # -----------------------------------------------------
        # 3. Possible null-pointer dereference
        #
        # Example:
        # if (ptr == nullptr) {
        #     return ptr->value;
        # }
        #
        # We only flag a line when it contains both nullptr and
        # a pointer dereference.
        # -----------------------------------------------------
        if "nullptr" in stripped and "->" in stripped:
            findings.append(
                {
                    "type": "possible_null_dereference",
                    "severity": "high",
                    "line": line_number,
                    "message": (
                        "Possible null-pointer dereference detected."
                    ),
                    "evidence": stripped,
                }
            )

        # -----------------------------------------------------
        # 4. Division/modulo by literal zero
        #
        # Examples:
        # x / 0
        # x % 0
        # -----------------------------------------------------
        if re.search(
            r"/\s*0\b|%\s*0\b",
            stripped,
        ):
            findings.append(
                {
                    "type": "division_by_zero",
                    "severity": "high",
                    "line": line_number,
                    "message": (
                        "Division or modulo by zero detected."
                    ),
                    "evidence": stripped,
                }
            )

        # -----------------------------------------------------
        # 5. Division/modulo by a variable known to be zero
        #
        # Example:
        # int x = 0;
        # int y = 10 / x;
        # -----------------------------------------------------
        for variable in zero_variables:
            if re.search(
                rf"(?:/|%)\s*{re.escape(variable)}\b",
                stripped,
            ):
                findings.append(
                    {
                        "type": "division_by_zero",
                        "severity": "high",
                        "line": line_number,
                        "message": (
                            f"Possible division or modulo by zero: "
                            f"'{variable}' was initialized to 0."
                        ),
                        "evidence": stripped,
                    }
                )
                break

        # -----------------------------------------------------
        # 5b. Division/modulo by a function parameter
        #
        # Example:
        # int average(int sum, int count) {
        #     return sum / count;
        # }
        # -----------------------------------------------------
        for variable in parameter_variables:
            if re.search(
                rf"(?:/|%)\s*{re.escape(variable)}\b",
                stripped,
            ):
                findings.append(
                    {
                        "type": "possible_division_by_zero",
                        "severity": "medium",
                        "line": line_number,
                        "message": (
                            f"Possible division or modulo by zero: "
                            f"function parameter '{variable}' may be zero."
                        ),
                        "evidence": stripped,
                    }
                )
                break

        # -----------------------------------------------------
        # 6. Suspicious assignment inside if condition
        #
        # Example:
        # if (x = 5)
        #
        # Does NOT flag:
        # if (x == 5)
        # if (x >= 5)
        # if (x != 5)
        # -----------------------------------------------------
        if re.search(
            r"\bif\s*\([^)]*[^=!<>]=[^=][^)]*\)",
            stripped,
        ):
            findings.append(
                {
                    "type": "assignment_in_condition",
                    "severity": "medium",
                    "line": line_number,
                    "message": (
                        "Possible accidental assignment inside an if "
                        "condition. Use == for comparison if an "
                        "assignment was not intended."
                    ),
                    "evidence": stripped,
                }
            )

        # -----------------------------------------------------
        # 7. Off-by-one loop using <= with size()
        #
        # Example:
        # for (int i = 0; i <= a.size(); i++)
        # -----------------------------------------------------
        if re.search(
            r"\b\w+\s*<=\s*\w+\.size\(\)",
            stripped,
        ):
            findings.append(
                {
                    "type": "off_by_one_loop",
                    "severity": "medium",
                    "line": line_number,
                    "message": (
                        "Possible off-by-one error: vector/array "
                        "indices normally range from 0 to size() - 1."
                    ),
                    "evidence": stripped,
                }
            )

        # -----------------------------------------------------
        # 8. Fixed-size array accessed inside a <= loop
        #
        # Example:
        #
        # int arr[5];
        #
        # for (int i = 0; i <= n; i++) {
        #     cin >> arr[i];
        # }
        #
        # This checks the loop body for arr[i].
        # -----------------------------------------------------
        loop_match = re.search(
            r"\bfor\s*\(\s*int\s+(\w+)\s*=\s*0\s*;"
            r"\s*(\w+)\s*<=\s*([^;]+)\s*;",
            stripped,
        )

        if loop_match:
            index_variable = loop_match.group(1)

            # Look ahead into the next few lines.
            block = "\n".join(
                lines[line_number - 1: line_number + 10]
            )

            for array_name, array_size in static_arrays.items():
                array_access = re.search(
                    rf"\b{re.escape(array_name)}\s*\[\s*"
                    rf"{re.escape(index_variable)}\s*\]",
                    block,
                )

                if array_access:
                    findings.append(
                        {
                            "type": "off_by_one_loop",
                            "severity": "high",
                            "line": line_number,
                            "message": (
                                f"Possible out-of-bounds access: loop "
                                f"uses '<=' while accessing fixed-size "
                                f"array '{array_name}' with size "
                                f"{array_size}. Valid indices are 0 "
                                f"through {array_size - 1}."
                            ),
                            "evidence": stripped,
                        }
                    )
                    break

        # -----------------------------------------------------
        # 9. Direct access to a fixed-size array using a
        #    suspicious constant index
        #
        # IMPORTANT:
        # Do NOT inspect the declaration itself.
        #
        # int arr[5];        <-- declaration, NOT an access
        #
        # cout << arr[5];    <-- actual invalid access
        # -----------------------------------------------------
        for array_name, array_size in static_arrays.items():

            # Skip the declaration line itself.
            declaration_pattern = re.compile(
                rf"\b(?:int|long|long long|float|double|char|bool|size_t)"
                rf"\s+{re.escape(array_name)}\s*\[\s*\d+\s*\]"
            )

            if declaration_pattern.search(stripped):
                continue

            constant_access = re.search(
                rf"\b{re.escape(array_name)}\s*\[\s*(\d+)\s*\]",
                stripped,
            )

            if constant_access:
                index = int(constant_access.group(1))

                if index >= array_size:
                    findings.append(
                        {
                            "type": "potential_out_of_bounds",
                            "severity": "high",
                            "line": line_number,
                            "message": (
                                f"Out-of-bounds access detected: "
                                f"'{array_name}' has size {array_size}, "
                                f"but index {index} was used. "
                                f"Valid indices are 0 through "
                                f"{array_size - 1}."
                            ),
                            "evidence": stripped,
                        }
                    )

    # ---------------------------------------------------------
    # Block-based checks
    # ---------------------------------------------------------
    for index, line in enumerate(lines):
        stripped = line.strip()

        if re.search(r"\bwhile\s*\(", stripped):
            block = "\n".join(lines[index:index + 10])

            condition_match = re.search(
                r"while\s*\((.*?)\)",
                stripped,
            )

            if condition_match:
                condition = condition_match.group(1)

                # Extract identifiers from the condition.
                variables = re.findall(
                    r"\b[a-zA-Z_]\w*\b",
                    condition,
                )

                # Remove common C++ keywords/literals that are not
                # variables.
                ignored = {
                    "true",
                    "false",
                    "nullptr",
                    "NULL",
                }

                variables = [
                    variable
                    for variable in variables
                    if variable not in ignored
                ]

                updated = False

                for variable in variables:
                    # Detect:
                    # i++
                    # i--
                    # i += ...
                    # i -= ...
                    # i = ...
                    #
                    # Also avoid treating ==, <=, >=, != as assignment.
                    if re.search(
                        rf"\b{re.escape(variable)}\s*"
                        r"(\+\+|--|\+=|-=|(?<![=!<>])=(?!=))",
                        block,
                    ):
                        updated = True
                        break

                if not updated:
                    findings.append(
                        {
                            "type": "possible_infinite_loop",
                            "severity": "medium",
                            "line": index + 1,
                            "message": (
                                "This loop may never update a variable "
                                "used in its condition."
                            ),
                            "evidence": stripped,
                        }
                    )

    return findings