import tempfile,unittest
from pathlib import Path
from model_checkpoint_io import *
class T(unittest.TestCase):
 def test_manifest(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"w.bin"; p.write_bytes(b"weights"); m=Path(d)/"m.json"; write_checkpoint_manifest(p,m,model_id="ge",model_version="0.1",architecture="test"); self.assertTrue(verify_checkpoint(p,m)); p.write_bytes(b"changed"); self.assertFalse(verify_checkpoint(p,m))
