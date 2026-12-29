from collections.abc import Mapping


def _endpoint_map(endpoints):
    result = {}
    for endpoint in endpoints or []:
        if not isinstance(endpoint, Mapping):
            continue
        path = endpoint.get("path")
        method = endpoint.get("method")
        if isinstance(path, str) and isinstance(method, str):
            result[(path, method)] = endpoint
    return result


def compare_endpoints(old_endpoints: list, new_endpoints: list) -> dict:
    """Return endpoint keys added/removed and the complete old/new modified records."""
    old_lookup = _endpoint_map(old_endpoints)
    new_lookup = _endpoint_map(new_endpoints)
    old_keys = set(old_lookup)
    new_keys = set(new_lookup)

    modified = []
    for key in sorted(old_keys & new_keys):
        old_endpoint = old_lookup[key]
        new_endpoint = new_lookup[key]
        if old_endpoint != new_endpoint:
            modified.append({
                "path": key[0],
                "method": key[1],
                "old": old_endpoint,
                "new": new_endpoint,
            })

    return {
        "added": new_keys - old_keys,
        "removed": old_keys - new_keys,
        "modified": modified,
    }


def _mapping(value):
    return value if isinstance(value, Mapping) else {}


def _ordered(values):
    return sorted(values, key=lambda value: str(value))


def _schema_type_changed(old_type, new_type):
    if old_type is None or new_type is None:
        return False
    if isinstance(old_type, (list, tuple)) and isinstance(new_type, (list, tuple)):
        return {_freeze(value) for value in old_type} != {
            _freeze(value) for value in new_type
        }
    return old_type != new_type


def _enum_values(value):
    return value if isinstance(value, (list, tuple)) else None


def _required_properties(schema):
    required = _mapping(schema).get("required")
    if not isinstance(required, (list, tuple, set)):
        return set()
    return {name for name in required if isinstance(name, str)}


def _parameter_map(parameters):
    result = {}
    if not isinstance(parameters, (list, tuple)):
        return result
    for parameter in parameters:
        parameter = _mapping(parameter)
        name = parameter.get("name")
        location = parameter.get("in")
        if isinstance(name, str) and isinstance(location, str):
            result[(name, location)] = parameter
    return result


def _security_alternatives(security):
    if not isinstance(security, (list, tuple)):
        return {frozenset()}

    alternatives = set()
    for requirement in security:
        requirement = _mapping(requirement)
        if not requirement:
            return {frozenset()}

        schemes = set()
        for scheme, scopes in requirement.items():
            if not isinstance(scheme, str):
                continue
            if not isinstance(scopes, (list, tuple, set)):
                scopes = ()
            schemes.add((scheme, frozenset(
                scope for scope in scopes if isinstance(scope, str)
            )))
        alternatives.add(frozenset(schemes))

    return alternatives or {frozenset()}


def _requirement_entails(candidate, baseline):
    candidate_schemes = dict(candidate)
    for scheme, baseline_scopes in baseline:
        if scheme not in candidate_schemes:
            return False
        if not baseline_scopes.issubset(candidate_schemes[scheme]):
            return False
    return True


def _security_at_least_as_strict(candidate, baseline):
    return all(
        any(_requirement_entails(option, previous) for previous in baseline)
        for option in candidate
    )


def _security_became_stricter(old_security, new_security):
    old_alternatives = _security_alternatives(old_security)
    new_alternatives = _security_alternatives(new_security)
    return (
        _security_at_least_as_strict(new_alternatives, old_alternatives)
        and not _security_at_least_as_strict(old_alternatives, new_alternatives)
    )


def _freeze(value):
    if isinstance(value, Mapping):
        return tuple(sorted(
            ((str(key), _freeze(item)) for key, item in value.items()),
            key=lambda pair: pair[0],
        ))
    if isinstance(value, (list, tuple)):
        return tuple(_freeze(item) for item in value)
    if isinstance(value, set):
        return tuple(sorted((_freeze(item) for item in value), key=str))
    try:
        hash(value)
    except TypeError:
        return repr(value)
    return value


