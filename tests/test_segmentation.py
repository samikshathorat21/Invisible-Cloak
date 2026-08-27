import unittest
import numpy as np
import cv2
from src.segmentation import SegmentationManager

class TestSegmentation(unittest.TestCase):
    def setUp(self):
        self.config = {
            "cloak_color": "blue",
            "min_contour_area": 100,
            "morphology_kernel_size": 3,
            "blur_amount": 3,
            "hsv": {
                "blue": {
                    "lower": [90, 80, 80],
                    "upper": [130, 255, 255]
                },
                "green": {
                    "lower": [35, 60, 60],
                    "upper": [90, 255, 255]
                },
                "red": {
                    "lower1": [0, 100, 100],
                    "upper1": [10, 255, 255],
                    "lower2": [160, 100, 100],
                    "upper2": [179, 255, 255]
                }
            }
        }
        self.seg_manager = SegmentationManager(self.config)

    def test_get_color_mask_blue(self):
        # Create an HSV frame with blue pixels
        hsv_frame = np.zeros((100, 100, 3), dtype=np.uint8)
        # Set central block to blue (H=110, S=200, V=200)
        hsv_frame[30:70, 30:70] = [110, 200, 200]
        
        mask = self.seg_manager.get_color_mask(hsv_frame, "blue")
        
        # Central block should be detected (255)
        self.assertEqual(mask[50, 50], 255)
        # Background should be 0
        self.assertEqual(mask[5, 5], 0)

    def test_get_color_mask_red(self):
        # Red spans lower and upper wrap ranges
        hsv_frame = np.zeros((100, 100, 3), dtype=np.uint8)
        # Set part to lower red (H=5) and part to upper red (H=170)
        hsv_frame[10:40, 10:40] = [5, 200, 200]
        hsv_frame[60:90, 60:90] = [170, 200, 200]
        
        mask = self.seg_manager.get_color_mask(hsv_frame, "red")
        
        self.assertEqual(mask[25, 25], 255)
        self.assertEqual(mask[75, 75], 255)
        self.assertEqual(mask[50, 50], 0)

    def test_clean_mask_morphology(self):
        # Mask with random small white pixel noise
        mask = np.zeros((100, 100), dtype=np.uint8)
        mask[50, 50] = 255  # Single pixel noise
        
        cleaned = self.seg_manager.clean_mask(mask)
        # Single pixel noise should be removed by morphological opening
        self.assertEqual(cleaned[50, 50], 0)

    def test_filter_contours(self):
        # Mask with a small region and a large region
        mask = np.zeros((100, 100), dtype=np.uint8)
        # Small square (4x4 = 16 area < 100 threshold)
        mask[10:14, 10:14] = 255
        # Large square (20x20 = 400 area >= 100 threshold)
        mask[40:60, 40:60] = 255
        
        filtered, detected, pct = self.seg_manager.filter_contours(mask)
        
        self.assertTrue(detected)
        self.assertEqual(filtered[12, 12], 0)     # Small region filtered out
        self.assertEqual(filtered[50, 50], 255)   # Large region kept
        self.assertGreater(pct, 0.0)

if __name__ == "__main__":
    unittest.main()
