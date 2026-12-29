from contractguard.parser.extractor import extract_endpoints

def test_empty_paths():
    spec = {
        "openapi": "3.0.0",
        "info": {
            "title": "User API",
            "version": "1.0.0"
        },
        "paths": {}
    }
    
    # Test with an empty list of paths
    result = extract_endpoints(spec)
    assert result == [], "Expected an empty list for empty input paths"
