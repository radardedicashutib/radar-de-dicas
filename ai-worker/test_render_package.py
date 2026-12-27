import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from render_package import build_render_manifest, write_render_manifest


class RenderPackageTests(unittest.TestCase):
    def test_builds_hash_manifest_and_writes_json(self):
        video=b"\\x00\\x00\\x00\\x18ftypisomdata"
        manifest=build_render_manifest(video,job_id="job-1",product_name="Produto",scene_ids=["s1","s2"],subtitle_srt="1\\n00:00:00,000 --> 00:00:01,000\\nOi\\n")
        self.assertEqual(manifest["assets"]["final.mp4"]["sha256"],hashlib.sha256(video).hexdigest())
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"manifest.json"; write_render_manifest(manifest,path)
            self.assertEqual(json.loads(path.read_text())["format"],"9:16")
    def test_rejects_bad_video_and_duplicate_scenes(self):
        with self.assertRaises(ValueError): build_render_manifest(b"bad",job_id="x",product_name="p",scene_ids=["s"])
        with self.assertRaises(ValueError): build_render_manifest(b"\\x00\\x00\\x00\\x18ftypisom",job_id="x",product_name="p",scene_ids=["s","s"])


if __name__ == "__main__": unittest.main()
