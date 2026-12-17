import unittest

from linkml.validator import Validator
from linkml.validator.plugins import JsonschemaValidationPlugin

SCHEMA_PATH = "src/sssom_schema/schema/sssom_schema.yaml"


class TestMappingRulesTestCase(unittest.TestCase):
    """Checks Mapping class rules for subject/object identifiers and literals."""

    @classmethod
    def setUpClass(cls):
        cls.validator = Validator(
            SCHEMA_PATH,
            validation_plugins=[JsonschemaValidationPlugin(closed=True)],
        )

    def _validate(self, mapping: dict) -> list[str]:
        report = self.validator.validate(mapping, target_class="mapping")
        return [r.message for r in report.results]

    def test_valid_mapping_without_entity_types(self):
        errors = self._validate(
            {
                "subject_id": "HP:0009124",
                "predicate_id": "skos:exactMatch",
                "object_id": "MP:0000003",
                "mapping_justification": "semapv:ManualMappingCuration",
            }
        )
        self.assertEqual([], errors)

    def test_missing_subject_id_without_subject_type_fails(self):
        errors = self._validate(
            {
                "predicate_id": "skos:exactMatch",
                "object_id": "MP:0000003",
                "mapping_justification": "semapv:ManualMappingCuration",
            }
        )
        self.assertTrue(
            any("subject_id" in msg for msg in errors),
            f"Expected subject_id required error, got: {errors}",
        )

    def test_missing_object_id_without_object_type_fails(self):
        errors = self._validate(
            {
                "subject_id": "HP:0009124",
                "predicate_id": "skos:exactMatch",
                "mapping_justification": "semapv:ManualMappingCuration",
            }
        )
        self.assertTrue(
            any("object_id" in msg for msg in errors),
            f"Expected object_id required error, got: {errors}",
        )

    def test_missing_subject_id_with_non_literal_type_fails(self):
        errors = self._validate(
            {
                "subject_type": "owl class",
                "predicate_id": "skos:exactMatch",
                "object_id": "MP:0000003",
                "mapping_justification": "semapv:ManualMappingCuration",
            }
        )
        self.assertTrue(
            any("subject_id" in msg for msg in errors),
            f"Expected subject_id required error, got: {errors}",
        )

    def test_missing_object_id_with_non_literal_type_fails(self):
        errors = self._validate(
            {
                "subject_id": "HP:0009124",
                "predicate_id": "skos:exactMatch",
                "object_type": "owl class",
                "mapping_justification": "semapv:ManualMappingCuration",
            }
        )
        self.assertTrue(
            any("object_id" in msg for msg in errors),
            f"Expected object_id required error, got: {errors}",
        )

    def test_literal_subject_without_subject_id_passes_with_label(self):
        errors = self._validate(
            {
                "subject_type": "rdfs literal",
                "subject_label": "Abnormal adipose tissue morphology",
                "predicate_id": "skos:exactMatch",
                "object_id": "MP:0000003",
                "mapping_justification": "semapv:ManualMappingCuration",
            }
        )
        self.assertEqual([], errors)

    def test_literal_subject_without_subject_label_fails(self):
        errors = self._validate(
            {
                "subject_type": "rdfs literal",
                "predicate_id": "skos:exactMatch",
                "object_id": "MP:0000003",
                "mapping_justification": "semapv:ManualMappingCuration",
            }
        )
        self.assertTrue(
            any("subject_label" in msg for msg in errors),
            f"Expected subject_label required error, got: {errors}",
        )

    def test_literal_object_without_object_id_passes_with_label(self):
        errors = self._validate(
            {
                "subject_id": "HP:0009124",
                "predicate_id": "skos:exactMatch",
                "object_type": "rdfs literal",
                "object_label": "abnormal adipose tissue morphology",
                "mapping_justification": "semapv:ManualMappingCuration",
            }
        )
        self.assertEqual([], errors)

    def test_literal_object_without_object_label_fails(self):
        errors = self._validate(
            {
                "subject_id": "HP:0009124",
                "predicate_id": "skos:exactMatch",
                "object_type": "rdfs literal",
                "mapping_justification": "semapv:ManualMappingCuration",
            }
        )
        self.assertTrue(
            any("object_label" in msg for msg in errors),
            f"Expected object_label required error, got: {errors}",
        )


if __name__ == "__main__":
    unittest.main()
