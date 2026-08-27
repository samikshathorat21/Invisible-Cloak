import cv2
import numpy as np
import logging
from src.utils import save_config

class CalibrationManager:
    def __init__(self, config, config_path="config.json"):
        self.config = config
        self.config_path = config_path
        self.window_name = "Cloak Color Calibration"
        self.is_active = False

    def nothing(self, x):
        pass

    def start(self):
        if self.is_active:
            return

        cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(self.window_name, 500, 350)
        
        color_name = self.config.get("cloak_color", "blue")
        hsv_settings = self.config.get("hsv", {})
        
        if color_name == "red":
            red_config = hsv_settings.get("red", {})
            h_min, s_min, v_min = red_config.get("lower1", [0, 100, 100])
            h_max, s_max, v_max = red_config.get("upper1", [10, 255, 255])
        else:
            color_config = hsv_settings.get(color_name, {})
            if not color_config:
                color_config = hsv_settings.get("custom", {"lower": [0, 0, 0], "upper": [179, 255, 255]})
            h_min, s_min, v_min = color_config.get("lower", [0, 0, 0])
            h_max, s_max, v_max = color_config.get("upper", [179, 255, 255])

        cv2.createTrackbar("H Min", self.window_name, h_min, 179, self.nothing)
        cv2.createTrackbar("H Max", self.window_name, h_max, 179, self.nothing)
        cv2.createTrackbar("S Min", self.window_name, s_min, 255, self.nothing)
        cv2.createTrackbar("S Max", self.window_name, s_max, 255, self.nothing)
        cv2.createTrackbar("V Min", self.window_name, v_min, 255, self.nothing)
        cv2.createTrackbar("V Max", self.window_name, v_max, 255, self.nothing)

        self.is_active = True
        logging.info("HSV calibration window active.")

    def update_values(self):
        if not self.is_active:
            return

        try:
            h_min = cv2.getTrackbarPos("H Min", self.window_name)
            h_max = cv2.getTrackbarPos("H Max", self.window_name)
            s_min = cv2.getTrackbarPos("S Min", self.window_name)
            s_max = cv2.getTrackbarPos("S Max", self.window_name)
            v_min = cv2.getTrackbarPos("V Min", self.window_name)
            v_max = cv2.getTrackbarPos("V Max", self.window_name)
        except Exception:
            self.is_active = False
            return

        color_name = self.config.get("cloak_color", "blue")
        hsv_settings = self.config.get("hsv", {})

        if color_name == "red":
            hsv_settings["red"]["lower1"] = [h_min, s_min, v_min]
            hsv_settings["red"]["upper1"] = [h_max, s_max, v_max]
        elif color_name in hsv_settings:
            hsv_settings[color_name]["lower"] = [h_min, s_min, v_min]
            hsv_settings[color_name]["upper"] = [h_max, s_max, v_max]
        else:
            hsv_settings["custom"] = {
                "lower": [h_min, s_min, v_min],
                "upper": [h_max, s_max, v_max]
            }

    def save_calibration(self):
        self.update_values()
        save_config(self.config_path, self.config)
        logging.info("Saved calibration trackbar values to config.")

    def stop(self):
        if self.is_active:
            try:
                cv2.destroyWindow(self.window_name)
            except Exception:
                pass
            self.is_active = False
            logging.info("HSV calibration window closed.")
