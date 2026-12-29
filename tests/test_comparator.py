from contractguard.parser.comparator import compare_endpoints

def test_added_endpoints():
    old_endpoints = [
        {"path": "/api/v1/users", "method": "GET"},
        {"path": "/api/v1/users", "method": "POST"},
    ]
    new_endpoints = [
        {"path": "/api/v1/users", "method": "GET"},
        {"path": "/api/v1/users", "method": "POST"},
        {"path": "/api/v1/users/{id}", "method": "GET"},
    ]

    result = compare_endpoints(old_endpoints, new_endpoints)
    assert result["added"] == {("/api/v1/users/{id}", "GET")}
    assert result["removed"] == set()
    assert result["modified"] == []

def test_removed_endpoints():
    old_endpoints = [
        {"path": "/api/v1/users", "method": "GET"},
        {"path": "/api/v1/users", "method": "POST"},
    ]
    new_endpoints = [
        {"path": "/api/v1/users", "method": "GET"},
    ]

    result = compare_endpoints(old_endpoints, new_endpoints)
    assert result["added"] == set()
    assert result["removed"] == {("/api/v1/users", "POST")}
    assert result["modified"] == []

def test_modified_endpoints():
    old_endpoints = [
        {"path": "/api/v1/users", "method": "GET", "operation_id": "getUsers", "responses": ["200","404"]},
    ]
    new_endpoints = [
        {"path": "/api/v1/users", "method": "GET", "operation_id": "fetchUsers", "responses": ["200", "401"]},
    ]

    result = compare_endpoints(old_endpoints, new_endpoints)
    assert result["added"] == set()
    assert result["removed"] == set()
    assert result["modified"] == [
        {
            "path": "/api/v1/users",
            "method": "GET",
            "old": {"path": "/api/v1/users", "method": "GET", "operation_id": "getUsers", "responses": ["200","404"]},
            "new": {"path": "/api/v1/users", "method": "GET", "operation_id": "fetchUsers", "responses": ["200", "401"]},
        }
    ]

def test_no_changes():
    old_endpoints = [
        {"path": "/api/v1/users", "method": "GET"},
    ]
    new_endpoints = [
        {"path": "/api/v1/users", "method": "GET"},
    ]

    result = compare_endpoints(old_endpoints, new_endpoints)
    assert result["added"] == set()
    assert result["removed"] == set()
    assert result["modified"] == []

def test_empty_endpoints():
    result = compare_endpoints([], [])

    assert result["added"] == set()
    assert result["removed"] == set()
    assert result["modified"] == []