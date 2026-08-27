import cv2
import numpy as np
import time

class EffectsManager:
    def __init__(self, config):
        self.config = config

    def apply_soft_mask(self, mask):
        blur_size = self.config.get("soft_mask_blur", 9)
        if blur_size % 2 == 0:
            blur_size += 1
        
        soft_mask = cv2.GaussianBlur(mask, (blur_size, blur_size), 0)
        return soft_mask

    def composite(self, current_frame, background_frame, mask):
        if background_frame is None:
            return current_frame.copy()

        if self.config.get("soft_mask", True):
            alpha_mask = self.apply_soft_mask(mask)
        else:
            alpha_mask = mask

        alpha = alpha_mask.astype(float) / 255.0
        alpha_3d = np.repeat(alpha[:, :, np.newaxis], 3, axis=2)

        foreground = current_frame.astype(float)
        background = background_frame.astype(float)

        composited = background * alpha_3d + foreground * (1.0 - alpha_3d)

        return composited.astype(np.uint8)

    def draw_magic_effects(self, frame, mask, detected):
        if not detected:
            return frame

        output = frame.copy()
        
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        if self.config.get("glow_effect", False):
            glow_mask = np.zeros_like(mask)
            cv2.drawContours(glow_mask, contours, -1, 255, thickness=6)
            glow_blurred = cv2.GaussianBlur(glow_mask, (21, 21), 0)
            
            color_map = {
                "blue": (255, 128, 0),
                "green": (0, 255, 128),
                "red": (0, 0, 255),
                "custom": (255, 0, 255)
            }
            color = color_map.get(self.config.get("cloak_color", "blue"), (255, 255, 0))
            
            glow_3d = np.repeat(glow_blurred[:, :, np.newaxis], 3, axis=2) / 255.0
            colored_glow = np.zeros_like(frame)
            colored_glow[:] = color
            
            output = (output.astype(float) * (1.0 - glow_3d * 0.5) + colored_glow.astype(float) * (glow_3d * 0.5)).astype(np.uint8)

        if self.config.get("shimmer_effect", False):
            t = time.time()
            shimmer_brightness = int(127 + 127 * np.sin(t * 15.0))
            
            cv2.drawContours(output, contours, -1, (shimmer_brightness, 255, 255), 2)

        return output
