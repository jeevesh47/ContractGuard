
HTTP_METHODS = {
    "get",
    "post",
    "put",
    "delete",
    "patch",
    "options",
    "head",
    "trace",
}

    
def normalize_specification(spec: dict) -> dict:
    # Validate the OpenAPI version
    if "openapi" not in spec:
        raise ValueError("Missing OpenAPI version.")

    # Extract API metadata
    info = spec.get("info")

    if not isinstance(info, dict):
        raise ValueError("Missing or invalid API information.")

    title = info.get("title")
    version = info.get("version")

    if not title or not version:
        raise ValueError("API title and version are required.")

    # Extract API paths
    paths = spec.get("paths")

    if not isinstance(paths, dict):
        raise ValueError("Missing or invalid API paths.")

    endpoints = {}

    for path, methods in paths.items():

        if not isinstance(methods, dict):
            continue

        endpoints[path] = [
            method.lower()
            for method in methods
            if method.lower() in HTTP_METHODS
        ]

    return {
        "title": title,
        "version": version,
        "endpoints": endpoints,
    }
