import unittest

from jsonasobj2 import as_dict
from linkml_runtime.linkml_model.meta import SlotDefinition
from linkml_runtime.utils.schemaview import SchemaView, load_schema_wrap

SCHEMA_PATH = "src/sssom_schema/schema/sssom_schema.yaml"
ANNOTATION = "examples_tsv"
ALLOWED_KEYS = {"value", "description"}


def examples_tsv_problems(schema_path=SCHEMA_PATH):
    """Return a list of problems with the examples_tsv annotations in the schema.

    examples_tsv is a plain LinkML annotation, so nothing in the metamodel
    checks its shape. Its value must be a non-empty list of examples, each
    with a non-empty string `value` and an optional string `description`
    (the same shape as the entries of the `examples` slot), as this is what
    the slot documentation template expects.
    """
    problems = []
    sv = SchemaView(load_schema_wrap(schema_path))
    for element_name, element in sv.all_elements().items():
        annotation = (element.annotations or {}).get(ANNOTATION, None)
        if annotation is None:
            continue

        if not isinstance(element, SlotDefinition):
            # Only the slot documentation template renders this annotation
            problems.append(f"{element_name}: {ANNOTATION} is only allowed on slots")
            continue

        examples = as_dict(annotation).get("value")
        if not isinstance(examples, list) or len(examples) == 0:
            problems.append(f"{element_name}: {ANNOTATION} must be a non-empty list")
            continue

        for i, example in enumerate(examples):
            where = f"{element_name}: {ANNOTATION}[{i}]"
            if not isinstance(example, dict):
                problems.append(
                    f"{where} must have a value and an optional description"
                )
                continue

            extra_keys = set(example.keys()) - ALLOWED_KEYS
            if extra_keys:
                problems.append(f"{where} has unexpected keys: {sorted(extra_keys)}")

            value = example.get("value")
            if not isinstance(value, str) or not value.strip():
                problems.append(f"{where} must have a non-empty string value")
            elif "|" in value and not element.multivalued:
                # In SSSOM/TSV, | only separates values of multivalued slots
                problems.append(f"{where} uses | but {element_name} is not multivalued")

            description = example.get("description")
            if description is not None and not isinstance(description, str):
                problems.append(f"{where} has a description that is not a string")

    return problems


class TestExamplesTsvAnnotationTestCase(unittest.TestCase):
    """Checks that all examples_tsv annotations have the expected shape."""

    def test_examples_tsv_annotations(self):
        self.assertListEqual([], examples_tsv_problems())


if __name__ == "__main__":
    unittest.main()
