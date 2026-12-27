import unittest
from render_provenance import build_render_provenance

class RenderProvenanceTests(unittest.TestCase):
    def test_is_deterministic_and_does_not_store_prompt(self):
        args=dict(engine_version="0.1",model_id="local-video",model_revision="r1",
                  prompt="show product",product_sha256="a"*64,seed=42)
        first=build_render_provenance(**args); second=build_render_provenance(**args)
        self.assertEqual(first,second)
        self.assertNotIn("prompt",first)
    def test_changes_when_seed_or_prompt_changes(self):
        base=dict(engine_version="0.1",model_id="m",model_revision="r1",
                  prompt="A",product_sha256="b"*64,seed=1)
        first=build_render_provenance(**base)
        base["seed"]=2
        self.assertNotEqual(first["provenance_sha256"],build_render_provenance(**base)["provenance_sha256"])
    def test_rejects_invalid_hash_and_seed(self):
        base=dict(engine_version="0.1",model_id="m",model_revision="r1",
                  prompt="A",product_sha256="bad",seed=1)
        with self.assertRaises(ValueError): build_render_provenance(**base)
        base["product_sha256"]="c"*64; base["seed"]=True
        with self.assertRaises(ValueError): build_render_provenance(**base)
if __name__ == "__main__": unittest.main()
