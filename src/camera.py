import cv2
import logging

class Camera:
    def __init__(self, camera_index=0, width=1280, height=720, target_fps=30, mirror=True):
        self.camera_index = camera_index
        self.width = width
        self.height = height
        self.target_fps = target_fps
        self.mirror = mirror
        self.cap = None

    def start(self):
        logging.info(f"Opening camera index {self.camera_index}...")
        self.cap = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW if cv2.os.name == 'nt' else cv2.CAP_ANY)
        
        if not self.cap.isOpened():
            self.cap = cv2.VideoCapture(self.camera_index)
            if not self.cap.isOpened():
                logging.error(f"Could not open camera with index {self.camera_index}")
                return False

        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        self.cap.set(cv2.CAP_PROP_FPS, self.target_fps)

        actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        actual_fps = self.cap.get(cv2.CAP_PROP_FPS)

        logging.info(f"Camera opened successfully. Resolution: {actual_width}x{actual_height} @ {actual_fps} FPS")
        self.width = actual_width
        self.height = actual_height
        return True

    def read(self):
        if self.cap is None:
            return False, None

        ret, frame = self.cap.read()
        if not ret or frame is None:
            return False, None

        if self.mirror:
            frame = cv2.flip(frame, 1)

        return True, frame

    def release(self):
        if self.cap is not None:
            logging.info("Releasing camera...")
            self.cap.release()
            self.cap = None
            cv2.destroyAllWindows()
