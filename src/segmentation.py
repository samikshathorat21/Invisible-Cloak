import cv2
import numpy as np

class SegmentationManager:
    def __init__(self, config):
        self.config = config

    def get_color_mask(self, hsv_frame, color_name):
        hsv_settings = self.config.get("hsv", {})
        
        if color_name == "red":
            red_config = hsv_settings.get("red", {})
            lower1 = np.array(red_config.get("lower1", [0, 100, 100]), dtype=np.uint8)
            upper1 = np.array(red_config.get("upper1", [10, 255, 255]), dtype=np.uint8)
            lower2 = np.array(red_config.get("lower2", [160, 100, 100]), dtype=np.uint8)
            upper2 = np.array(red_config.get("upper2", [179, 255, 255]), dtype=np.uint8)
            
            mask1 = cv2.inRange(hsv_frame, lower1, upper1)
            mask2 = cv2.inRange(hsv_frame, lower2, upper2)
            return cv2.bitwise_or(mask1, mask2)
        else:
            color_config = hsv_settings.get(color_name, {})
            if not color_config and color_name != "custom":
                color_config = hsv_settings.get("custom", {"lower": [0, 0, 0], "upper": [179, 255, 255]})
                
            lower = np.array(color_config.get("lower", [90, 80, 80]), dtype=np.uint8)
            upper = np.array(color_config.get("upper", [130, 255, 255]), dtype=np.uint8)
            return cv2.inRange(hsv_frame, lower, upper)

    def clean_mask(self, binary_mask):
        kernel_size = self.config.get("morphology_kernel_size", 5)
        blur_amount = self.config.get("blur_amount", 5)
        
        if blur_amount % 2 == 0:
            blur_amount += 1
            
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))

        if blur_amount > 0:
            binary_mask = cv2.GaussianBlur(binary_mask, (blur_amount, blur_amount), 0)
            _, binary_mask = cv2.threshold(binary_mask, 127, 255, cv2.THRESH_BINARY)

        binary_mask = cv2.morphologyEx(binary_mask, cv2.MORPH_OPEN, kernel, iterations=2)
        binary_mask = cv2.morphologyEx(binary_mask, cv2.MORPH_CLOSE, kernel, iterations=1)
        binary_mask = cv2.dilate(binary_mask, kernel, iterations=1)

        return binary_mask

    def filter_contours(self, binary_mask):
        min_area = self.config.get("min_contour_area", 1000)
        
        filtered_mask = np.zeros_like(binary_mask)
        
        contours, _ = cv2.findContours(binary_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        cloak_detected = False
        detected_percentage = 0.0
        total_pixels = binary_mask.size
        detected_pixels = 0
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if area >= min_area:
                cv2.drawContours(filtered_mask, [contour], -1, 255, thickness=cv2.FILLED)
                detected_pixels += area
                cloak_detected = True

        if total_pixels > 0:
            detected_percentage = (detected_pixels / total_pixels) * 100.0

        return filtered_mask, cloak_detected, detected_percentage
