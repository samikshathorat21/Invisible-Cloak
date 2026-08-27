import unittest
import numpy as np
from src.background import BackgroundManager

class DummyCamera:
    def __init__(self, frames):
        self.frames = frames
        self.index = 0

    def read(self):
        if self.index < len(self.frames):
            frame = self.frames[self.index]
            self.index += 1
            return True, frame
        return False, None

class TestBackground(unittest.TestCase):
    def test_calibrate_median(self):
        # Create 5 identical frames, except for noise
        f1 = np.ones((100, 100, 3), dtype=np.uint8) * 10
        f2 = np.ones((100, 100, 3), dtype=np.uint8) * 10
        f3 = np.ones((100, 100, 3), dtype=np.uint8) * 200 # Outlier
        f4 = np.ones((100, 100, 3), dtype=np.uint8) * 10
        f5 = np.ones((100, 100, 3), dtype=np.uint8) * 10

        # Discard warmup frames setup: we want 2 warmup and 5 capture frames
        dummy_frames = [f1, f2] + [f1, f2, f3, f4, f5]
        camera = DummyCamera(dummy_frames)
        
        bg_mgr = BackgroundManager()
        success, msg = bg_mgr.calibrate(camera, num_warmup_frames=2, num_capture_frames=5)
        
        self.assertTrue(success)
        self.assertIsNotNone(bg_mgr.background_frame)
        # Median of [10, 10, 200, 10, 10] is 10
        self.assertEqual(bg_mgr.background_frame[0, 0, 0], 10)

    def test_detect_camera_movement(self):
        bg_mgr = BackgroundManager(camera_movement_threshold=10.0)
        
        # Reference frame (static background)
        bg = np.zeros((720, 1280, 3), dtype=np.uint8)
        bg_mgr.set_background(bg)
        
        # Current frame with no movement
        curr_no_move = np.zeros((720, 1280, 3), dtype=np.uint8)
        has_moved, score = bg_mgr.detect_camera_movement(curr_no_move)
        self.assertFalse(has_moved)
        self.assertLess(score, 10.0)
        
        # Current frame with significant movement (e.g. half frame changed white)
        curr_move = np.zeros((720, 1280, 3), dtype=np.uint8)
        curr_move[:, 640:] = 255
        has_moved, score = bg_mgr.detect_camera_movement(curr_move)
        self.assertTrue(has_moved)
        self.assertGreater(score, 10.0)

if __name__ == "__main__":
    unittest.main()
