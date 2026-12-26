import unittest

from scene_planner import FIDELITY_RULES, build_scene_plan


class ScenePlannerTests(unittest.TestCase):
    def test_builds_four_vertical_scenes_with_exact_total_duration(self):
        plan = build_scene_plan(
            product_name="Luminária", reference_image_url="https://cdn.example.com/item.jpg",
            style="UGC", total_seconds=20, scene_count=4,
        )
        self.assertEqual(plan.format, "9:16")
        self.assertEqual(len(plan.scenes), 4)
        self.assertEqual(sum(scene.duration_seconds for scene in plan.scenes), 20)
        self.assertEqual(plan.reference_image_url, "https://cdn.example.com/item.jpg")

    def test_preserves_fidelity_constraints(self):
        plan = build_scene_plan(
            product_name="Produto", reference_image_url=None, style="Review"
        )
        joined = " ".join(plan.global_constraints).lower()
        self.assertIn("cor", joined)
        self.assertIn("número de peças", joined)
        self.assertIn("não inventar", joined)

    def test_all_supported_styles_have_scene_beats(self):
        from worker import ALLOWED_STYLES
        for style in ALLOWED_STYLES:
            with self.subTest(style=style):
                plan = build_scene_plan(
                    product_name="Produto", reference_image_url=None,
                    style=style, total_seconds=16, scene_count=4,
                )
                self.assertEqual(plan.style, style)

    def test_rejects_duration_incompatible_with_scene_count(self):
        with self.assertRaises(ValueError):
            build_scene_plan(
                product_name="Produto", reference_image_url=None,
                style="UGC", total_seconds=5, scene_count=4,
            )

    def test_rejects_invalid_style_and_scene_count(self):
        with self.assertRaises(ValueError):
            build_scene_plan(
                product_name="Produto", reference_image_url=None,
                style="outro", total_seconds=20, scene_count=4,
            )
        with self.assertRaises(ValueError):
            build_scene_plan(
                product_name="Produto", reference_image_url=None,
                style="UGC", total_seconds=20, scene_count=9,
            )

    def test_custom_notes_are_bounded_and_included(self):
        plan = build_scene_plan(
            product_name="Produto", reference_image_url=None,
            style="Ads", extra_notes="Cenário de cozinha",
        )
        self.assertIn("Cenário de cozinha", plan.scenes[0].prompt)
        with self.assertRaises(ValueError):
            build_scene_plan(
                product_name="Produto", reference_image_url=None,
                style="Ads", extra_notes="x" * 1201,
            )


if __name__ == "__main__":
    unittest.main()
