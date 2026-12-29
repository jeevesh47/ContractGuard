
def extract_endpoints(spec: dict) -> list:
    result = []

    paths = spec.get("paths", {})

    http_methods = {
        "get", "post", "put", "delete",
        "patch", "options", "head", "trace"
    }

    global_security = spec.get("security", [])
    global_servers = spec.get("servers", [])

    for path, methods in paths.items():
        if not isinstance(methods, dict):
            continue

        for method, details in methods.items():
            if method in http_methods and isinstance(details, dict):

                result.append({
                    "path": path,
                    "method": method.upper(),

                    "operation_id": details.get("operationId"),
                    "summary": details.get("summary"),
                    "description": details.get("description"),
                    "tags": details.get("tags", []),
                    "deprecated": details.get("deprecated", False),

                    "parameters": details.get("parameters", []),
                    "request_body": details.get("requestBody"),

                    "responses": details.get("responses") or {},

                    "security": details.get("security", global_security),
                    "servers": details.get("servers", global_servers)
                })

    return result
