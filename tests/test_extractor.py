from contractguard.parser.extractor import extract_endpoints

def test_multiple_endpoints():
    spec = {
        "openapi": "3.0.0",
        "info": {
            "title": "User API",
            "version": "1.0.0"
        },
        "paths": {
            "/users": {
                "get": {
                    "operationId": "getUsers",
                    "responses": {
                        "200": {"description": "Success"},
                        "404": {"description": "Not Found"}
                    }
                },
                "post": {
                    "operationId": "createUser",
                    "responses": {
                        "201": {"description": "Created"}
                    }
                }
            },
            "/users/{id}": {
                "get": {
                    "operationId": "getUserById",
                    "responses": {
                        "200": {"description": "Success"}
                    }
                }
            }
        }
    }

    result = extract_endpoints(spec)

    expected = [
        {
            "path": "/users",
            "method": "GET",
            "operation_id": "getUsers",
            "summary": None,
            "description": None,
            "tags": [],
            "deprecated": False,
            "parameters": [],
            "request_body": None,
            "responses": {
                "200": {"description": "Success"},
                "404": {"description": "Not Found"}
            },
            "security": [],
            "servers": []
        },
        {
            "path": "/users",
            "method": "POST",
            "operation_id": "createUser",
            "summary": None,
            "description": None,
            "tags": [],
            "deprecated": False,
            "parameters": [],
            "request_body": None,
            "responses": {
                "201": {"description": "Created"}
            },
            "security": [],
            "servers": []
        },
        {
            "path": "/users/{id}",
            "method": "GET",
            "operation_id": "getUserById",
            "summary": None,
            "description": None,
            "tags": [],
            "deprecated": False,
            "parameters": [],
            "request_body": None,
            "responses": {
                "200": {"description": "Success"}
            },
            "security": [],
            "servers": []
        }
    ]

    assert result == expected

def test_invalid_http_method():
    spec = {
        "openapi": "3.0.0",
        "info": {
            "title": "User API",
            "version": "1.0.0"
        },
        "paths": {
            "/users": {
                "get": {
                    "operationId": "getUsers",
                    "responses": {
                        "200": {"description": "Success"}
                    }
                },
                "fetch": {
                    "operationId": "fetchUsers",
                    "responses": {
                        "200": {"description": "Success"}
                    }
                }
            }
        }
    }

    result = extract_endpoints(spec)

    expected = [
        {
            "path": "/users",
            "method": "GET",
            "operation_id": "getUsers",
            "summary": None,
            "description": None,
            "tags": [],
            "deprecated": False,
            "parameters": [],
            "request_body": None,
            "responses": {
                "200": {"description": "Success"}
            },
            "security": [],
            "servers": []
        }
    ]

    assert result == expected

def test_missing_optional_fields():
    spec = {
        "paths": {
            "/users": {
                "get": {}
            }
        }
    }

    result = extract_endpoints(spec)

    expected = [
        {
            "path": "/users",
            "method": "GET",
            "operation_id": None,
            "summary": None,
            "description": None,
            "tags": [],
            "deprecated": False,
            "parameters": [],
            "request_body": None,
            "responses": {},
            "security": [],
            "servers": []
        }
    ]

    assert result == expected

def test_invalid_endpoint_details():
    spec = {
        "paths": {
            "/users": {
                "get": None
            }
        }
    }

    result = extract_endpoints(spec)
    assert result == []

def test_non_dict_endpoint_details():
    spec = {
        "paths": {
            "/users": {
                "get": "invalid_details"
            }
        }
    }

    result = extract_endpoints(spec)
    assert result == []

def test_invalid_methods_container():
    spec = {
    "paths": {
        "/users": None
    }
}
    result = extract_endpoints(spec)
    assert result == []

def test_none_responses():
    spec = {
        "paths": {
            "/users": {
                "get": {
                    "operationId": "getUsers",
                    "responses": None
                }
            }
        }
    }

    result = extract_endpoints(spec)

    expected = [
        {
            "path": "/users",
            "method": "GET",
            "operation_id": "getUsers",
            "summary": None,
            "description": None,
            "tags": [],
            "deprecated": False,
            "parameters": [],
            "request_body": None,
            "responses": {},
            "security": [],
            "servers": []
        }
    ]

    assert result == expected