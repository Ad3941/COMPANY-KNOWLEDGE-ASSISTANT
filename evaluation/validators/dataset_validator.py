
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DEFAULT_DATASET_PATH = (
    PROJECT_ROOT
    / "evaluation"
    / "datasets"
    / "rag_golden_dataset_v1.json"
)

DEFAULT_SCHEMA_PATH = (
    PROJECT_ROOT
    / "evaluation"
    / "datasets"
    / "dataset_schema.json"
)

SOURCE_DOCUMENT_IDS = {
    "Employee_Handbook.pdf": 10,
    "Company_Knowledge_Assistant_Frontend_Test_Report.docx": 11,
    "ASSIGNMENT 3.docx": 12,
    "Product_Information.txt": 13,
    "resume-sample.pdf": 14,
}


class DatasetValidationError(ValueError):
    """Raised when the golden dataset fails validation."""

    def __init__(self, issues: list[str]):
        self.issues = issues
        message = "Dataset validation failed:\n- " + "\n- ".join(issues)
        super().__init__(message)


def load_json_file(path: Path) -> Any:
    """Load and parse a JSON file."""

    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)

    except FileNotFoundError as exc:
        raise DatasetValidationError(
            [f"File not found: {path}"]
        ) from exc

    except json.JSONDecodeError as exc:
        raise DatasetValidationError(
            [f"Invalid JSON in {path}: {exc}"]
        ) from exc


def validate_dataset_data(
    dataset: dict[str, Any],
    schema: dict[str, Any],
) -> dict[str, Any]:
    """
    Validate the dataset against JSON Schema and additional
    project-specific integrity rules.
    """

    issues: list[str] = []

    # 1. Validate JSON Schema.
    try:
        validator = Draft202012Validator(schema)
        schema_errors = sorted(
            validator.iter_errors(dataset),
            key=lambda error: list(error.absolute_path),
        )

        for error in schema_errors:
            location = ".".join(
                str(part) for part in error.absolute_path
            ) or "$"

            issues.append(
                f"Schema error at {location}: {error.message}"
            )

    except Exception as exc:
        raise DatasetValidationError(
            [f"Could not validate JSON Schema: {exc}"]
        ) from exc

    # Stop semantic checks if the top-level structure is invalid.
    if not isinstance(dataset, dict):
        raise DatasetValidationError(issues or [
            "Dataset must be a JSON object."
        ])

    cases = dataset.get("test_cases")

    if not isinstance(cases, list):
        raise DatasetValidationError(issues + [
            "'test_cases' must be a list."
        ])

    # 2. Check total case count.
    declared_total = dataset.get("total_cases")

    if declared_total != len(cases):
        issues.append(
            f"total_cases is {declared_total}, "
            f"but the dataset contains {len(cases)} cases."
        )

    # 3. Check unique case IDs.
    case_ids = [
        case.get("id")
        for case in cases
        if isinstance(case, dict)
    ]

    duplicate_ids = sorted(
        case_id
        for case_id, count in Counter(case_ids).items()
        if count > 1
    )

    if duplicate_ids:
        issues.append(
            f"Duplicate test-case IDs found: {duplicate_ids}"
        )

    # 4. Calculate actual category and behaviour distributions.
    category_counts = Counter()
    behaviour_counts = Counter()

    for case in cases:
        if not isinstance(case, dict):
            continue

        category = case.get("category")
        behaviour = case.get("expected_behavior")

        if isinstance(category, str):
            category_counts[category] += 1

        if isinstance(behaviour, str):
            behaviour_counts[behaviour] += 1

    # 5. Check declared category distribution.
    declared_categories = dataset.get("category_distribution")

    if isinstance(declared_categories, dict):
        actual_categories = dict(category_counts)
        declared_categories = {
            key: value
            for key, value in declared_categories.items()
            if value != 0
        }

        if declared_categories != actual_categories:
            issues.append(
                "category_distribution does not match actual "
                f"case counts. Declared: {declared_categories}; "
                f"actual: {actual_categories}"
            )

    # 6. Check evidence and source/document ID consistency.
    evidence_count = 0
    document_ids = set()

    for case in cases:
        if not isinstance(case, dict):
            continue

        case_id = case.get("id", "UNKNOWN")
        evidence_items = case.get("evidence", [])

        if not isinstance(evidence_items, list):
            continue

        if (
            case.get("expected_behavior") == "answer"
            and not evidence_items
        ):
            issues.append(
                f"{case_id}: answer case has no supporting evidence."
            )

        for index, evidence in enumerate(evidence_items):
            if not isinstance(evidence, dict):
                continue

            evidence_count += 1

            source_file = evidence.get("source_file")
            document_id = evidence.get(
                "current_database_document_id"
            )

            if isinstance(document_id, int):
                document_ids.add(document_id)

            expected_document_id = SOURCE_DOCUMENT_IDS.get(
                source_file
            )

            if expected_document_id is None:
                issues.append(
                    f"{case_id}: unsupported evidence source "
                    f"'{source_file}'."
                )

            elif document_id != expected_document_id:
                issues.append(
                    f"{case_id}: evidence item {index} maps "
                    f"'{source_file}' to document ID {document_id}; "
                    f"expected {expected_document_id}."
                )

    # 7. Raise all discovered validation issues together.
    if issues:
        raise DatasetValidationError(issues)

    return {
        "valid": True,
        "dataset_name": dataset.get("dataset_name"),
        "version": dataset.get("version"),
        "total_cases": len(cases),
        "category_counts": dict(sorted(category_counts.items())),
        "behaviour_counts": dict(sorted(behaviour_counts.items())),
        "evidence_entries": evidence_count,
        "source_document_ids": sorted(document_ids),
    }


def validate_dataset(
    dataset_path: Path = DEFAULT_DATASET_PATH,
    schema_path: Path = DEFAULT_SCHEMA_PATH,
) -> dict[str, Any]:
    """Load the dataset and schema, then validate both."""

    dataset = load_json_file(Path(dataset_path))
    schema = load_json_file(Path(schema_path))

    return validate_dataset_data(dataset, schema)


def main() -> int:
    """Command-line entry point."""

    print("=" * 65)
    print("COMPANY KNOWLEDGE ASSISTANT - DATASET VALIDATION")
    print("=" * 65)

    try:
        report = validate_dataset()

    except DatasetValidationError as exc:
        print("\nVALIDATION FAILED")
        print(exc)
        return 1

    print("\nVALIDATION PASSED")
    print(f"Dataset: {report['dataset_name']}")
    print(f"Version: {report['version']}")
    print(f"Total cases: {report['total_cases']}")
    print(f"Evidence entries: {report['evidence_entries']}")
    print(f"Document IDs: {report['source_document_ids']}")

    print("\nCategory distribution:")
    for category, count in report["category_counts"].items():
        print(f"  {category}: {count}")

    print("\nExpected behaviour distribution:")
    for behaviour, count in report["behaviour_counts"].items():
        print(f"  {behaviour}: {count}")

    print("\nAll dataset validation checks passed.")
    print("=" * 65)

    return 0


if __name__ == "__main__":
    sys.exit(main())
