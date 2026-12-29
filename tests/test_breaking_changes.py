from contractguard.parser.comparator import breaking_changes


def test_removed_endpoints():
    old_endpoints = [
    {"path": "/users", "method": "GET", "responses": ["200"]}
]

    new_endpoints = []

    result = breaking_changes(old_endpoints, new_endpoints)
    expected = [{"path": "/users", "method": "GET", "change_type": "endpoint_removed", "severity": "high", "description": "Endpoint was removed from the API."}]

    assert result["breaking_changes"] == expected

def test_removed_response_codes():
    old_endpoints = [
        {
            "path": "/users",
            "method": "GET",
            "responses": {
                "200": {"description": "Success"},
                "404": {"description": "Not Found"}
            }
        }
    ]

    new_endpoints = [
        {
            "path": "/users",
            "method": "GET",
            "responses": {
                "200": {"description": "Success"}
            }
        }
    ]

    result = breaking_changes(old_endpoints, new_endpoints)

    assert any(
        change["change_type"] == "response_codes_removed"
        for change in result["breaking_changes"]
    )

def test_added_response_codes():
    old_endpoints = [
        {
            "path": "/users",
            "method": "GET",
            "responses": {
                "200": {"description": "Success"}
            }
        }
    ]

    new_endpoints = [
        {
            "path": "/users",
            "method": "GET",
            "responses": {
                "200": {"description": "Success"},
                "404": {"description": "Not Found"}
            }
        }
    ]

    result = breaking_changes(old_endpoints, new_endpoints)

    assert not any(
        change["change_type"] == "response_codes_removed"
        for change in result["breaking_changes"]
    )

def test_operation_id_change():
    old_endpoints = [
        {"path": "/users", "method": "GET", "operation_id": "getUsers"}
    ]
    new_endpoints = [
        {"path": "/users", "method": "GET", "operation_id": "fetchUsers"}
    ]

    result = breaking_changes(old_endpoints, new_endpoints)
    expected = []

    assert result["breaking_changes"] == expected

def test_unchanged_endpoints():
    old_endpoints = [
        {"path": "/users", "method": "GET", "responses": ["200"]}
    ]
    new_endpoints = [
        {"path": "/users", "method": "GET", "responses": ["200"]}
    ]

    result = breaking_changes(old_endpoints, new_endpoints)
    expected = []

    assert result["breaking_changes"] == expected

def test_removed_parameter():
    old_endpoints = [
        {
            "path": "/users",
            "method": "GET",
            "parameters": [
                {
                    "name": "userId",
                    "in": "query",
                    "required": True,
                    "schema": {"type": "integer"}
                }
            ],
            "responses": {"200": {"description": "Success"}}
        }
    ]

    new_endpoints = [
        {
            "path": "/users",
            "method": "GET",
            "parameters": [],
            "responses": {"200": {"description": "Success"}}
        }
    ]

    result = breaking_changes(old_endpoints, new_endpoints)

    assert any(
        change["change_type"] == "parameter_removed"
        for change in result["breaking_changes"]
    )

def test_optional_parameter_becomes_required():
    old_endpoints = [
        {
            "path": "/users",
            "method": "GET",
            "parameters": [
                {
                    "name": "userId",
                    "in": "query",
                    "required": False,
                    "schema": {"type": "integer"}
                }
            ],
            "responses": {"200": {"description": "Success"}}
        }
    ]

    new_endpoints = [
        {
            "path": "/users",
            "method": "GET",
            "parameters": [
                {
                    "name": "userId",
                    "in": "query",
                    "required": True,
                    "schema": {"type": "integer"}
                }
            ],
            "responses": {"200": {"description": "Success"}}
        }
    ]

    result = breaking_changes(old_endpoints, new_endpoints)

    assert any(
        change["change_type"] == "parameter_became_required"
        for change in result["breaking_changes"]
    )


