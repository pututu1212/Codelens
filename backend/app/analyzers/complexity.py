import re


def estimate_complexity(code: str) -> dict:
    """
    Estimate time and auxiliary space complexity using lightweight heuristics.

    This is intentionally not a full C++ parser. It detects common patterns such as:
    - single loops
    - nested loops
    - binary search
    - recursion
    - dynamic memory allocation
    - locally-created dynamic containers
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
        time_complexity = "O(n^2)"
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
        # Recursive calls consume call-stack space.
        # The current heuristic cannot determine the exact recurrence,
        # so it conservatively reports the common possibilities.
        space_complexity = "O(n) or O(log n)"

    elif has_dynamic_allocation(code):
        # Examples:
        #   new int[n]
        #   new Node[n]
        #   new int[n * 2]
        #
        # These allocate input-dependent auxiliary memory.
        space_complexity = "O(n)"

    elif has_local_dynamic_container(code):
        # Examples:
        #   vector<int> temp(n);
        #   vector<int> result;
        #   result.push_back(x);
        #
        # A locally-created container that stores input-dependent data
        # requires O(n) auxiliary space.
        space_complexity = "O(n)"

    else:
        # References/parameters such as vector<int>& a do not create
        # another copy of the input, and scalar locals use constant space.
        space_complexity = "O(1)"

    return {
        "time": time_complexity,
        "space": space_complexity,
        "explanation": explanation,
    }


# =============================================================
# Space helpers
# =============================================================

def has_dynamic_allocation(code: str) -> bool:
    """
    Detect explicit C++ dynamic array allocation such as:

        new int[n]
        new Node[n]
        new double[n * 2]

    Also detects scalar dynamic allocation such as:

        new int
        new Node

    Scalar allocation is technically O(1), so only array allocation
    is considered O(n) here.
    """

    return bool(
        re.search(
            r"\bnew\s+[A-Za-z_]\w*(?:\s*<[^;{}]+>)?\s*\[[^\]]+\]",
            code,
        )
    )


def has_local_dynamic_container(code: str) -> bool:
    """
    Detect locally-created STL containers that can grow with the input.

    Examples considered O(n):

        vector<int> temp(n);
        vector<int> result(n);
        vector<int> result;
        result.push_back(x);

    Parameter references such as:

        vector<int>& a

    are NOT counted as auxiliary space.
    """

    container_types = (
        r"(?:vector|list|deque|set|map|unordered_map|unordered_set)"
    )

    # A local container constructed with an input-dependent size.
    sized_container = bool(
        re.search(
            container_types
            + r"\s*<[^;{}]+>\s+[A-Za-z_]\w*\s*\([^;{}]*\)\s*;",
            code,
        )
    )

    if sized_container:
        return True

    # A local container declaration by value.
    # We then check whether it is subsequently used with operations
    # that can grow its storage.
    declarations = re.findall(
        container_types
        + r"\s*<[^;{}]+>\s+([A-Za-z_]\w*)\s*(?:=\s*[^;{}]+)?\s*;",
        code,
    )

    for variable in declarations:
        if re.search(
            rf"\b{re.escape(variable)}\s*\.\s*"
            r"(?:push_back|emplace_back|insert|emplace)\s*\(",
            code,
        ):
            return True

    return False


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
            r"\bmid\s*=\s*[^;]*/\s*2\s*;",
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
        size_t count(...)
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
