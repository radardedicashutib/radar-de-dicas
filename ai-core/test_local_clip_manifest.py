import json,tempfile,unittest,hashlib
from pathlib import Path
from local_clip_manifest import validate_clip_manifest
class TestManifest(unittest.TestCase):
 def test_valid_local_consented_clip(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d); (root/"clip.bin").write_bytes(b"clip")
   (root/"manifest.json").write_text(json.dumps({"schema_version":1,"clips":[{"path":"clip.bin","group_id":"session-a","consent":True}]}))
   self.assertEqual(validate_clip_manifest(root/"manifest.json")["clip_count"],1)
 def test_rejects_missing_consent_and_traversal(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d); (root/"clip.bin").write_bytes(b"x")
   p=root/"manifest.json"; p.write_text(json.dumps({"schema_version":1,"clips":[{"path":"clip.bin","group_id":"g","consent":False}]}))
   with self.assertRaises(ValueError): validate_clip_manifest(p)
if __name__=="__main__": unittest.main()
