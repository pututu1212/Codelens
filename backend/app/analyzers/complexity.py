import re


def estimate_complexity(code: str) -> dict:
    loop_count = len(re.findall(r"\b(for|while)\s*\(", code))

    nested_loops = detect_nested_loops(code)
    binary_search = detect_binary_search(code)
    recursion = detect_recursion(code)

    # ---------------------------------------------------------
    # Time complexity
    # ---------------------------------------------------------

    if binary_search:
        time_complexity = "O(log n)"
        explanation = (
            "The code repeatedly divides the search range, "
            "which is characteristic of binary search."
        )

    elif nested_loops:
        time_complexity = "O(n²)"
        explanation = (
            "Nested loops suggest that the input may be processed "
            "quadratically."
        )

    elif recursion and loop_count:
        time_complexity = "O(n log n) or higher"
        explanation = (
            "Recursion combined with iteration may produce "
            "logarithmic, linearithmic, or higher complexity "
            "depending on the recurrence."
        )

    elif recursion:
        time_complexity = "O(n) or O(log n)"
        explanation = (
            "Recursive complexity depends on the recurrence "
            "and number of recursive calls."
        )

    elif loop_count:
        time_complexity = "O(n)"
        explanation = (
            "A loop over the input suggests linear time complexity."
        )

    else:
        time_complexity = "O(1)"
        explanation = (
            "No input-dependent loops or recursion were detected."
        )

    # ---------------------------------------------------------
    # Space complexity
    # ---------------------------------------------------------

    if recursion:
        space_complexity = "O(n) or O(log n)"
    else:
        space_complexity = "O(1)"

    return {
        "time": time_complexity,
        "space": space_complexity,
        "explanation": explanation,
    }


def detect_nested_loops(code: str) -> bool:
    """
    Heuristically detect whether one loop exists inside another loop.
    """

    lines = code.splitlines()

    brace_depth = 0
    loop_depths = []

    for line in lines:
        stripped = line.strip()

        # Check for a loop before updating the brace depth.
        if re.search(r"\b(for|while)\s*\(", stripped):
            loop_depths.append(brace_depth)

        # Track opening and closing braces.
        brace_depth += stripped.count("{")
        brace_depth -= stripped.count("}")

    # A later loop at a deeper brace level is likely
    # nested inside an earlier loop.
    for i in range(len(loop_depths)):
        for j in range(i + 1, len(loop_depths)):
            if loop_depths[j] > loop_depths[i]:
                return True

    return False


def detect_binary_search(code: str) -> bool:
    """
    Heuristically detect binary-search style code.

    Looks for:
    - left/right boundaries
    - midpoint calculation
    - narrowing one side of the search range
    """

    has_mid = bool(
        re.search(
            r"\bmid\s*=\s*\([^;]*\+\s*[^;]*\)\s*/\s*2",
            code,
        )
    )

    has_left_right = (
        bool(re.search(r"\bleft\b", code))
        and bool(re.search(r"\bright\b", code))
    )

    narrows_range = bool(
        re.search(
            r"\bleft\s*=\s*mid\s*\+\s*1",
            code,
        )
    ) or bool(
        re.search(
            r"\bright\s*=\s*mid\s*-\s*1",
            code,
        )
    )

    return has_mid and has_left_right and narrows_range


def detect_recursion(code: str) -> bool:
    """
    Detect whether a function appears to call itself.
    """

    match = re.search(
        r"\b(?:int|void|bool|double|string|float|long)\s+"
        r"(\w+)\s*\([^)]*\)\s*\{",
        code,
    )

    if not match:
        return False

    function_name = match.group(1)
    body = code[match.end():]

    return bool(
        re.search(
            rf"\b{re.escape(function_name)}\s*\(",
            body,
        )
    )