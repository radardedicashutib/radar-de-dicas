import tempfile
import unittest
from pathlib import Path
from motion_artifact_integrity import write_integrity_envelope, verify_integrity


class ArtifactIntegrityTests(unittest.TestCase):
    def test_verifies_and_detects_changed_artifact(self):
        with tempfile.TemporaryDirectory() as folder:
            artifact=Path(folder)/"model.json"; envelope=Path(folder)/"model.sha256.json"
            artifact.write_text('{"model":1}')
            write_integrity_envelope(artifact,envelope)
            self.assertTrue(verify_integrity(artifact,envelope))
            artifact.write_text('{"model":2}')
            self.assertFalse(verify_integrity(artifact,envelope))


if __name__ == "__main__": unittest.main()
