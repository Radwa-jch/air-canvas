"""
Module 3: UI Overlay
--------------------
Header bar with colour buttons, Clear, Undo, Save, and Mode toggle.
"""

import cv2
import numpy as np


class Button:
    def __init__(self, x, y, w, h, label, color_bgr, text_color=(255, 255, 255)):
        self.x         = x
        self.y         = y
        self.w         = w
        self.h         = h
        self.label     = label
        self.color_bgr = color_bgr
        self.text_color= text_color

    @property
    def rect(self):
        return (self.x, self.y, self.x + self.w, self.y + self.h)

    def contains(self, point):
        if point is None:
            return False
        px, py = point
        return self.x <= px <= self.x + self.w and self.y <= py <= self.y + self.h

    def draw(self, frame, active=False, hover=False):
        x1, y1, x2, y2 = self.rect
        alpha   = 0.85 if not hover else 1.0
        overlay = frame.copy()
        cv2.rectangle(overlay, (x1, y1), (x2, y2), self.color_bgr, -1)
        cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)
        border_color = (255, 255, 255) if active else (180, 180, 180)
        thickness    = 3              if active else 1
        cv2.rectangle(frame, (x1, y1), (x2, y2), border_color, thickness)
        font       = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.45
        (tw, th), _ = cv2.getTextSize(self.label, font, font_scale, 1)
        tx = x1 + (self.w - tw) // 2
        ty = y1 + (self.h + th) // 2
        cv2.putText(frame, self.label, (tx, ty), font, font_scale,
                    self.text_color, 1, cv2.LINE_AA)


class UIOverlay:
    PALETTE = [
        ("Blue",   (255,  50,  50)),
        ("Green",  ( 50, 230,  50)),
        ("Red",    ( 50,  50, 255)),
        ("Yellow", ( 50, 230, 230)),
        ("White",  (255, 255, 255)),
    ]

    def __init__(self, frame_width: int, bar_height: int = 80,
                 hover_frames: int = 18):
        self.bar_height         = bar_height
        self.hover_frames       = hover_frames
        self._hover_count       = {}
        self.color_buttons      = []
        self.action_buttons     = []
        self.mode_button        = None
        self.selected_color_label = self.PALETTE[0][0]
        self.current_mode       = "DRAW"
        self._build_buttons(frame_width, bar_height)

    def _build_buttons(self, frame_width, bar_height):
        pad   = 6
        btn_h = bar_height - 2 * pad

        # Colour buttons
        btn_w    = 82
        x_cursor = pad
        for label, color in self.PALETTE:
            self.color_buttons.append(
                Button(x_cursor, pad, btn_w, btn_h, label, color))
            x_cursor += btn_w + pad

        # Right-side action buttons (built right-to-left)
        action_defs = [
            ("Save",  (20,  100,  20)),
            ("Clear", (60,   60,  60)),
            ("Undo",  (80,   60, 100)),
        ]
        action_w = 76
        x_cursor = frame_width - pad
        for label, color in reversed(action_defs):
            x_cursor -= action_w
            self.action_buttons.append(
                Button(x_cursor, pad, action_w, btn_h, label, color))
            x_cursor -= pad

        # Mode toggle button
        mode_w = 100
        mode_x = x_cursor - mode_w - pad
        self.mode_button = Button(
            mode_x, pad, mode_w, btn_h, "[ DRAW ]",
            (30, 120, 80), text_color=(200, 255, 200))

        for btn in self.all_buttons:
            self._hover_count[btn.label] = 0

    @property
    def all_buttons(self):
        return self.color_buttons + self.action_buttons + [self.mode_button]

    def draw_bar(self, frame, active_point=None):
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (frame.shape[1], self.bar_height),
                      (20, 20, 20), -1)
        cv2.addWeighted(overlay, 0.65, frame, 0.35, 0, frame)

        self.mode_button.label     = f"[ {self.current_mode} ]"
        self.mode_button.color_bgr = (30, 120, 80) if self.current_mode == "DRAW" \
                                     else (120, 50, 30)

        action = None

        for btn in self.all_buttons:
            if btn in self.color_buttons and self.current_mode == "TYPE":
                continue

            is_color  = btn in self.color_buttons
            is_active = is_color and btn.label == self.selected_color_label
            hovering  = btn.contains(active_point)

            if hovering:
                self._hover_count[btn.label] += 1
            else:
                self._hover_count[btn.label] = 0

            btn.draw(frame, active=is_active, hover=hovering)

            if self._hover_count[btn.label] == self.hover_frames:
                self._hover_count[btn.label] = 0
                if is_color:
                    self.selected_color_label = btn.label
                    action = f"color:{btn.label}"
                elif btn.label == "Clear":
                    action = "clear"
                elif btn.label == "Undo":
                    action = "undo"
                elif btn.label == "Save":
                    action = "save"
                elif btn == self.mode_button:
                    self.current_mode = "TYPE" if self.current_mode == "DRAW" \
                                        else "DRAW"
                    action = f"mode:{self.current_mode}"

        cv2.line(frame, (0, self.bar_height),
                 (frame.shape[1], self.bar_height), (100, 100, 100), 1)
        self._draw_hover_feedback(frame, active_point)
        return action

    def _draw_hover_feedback(self, frame, point):
        if point is None:
            return
        for btn in self.all_buttons:
            if btn in self.color_buttons and self.current_mode == "TYPE":
                continue
            count = self._hover_count.get(btn.label, 0)
            if count > 0 and btn.contains(point):
                cx = btn.x + btn.w // 2
                cy = btn.y + btn.h // 2
                r  = min(btn.w, btn.h) // 2 + 6
                angle = int(360 * count / self.hover_frames)
                cv2.ellipse(frame, (cx, cy), (r, r), -90, 0, angle,
                            (255, 255, 255), 2, cv2.LINE_AA)
