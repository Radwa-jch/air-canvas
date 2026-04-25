"""
Module 4: Main Loop
-------------------
Run:
    python main.py

Keyboard shortcuts:
    Q / ESC  – quit
    C        – clear canvas / typed text
    Z        – undo last stroke (draw mode)
    T        – toggle DRAW / TYPE mode
    S        – save drawing as PNG

Gesture guide:
    INDEX finger only UP     → draw (draw mode) / hover keys (type mode)
    INDEX + MIDDLE UP        → hover UI bar — no drawing
    Hover any button ~0.6 s  → trigger it
"""

import cv2
import os
from hand_tracking    import HandTracker
from canvas_logic     import Canvas
from ui_overlay       import UIOverlay
from virtual_keyboard import VirtualKeyboard

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
CAMERA_INDEX    = 0
FRAME_WIDTH     = 1280
FRAME_HEIGHT    = 720
BRUSH_THICKNESS = 10
BAR_HEIGHT      = 80
HOVER_FRAMES    = 18
FLIP_FRAME      = True
SAVE_FOLDER     = "."          # folder where PNGs are saved

WINDOW_NAME     = "Air Canvas" # NEVER changes — prevents window-crash bug

# ---------------------------------------------------------------------------
# HUD
# ---------------------------------------------------------------------------
def draw_hud(frame, app_mode, gesture_str, color_name, color_bgr, saved_msg=""):
    h   = frame.shape[0]
    hud_y = h - 18
    if app_mode == "DRAW":
        info = f"DRAW  |  {gesture_str}  |  Colour: {color_name}  |  S=save  Z=undo  C=clear"
    else:
        info = "TYPE  |  Raise index finger and hover a key  |  C=clear text  T=back to draw"
    cv2.putText(frame, info, (14, hud_y),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1, cv2.LINE_AA)
    if app_mode == "DRAW":
        sx, sy = 10, hud_y - 24
        cv2.rectangle(frame, (sx, sy), (sx + 18, sy + 18), color_bgr, -1)
        cv2.rectangle(frame, (sx, sy), (sx + 18, sy + 18), (255, 255, 255), 1)
    # Flash "Saved!" message
    if saved_msg:
        cv2.putText(frame, saved_msg, (frame.shape[1] // 2 - 60, h - 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (50, 230, 50), 2, cv2.LINE_AA)

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    # --- Camera object ---
    cap = cv2.VideoCapture(CAMERA_INDEX) #opens the default webcam(index 0 from configuration)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  FRAME_WIDTH) 
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)  #forces the camera to output at 1280*720 CAP PROP are opencv property codes

    if not cap.isOpened():
        print("[ERROR] Cannot open camera. Check CAMERA_INDEX.")
        return    #safety check: if the camera failed to open print an error and exit

    ret, sample = cap.read()   # ret=boolean it asks did the reed succed? , sample = the actual image frame. this reads one test frame just to get the real resolution
    if not ret:
        print("[ERROR] Cannot read from camera.")
        return  #if even the first frame failed abort

    h, w = sample.shape[:2]  # returns height and width , takes only the first 2 so h= frame height and w is width in pixels
    print(f"[INFO] Camera resolution: {w}x{h}") 

    # --- Modules ---
    tracker  = HandTracker(max_hands=1, detection_conf=0.8, tracking_conf=0.8) # the hand detector object tracks 1 hand max needs 80% confidence to track and keep tracking
    canvas   = Canvas(width=w, height=h, brush_thickness=BRUSH_THICKNESS) # drawing layer object, holds a transparent image the same size as the camera frame where strokes are painted
    ui       = UIOverlay(frame_width=w, bar_height=BAR_HEIGHT, # the top toolbar object draws the color buttons 
                         hover_frames=HOVER_FRAMES)
    keyboard = VirtualKeyboard(frame_w=w, frame_h=h,
                               bar_height=BAR_HEIGHT, hover_frames=HOVER_FRAMES)  # the on screen keyboard object 

    # --- Single persistent window (fixes mode-switch crash) ---
    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL) # creates a display window once with a fixed name AIr canvas 

    was_drawing  = False  # tracks weither the finger was drawing in the previous frame. used to detect the moment drawing stops 
    saved_msg    = ""   # holds the text string saved 
    saved_timer  = 0        # countdown timer 

    print("[INFO] Air Canvas started. Press Q or ESC to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            continue  # reads the next frame if it failed , continue skips this iteration and tries again instead of crashing

        if FLIP_FRAME:
            frame = cv2.flip(frame, 1)

        # ── 1. Hand tracking ──────────────────────────────────────────
        frame = tracker.process(frame)  # runs mediapipe hand detection on the frame 
        index_pt  = tracker.index_tip() # pixel coordinates of the fingertip and middle finger 
        middle_pt = tracker.middle_tip()

        # UI point: midpoint between index+middle in selection mode
        if tracker.is_selection_mode() and index_pt and middle_pt:  # true when both middle finger and index are raised in that case ui point is calculated  as the midpoint between the two fingertips
            ui_point = ((index_pt[0] + middle_pt[0]) // 2,
                        (index_pt[1] + middle_pt[1]) // 2)
        else:
            ui_point = index_pt

        # ── 2. UI header bar ─────────────────────────────────────────
        action = ui.draw_bar(frame, active_point=ui_point)  # draws the top toolbar onto frame and checks if ui-point has hoovred a button long enogh

        if action:
            if action.startswith("color:"):
                canvas.set_color_by_name(action.split(":")[1])  
            elif action == "clear":
                canvas.clear()
                keyboard.clear_text()
            elif action == "undo":
                canvas.undo()
            elif action == "save":
                path = canvas.save(SAVE_FOLDER)
                saved_msg   = f"Saved: {os.path.basename(path)}"
                saved_timer = 90   # show for ~3 s at 30 fps
                print(f"[INFO] Canvas saved → {path}")
            # mode toggle is handled inside UIOverlay already
 
        app_mode = ui.current_mode  # draws the current mode string either DRAW or TYPE

        # Sync colour WITHOUT calling stop_stroke every frame
        # (set_color now only stops stroke when colour actually changes)
        target_color = ui.PALETTE[
            [p[0] for p in ui.PALETTE].index(ui.selected_color_label)][1]
        canvas.set_color(target_color)   # syncs the canvas brush color with watever color is selected in the ui bar for every single frame 

        # ── 3a. DRAW MODE ─────────────────────────────────────────────
        if app_mode == "DRAW":
            drawing = tracker.is_drawing_mode()

            if drawing and index_pt:
                if index_pt[1] > BAR_HEIGHT:     # below UI bar swt a point draw whatever lines the hand is gesturing
                    canvas.draw(index_pt)
                    was_drawing = True
                else:                             # in UI bar zone stop the drawing so the lines dont interfere
                    if was_drawing:
                        canvas.stop_stroke()
                        was_drawing = False
            else:
                if was_drawing:
                    canvas.stop_stroke()
                    was_drawing = False # if the user lifted fingers end the stroke completly 

            # Composite drawing onto camera feed returns the merged image 
            frame = canvas.overlay(frame)
            gesture_str = "Drawing" if drawing else "Hover to select"  # only passes saved_msg if the timer is still counting 
            draw_hud(frame, "DRAW", gesture_str,
                     ui.selected_color_label, canvas.current_color,
                     saved_msg if saved_timer > 0 else "")

        # ── 3b. TYPE MODE ─────────────────────────────────────────────
        else:
            # Stop any in-progress drawing stroke when switching to type mode 
            if was_drawing:
                canvas.stop_stroke()
                was_drawing = False

            # Only index-only gesture hovers keys; two fingers = no press
            key_point = index_pt if tracker.is_drawing_mode() else None
            keyboard.draw(frame, hover_point=key_point)

            # Still show existing canvas drawings underneath the keyboard
            frame = canvas.overlay(frame)
            draw_hud(frame, "TYPE", "", "", (0, 0, 0))

        # ── 4. Saved message timer ────────────────────────────────────
        if saved_timer > 0:
            saved_timer -= 1
        else:
            saved_msg = ""

        # ── 5. Render ─────────────────────────────────────────────────
        cv2.imshow(WINDOW_NAME, frame)   # always the SAME window name

        # ── 6. Keyboard shortcuts ─────────────────────────────────────
        key = cv2.waitKey(1) & 0xFF
        if key in (ord('q'), 27):                    # Q or ESC → quit
            break
        elif key == ord('c'):
            canvas.clear()
            keyboard.clear_text()
        elif key == ord('z'):
            canvas.undo()
        elif key == ord('t'):
            ui.current_mode = "TYPE" if ui.current_mode == "DRAW" else "DRAW"
        elif key == ord('s'):
            path = canvas.save(SAVE_FOLDER)
            saved_msg   = f"Saved: {os.path.basename(path)}"
            saved_timer = 90
            print(f"[INFO] Canvas saved → {path}")

    cap.release()
    cv2.destroyAllWindows()
    print("[INFO] Air Canvas closed.")


if __name__ == "__main__":
    main()
