import asyncio
from typing import Dict, Any
from app.tools import get_tool

# -------------------
# NODE FUNCTIONS
# -------------------

async def extract_functions(state: Dict[str, Any], tools) -> str:
    """
    Extracts functions from the input code.
    If no functions found, treats whole file as one function.
    """
    code = state.get("code", "")
    functions = []
    lines = code.splitlines()
    current_fn = []
    current_fn_name = None

    for line in lines:
        if line.strip().startswith("def "):
            # Save previous function if exists
            if current_fn_name:
                functions.append({"name": current_fn_name, "code": "\n".join(current_fn)})

            current_fn = [line]
            current_fn_name = line.strip().split("(")[0].replace("def ", "")
        else:
            if current_fn_name:
                current_fn.append(line)

    # Add last function
    if current_fn_name and current_fn:
        functions.append({"name": current_fn_name, "code": "\n".join(current_fn)})

    # If no functions found → treat entire file as one block
    if not functions:
        functions = [{"name": "file", "code": code}]

    state["functions"] = functions
    await asyncio.sleep(0)
    return "check_complexity"


async def check_complexity(state: Dict[str, Any], tools) -> str:
    """
    Estimate complexity of each function and compute average.
    Based on this, decide next node.
    """
    estimate = get_tool("estimate_complexity")
    funcs = state.get("functions", [])

    for fn in funcs:
        result = estimate(fn["code"])
        fn["complexity_score"] = result["complexity_score"]

    avg = sum(fn["complexity_score"] for fn in funcs) / max(1, len(funcs))
    state["avg_complexity"] = avg

    if avg >= state.get("complexity_threshold", 5):
        return "detect_issues"
    else:
        return "suggest_improvements"


async def detect_issues(state: Dict[str, Any], tools) -> str:
    """
    Detect issues (code smells) in each function.
    """
    detector = get_tool("detect_smells")
    funcs = state.get("functions", [])

    total_issues = 0
    details = []

    for fn in funcs:
        result = detector(fn["code"])
        fn["issues"] = result["issues"]

        if result["issues"] > 0:
            details.append({"fn": fn["name"], "reasons": result["reasons"]})

        total_issues += result["issues"]

    state["total_issues"] = total_issues
    state["issues_details"] = details

    await asyncio.sleep(0)
    return "suggest_improvements"


async def suggest_improvements(state: Dict[str, Any], tools) -> str:
    """
    Suggest improvements based on complexity and issues.
    Loop until quality improves or max loops reached.
    """
    funcs = state.get("functions", [])
    issues = state.get("total_issues", 0)
    avg_complexity = state.get("avg_complexity", 1)

    quality_score = max(0, 10 - int(avg_complexity) - int(issues))
    state["quality_score"] = quality_score

    suggestions = []

    if issues > 0:
        suggestions.append("Remove TODOs and print statements")

    for fn in funcs:
        if fn.get("complexity_score", 0) >= 8:
            suggestions.append(f"Refactor function {fn['name']} to reduce complexity")

    state["suggestions"] = suggestions or ["Code looks clean"]

    # Loop logic
    threshold = state.get("quality_threshold", 8)
    runs = state.get("loop_runs", 0)
    state["loop_runs"] = runs + 1

    if quality_score >= threshold or runs >= state.get("max_loops", 3):
        return None  # End of workflow
    else:
        # simulate improvements
        for fn in funcs:
            fn["complexity_score"] = max(1, fn["complexity_score"] - 1)
            if fn.get("issues", 0) > 0:
                fn["issues"] -= 1

        return "check_complexity"
