import cv2
import os
import time
import logging
from src.utils import ensure_directory

class Recorder:
    def __init__(self, config):
        self.config = config
        self.screenshot_dir = self.config.get("screenshot_dir", "screenshots")
        self.recording_dir = self.config.get("recording_dir", "recordings")
        
        ensure_directory(self.screenshot_dir)
        ensure_directory(self.recording_dir)
        
        self.video_writer = None
        self.is_recording = False
        self.recording_filepath = ""

    def capture_screenshot(self, frame):
        if frame is None:
            return False, "Failed to capture: empty frame."

        timestamp = time.strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"cloak_{timestamp}.jpg"
        filepath = os.path.join(self.screenshot_dir, filename)

        try:
            success = cv2.imwrite(filepath, frame)
            if success:
                logging.info(f"Screenshot saved to {filepath}")
                return True, f"Screenshot saved to {filename}!"
            else:
                return False, "Failed to write image file."
        except Exception as e:
            logging.error(f"Error saving screenshot: {e}")
            return False, f"Error saving screenshot: {str(e)}"

    def start_recording(self, width, height, fps=30.0):
        if self.is_recording:
            return False, "Already recording."

        timestamp = time.strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"cloak_recording_{timestamp}.mp4"
        self.recording_filepath = os.path.join(self.recording_dir, filename)

        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        
        try:
            self.video_writer = cv2.VideoWriter(
                self.recording_filepath, 
                fourcc, 
                fps, 
                (width, height)
            )
            
            if not self.video_writer.isOpened():
                logging.warning("mp4v codec failed. Falling back to XVID AVI format.")
                filename = f"cloak_recording_{timestamp}.avi"
                self.recording_filepath = os.path.join(self.recording_dir, filename)
                fourcc = cv2.VideoWriter_fourcc(*'XVID')
                self.video_writer = cv2.VideoWriter(self.recording_filepath, fourcc, fps, (width, height))
                
                if not self.video_writer.isOpened():
                    raise RuntimeError("Could not initialize video writer with any fallback codec.")

            self.is_recording = True
            logging.info(f"Started video recording: {self.recording_filepath}")
            return True, f"Recording started: {filename}"
        except Exception as e:
            self.video_writer = None
            self.is_recording = False
            logging.error(f"Failed to start recording: {e}")
            return False, f"Failed to start recording: {str(e)}"

    def write_frame(self, frame):
        if self.is_recording and self.video_writer is not None:
            self.video_writer.write(frame)

    def stop_recording(self):
        if not self.is_recording:
            return False, "No active recording to stop."

        try:
            if self.video_writer is not None:
                self.video_writer.release()
            logging.info(f"Stopped video recording. File saved: {self.recording_filepath}")
            filename = os.path.basename(self.recording_filepath)
            self.is_recording = False
            self.video_writer = None
            return True, f"Recording saved to {filename}!"
        except Exception as e:
            logging.error(f"Error stopping video recording: {e}")
            self.is_recording = False
            self.video_writer = None
            return False, f"Error saving recording: {str(e)}"
