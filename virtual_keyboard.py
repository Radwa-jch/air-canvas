"""
Module 5: Virtual Keyboard
--------------------------
QWERTY on-screen keyboard. Hover index finger over a key for
~0.6 s to type. Includes SPACE, BKSP, ENTER.
"""

import cv2
import numpy as np


class VirtualKeyboard:
    ROWS = [
        list("QWERTYUIOP"),
        list("ASDFGHJKL"),
        list("ZXCVBNM"),
        ["SPACE", "BKSP", "ENTER"],
    ]

    KEY_W    = 78
    KEY_H    = 65
    KEY_GAP  = 7
    CORNER_R = 9

    def __init__(self, frame_w: int, frame_h: int,
                 bar_height: int = 80, hover_frames: int = 18):
        self.frame_w      = frame_w
        self.frame_h      = frame_h
        self.bar_height   = bar_height
        self.hover_frames = hover_frames
        self.typed_text   = ""
        self._hover_count = {}
        self.keys         = []
        self._build_layout()

    def _build_layout(self):
        total_kb_h = len(self.ROWS) * (self.KEY_H + self.KEY_GAP) + self.KEY_GAP
        start_y    = self.frame_h - total_kb_h - 20

        for row_idx, row in enumerate(self.ROWS):
            row_w   = sum(self._key_width(k) for k in row) + self.KEY_GAP * (len(row) - 1)
            start_x = (self.frame_w - row_w) // 2
            y       = start_y + row_idx * (self.KEY_H + self.KEY_GAP)
            x       = start_x
            for label in row:
                kw = self._key_width(label)
                self.keys.append({"label": label, "x": x, "y": y,
                                   "w": kw, "h": self.KEY_H})
                self._hover_count[label] = 0
                x += kw + self.KEY_GAP

    def _key_width(self, label):
        if label == "SPACE":
            return self.KEY_W * 3 + self.KEY_GAP * 2
        if label in ("BKSP", "ENTER"):
            return self.KEY_W * 2
        return self.KEY_W

    def draw(self, frame, hover_point=None):
        triggered = None
        for key in self.keys:
            label    = key["label"]
            hovering = self._point_in_key(hover_point, key)
            if hovering:
                self._hover_count[label] += 1
            else:
                self._hover_count[label] = 0
            progress = min(self._hover_count[label] / self.hover_frames, 1.0)
            self._draw_key(frame, key, progress=progress, hovering=hovering)
            if self._hover_count[label] == self.hover_frames:
                self._hover_count[label] = 0
                triggered = label
                self._apply_key(label)
        self._draw_text_panel(frame)
        return triggered

    def _draw_key(self, frame, key, progress=0.0, hovering=False):
        x, y, w, h = key["x"], key["y"], key["w"], key["h"]
        label       = key["label"]
        base        = np.array([45, 45, 55],    dtype=float)
        hi          = np.array([100, 180, 255], dtype=float)
        color       = (base + (hi - base) * progress).astype(int).tolist()
        overlay     = frame.copy()
        cv2.rectangle(overlay, (x + self.CORNER_R, y),
                      (x + w - self.CORNER_R, y + h), color, -1)
        cv2.rectangle(overlay, (x, y + self.CORNER_R),
                      (x + w, y + h - self.CORNER_R), color, -1)
        for cx, cy in [(x + self.CORNER_R,     y + self.CORNER_R),
                       (x + w - self.CORNER_R, y + self.CORNER_R),
                       (x + self.CORNER_R,     y + h - self.CORNER_R),
                       (x + w - self.CORNER_R, y + h - self.CORNER_R)]:
            cv2.circle(overlay, (cx, cy), self.CORNER_R, color, -1)
        cv2.addWeighted(overlay, 0.85, frame, 0.15, 0, frame)
        border = (200, 200, 200) if hovering else (80, 80, 90)
        cv2.rectangle(frame, (x, y), (x + w, y + h), border, 1)
        if progress > 0:
            cv2.line(frame, (x, y), (x + int(w * progress), y),
                     (100, 220, 255), 3)
        display    = {"SPACE": "SPACE", "BKSP": "DEL", "ENTER": "ENTER"}.get(label, label)
        font       = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.48 if len(display) > 3 else 0.62
        (tw, th), _ = cv2.getTextSize(display, font, font_scale, 1)
        cv2.putText(frame, display,
                    (x + (w - tw) // 2, y + (h + th) // 2),
                    font, font_scale, (240, 240, 240), 1, cv2.LINE_AA)

    def _draw_text_panel(self, frame):
        first_y = min(k["y"] for k in self.keys)
        ph      = 55
        py      = first_y - ph - 10
        px      = 40
        pw      = self.frame_w - 80
        overlay = frame.copy()
        cv2.rectangle(overlay, (px, py), (px + pw, py + ph), (20, 20, 30), -1)
        cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)
        cv2.rectangle(frame, (px, py), (px + pw, py + ph), (80, 80, 100), 1)
        display = (self.typed_text[-60:] if len(self.typed_text) > 60
                   else self.typed_text) + "|"
        cv2.putText(frame, display, (px + 12, py + 36),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, (100, 220, 255), 1, cv2.LINE_AA)
        cv2.putText(frame, "TYPED TEXT", (px + 12, py - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.38, (140, 140, 160), 1, cv2.LINE_AA)

    def _apply_key(self, label):
        if label == "BKSP":
            self.typed_text = self.typed_text[:-1]
        elif label == "SPACE":
            self.typed_text += " "
        elif label == "ENTER":
            self.typed_text += "\n"
        else:
            self.typed_text += label

    def clear_text(self):
        self.typed_text = ""

    def _point_in_key(self, point, key):
        if point is None:
            return False
        px, py = point
        return (key["x"] <= px <= key["x"] + key["w"] and
                key["y"] <= py <= key["y"] + key["h"])
