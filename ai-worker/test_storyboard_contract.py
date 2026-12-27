import unittest
from storyboard_contract import StoryBeat, validate_storyboard

class StoryboardContractTests(unittest.TestCase):
    def beats(self):
        return [StoryBeat("1","hook","Olha isso!","Apresentador mostra o produto"),
                StoryBeat("2","demo","Veja como funciona","Mãos demonstram o produto"),
                StoryBeat("3","cta","Confira agora","Produto em destaque")]
    def test_accepts_commercial_structure(self):
        self.assertTrue(validate_storyboard(self.beats())["has_demo"])
    def test_rejects_missing_demo_or_cta(self):
        rows=self.beats()
        rows[1]=StoryBeat("2","benefit","É ótimo","Apresentador sorri",False)
        with self.assertRaises(ValueError): validate_storyboard(rows)
        rows=self.beats(); rows[-1]=StoryBeat("3","benefit","Muito bom","Produto")
        with self.assertRaises(ValueError): validate_storyboard(rows)
    def test_rejects_duplicate_ids(self):
        rows=self.beats(); rows[1]=StoryBeat("1","demo","Veja","Demonstra")
        with self.assertRaises(ValueError): validate_storyboard(rows)
if __name__ == "__main__": unittest.main()
