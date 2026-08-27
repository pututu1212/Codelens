import re


def estimate_complexity(code: str) -> dict:
    """
    Estimate time and space complexity using lightweight heuristics.

    This is intentionally not a full C++ parser. It detects common
    patterns such as:
    - single loops
    - nested loops
    - binary search
    - recursion
    """

    loop_count = count_loops(code)
    nested_loops = detect_nested_loops(code)
    binary_search = detect_binary_search(code)
    recursion = detect_recursion(code)

    # ---------------------------------------------------------
    # Time complexity
    # ---------------------------------------------------------

    if binary_search:
        time_complexity = "O(log n)"
        explanation = (
            "The code appears to use binary-search style logic, "
            "repeatedly reducing the search range."
        )

    elif nested_loops:
        time_complexity = "O(n²)"
        explanation = (
            "Nested loops were detected. If both loops depend on "
            "the input size, the time complexity is approximately quadratic."
        )

    elif recursion and loop_count:
        time_complexity = "O(n log n) or higher"
        explanation = (
            "The code contains both recursion and iteration. "
            "The exact complexity depends on the recursive recurrence "
            "and how the loops interact with it."
        )

    elif recursion:
        time_complexity = "O(n) or O(log n)"
        explanation = (
            "Recursive calls were detected. The exact time complexity "
            "depends on the number of recursive calls and the recurrence."
        )

    elif loop_count:
        time_complexity = "O(n)"
        explanation = (
            "A loop was detected. Assuming the loop processes input-sized "
            "data, the time complexity is approximately linear."
        )

    else:
        time_complexity = "O(1)"
        explanation = (
            "No input-dependent loops, recursion, or binary-search patterns "
            "were detected."
        )

    # ---------------------------------------------------------
    # Space complexity
    # ---------------------------------------------------------

    if recursion:
        space_complexity = "O(n) or O(log n)"
    else:
        # Detect dynamically-sized containers.
        dynamic_memory = bool(
            re.search(
                r"\b(vector|list|deque|set|map|unordered_map|unordered_set)\s*<",
                code,
            )
        )

        if dynamic_memory:
            space_complexity = "O(n)"
        else:
            space_complexity = "O(1)"

    return {
        "time": time_complexity,
        "space": space_complexity,
        "explanation": explanation,
    }


# =============================================================
# Loop detection
# =============================================================

def count_loops(code: str) -> int:
    """
    Count for/while loops.
    """

    return len(
        re.findall(
            r"\b(for|while)\s*\(",
            code,
        )
    )


def detect_nested_loops(code: str) -> bool:
    """
    Heuristically detect whether one loop exists inside another loop.

    Example:

        for (...) {
            for (...) {
            }
        }

    returns True.
    """

    lines = code.splitlines()

    brace_depth = 0
    loop_depths = []

    for line in lines:
        stripped = line.strip()

        # Detect the loop before updating brace depth.
        if re.search(r"\b(for|while)\s*\(", stripped):
            loop_depths.append(brace_depth)

        # Track braces.
        brace_depth += stripped.count("{")
        brace_depth -= stripped.count("}")

        # Prevent malformed code from producing negative depth.
        if brace_depth < 0:
            brace_depth = 0

    # If a later loop occurs at a deeper brace level,
    # it is likely nested inside an earlier loop.
    for i in range(len(loop_depths)):
        for j in range(i + 1, len(loop_depths)):
            if loop_depths[j] > loop_depths[i]:
                return True

    return False


# =============================================================
# Binary search detection
# =============================================================

def detect_binary_search(code: str) -> bool:
    """
    Heuristically detect binary-search style code.

    Looks for:
    - left/right boundaries
    - midpoint calculation
    - narrowing the search range
    """

    # Examples:
    #
    # int mid = (left + right) / 2;
    # int mid = left + (right - left) / 2;

    has_mid = bool(
        re.search(
            r"\bmid\s*=\s*[^;]*\/\s*2\s*;",
            code,
        )
    )

    has_left_right = (
        bool(re.search(r"\bleft\b", code))
        and bool(re.search(r"\bright\b", code))
    )

    # Examples:
    #
    # left = mid + 1;
    # right = mid - 1;
    # left = mid + 1
    # right = mid - 1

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


# =============================================================
# Recursion detection
# =============================================================

def detect_recursion(code: str) -> bool:
    """
    Detect whether a function appears to call itself.

    Supports common C++ return types such as:

        int factorial(...)
        long factorial(...)
        bool search(...)
        void solve(...)
        double calculate(...)
        string process(...)
    """

    function_pattern = re.compile(
        r"""
        \b
        (?:
            int
            |void
            |bool
            |double
            |float
            |long
            |short
            |char
            |string
            |size_t
        )
        \s+
        ([A-Za-z_]\w*)
        \s*
        \(
        """,
        re.VERBOSE,
    )

    functions = function_pattern.finditer(code)

    for match in functions:
        function_name = match.group(1)

        # Everything after the function declaration.
        body = code[match.end():]

        # Look for a call to the same function.
        recursive_call = re.search(
            rf"\b{re.escape(function_name)}\s*\(",
            body,
        )

        if recursive_call:
            return True

    return False