def _compare_schema(
    old_schema,
    new_schema,
    path,
    method,
    schema_kind,
    status_code=None,
):
    old_schema = _mapping(old_schema)
    new_schema = _mapping(new_schema)
    changes = []

    def report(change_type, severity, description, **details):
        change = {
            "path": path,
            "method": method,
            "change_type": change_type,
            "severity": severity,
            "description": description,
        }
        if status_code is not None:
            change["status_code"] = status_code
        change.update(details)
        changes.append(change)

    old_type = old_schema.get("type")
    new_type = new_schema.get("type")
    property_name = schema_kind.get("property_name")
    if _schema_type_changed(old_type, new_type):
        if schema_kind["kind"] == "request_body":
            change_type = (
                "request_body_property_type_changed"
                if property_name is not None
                else "request_body_type_changed"
            )
            description = (
                f"The type of request body property '{property_name}' changed."
                if property_name is not None
                else "The request body schema type was changed."
            )
            severity = "high"
        else:
            change_type = (
                "response_property_type_changed"
                if property_name is not None
                else "response_schema_type_changed"
            )
            description = (
                f"The type of response property '{property_name}' changed."
                if property_name is not None
                else "The response schema type was changed."
            )
            severity = "medium"
        report(
            change_type,
            severity,
            description,
            **({"property_name": property_name} if property_name is not None else {}),
            old_type=old_type,
            new_type=new_type,
        )
        return changes

    old_format = old_schema.get("format")
    new_format = new_schema.get("format")
    if old_format != new_format and (old_format is not None or new_format is not None):
        if schema_kind["kind"] == "request_body":
            change_type = (
                "request_body_property_format_changed"
                if property_name is not None
                else "request_body_format_changed"
            )
            severity = "high"
            description = (
                f"The format of request body property '{property_name}' changed."
                if property_name is not None
                else "The request body schema format was changed."
            )
        else:
            change_type = (
                "response_property_format_changed"
                if property_name is not None
                else "response_format_changed"
            )
            severity = "medium"
            description = (
                f"The format of response property '{property_name}' changed."
                if property_name is not None
                else "The response schema format was changed."
            )
        report(
            change_type,
            severity,
            description,
            **({"property_name": property_name} if property_name is not None else {}),
            old_format=old_format,
            new_format=new_format,
        )

    old_enum = _enum_values(old_schema.get("enum"))
    new_enum = _enum_values(new_schema.get("enum"))
    if old_enum is not None and new_enum is not None:
        removed_values = [value for value in old_enum if value not in new_enum]
        if removed_values:
            if schema_kind["kind"] == "request_body":
                change_type = (
                    "request_body_property_enum_values_removed"
                    if property_name is not None
                    else "request_body_enum_values_removed"
                )
                severity = "high"
                description = (
                    f"Enum values were removed from request body property "
                    f"'{property_name}'."
                    if property_name is not None
                    else "Enum values were removed from the request body schema."
                )
            else:
                change_type = (
                    "response_enum_values_removed"
                )
                severity = "medium"
                description = (
                    f"Enum values were removed from response property "
                    f"'{property_name}'."
                    if property_name is not None
                    else "Enum values were removed from the response schema."
                )
            report(
                change_type,
                severity,
                description,
                **({"property_name": property_name} if property_name is not None else {}),
                removed_values=removed_values,
            )

    old_properties = _mapping(old_schema.get("properties"))
    new_properties = _mapping(new_schema.get("properties"))
    for name in _ordered(old_properties.keys() - new_properties.keys()):
        full_name = f"{property_name}.{name}" if property_name else name
        if schema_kind["kind"] == "request_body":
            change_type = "request_body_property_removed"
            description = f"The request body property '{full_name}' was removed."
            severity = "high"
        else:
            change_type = "response_property_removed"
            description = f"The response property '{full_name}' was removed."
            severity = "medium"
        report(
            change_type,
            severity,
            description,
            property_name=full_name,
        )

    old_required = _required_properties(old_schema)
    new_required = _required_properties(new_schema)
    for name in _ordered(new_required - old_required):
        if name not in new_properties:
            continue
        if schema_kind["kind"] == "response" and name not in old_properties:
            continue
        full_name = f"{property_name}.{name}" if property_name else name
        if schema_kind["kind"] == "request_body":
            change_type = "request_body_property_became_required"
            description = f"The request body property '{full_name}' became required."
            severity = "high"
        else:
            change_type = "response_property_became_required"
            description = f"The response property '{full_name}' became required."
            severity = "high"
        report(
            change_type,
            severity,
            description,
            property_name=full_name,
        )

    for name in _ordered(old_properties.keys() & new_properties.keys()):
        full_name = f"{property_name}.{name}" if property_name else name
        changes.extend(_compare_schema(
            old_properties[name],
            new_properties[name],
            path,
            method,
            {**schema_kind, "property_name": full_name},
            status_code,
        ))

    return changes


