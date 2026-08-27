import cv2
import numpy as np
import time
import logging

class BackgroundManager:
    def __init__(self, camera_movement_threshold=30.0):
        self.background_frame = None
        self.camera_movement_threshold = camera_movement_threshold

    def calibrate(self, camera, num_warmup_frames=15, num_capture_frames=20, ui_callback=None):
        logging.info("Starting background calibration...")
        
        for i in range(num_warmup_frames):
            success, frame = camera.read()
            if not success:
                logging.error("Failed to read frame during camera warmup.")
                return False, "Failed to read frame from camera during warmup."
            if ui_callback:
                progress = int((i / num_warmup_frames) * 30)
                ui_callback("WARMUP", progress)
            time.sleep(0.01)

        frames = []
        instability_scores = []
        prev_frame_gray = None

        for i in range(num_capture_frames):
            success, frame = camera.read()
            if not success:
                logging.error("Failed to read frame during background capture.")
                return False, "Failed to read frame during capture."
            
            frames.append(frame)
            
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            if prev_frame_gray is not None:
                diff = cv2.absdiff(gray, prev_frame_gray)
                mean_diff = np.mean(diff)
                instability_scores.append(mean_diff)
            prev_frame_gray = gray

            if ui_callback:
                progress = 30 + int((i / num_capture_frames) * 70)
                ui_callback("CAPTURING", progress)
            time.sleep(0.02)

        if instability_scores:
            avg_instability = np.mean(instability_scores)
            logging.info(f"Background instability score (avg frame difference): {avg_instability:.2f}")
            if avg_instability > 10.0:
                logging.warning("Background calibration detected movement!")

        stacked_frames = np.stack(frames, axis=0)
        self.background_frame = np.median(stacked_frames, axis=0).astype(np.uint8)
        logging.info("Background calibration complete.")
        
        warning_msg = ""
        if instability_scores and np.mean(instability_scores) > 10.0:
            warning_msg = "Background is unstable. Keep camera still."

        return True, warning_msg

    def detect_camera_movement(self, current_frame):
        if self.background_frame is None or current_frame is None:
            return False, 0.0

        curr_small = cv2.resize(current_frame, (320, 180))
        bg_small = cv2.resize(self.background_frame, (320, 180))

        curr_gray = cv2.cvtColor(curr_small, cv2.COLOR_BGR2GRAY)
        bg_gray = cv2.cvtColor(bg_small, cv2.COLOR_BGR2GRAY)

        diff = cv2.absdiff(curr_gray, bg_gray)
        _, thresh = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)
        
        movement_score = (np.sum(thresh == 255) / thresh.size) * 100.0
        has_moved = movement_score > self.camera_movement_threshold
        return has_moved, movement_score

    def set_background(self, frame):
        self.background_frame = frame.copy() if frame is not None else None
