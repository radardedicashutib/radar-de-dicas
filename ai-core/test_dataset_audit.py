import unittest

from dataset_audit import audit_samples


def sample(sample_id, digest, split="train", consent=True):
    return {
        "id": sample_id, "sha256": digest, "split": split,
        "consent": consent, "source": "project-created",
        "license": "project-owned",
    }


class DatasetAuditTests(unittest.TestCase):
    def test_clean_dataset_passes(self):
        report = audit_samples([
            sample("a", "a" * 64, "train"),
            sample("b", "b" * 64, "validation"),
            sample("c", "c" * 64, "test"),
        ])
        self.assertTrue(report.passed)
        self.assertEqual(report.eligible_count, 3)
        self.assertEqual(report.issues, ())

    def test_same_hash_across_splits_is_error(self):
        report = audit_samples([
            sample("a", "f" * 64, "train"),
            sample("b", "f" * 64, "validation"),
        ])
        self.assertFalse(report.passed)
        self.assertEqual(sum(i.code == "hash_leakage" for i in report.issues), 2)

    def test_duplicate_hash_in_same_split_is_warning(self):
        report = audit_samples([
            sample("a", "e" * 64, "train"),
            sample("b", "e" * 64, "train"),
        ])
        self.assertTrue(report.passed)
        self.assertTrue(all(i.severity == "warning" for i in report.issues))

    def test_unconfirmed_consent_blocks_training_eligibility(self):
        report = audit_samples([sample("a", "d" * 64, consent=False)])
        self.assertFalse(report.passed)
        self.assertEqual(report.eligible_count, 0)
        self.assertIn("consent_not_confirmed", {i.code for i in report.issues})

    def test_missing_origin_and_license_are_reported(self):
        row = sample("a", "c" * 64)
        row["source"] = ""
        row["license"] = ""
        report = audit_samples([row])
        self.assertFalse(report.passed)
        self.assertIn("missing_source", {i.code for i in report.issues})
        self.assertIn("missing_license", {i.code for i in report.issues})

    def test_does_not_mutate_input(self):
        row = sample("a", "b" * 64)
        before = dict(row)
        audit_samples([row])
        self.assertEqual(row, before)


if __name__ == "__main__":
    unittest.main()
