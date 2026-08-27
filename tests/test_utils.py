import unittest
import os
import shutil
import tempfile
from src.utils import load_config, save_config, ensure_directory

class TestUtils(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.config_path = os.path.join(self.test_dir, "test_config.json")

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_ensure_directory(self):
        sub_dir = os.path.join(self.test_dir, "new_sub_dir")
        self.assertFalse(os.path.exists(sub_dir))
        success = ensure_directory(sub_dir)
        self.assertTrue(success)
        self.assertTrue(os.path.exists(sub_dir))

    def test_save_and_load_config(self):
        test_data = {
            "camera_index": 5,
            "mirror": False,
            "cloak_color": "custom"
        }
        
        # Save config
        save_success = save_config(self.config_path, test_data)
        self.assertTrue(save_success)
        self.assertTrue(os.path.exists(self.config_path))
        
        # Load config
        loaded_data = load_config(self.config_path)
        self.assertEqual(loaded_data["camera_index"], 5)
        self.assertEqual(loaded_data["mirror"], False)
        self.assertEqual(loaded_data["cloak_color"], "custom")

    def test_load_nonexistent_config_falls_back(self):
        missing_path = os.path.join(self.test_dir, "nonexistent.json")
        loaded_data = load_config(missing_path)
        self.assertTrue(os.path.exists(missing_path))
        self.assertEqual(loaded_data["camera_index"], 0)
        self.assertEqual(loaded_data["cloak_color"], "blue")

if __name__ == "__main__":
    unittest.main()
