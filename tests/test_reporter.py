from contractguard.parser.reporter import generate_report


def test_empty_report():
    report = generate_report([], [], {
        "added": set(),
        "removed": set(),
        "modified": []
    }, {"breaking_changes": []})

    assert report["summary"]["total_endpoints"] == 0
    assert report["summary"]["breaking_changes"] == 0
    assert report["severity"] == {
        "high": 0,
        "medium": 0,
        "low": 0
    }


def test_endpoint_counts():
    old_endpoints = [
        {"path": "/users", "method": "GET"}
    ]

    new_endpoints = [
        {"path": "/users", "method": "GET"},
        {"path": "/products", "method": "POST"}
    ]

    comparison = {
        "added": {("/products", "POST")},
        "removed": set(),
        "modified": []
    }

    report = generate_report(
        old_endpoints,
        new_endpoints,
        comparison,
        {"breaking_changes": []}
    )

    assert report["summary"]["total_endpoints"] == 2
    assert report["summary"]["added"] == 1
    assert report["summary"]["removed"] == 0


def test_severity_counts():
    breaking_result = {
        "breaking_changes": [
            {"severity": "high"},
            {"severity": "high"},
            {"severity": "medium"},
            {"severity": "low"}
        ]
    }

    report = generate_report(
        [], [],
        {"added": set(), "removed": set(), "modified": []},
        breaking_result
    )

    assert report["severity"] == {
        "high": 2,
        "medium": 1,
        "low": 1
    }


def test_modified_endpoint_count():
    comparison = {
        "added": set(),
        "removed": set(),
        "modified": [
            {
                "path": "/users",
                "method": "GET",
                "old": {},
                "new": {}
            }
        ]
    }

    report = generate_report(
        [], [], comparison,
        {"breaking_changes": []}
    )

    assert report["summary"]["modified"] == 1


def test_breaking_changes_in_report():
    breaking = [
        {
            "path": "/users",
            "method": "GET",
            "change_type": "endpoint_removed",
            "severity": "high",
            "description": "Endpoint removed."
        }
    ]

    report = generate_report(
        [], [],
        {"added": set(), "removed": set(), "modified": []},
        {"breaking_changes": breaking}
    )

    assert report["summary"]["breaking_changes"] == 1
    assert report["changes"]["breaking"] == breaking
