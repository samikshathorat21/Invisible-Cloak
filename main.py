import cv2
import numpy as np
import argparse
import sys
import time
import logging

from src.utils import load_config
from src.camera import Camera
from src.background import BackgroundManager
from src.segmentation import SegmentationManager
from src.effects import EffectsManager
from src.recorder import Recorder
from src.calibration import CalibrationManager
from src.ui import UIManager

def parse_args():
    parser = argparse.ArgumentParser(description="Invisible Cloak - Real-Time OpenCV Magic")
    parser.add_argument("--camera", type=int, help="Index of the camera/webcam to use")
    parser.add_argument("--color", type=str, choices=["blue", "green", "red", "custom"], help="Cloak color to detect")
    parser.add_argument("--width", type=int, help="Requested width of camera frame")
    parser.add_argument("--height", type=int, help="Requested height of camera frame")
    parser.add_argument("--debug", action="store_true", help="Start the application in Debug view mode")
    parser.add_argument("--config", type=str, default="config.json", help="Path to config.json file")
    return parser.parse_args()

def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    print("========================================")
    print("       * INVISIBLE CLOAK *")
    print("========================================")

    args = parse_args()
    config = load_config(args.config)

    if args.camera is not None:
        config["camera_index"] = args.camera
    if args.color is not None:
        config["cloak_color"] = args.color
    if args.width is not None:
        config["width"] = args.width
    if args.height is not None:
        config["height"] = args.height
    if args.debug:
        config["debug_mode"] = True
    else:
        if "debug_mode" not in config:
            config["debug_mode"] = False

    camera = Camera(
        camera_index=config.get("camera_index", 0),
        width=config.get("width", 1280),
        height=config.get("height", 720),
        target_fps=config.get("target_fps", 30),
        mirror=config.get("mirror", True)
    )

    if not camera.start():
        print("CRITICAL ERROR: Camera could not be initialized. Exiting.")
        sys.exit(1)

    bg_manager = BackgroundManager(
        camera_movement_threshold=config.get("camera_movement_threshold", 30.0)
    )
    seg_manager = SegmentationManager(config)
    effects_manager = EffectsManager(config)
    recorder = Recorder(config)
    calib_manager = CalibrationManager(config, args.config)
    ui_manager = UIManager(config)

    main_window_title = "Invisible Cloak - Live Effect"
    cv2.namedWindow(main_window_title, cv2.WINDOW_NORMAL)

    fps_start_time = time.time()
    fps_counter = 0
    fps = config.get("target_fps", 30)

    state = "NEED_CALIBRATION"
    last_frame = None

    def calib_ui_callback(stage, progress):
        nonlocal last_frame
        success, frame = camera.read()
        if success and frame is not None:
            last_frame = frame
            disp_frame = ui_manager.draw_calibration_countdown(frame.copy(), stage, progress)
            cv2.imshow(main_window_title, disp_frame)
            cv2.waitKey(1)

    print("\nInitializing camera...\nCamera ready.")
    print("\nPress SPACE to capture background.\nPress Q or ESC to quit.")

    try:
        while True:
            success, frame = camera.read()
            if not success or frame is None:
                logging.error("Failed to read frame from camera.")
                time.sleep(0.1)
                continue

            fps_counter += 1
            if fps_counter >= 30:
                end_t = time.time()
                fps = fps_counter / (end_t - fps_start_time)
                fps_start_time = time.time()
                fps_counter = 0

            if state == "NEED_CALIBRATION":
                disp_frame = frame.copy()
                h, w = disp_frame.shape[:2]
                
                overlay = disp_frame.copy()
                cv2.rectangle(overlay, (0, 0), (w, h), (0, 0, 0), -1)
                cv2.addWeighted(overlay, 0.5, disp_frame, 0.5, 0, disp_frame)
                
                cv2.putText(disp_frame, "INVISIBLE CLOAK", (w // 2 - 180, h // 2 - 60),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 165, 255), 3, cv2.LINE_AA)
                cv2.putText(disp_frame, "Press SPACE to start background calibration.", (w // 2 - 250, h // 2),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
                cv2.putText(disp_frame, "Step OUT of the camera frame during calibration.", (w // 2 - 230, h // 2 + 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1, cv2.LINE_AA)
                cv2.putText(disp_frame, "Press Q to Quit.", (w // 2 - 80, h // 2 + 100),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 100, 255), 1, cv2.LINE_AA)

                cv2.imshow(main_window_title, disp_frame)

            elif state == "CALIBRATING":
                success_cal, warning = bg_manager.calibrate(
                    camera, 
                    num_warmup_frames=20, 
                    num_capture_frames=25, 
                    ui_callback=calib_ui_callback
                )
                if success_cal:
                    state = "RUNNING"
                    if warning:
                        ui_manager.set_status_message(warning, duration=4.0)
                    else:
                        ui_manager.set_status_message("Background captured successfully!", duration=2.5)
                else:
                    state = "NEED_CALIBRATION"
                    ui_manager.set_status_message("Calibration failed. Press SPACE to try again.", duration=3.0)

            elif state == "RUNNING":
                hsv_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
                
                if calib_manager.is_active:
                    calib_manager.update_values()

                raw_mask = seg_manager.get_color_mask(hsv_frame, config.get("cloak_color", "blue"))
                cleaned_mask = seg_manager.clean_mask(raw_mask)
                final_mask, cloak_detected, detected_pct = seg_manager.filter_contours(cleaned_mask)

                output_frame = effects_manager.composite(frame, bg_manager.background_frame, final_mask)
                output_frame = effects_manager.draw_magic_effects(output_frame, final_mask, cloak_detected)

                has_moved, move_score = bg_manager.detect_camera_movement(frame)
                if has_moved:
                    output_frame = ui_manager.draw_camera_warning(output_frame)

                hud_frame = ui_manager.draw_hud(
                    frame=output_frame,
                    mode="NORMAL",
                    cloak_color=config.get("cloak_color", "blue"),
                    fps=fps,
                    cloak_detected=cloak_detected,
                    detected_pct=detected_pct,
                    is_recording=recorder.is_recording
                )

                if recorder.is_recording:
                    recorder.write_frame(hud_frame)

                if config.get("debug_mode", False):
                    raw_mask_3ch = cv2.cvtColor(raw_mask, cv2.COLOR_GRAY2BGR)
                    final_mask_3ch = cv2.cvtColor(final_mask, cv2.COLOR_GRAY2BGR)
                    
                    cv2.putText(frame, "1. ORIGINAL", (15, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                    cv2.putText(raw_mask_3ch, "2. RAW HSV MASK", (15, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                    cv2.putText(final_mask_3ch, "3. FILTERED MASK", (15, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                    hud_debug = hud_frame.copy()
                    cv2.putText(hud_debug, "4. FINAL OUTPUT", (15, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

                    fh, fw = frame.shape[:2]
                    dw, dh = fw // 2, fh // 2
                    
                    r1 = cv2.resize(frame, (dw, dh))
                    r2 = cv2.resize(raw_mask_3ch, (dw, dh))
                    r3 = cv2.resize(final_mask_3ch, (dw, dh))
                    r4 = cv2.resize(hud_debug, (dw, dh))

                    top_row = np.hstack((r1, r2))
                    bottom_row = np.hstack((r3, r4))
                    grid_frame = np.vstack((top_row, bottom_row))
                    
                    cv2.imshow(main_window_title, grid_frame)
                else:
                    cv2.imshow(main_window_title, hud_frame)

            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q') or key == 27:
                break
            elif key == ord(' '):
                state = "CALIBRATING"
            elif key == ord('b'):
                state = "CALIBRATING"
            elif key == ord('c'):
                if calib_manager.is_active:
                    calib_manager.stop()
                    ui_manager.set_status_message("Calibration saved and closed.")
                else:
                    calib_manager.start()
                    ui_manager.set_status_message("Tuning Window Open. [S] Save.")
            elif key == ord('s') or key == ord('S'):
                if state == "RUNNING":
                    target_frame = hud_frame if not config.get("debug_mode", False) else grid_frame
                    success_ss, msg = recorder.capture_screenshot(target_frame)
                    ui_manager.set_status_message(msg)
                    if calib_manager.is_active:
                        calib_manager.save_calibration()
            elif key == ord('r') or key == ord('R'):
                if state == "RUNNING":
                    if recorder.is_recording:
                        success_rec, msg = recorder.stop_recording()
                        ui_manager.set_status_message(msg, duration=3.0)
                    else:
                        h_rec, w_rec = hud_frame.shape[:2]
                        success_rec, msg = recorder.start_recording(w_rec, h_rec, fps=fps)
                        ui_manager.set_status_message(msg, duration=3.0)
            elif key == ord('d') or key == ord('D'):
                config["debug_mode"] = not config.get("debug_mode", False)
                status_view = "Debug View Enabled" if config["debug_mode"] else "Normal View Enabled"
                ui_manager.set_status_message(status_view)
            elif key == ord('m') or key == ord('M'):
                camera.mirror = not camera.mirror
                config["mirror"] = camera.mirror
                status_mirror = "Mirror Mode ON" if camera.mirror else "Mirror Mode OFF"
                ui_manager.set_status_message(status_mirror)
            elif key == ord('1'):
                config["cloak_color"] = "blue"
                ui_manager.set_status_message("Color mode: BLUE")
                if calib_manager.is_active:
                    calib_manager.stop()
                    calib_manager.start()
            elif key == ord('2'):
                config["cloak_color"] = "green"
                ui_manager.set_status_message("Color mode: GREEN")
                if calib_manager.is_active:
                    calib_manager.stop()
                    calib_manager.start()
            elif key == ord('3'):
                config["cloak_color"] = "red"
                ui_manager.set_status_message("Color mode: RED")
                if calib_manager.is_active:
                    calib_manager.stop()
                    calib_manager.start()

    except Exception as e:
        logging.exception(f"Unexpected application crash: {e}")
    finally:
        if recorder.is_recording:
            recorder.stop_recording()
        calib_manager.stop()
        camera.release()
        logging.info("Invisible Cloak application exited gracefully.")

if __name__ == "__main__":
    main()