def _compare_parameter_schema(old_parameter, new_parameter, path, method, name, location):
    old_schema = _mapping(old_parameter.get("schema"))
    new_schema = _mapping(new_parameter.get("schema"))
    changes = []
    old_type = old_schema.get("type")
    new_type = new_schema.get("type")
    if _schema_type_changed(old_type, new_type):
        changes.append({
            "path": path,
            "method": method,
            "change_type": "parameter_type_changed",
            "severity": "high",
            "parameter_name": name,
            "parameter_location": location,
            "old_type": old_type,
            "new_type": new_type,
            "description": "An existing parameter's data type was changed.",
        })

    old_format = old_schema.get("format")
    new_format = new_schema.get("format")
    if old_format != new_format and (old_format is not None or new_format is not None):
        changes.append({
            "path": path,
            "method": method,
            "change_type": "parameter_format_changed",
            "severity": "medium",
            "parameter_name": name,
            "parameter_location": location,
            "old_format": old_format,
            "new_format": new_format,
            "description": "An existing parameter's format was changed.",
        })

    old_enum = _enum_values(old_schema.get("enum"))
    new_enum = _enum_values(new_schema.get("enum"))
    if old_enum is not None and new_enum is not None:
        removed_values = [value for value in old_enum if value not in new_enum]
        if removed_values:
            changes.append({
                "path": path,
                "method": method,
                "change_type": "parameter_enum_values_removed",
                "severity": "high",
                "parameter_name": name,
                "parameter_location": location,
                "removed_values": removed_values,
                "description": "Previously supported parameter enum values were removed.",
            })
    return changes


