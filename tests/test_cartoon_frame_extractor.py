import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from extract_cartoon_pose_frames import dhash, hamming, should_keep_hash

class CartoonFrameExtractorTests(unittest.TestCase):
    def test_dhash_requires_8_by_9_matrix(self):
        with self.assertRaises(ValueError): dhash([[0,1]])
    def test_identical_hashes_are_duplicates(self):
        self.assertFalse(should_keep_hash(1234, [1234], 5))
    def test_different_hashes_are_kept(self):
        self.assertTrue(should_keep_hash(0, [(1 << 64)-1], 5))
    def test_hamming_distance(self):
        self.assertEqual(hamming(0b1010,0b0011),2)
if __name__ == "__main__": unittest.main()