def test_parameter_type_changed():
    old_endpoints = [
        {
            "path": "/users",
            "method": "GET",
            "parameters": [
                {
                    "name": "userId",
                    "in": "query",
                    "required": False,
                    "schema": {"type": "integer"}
                }
            ],
            "responses": {"200": {"description": "Success"}}
        }
    ]

    new_endpoints = [
        {
            "path": "/users",
            "method": "GET",
            "parameters": [
                {
                    "name": "userId",
                    "in": "query",
                    "required": False,
                    "schema": {"type": "string"}
                }
            ],
            "responses": {"200": {"description": "Success"}}
        }
    ]

    result = breaking_changes(old_endpoints, new_endpoints)

    assert any(
        change["change_type"] == "parameter_type_changed"
        for change in result["breaking_changes"]
    )

def test_request_body_removed():
    old_endpoints = [
        {
            "path": "/users",
            "method": "POST",
            "request_body": {
                "content": {
                    "application/json": {
                        "schema": {"type": "object"}
                    }
                }
            },
            "responses": {"201": {"description": "Created"}}
        }
    ]

    new_endpoints = [
        {
            "path": "/users",
            "method": "POST",
            "request_body": None,
            "responses": {"201": {"description": "Created"}}
        }
    ]

    result = breaking_changes(old_endpoints, new_endpoints)

    assert any(
        change["change_type"] == "request_body_removed"
        for change in result["breaking_changes"]
    )

def test_request_body_type_changed():
    old_endpoints = [
        {
            "path": "/users",
            "method": "POST",
            "request_body": {
                "content": {
                    "application/json": {
                        "schema": {"type": "object"}
                    }
                }
            },
            "responses": {"201": {"description": "Created"}}
        }
    ]

    new_endpoints = [
        {
            "path": "/users",
            "method": "POST",
            "request_body": {
                "content": {
                    "application/json": {
                        "schema": {"type": "array"}
                    }
                }
            },
            "responses": {"201": {"description": "Created"}}
        }
    ]

    result = breaking_changes(old_endpoints, new_endpoints)

    assert any(
        change["change_type"] == "request_body_type_changed"
        for change in result["breaking_changes"]
    )

def test_request_body_becomes_required():
    old_endpoints = [
        {
            "path": "/users",
            "method": "POST",
            "request_body": {
                "content": {
                    "application/json": {
                        "schema": {"type": "object"}
                    }
                },
                "required": False
            },
            "responses": {"201": {"description": "Created"}}
        }
    ]

    new_endpoints = [
        {
            "path": "/users",
            "method": "POST",
            "request_body": {
                "content": {
                    "application/json": {
                        "schema": {"type": "object"}
                    }
                },
                "required": True
            },
            "responses": {"201": {"description": "Created"}}
        }
    ]

    result = breaking_changes(old_endpoints, new_endpoints)

    assert any(
        change["change_type"] == "request_body_became_required"
        for change in result["breaking_changes"]
    )

def test_request_body_property_removed():
    old_endpoints = [
        {
            "path": "/users",
            "method": "POST",
            "request_body": {
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "string"},
                                "email": {"type": "string"}
                            },
                            "required": ["name", "email"]
                        }
                    }
                }
            },
            "responses": {"201": {"description": "Created"}}
        }
    ]

    new_endpoints = [
        {
            "path": "/users",
            "method": "POST",
            "request_body": {
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "string"}
                            },
                            "required": ["name"]
                        }
                    }
                }
            },
            "responses": {"201": {"description": "Created"}}
        }
    ]

    result = breaking_changes(old_endpoints, new_endpoints)

    assert any(
        change["change_type"] == "request_body_property_removed"
        for change in result["breaking_changes"]
    )