def breaking_changes(old_endpoints: list, new_endpoints: list) -> dict:
    comparison = compare_endpoints(old_endpoints, new_endpoints)
    changes = []
    old_lookup = _endpoint_map(old_endpoints)
    new_lookup = _endpoint_map(new_endpoints)

    def report(path, method, change_type, severity, description, **details):
        change = {
            "path": path,
            "method": method,
            "change_type": change_type,
            "severity": severity,
            "description": description,
        }
        change.update(details)
        changes.append(change)

    for path, method in sorted(comparison["removed"]):
        report(
            path,
            method,
            "endpoint_removed",
            "high",
            "Endpoint was removed from the API.",
        )

    modified_keys = [
        (change["path"], change["method"])
        for change in comparison["modified"]
    ]
    for key in sorted(modified_keys):
        old_endpoint = old_lookup[key]
        new_endpoint = new_lookup[key]
        path, method = key

        old_responses = _mapping(old_endpoint.get("responses"))
        new_responses = _mapping(new_endpoint.get("responses"))
        removed_codes = _ordered(
            (old_responses.keys() - new_responses.keys()) - {"default"}
        )
        if removed_codes:
            report(
                path,
                method,
                "response_codes_removed",
                "medium",
                "One or more response codes were removed.",
                removed_responses=removed_codes,
            )
        if "default" in old_responses and "default" not in new_responses:
            report(
                path,
                method,
                "default_response_removed",
                "medium",
                "The default response was removed.",
            )

        old_parameters = _parameter_map(old_endpoint.get("parameters"))
        new_parameters = _parameter_map(new_endpoint.get("parameters"))
        for name, location in sorted(old_parameters.keys() - new_parameters.keys()):
            report(
                path,
                method,
                "parameter_removed",
                "high",
                "An existing API parameter was removed.",
                parameter_name=name,
                parameter_location=location,
            )
        for name, location in sorted(new_parameters.keys() - old_parameters.keys()):
            if new_parameters[(name, location)].get("required", False):
                report(
                    path,
                    method,
                    "parameter_became_required",
                    "high",
                    "A required parameter was added.",
                    parameter_name=name,
                    parameter_location=location,
                )
        for key in sorted(old_parameters.keys() & new_parameters.keys()):
            old_parameter = old_parameters[key]
            new_parameter = new_parameters[key]
            name, location = key
            if not old_parameter.get("required", False) and new_parameter.get(
                "required", False
            ):
                report(
                    path,
                    method,
                    "parameter_became_required",
                    "high",
                    "An optional parameter became required.",
                    parameter_name=name,
                    parameter_location=location,
                )
            changes.extend(_compare_parameter_schema(
                old_parameter,
                new_parameter,
                path,
                method,
                name,
                location,
            ))

        old_body_value = old_endpoint.get("request_body")
        new_body_value = new_endpoint.get("request_body")
        old_body = _mapping(old_body_value)
        new_body = _mapping(new_body_value)
        if old_body_value is not None and new_body_value is None:
            report(
                path,
                method,
                "request_body_removed",
                "high",
                "The request body was removed from the endpoint.",
            )
        if not old_body.get("required", False) and new_body.get("required", False):
            report(
                path,
                method,
                "request_body_became_required",
                "high",
                "The request body became required.",
            )

        old_request_content = _mapping(old_body.get("content"))
        new_request_content = _mapping(new_body.get("content"))
        if new_body_value is not None:
            for content_type in _ordered(
                old_request_content.keys() - new_request_content.keys()
            ):
                report(
                    path,
                    method,
                    "request_body_content_type_removed",
                    "high",
                    f"The request content type '{content_type}' was removed.",
                    content_type=content_type,
                )

        if old_body_value is not None and new_body_value is not None:
            for content_type in _ordered(
                old_request_content.keys() & new_request_content.keys()
            ):
                if content_type != "application/json":
                    continue
                old_media = _mapping(old_request_content[content_type])
                new_media = _mapping(new_request_content[content_type])
                changes.extend(_compare_schema(
                    old_media.get("schema"),
                    new_media.get("schema"),
                    path,
                    method,
                    {"kind": "request_body"},
                ))

        for status_code in _ordered(old_responses.keys() & new_responses.keys()):
            old_response = _mapping(old_responses[status_code])
            new_response = _mapping(new_responses[status_code])
            old_content = _mapping(old_response.get("content"))
            new_content = _mapping(new_response.get("content"))
            for content_type in _ordered(old_content.keys() - new_content.keys()):
                report(
                    path,
                    method,
                    "response_content_type_removed",
                    "medium",
                    f"The content type '{content_type}' was removed from the response "
                    f"with status code '{status_code}'.",
                    status_code=status_code,
                    content_type=content_type,
                )

            old_json = _mapping(old_content.get("application/json"))
            new_json = _mapping(new_content.get("application/json"))
            if "application/json" in old_content and "application/json" in new_content:
                changes.extend(_compare_schema(
                    old_json.get("schema"),
                    new_json.get("schema"),
                    path,
                    method,
                    {"kind": "response"},
                    status_code,
                ))

        if _security_became_stricter(
            old_endpoint.get("security"),
            new_endpoint.get("security"),
        ):
            report(
                path,
                method,
                "security_requirements_tightened",
                "high",
                "The endpoint's security requirements became more restrictive.",
            )

    unique_changes = {}
    for change in changes:
        unique_changes[_freeze(change)] = change
    ordered_changes = sorted(
        unique_changes.values(),
        key=lambda change: (
            str(change["path"]),
            str(change["method"]),
            change["change_type"],
            str(change.get("status_code", "")),
            str(change.get("parameter_name", change.get("property_name", ""))),
            str(change.get("content_type", "")),
        ),
    )
    return {"breaking_changes": ordered_changes}
