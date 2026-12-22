
import copy
import json
import unittest
from pathlib import Path

from evaluation.validators.dataset_validator import (
    DEFAULT_DATASET_PATH,
    DEFAULT_SCHEMA_PATH,
    DatasetValidationError,
    validate_dataset,
    validate_dataset_data,
)


class TestDatasetValidation(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        with DEFAULT_DATASET_PATH.open(
            "r", encoding="utf-8"
        ) as file:
            cls.dataset = json.load(file)

        with DEFAULT_SCHEMA_PATH.open(
            "r", encoding="utf-8"
        ) as file:
            cls.schema = json.load(file)

    def test_original_dataset_is_valid(self):
        report = validate_dataset()

        self.assertTrue(report["valid"])
        self.assertEqual(report["total_cases"], 40)

    def test_dataset_has_unique_ids(self):
        dataset = copy.deepcopy(self.dataset)

        dataset["test_cases"][1]["id"] = (
            dataset["test_cases"][0]["id"]
        )

        with self.assertRaises(DatasetValidationError) as context:
            validate_dataset_data(dataset, self.schema)

        self.assertIn("Duplicate test-case IDs", str(context.exception))

    def test_total_cases_must_match_actual_cases(self):
        dataset = copy.deepcopy(self.dataset)
        dataset["total_cases"] = 41

        with self.assertRaises(DatasetValidationError) as context:
            validate_dataset_data(dataset, self.schema)

        self.assertIn("total_cases", str(context.exception))

    def test_category_distribution_must_match(self):
        dataset = copy.deepcopy(self.dataset)
        dataset["category_distribution"]["simple_factual"] = 99

        with self.assertRaises(DatasetValidationError) as context:
            validate_dataset_data(dataset, self.schema)

        self.assertIn(
            "category_distribution",
            str(context.exception),
        )

    def test_source_document_mapping_must_be_correct(self):
        dataset = copy.deepcopy(self.dataset)

        dataset["test_cases"][0]["evidence"][0][
            "current_database_document_id"
        ] = 13

        with self.assertRaises(DatasetValidationError) as context:
            validate_dataset_data(dataset, self.schema)

        self.assertIn(
            "expected 10",
            str(context.exception),
        )

    def test_invalid_expected_behaviour_is_rejected(self):
        dataset = copy.deepcopy(self.dataset)
        dataset["test_cases"][0]["expected_behavior"] = "unknown"

        with self.assertRaises(DatasetValidationError):
            validate_dataset_data(dataset, self.schema)

    def test_missing_required_question_is_rejected(self):
        dataset = copy.deepcopy(self.dataset)
        del dataset["test_cases"][0]["question"]

        with self.assertRaises(DatasetValidationError):
            validate_dataset_data(dataset, self.schema)

    def test_non_answer_cases_are_preserved(self):
        report = validate_dataset()

        self.assertEqual(
            report["behaviour_counts"]["abstain"],
            5,
        )
        self.assertEqual(
            report["behaviour_counts"]["clarify"],
            3,
        )

    def test_evidence_entries_are_counted(self):
        report = validate_dataset()

        self.assertEqual(report["evidence_entries"], 45)


if __name__ == "__main__":
    unittest.main()