def test_request_body_property_type_changed():
    old_endpoints = [
        {
            "path": "/users",
            "method": "POST",
            "request_body": {
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "string"}
                            },
                            "required": ["name"]
                        }
                    }
                }
            },
            "responses": {"201": {"description": "Created"}}
        }
    ]

    new_endpoints = [
        {
            "path": "/users",
            "method": "POST",
            "request_body": {
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "integer"}
                            },
                            "required": ["name"]
                        }
                    }
                }
            },
            "responses": {"201": {"description": "Created"}}
        }
    ]

    result = breaking_changes(old_endpoints, new_endpoints)

    assert any(
        change["change_type"] == "request_body_property_type_changed"
        for change in result["breaking_changes"]
    )

def test_response_property_removed():
    old_endpoints = [
        {
            "path": "/users",
            "method": "GET",
            "responses": {
                "200": {
                    "description": "Success",
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "id": {"type": "integer"},
                                    "name": {"type": "string"}
                                },
                                "required": ["id", "name"]
                            }
                        }
                    }
                }
            }
        }
    ]

    new_endpoints = [
        {
            "path": "/users",
            "method": "GET",
            "responses": {
                "200": {
                    "description": "Success",
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "id": {"type": "integer"}
                                },
                                "required": ["id"]
                            }
                        }
                    }
                }
            }
        }
    ]

    result = breaking_changes(old_endpoints, new_endpoints)

    assert any(
        change["change_type"] == "response_property_removed"
        for change in result["breaking_changes"]
    )

def test_response_property_type_changed():

    old_endpoints = [
        {
            "path": "/users",
            "method": "GET",
            "responses": {
                "200": {
                    "description": "Success",
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "id": {"type": "integer"}
                                },
                                "required": ["id"]
                            }
                        }
                    }
                }
            }
        }
    ]

    new_endpoints = [
        {
            "path": "/users",
            "method": "GET",
            "responses": {
                "200": {
                    "description": "Success",
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "id": {"type": "string"}
                                },
                                "required": ["id"]
                            }
                        }
                    }
                }
            }
        }
    ]

    result = breaking_changes(old_endpoints, new_endpoints)

    assert any(
        change["change_type"] == "response_property_type_changed"
        for change in result["breaking_changes"]
    )

def test_response_property_becomes_required():
    old_endpoints = [
        {
            "path": "/users",
            "method": "GET",
            "responses": {
                "200": {
                    "description": "Success",
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "id": {"type": "integer"},
                                    "name": {"type": "string"}
                                },
                                "required": ["id"]
                            }
                        }
                    }
                }
            }
        }
    ]

    new_endpoints = [
        {
            "path": "/users",
            "method": "GET",
            "responses": {
                "200": {
                    "description": "Success",
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "id": {"type": "integer"},
                                    "name": {"type": "string"}
                                },
                                "required": ["id", "name"]
                            }
                        }
                    }
                }
            }
        }
    ]

    result = breaking_changes(old_endpoints, new_endpoints)

    assert any(
        change["change_type"] == "response_property_became_required"
        for change in result["breaking_changes"]
    )

def test_response_property_becomes_optional():
    old_endpoints = [
        {
            "path": "/users",
            "method": "GET",
            "responses": {
                "200": {
                    "description": "Success",
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "id": {"type": "integer"},
                                    "name": {"type": "string"}
                                },
                                "required": ["id", "name"]
                            }
                        }
                    }
                }
            }
        }
    ]

    new_endpoints = [
        {
            "path": "/users",
            "method": "GET",
            "responses": {
                "200": {
                    "description": "Success",
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "id": {"type": "integer"},
                                    "name": {"type": "string"}
                                },
                                "required": ["id"]
                            }
                        }
                    }
                }
            }
        }
    ]

    result = breaking_changes(old_endpoints, new_endpoints)

    assert result["breaking_changes"] == []

