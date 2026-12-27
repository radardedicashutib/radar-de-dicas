import unittest
from motion_label_schema import build_label_schema, validate_label_schema


class LabelSchemaTests(unittest.TestCase):
    def test_builds_stable_mapping(self):
        schema=build_label_schema(["walk","run"])
        self.assertEqual(schema["label_to_index"],{"run":0,"walk":1})
        self.assertTrue(validate_label_schema(schema))

    def test_rejects_duplicates_and_tampering(self):
        with self.assertRaises(ValueError): build_label_schema(["walk","walk"])
        schema=build_label_schema(["walk"]); schema["label_to_index"]["walk"]=4
        self.assertFalse(validate_label_schema(schema))


if __name__ == "__main__": unittest.main()
