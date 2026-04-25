"""
Module 2: Canvas Logic
----------------------
Maintains a transparent drawing layer (numpy array).
Stores per-stroke point lists and renders them as smooth lines.
Supports colour switching, canvas clearing, undo, and saving.
"""

import cv2
import numpy as np
from datetime import datetime


class Canvas:
    def __init__(self, width: int, height: int, brush_thickness: int = 8):
        self.width           = width
        self.height          = height
        self.brush_thickness = brush_thickness
        self.canvas          = np.zeros((height, width, 3), dtype=np.uint8)

        self.colors = {
            "Blue"  : (255,  50,  50),
            "Green" : ( 50, 230,  50),
            "Red"   : ( 50,  50, 255),
            "Yellow": ( 50, 230, 230),
            "White" : (255, 255, 255),
        }
        self.current_color = self.colors["Blue"]
        self._prev_point   = None
        self._strokes      = []
        self._cur_stroke   = []

    def draw(self, point):
        if point is None:
            return
        if self._prev_point is not None:
            cv2.line(self.canvas, self._prev_point, point,
                     self.current_color, self.brush_thickness, lineType=cv2.LINE_AA)
            cv2.circle(self.canvas, point, self.brush_thickness // 2,
                       self.current_color, -1, lineType=cv2.LINE_AA)
        self._prev_point = point
        self._cur_stroke.append(point)

    def stop_stroke(self):
        if self._cur_stroke:
            self._strokes.append((list(self._cur_stroke), self.current_color))
            self._cur_stroke = []
        self._prev_point = None

    def clear(self):
        self.canvas[:] = 0
        self._strokes.clear()
        self._cur_stroke.clear()
        self._prev_point = None

    def undo(self):
        if not self._strokes:
            return
        self._strokes.pop()
        self._redraw_all()

    def set_color_by_name(self, name: str):
        key = name.capitalize()
        if key in self.colors:
            if self.colors[key] != self.current_color:
                self.current_color = self.colors[key]
                self.stop_stroke()

    def set_color(self, bgr_tuple):
        # Only stop stroke if colour actually changes
        if bgr_tuple != self.current_color:
            self.current_color = bgr_tuple
            self.stop_stroke()

    def overlay(self, frame):
        mask = cv2.cvtColor(self.canvas, cv2.COLOR_BGR2GRAY)
        _, mask = cv2.threshold(mask, 10, 255, cv2.THRESH_BINARY)
        mask_inv = cv2.bitwise_not(mask)
        bg = cv2.bitwise_and(frame,       frame,       mask=mask_inv)
        fg = cv2.bitwise_and(self.canvas, self.canvas, mask=mask)
        return cv2.add(bg, fg)

    def save(self, folder: str = ".") -> str:
        """Save the canvas drawing as a PNG and return the file path."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename  = f"{folder}/air_canvas_{timestamp}.png"
        cv2.imwrite(filename, self.canvas)
        return filename

    def _redraw_all(self):
        self.canvas[:] = 0
        for stroke_pts, color in self._strokes:
            for i in range(1, len(stroke_pts)):
                cv2.line(self.canvas, stroke_pts[i - 1], stroke_pts[i],
                         color, self.brush_thickness, lineType=cv2.LINE_AA)