def test_request_body_property_becomes_required():
    old_endpoints = [
        {
            "path": "/users",
            "method": "POST",
            "request_body": {
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "string"},
                                "email": {"type": "string"}
                            },
                            "required": ["name"]
                        }
                    }
                }
            },
            "responses": {"201": {"description": "Created"}}
        }
    ]

    new_endpoints = [
        {
            "path": "/users",
            "method": "POST",
            "request_body": {
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "string"},
                                "email": {"type": "string"}
                            },
                            "required": ["name", "email"]
                        }
                    }
                }
            },
            "responses": {"201": {"description": "Created"}}
        }
    ]

    result = breaking_changes(old_endpoints, new_endpoints)

    assert any(
        change["change_type"] == "request_body_property_became_required"
        for change in result["breaking_changes"]
    )

def test_request_body_property_becomes_optional():
    old_endpoints = [
        {
            "path": "/users",
            "method": "POST",
            "request_body": {
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "string"},
                                "email": {"type": "string"}
                            },
                            "required": ["name", "email"]
                        }
                    }
                }
            },
            "responses": {"201": {"description": "Created"}}
        }
    ]

    new_endpoints = [
        {
            "path": "/users",
            "method": "POST",
            "request_body": {
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "string"},
                                "email": {"type": "string"}
                            },
                            "required": ["name"]
                        }
                    }
                }
            },
            "responses": {"201": {"description": "Created"}}
        }
    ]

    result = breaking_changes(old_endpoints, new_endpoints)

    assert result["breaking_changes"] == []


def _endpoint(**fields):
    endpoint = {"path": "/items", "method": "GET"}
    endpoint.update(fields)
    return endpoint


def test_parameter_enum_values_removed():
    old = _endpoint(parameters=[{
        "name": "state",
        "in": "query",
        "schema": {"type": "string", "enum": ["open", "closed"]},
    }])
    new = _endpoint(parameters=[{
        "name": "state",
        "in": "query",
        "schema": {"type": "string", "enum": ["open"]},
    }])

    changes = breaking_changes([old], [new])["breaking_changes"]

    assert [change["change_type"] for change in changes] == [
        "parameter_enum_values_removed"
    ]


def test_parameter_format_changed():
    old = _endpoint(parameters=[{
        "name": "created",
        "in": "query",
        "schema": {"type": "string", "format": "date"},
    }])
    new = _endpoint(parameters=[{
        "name": "created",
        "in": "query",
        "schema": {"type": "string", "format": "date-time"},
    }])

    changes = breaking_changes([old], [new])["breaking_changes"]

    assert [change["change_type"] for change in changes] == [
        "parameter_format_changed"
    ]


def test_parameter_matching_uses_name_and_location():
    old = _endpoint(parameters=[{
        "name": "token",
        "in": "query",
        "schema": {"type": "string"},
    }])
    new = _endpoint(parameters=[{
        "name": "token",
        "in": "header",
        "schema": {"type": "string"},
    }])

    changes = breaking_changes([old], [new])["breaking_changes"]

    assert [change["change_type"] for change in changes] == ["parameter_removed"]
    assert changes[0]["parameter_location"] == "query"


def test_added_required_parameter_is_breaking():
    old = _endpoint(parameters=[])
    new = _endpoint(parameters=[{
        "name": "tenant",
        "in": "header",
        "required": True,
        "schema": {"type": "string"},
    }])

    changes = breaking_changes([old], [new])["breaking_changes"]

    assert [change["change_type"] for change in changes] == [
        "parameter_became_required"
    ]


def test_request_body_content_type_removed():
    old = _endpoint(method="POST", request_body={"content": {
        "application/json": {"schema": {"type": "object"}},
        "application/xml": {"schema": {"type": "object"}},
    }})
    new = _endpoint(method="POST", request_body={"content": {
        "application/json": {"schema": {"type": "object"}},
    }})

    changes = breaking_changes([old], [new])["breaking_changes"]

    assert [change["change_type"] for change in changes] == [
        "request_body_content_type_removed"
    ]


