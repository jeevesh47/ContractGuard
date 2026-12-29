
from contractguard.parser.loader import load_specification
from contractguard.parser.normalizer import normalize_specification
from contractguard.parser.extractor import extract_endpoints
from contractguard.parser.comparator import (
    compare_endpoints,
    breaking_changes
)
from contractguard.parser.reporter import generate_report
from contractguard.parser.exporter import export_json


OLD_SPEC_PATH = "examples/old_api.yaml"
NEW_SPEC_PATH = "examples/new_api.yaml"
OUTPUT_PATH = "reports/contractguard_report.json"


def main():
    # 1. Load specifications
    old_spec = load_specification(OLD_SPEC_PATH)
    new_spec = load_specification(NEW_SPEC_PATH)

    # 2. Normalize specifications (validation and metadata)
    normalized_old_spec = normalize_specification(old_spec)
    normalized_new_spec = normalize_specification(new_spec)

    # 3. Extract endpoints from ORIGINAL specifications
    old_endpoints = extract_endpoints(old_spec)
    new_endpoints = extract_endpoints(new_spec)

    # 4. Compare endpoints
    comparison = compare_endpoints(old_endpoints, new_endpoints)

    # 5. Detect breaking changes
    breaking_result = breaking_changes(old_endpoints, new_endpoints)

    # 6. Generate report
    report = generate_report(
        old_endpoints,
        new_endpoints,
        comparison,
        breaking_result
    )

    # 7. Export JSON report
    export_json(report, OUTPUT_PATH)

    # 8. Display summary
    print("\nContractGuard analysis completed!")
    print("-" * 35)
    print(f"API: {normalized_new_spec['title']}")
    print(f"Version: {normalized_new_spec['version']}")
    print(f"Total endpoints: {report['summary']['total_endpoints']}")
    print(f"Added: {report['summary']['added']}")
    print(f"Removed: {report['summary']['removed']}")
    print(f"Modified: {report['summary']['modified']}")
    print(f"Breaking changes: {report['summary']['breaking_changes']}")

    print("\nSeverity breakdown:")
    for severity, count in report["severity"].items():
        print(f"{severity.capitalize()}: {count}")

    print(f"\nReport saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
