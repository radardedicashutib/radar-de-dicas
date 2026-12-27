import unittest
import reference_image_encoder as m
class TestReferenceImageEncoder(unittest.TestCase):
 def test_dependency_guard_or_shape(self):
  if m.torch is None:
   with self.assertRaises(m.NeuralDependencyMissing): m.build_reference_image_encoder()
  else:
   model=m.build_reference_image_encoder(embedding_dim=16,base_channels=8)
   out=model(m.torch.rand(2,3,64,64)); self.assertEqual(tuple(out.shape),(2,16))
 def test_invalid_dimensions(self):
  if m.torch is not None:
   with self.assertRaises(ValueError): m.build_reference_image_encoder(embedding_dim=4)
if __name__=="__main__": unittest.main()