def test_request_body_enum_values_removed():
    old = _endpoint(method="POST", request_body={"content": {
        "application/json": {"schema": {"type": "string", "enum": ["a", "b"]}},
    }})
    new = _endpoint(method="POST", request_body={"content": {
        "application/json": {"schema": {"type": "string", "enum": ["a"]}},
    }})

    changes = breaking_changes([old], [new])["breaking_changes"]

    assert [change["change_type"] for change in changes] == [
        "request_body_enum_values_removed"
    ]


def test_request_body_property_format_changed():
    old = _endpoint(method="POST", request_body={"content": {
        "application/json": {"schema": {"type": "object", "properties": {
            "created": {"type": "string", "format": "date"},
        }}},
    }})
    new = _endpoint(method="POST", request_body={"content": {
        "application/json": {"schema": {"type": "object", "properties": {
            "created": {"type": "string", "format": "date-time"},
        }}},
    }})

    changes = breaking_changes([old], [new])["breaking_changes"]

    assert [change["change_type"] for change in changes] == [
        "request_body_property_format_changed"
    ]


def test_response_schema_type_changed():
    old = _endpoint(responses={"200": {"content": {
        "application/json": {"schema": {"type": "object"}},
    }}})
    new = _endpoint(responses={"200": {"content": {
        "application/json": {"schema": {"type": "array"}},
    }}})

    changes = breaking_changes([old], [new])["breaking_changes"]

    assert [change["change_type"] for change in changes] == [
        "response_schema_type_changed"
    ]


def test_response_enum_values_removed():
    old = _endpoint(responses={"200": {"content": {
        "application/json": {"schema": {"type": "object", "properties": {
            "state": {"type": "string", "enum": ["open", "closed"]},
        }}},
    }}})
    new = _endpoint(responses={"200": {"content": {
        "application/json": {"schema": {"type": "object", "properties": {
            "state": {"type": "string", "enum": ["open"]},
        }}},
    }}})

    changes = breaking_changes([old], [new])["breaking_changes"]

    assert [change["change_type"] for change in changes] == [
        "response_enum_values_removed"
    ]


def test_response_property_format_changed():
    old = _endpoint(responses={"200": {"content": {
        "application/json": {"schema": {"type": "object", "properties": {
            "created": {"type": "string", "format": "date"},
        }}},
    }}})
    new = _endpoint(responses={"200": {"content": {
        "application/json": {"schema": {"type": "object", "properties": {
            "created": {"type": "string", "format": "date-time"},
        }}},
    }}})

    changes = breaking_changes([old], [new])["breaking_changes"]

    assert [change["change_type"] for change in changes] == [
        "response_property_format_changed"
    ]


def test_default_response_removed():
    old = _endpoint(responses={
        "200": {"description": "OK"},
        "default": {"description": "Fallback"},
    })
    new = _endpoint(responses={"200": {"description": "OK"}})

    changes = breaking_changes([old], [new])["breaking_changes"]

    assert [change["change_type"] for change in changes] == [
        "default_response_removed"
    ]


def test_security_becomes_stricter():
    old = _endpoint(security=[])
    new = _endpoint(security=[{"apiKey": []}])

    changes = breaking_changes([old], [new])["breaking_changes"]

    assert [change["change_type"] for change in changes] == [
        "security_requirements_tightened"
    ]


def test_security_equivalent_or_less_restrictive_is_not_breaking():
    old = _endpoint(security=[{"oauth": ["read"]}, {"apiKey": []}])
    equivalent = _endpoint(security=[{"apiKey": []}, {"oauth": ["read"]}])
    less_restrictive = _endpoint(security=[])

    assert breaking_changes([old], [equivalent])["breaking_changes"] == []
    assert breaking_changes([old], [less_restrictive])["breaking_changes"] == []


