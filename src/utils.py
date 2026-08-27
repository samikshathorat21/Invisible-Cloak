import os
import json
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

DEFAULT_CONFIG = {
    "camera_index": 0,
    "width": 1280,
    "height": 720,
    "mirror": True,
    "target_fps": 30,
    "cloak_color": "blue",
    "min_contour_area": 1000,
    "morphology_kernel_size": 5,
    "blur_amount": 5,
    "soft_mask": True,
    "soft_mask_blur": 9,
    "shimmer_effect": False,
    "glow_effect": False,
    "screenshot_dir": "screenshots",
    "recording_dir": "recordings",
    "camera_movement_threshold": 30.0,
    "adaptive_background": False,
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
        },
        "custom": {
            "lower": [0, 0, 0],
            "upper": [179, 255, 255]
        }
    }
}

def load_config(config_path="config.json"):
    if not os.path.exists(config_path):
        logging.warning(f"Config file {config_path} not found. Creating default configuration.")
        save_config(config_path, DEFAULT_CONFIG)
        return DEFAULT_CONFIG.copy()

    try:
        with open(config_path, "r") as f:
            config = json.load(f)
            for k, v in DEFAULT_CONFIG.items():
                if k not in config:
                    config[k] = v
            return config
    except Exception as e:
        logging.error(f"Error loading configuration from {config_path}: {e}. Using defaults.")
        return DEFAULT_CONFIG.copy()

def save_config(config_path, config_data):
    try:
        dir_name = os.path.dirname(config_path)
        if dir_name:
            os.makedirs(dir_name, exist_ok=True)
        with open(config_path, "w") as f:
            json.dump(config_data, f, indent=4)
        logging.info(f"Config successfully saved to {config_path}")
        return True
    except Exception as e:
        logging.error(f"Failed to save config to {config_path}: {e}")
        return False

def ensure_directory(path):
    try:
        if path:
            os.makedirs(path, exist_ok=True)
            return True
    except Exception as e:
        logging.error(f"Failed to create directory {path}: {e}")
    return False
