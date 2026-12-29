def generate_report(old_endpoints: list,new_endpoints: list,comparison: dict,breaking_result: dict) -> dict:
    breaking = breaking_result.get("breaking_changes", [])

    severity = {
        "high": 0,
        "medium": 0,
        "low": 0
    }

    for change in breaking:
        level = change.get("severity", "").lower()

        if level in severity:
            severity[level] += 1

    added = [
        {"path": path, "method": method}
        for path, method in sorted(comparison["added"])
    ]

    removed = [
        {"path": path, "method": method}
        for path, method in sorted(comparison["removed"])
    ]

    modified = [
        {
            "path": change["path"],
            "method": change["method"]
        }
        for change in comparison["modified"]
    ]

    return {
        "summary": {
            "total_endpoints": len(new_endpoints),
            "added": len(added),
            "removed": len(removed),
            "modified": len(modified),
            "breaking_changes": len(breaking)
        },
        "severity": severity,
        "changes": {
            "added": added,
            "removed": removed,
            "modified": modified,
            "breaking": breaking
        }
    }