def test_compatible_additions_and_optional_changes_are_not_breaking():
    old = _endpoint(
        parameters=[{
            "name": "limit",
            "in": "query",
            "schema": {"type": "integer", "enum": [10, 20]},
        }],
        request_body={"content": {"application/json": {"schema": {
            "type": "object",
            "properties": {"name": {"type": "string"}},
            "required": ["name"],
        }}}},
        responses={"200": {"content": {"application/json": {"schema": {
            "type": "object",
            "properties": {"id": {"type": "integer"}, "name": {"type": "string"}},
            "required": ["id", "name"],
        }}}}},
    )
    new = _endpoint(
        parameters=[
            {
                "name": "limit",
                "in": "query",
                "schema": {"type": "integer", "enum": [10, 20, 50]},
            },
            {"name": "sort", "in": "query", "schema": {"type": "string"}},
        ],
        request_body={"content": {"application/json": {"schema": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "nickname": {"type": "string"},
            },
            "required": ["name"],
        }}}},
        responses={
            "200": {"content": {"application/json": {"schema": {
                "type": "object",
                "properties": {
                    "id": {"type": "integer"},
                    "name": {"type": "string"},
                    "nickname": {"type": "string"},
                },
                "required": ["id"],
            }}}},
            "202": {"description": "Accepted"},
        },
    )

    assert breaking_changes([old], [new])["breaking_changes"] == []


def test_missing_and_none_schema_values_are_safe():
    old = _endpoint(parameters=[{
        "name": "filter",
        "in": "query",
        "schema": None,
    }])
    new = _endpoint(parameters=[{
        "name": "filter",
        "in": "query",
        "schema": {},
    }])

    assert breaking_changes([old], [new])["breaking_changes"] == []


def test_unspecified_schema_types_and_empty_content_are_not_breaking():
    old = _endpoint(
        request_body={"content": None},
        responses={"200": None},
    )
    new = _endpoint(
        request_body={"content": {}},
        responses={"200": {"content": None}},
    )

    assert breaking_changes([old], [new])["breaking_changes"] == []


def test_adding_a_schema_type_when_old_type_was_unspecified_is_not_reported():
    old = _endpoint(responses={"200": {"content": {
        "application/json": {"schema": {}},
    }}})
    new = _endpoint(responses={"200": {"content": {
        "application/json": {"schema": {"type": "object"}},
    }}})

    assert breaking_changes([old], [new])["breaking_changes"] == []

def test_content_type_removed():
    old_endpoints = [
        {
            "path": "/users",
            "method": "GET",
            "responses": {
                "200": {
                    "description": "Success",
                    "content": {
                        "application/json": {
                            "schema": {"type": "object"}
                        },
                        "application/xml": {
                            "schema": {"type": "object"}
                        }
                    }
                }
            }
        }
    ]

    new_endpoints = [   
        {
            "path": "/users",
            "method": "GET",
            "responses": {
                "200": {
                    "description": "Success",
                    "content": {
                        "application/json": {
                            "schema": {"type": "object"}
                        }
                    }
                }
            }
        }
    ]

    result = breaking_changes(old_endpoints, new_endpoints)

    assert any(
        change["change_type"] == "response_content_type_removed"
        for change in result["breaking_changes"]
    )

def test_request_body_property_becomes_optional():
    old_endpoints = [
        {
            "path": "/users",
            "method": "POST",
            "request_body": {
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "string"},
                                "email": {"type": "string"}
                            },
                            "required": ["name", "email"]
                        }
                    }
                }
            },
            "responses": {"201": {"description": "Created"}}
        }
    ]

    new_endpoints = [
        {
            "path": "/users",
            "method": "POST",
            "request_body": {
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "string"},
                                "email": {"type": "string"}
                            },
                            "required": ["name"]
                        }
                    }
                }
            },
            "responses": {"201": {"description": "Created"}}
        }
    ]

    result = breaking_changes(old_endpoints, new_endpoints)

    assert not any(
        change["change_type"] == "request_body_property_became_required"
        for change in result["breaking_changes"]
    )

