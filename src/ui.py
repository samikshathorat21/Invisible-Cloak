import cv2
import numpy as np

class UIManager:
    def __init__(self, config):
        self.config = config
        self.status_message = ""
        self.status_message_expiry = 0.0

    def set_status_message(self, message, duration=2.0):
        import time
        self.status_message = message
        self.status_message_expiry = time.time() + duration

    def draw_hud(self, frame, mode, cloak_color, fps, cloak_detected, detected_pct, is_recording):
        h, w = frame.shape[:2]
        
        title_bar_height = 40
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, title_bar_height), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.4, frame, 0.6, 0, frame)

        cv2.putText(frame, "INVISIBLE CLOAK", (15, 26), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2, cv2.LINE_AA)

        if is_recording:
            cv2.circle(frame, (w - 120, 20), 8, (0, 0, 255), -1)
            cv2.putText(frame, "REC", (w - 105, 26), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2, cv2.LINE_AA)

        bottom_bar_height = 45
        overlay_bottom = frame.copy()
        cv2.rectangle(overlay_bottom, (0, h - bottom_bar_height), (w, h), (0, 0, 0), -1)
        cv2.addWeighted(overlay_bottom, 0.5, frame, 0.5, 0, frame)

        status_text = f"COLOR: {cloak_color.upper()} | DETECTED: {'YES' if cloak_detected else 'NO'} ({detected_pct:.1f}%) | FPS: {fps:.1f}"
        cv2.putText(frame, status_text, (15, h - 15), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)

        calib_text = "Press [C] Tune | [S] Screenshot | [R] Record | [B] Recalibrate"
        cv2.putText(frame, calib_text, (w - 470, h - 15), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1, cv2.LINE_AA)

        import time
        if self.status_message and time.time() < self.status_message_expiry:
            msg_w = 400
            msg_h = 50
            x1, y1 = (w - msg_w) // 2, (h - msg_h) // 2
            overlay_msg = frame.copy()
            cv2.rectangle(overlay_msg, (x1, y1), (x1 + msg_w, y1 + msg_h), (0, 0, 0), -1)
            cv2.rectangle(overlay_msg, (x1, y1), (x1 + msg_w, y1 + msg_h), (255, 255, 255), 1)
            cv2.addWeighted(overlay_msg, 0.7, frame, 0.3, 0, frame)
            
            cv2.putText(frame, self.status_message, (x1 + 20, y1 + 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)

        return frame

    def draw_calibration_countdown(self, frame, state_name, progress):
        h, w = frame.shape[:2]

        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, h), (15, 10, 10), -1)
        cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)

        card_w, card_h = 480, 260
        x1, y1 = (w - card_w) // 2, (h - card_h) // 2
        cv2.rectangle(frame, (x1, y1), (x1 + card_w, y1 + card_h), (30, 30, 30), -1)
        cv2.rectangle(frame, (x1, y1), (x1 + card_w, y1 + card_h), (0, 165, 255), 2)

        cv2.putText(frame, "BACKGROUND CALIBRATION", (x1 + 30, y1 + 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 165, 255), 2, cv2.LINE_AA)
        
        cv2.putText(frame, "Please step completely OUT of the camera frame.", (x1 + 30, y1 + 90),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (220, 220, 220), 1, cv2.LINE_AA)

        if state_name == "WARMUP":
            seconds_left = max(1, 3 - int(progress / 10))
            cv2.putText(frame, f"Stabilizing sensor in: {seconds_left}s", (x1 + 30, y1 + 140),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
        else:
            cv2.putText(frame, "Capturing reference frames...", (x1 + 30, y1 + 140),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 1, cv2.LINE_AA)

        bar_x1 = x1 + 30
        bar_y1 = y1 + 180
        bar_w = card_w - 60
        bar_h = 15
        cv2.rectangle(frame, (bar_x1, bar_y1), (bar_x1 + bar_w, bar_y1 + bar_h), (50, 50, 50), -1)
        fill_w = int((progress / 100) * bar_w)
        cv2.rectangle(frame, (bar_x1, bar_y1), (bar_x1 + fill_w, bar_y1 + bar_h), (0, 255, 0), -1)

        cv2.putText(frame, f"{progress}%", (bar_x1 + bar_w - 40, bar_y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (220, 220, 220), 1, cv2.LINE_AA)

        return frame

    def draw_camera_warning(self, frame):
        h, w = frame.shape[:2]
        cv2.rectangle(frame, (10, 50), (320, 100), (0, 0, 255), -1)
        cv2.putText(frame, "WARNING: Camera movement detected!", (20, 72),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.putText(frame, "Please keep the camera stationary.", (20, 90),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (220, 220, 220), 1, cv2.LINE_AA)
        return frame
