import unittest

from training_batch_contract import validate_training_batch


class TrainingBatchContractTests(unittest.TestCase):
    def test_valid(self):
        report = validate_training_batch(
            clips=[b"clip"],
            token_ids=[[2, 3]],
            reference_hashes=["a" * 64],
        )
        self.assertEqual(report["batch_size"], 1)
        self.assertEqual(report["sequence_lengths"], [2])

    def test_rejects_mismatched_batch_lengths(self):
        with self.assertRaises(ValueError):
            validate_training_batch(clips=[b"clip"], token_ids=[], reference_hashes=[])

    def test_rejects_empty_or_missing_clips(self):
        for clips in ([], [None]):
            with self.subTest(clips=clips), self.assertRaises(ValueError):
                validate_training_batch(clips=clips, token_ids=[[1]], reference_hashes=["a" * 64])

    def test_rejects_boolean_token_ids(self):
        with self.assertRaises(ValueError):
            validate_training_batch(clips=[b"clip"], token_ids=[[True]], reference_hashes=["a" * 64])

    def test_rejects_malformed_reference_hash(self):
        with self.assertRaises(ValueError):
            validate_training_batch(clips=[b"clip"], token_ids=[[1]], reference_hashes=["Z" * 64])


if __name__ == "__main__":
    unittest.main()
