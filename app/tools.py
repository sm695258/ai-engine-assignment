from typing import Dict, Any

# A simple tool registry
TOOLS = {}

def register_tool(name: str, fn):
    TOOLS[name] = fn

def get_tool(name: str):
    return TOOLS.get(name)

# -------------------
# Sample Tools
# -------------------

def detect_smells(code: str) -> Dict[str, Any]:
    """
    Naive code smell detector:
    - Checks for TODOs
    - Detects print statements
    - Flags very long files
    """
    issues = 0
    reasons = []

    if "TODO" in code:
        issues += 1
        reasons.append("Contains TODO comments")

    if "print(" in code:
        issues += 1
        reasons.append("Contains print statements")

    if len(code.splitlines()) > 200:
        issues += 1
        reasons.append("File is very long")

    return {"issues": issues, "reasons": reasons}


def estimate_complexity(fn_code: str) -> Dict[str, Any]:
    """
    Naive complexity estimator:
    Counts branching keywords like if, for, while, try, except.
    """
    score = 1
    for keyword in ["if ", "for ", "while ", "try:", "except"]:
        score += fn_code.count(keyword)

    return {"complexity_score": score}

# Register tools
register_tool("detect_smells", detect_smells)
register_tool("estimate_complexity", estimate_complexity)
