"""
Study Timer - multiple stopwatches for finals studying.

Run:  pythonw study_timer.py   (or double-click "Study Timer.pyw")
Data is saved next to this file in study_data.json.
"""
import json
import os
import random
import re
import sys
import time
import uuid
from datetime import date, datetime, timedelta
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import (QAction, QBrush, QColor, QFont, QIcon, QKeySequence,
                           QLinearGradient, QPainter, QPainterPath, QPen,
                           QPixmap, QRadialGradient, QShortcut)
from PySide6.QtWidgets import (QApplication, QButtonGroup, QFrame,
                               QGraphicsDropShadowEffect, QGridLayout,
                               QHBoxLayout, QInputDialog, QLabel, QMainWindow,
                               QMenu, QMessageBox, QPushButton, QScrollArea,
                               QSizePolicy, QVBoxLayout, QWidget)

APP_NAME = "Study Timer"
# A "study day" rolls over at 4 AM, so a late-night session counts toward the day you started it.
DAY_START_HOUR = 4


def app_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


DATA_FILE = app_dir() / "study_data.json"
ARCHIVE_DIR = app_dir() / "past semesters"

CLASS_COLORS = ["#3d8bfd", "#ff5f6d", "#20b26b", "#ffaa1d", "#9b6bff",
                "#00b5d1", "#ff74c0", "#8bc34a", "#ff8a3d", "#6c7a89"]


# ----------------------------------------------------------------------------- helpers

def day_key(ts=None) -> str:
    d = datetime.fromtimestamp(ts if ts is not None else time.time()) - timedelta(hours=DAY_START_HOUR)
    return d.date().isoformat()


def last_days(n):
    base = date.fromisoformat(day_key())
    return [(base - timedelta(days=i)).isoformat() for i in range(n - 1, -1, -1)]


def fmt_hms(s):
    s = int(s)
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}"


def fmt_short(s):
    s = int(s)
    h, m = s // 3600, s % 3600 // 60
    if h:
        return f"{h}h {m:02d}m"
    if m:
        return f"{m}m"
    return f"{s}s"


def fmt_pct(p):
    return f"{p * 100:.0f}%"


# ----------------------------------------------------------------------------- data

class Store:
    def __init__(self):
        self.data = {"theme": "aero", "classes": [], "log": {}}
        self.running = {}  # class id -> timestamp of last accumulation
        self.last_id = None
        if DATA_FILE.exists():
            try:
                self.data.update(json.loads(DATA_FILE.read_text(encoding="utf-8")))
            except Exception:
                # keep a copy of the unreadable file rather than overwriting it
                DATA_FILE.replace(DATA_FILE.with_suffix(".corrupt.json"))

    @property
    def classes(self):
        return self.data["classes"]

    def get(self, cid):
        return next((c for c in self.classes if c["id"] == cid), None)

    def save(self):
        tmp = DATA_FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data, indent=1), encoding="utf-8")
        os.replace(tmp, DATA_FILE)

    # --- semesters
    def archive(self, label):
        """Save everything to the archive folder and start empty. Returns the archive path."""
        self.stop_all()
        ARCHIVE_DIR.mkdir(exist_ok=True)
        safe = re.sub(r'[<>:"/\\|?*]', "", label).strip() or "Semester"
        path = ARCHIVE_DIR / f"{safe}.json"
        n = 2
        while path.exists():
            path = ARCHIVE_DIR / f"{safe} ({n}).json"
            n += 1
        path.write_text(json.dumps(self.data, indent=1), encoding="utf-8")
        self.data = {"theme": self.data.get("theme", "aero"), "classes": [], "log": {}}
        self.last_id = None
        self.save()
        return path

    def restore(self, path: Path):
        """Swap in an archived semester. The current one is archived first if it has anything in it."""
        loaded = json.loads(path.read_text(encoding="utf-8"))
        if self.classes:
            self.archive("Saved before restoring " + path.stem)
        self.stop_all()
        loaded["theme"] = self.data.get("theme", "aero")
        self.data = {"classes": [], "log": {}, **loaded}
        self.last_id = None
        self.save()
        path.unlink()

    @staticmethod
    def archives():
        return sorted(ARCHIVE_DIR.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True) \
            if ARCHIVE_DIR.exists() else []

    # --- classes
    def add_class(self, name):
        used = {c["color"] for c in self.classes}
        color = next((c for c in CLASS_COLORS if c not in used), CLASS_COLORS[len(self.classes) % len(CLASS_COLORS)])
        cid = uuid.uuid4().hex[:8]
        self.classes.append({"id": cid, "name": name, "color": color})
        self.save()
        return cid

    def delete_class(self, cid):
        self.running.pop(cid, None)
        self.data["classes"] = [c for c in self.classes if c["id"] != cid]
        for day in self.data["log"].values():
            day.pop(cid, None)
        self.save()

    # --- time
    def add_seconds(self, cid, secs, day=None):
        log = self.data["log"].setdefault(day or day_key(), {})
        log[cid] = max(0.0, log.get(cid, 0.0) + secs)

    def tick(self):
        now = time.time()
        for cid, last in list(self.running.items()):
            self.add_seconds(cid, now - last, day_key(now))
            self.running[cid] = now

    def start(self, cid):
        self.tick()
        self.running.clear()  # one class at a time
        self.running[cid] = time.time()
        self.last_id = cid

    def stop(self, cid):
        self.tick()
        self.running.pop(cid, None)
        self.save()

    def stop_all(self):
        self.tick()
        self.running.clear()
        self.save()

    def is_running(self, cid):
        return cid in self.running

    def first_day(self):
        days = [d for d, v in self.data["log"].items() if any(s > 0 for s in v.values())]
        return min(days) if days else day_key()

    def totals(self, rng="today", day=None):
        if rng == "today":
            days = [day or day_key()]
        elif rng == "week":
            days = last_days(7)
        else:
            days = list(self.data["log"].keys())
        ids = {c["id"] for c in self.classes}
        out = {cid: 0.0 for cid in ids}
        for d in days:
            for cid, secs in self.data["log"].get(d, {}).items():
                if cid in ids:
                    out[cid] += secs
        return out

    def daily_series(self, n=7):
        ids = {c["id"] for c in self.classes}
        return [(d, {k: v for k, v in self.data["log"].get(d, {}).items() if k in ids}) for d in last_days(n)]


# ----------------------------------------------------------------------------- themes

THEME = {
    "modern": dict(font="Segoe UI", text=QColor("#1c1c1e"), muted=QColor("#8a8a8e"),
                   track=QColor("#ececea"), grid=QColor("#efefed"), panel=QColor("#ffffff"),
                   bg=QColor("#f5f5f3")),
    "aero": dict(font="Trebuchet MS", text=QColor("#0b3553"), muted=QColor("#3d6d8c"),
                 track=QColor(150, 200, 230, 110), grid=QColor(110, 170, 210, 80),
                 panel=QColor(255, 255, 255), bg=QColor("#7fd0f5")),
}

QSS_MODERN = """
* { font-family: "Segoe UI Variable Text", "Segoe UI"; color: #1c1c1e; font-size: 13px; }
QWidget#root { background: #f5f5f3; }
QLabel { background: transparent; }
QFrame#card, QFrame#panel { background: #ffffff; border: 1px solid #e6e6e3; border-radius: 12px; }
QFrame#card[running="true"] { border: 1.5px solid #1c1c1e; }
QFrame#header { background: transparent; border: none; }
QLabel#titleLabel { font-size: 22px; font-weight: 600; }
QLabel#subtle, QLabel#cardSub, QLabel#hint, QLabel#legendTime, QLabel#empty { color: #8a8a8e; font-size: 12px; }
QLabel#empty { font-size: 14px; }
QLabel#bigTotal { font-size: 30px; font-weight: 600; }
QLabel#capLabel { color: #8a8a8e; font-size: 11px; font-weight: 600; letter-spacing: 1px; }
QLabel#status { color: #8a8a8e; font-size: 12px; }
QLabel#status[running="true"] { color: #1c1c1e; }
QLabel#cardName { font-size: 15px; font-weight: 600; }
QLabel#cardTime { font-family: "Segoe UI Variable Display", "Segoe UI"; font-size: 36px; font-weight: 300; }
QLabel#panelTitle { font-size: 15px; font-weight: 600; }
QLabel#legendName { font-size: 13px; }
QLabel#legendPct { font-size: 13px; font-weight: 600; }
QPushButton { border: 1px solid #dcdcd8; background: #ffffff; border-radius: 8px; padding: 7px 14px; }
QPushButton:hover { background: #f0f0ee; }
QPushButton#primaryBtn { background: #1c1c1e; color: #ffffff; border: none; font-weight: 600; }
QPushButton#primaryBtn:hover { background: #3a3a3c; }
QPushButton#startBtn { background: #1c1c1e; color: #ffffff; border: 1px solid #1c1c1e; min-width: 84px; font-weight: 600; }
QPushButton#startBtn:hover { background: #3a3a3c; }
QPushButton#startBtn[running="true"] { background: #ffffff; color: #1c1c1e; }
QPushButton#startBtn[running="true"]:hover { background: #f0f0ee; }
QPushButton#iconBtn { border: none; background: transparent; font-size: 18px; padding: 0px 6px; color: #8a8a8e; }
QPushButton#iconBtn:hover { color: #1c1c1e; background: #f0f0ee; }
QPushButton#iconBtn:disabled { color: #d5d5d2; background: transparent; }
QPushButton#linkBtn { border: none; background: transparent; font-weight: 600; padding: 4px; }
QPushButton#linkBtn:hover { background: #f0f0ee; }
QFrame#seg { background: #ececea; border: none; border-radius: 9px; }
QPushButton#segBtn { border: none; background: transparent; color: #6e6e73; padding: 5px 12px; border-radius: 7px; }
QPushButton#segBtn:hover { color: #1c1c1e; }
QPushButton#segBtn:checked { background: #ffffff; color: #1c1c1e; font-weight: 600; }
QScrollArea { background: transparent; border: none; }
QScrollArea > QWidget > QWidget { background: transparent; }
QScrollBar:vertical { width: 8px; background: transparent; margin: 2px; }
QScrollBar::handle:vertical { background: #d5d5d2; border-radius: 4px; min-height: 30px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
QMenu { background: #ffffff; border: 1px solid #e0e0dd; border-radius: 8px; padding: 4px; }
QMenu::item { padding: 6px 22px 6px 12px; border-radius: 5px; }
QMenu::item:selected { background: #f0f0ee; }
QMenu::separator { height: 1px; background: #ececea; margin: 4px 6px; }
QDialog, QMessageBox, QInputDialog { background: #ffffff; }
QLineEdit, QSpinBox { border: 1px solid #dcdcd8; border-radius: 6px; padding: 5px 8px; background: #ffffff; }
QLineEdit:focus, QSpinBox:focus { border-color: #1c1c1e; }
QToolTip { background: #1c1c1e; color: #ffffff; border: none; padding: 4px 8px; }
"""

_GLOSS = "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {a}, stop:0.49 {b}, stop:0.5 {c}, stop:1 {d})"


def gloss(a, b, c, d):
    return _GLOSS.format(a=a, b=b, c=c, d=d)


QSS_AERO = f"""
* {{ font-family: "Segoe UI", "Tahoma"; color: #0b3553; font-size: 13px; }}
QWidget#root {{ background: transparent; }}
QLabel {{ background: transparent; }}
QFrame#card, QFrame#panel {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(255,255,255,240),
                stop:0.45 rgba(255,255,255,175), stop:1 rgba(214,243,255,160));
    border: 1px solid rgba(255,255,255,250); border-radius: 18px; }}
QFrame#card[running="true"] {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(255,255,255,250),
                stop:0.45 rgba(235,252,255,215), stop:1 rgba(170,234,255,200));
    border: 2px solid #2ec4ff; }}
QFrame#header {{
    background: {gloss("rgba(255,255,255,215)", "rgba(255,255,255,130)", "rgba(255,255,255,75)", "rgba(255,255,255,125)")};
    border: 1px solid rgba(255,255,255,235); border-radius: 20px; }}
QLabel#titleLabel {{ font-family: "Trebuchet MS"; font-size: 26px; font-weight: bold; color: #08507f; }}
QLabel#subtle, QLabel#cardSub, QLabel#hint, QLabel#legendTime {{ color: #3d6d8c; font-size: 12px; }}
QLabel#empty {{ font-family: "Trebuchet MS"; color: #ffffff; font-size: 17px; font-weight: bold; }}
QLabel#bigTotal {{ font-family: "Trebuchet MS"; font-size: 30px; font-weight: bold; color: #0d6e2a; }}
QLabel#capLabel {{ font-family: "Trebuchet MS"; color: #2f6f96; font-size: 11px; font-weight: bold; }}
QLabel#status {{ color: #3d6d8c; font-size: 12px; font-style: italic; }}
QLabel#status[running="true"] {{ color: #0d6e2a; font-weight: bold; font-style: normal; }}
QLabel#cardName {{ font-family: "Trebuchet MS"; font-size: 16px; font-weight: bold; color: #08446c; }}
QLabel#cardTime {{ font-family: "Trebuchet MS"; font-size: 36px; font-weight: bold; color: #0b3553; }}
QLabel#panelTitle {{ font-family: "Trebuchet MS"; font-size: 16px; font-weight: bold; color: #08446c; }}
QLabel#legendName {{ font-size: 13px; }}
QLabel#legendPct {{ font-family: "Trebuchet MS"; font-size: 13px; font-weight: bold; }}
QPushButton {{
    background: {gloss("#ffffff", "#e8f5fd", "#cbe7f8", "#eaf7ff")};
    border: 1px solid #7fb2d6; border-radius: 12px; padding: 6px 14px; color: #0b3553; }}
QPushButton:hover {{ background: {gloss("#ffffff", "#eefaff", "#b4e1ff", "#e0f5ff")}; border-color: #2e9fe6; }}
QPushButton:pressed {{ background: {gloss("#b4e1ff", "#cdeeff", "#e2f6ff", "#ffffff")}; }}
QPushButton#primaryBtn {{
    background: {gloss("#c6ecff", "#61c6f7", "#1a9de6", "#5ed2ff")};
    border: 1px solid #0b72b5; border-radius: 15px; color: #ffffff; font-weight: bold;
    font-family: "Trebuchet MS"; font-size: 14px; padding: 7px 18px; }}
QPushButton#primaryBtn:hover {{ background: {gloss("#dcf4ff", "#7fd3fb", "#27aef5", "#7fe0ff")}; }}
QPushButton#primaryBtn:pressed {{ background: {gloss("#1a9de6", "#3db3f0", "#61c6f7", "#9fe0ff")}; }}
QPushButton#startBtn {{
    background: {gloss("#d6f8b8", "#86dc5e", "#4bb823", "#8ee96a")};
    border: 1px solid #2c8510; border-radius: 15px; color: #ffffff; font-weight: bold;
    font-family: "Trebuchet MS"; font-size: 14px; min-width: 84px; padding: 7px 16px; }}
QPushButton#startBtn:hover {{ background: {gloss("#e6ffd0", "#9be873", "#56c92b", "#a2f27f")}; }}
QPushButton#startBtn[running="true"] {{
    background: {gloss("#ffe6b3", "#ffb84d", "#ff9000", "#ffc870")}; border-color: #bf6500; }}
QPushButton#startBtn[running="true"]:hover {{ background: {gloss("#fff0cc", "#ffc566", "#ffa020", "#ffd38a")}; }}
QPushButton#iconBtn {{
    background: {gloss("#ffffff", "#eef8ff", "#d4ecfb", "#f2faff")};
    border: 1px solid #9cc6e2; border-radius: 11px; font-size: 14px; padding: 0px 7px; min-height: 20px; }}
QPushButton#iconBtn:disabled {{ color: #a9c6da; background: rgba(255,255,255,90); border-color: #c4dceb; }}
QPushButton#linkBtn {{ background: transparent; border: 1px solid transparent; border-radius: 10px;
    font-family: "Trebuchet MS"; font-weight: bold; color: #08446c; padding: 4px; }}
QPushButton#linkBtn:hover {{ background: rgba(255,255,255,150); border-color: rgba(255,255,255,230); }}
QFrame#seg {{ background: rgba(255,255,255,110); border: 1px solid rgba(255,255,255,220); border-radius: 13px; }}
QPushButton#segBtn {{ background: transparent; border: 1px solid transparent; border-radius: 11px;
    padding: 4px 12px; color: #2f5f80; }}
QPushButton#segBtn:hover {{ background: rgba(255,255,255,140); }}
QPushButton#segBtn:checked {{
    background: {gloss("#c6ecff", "#61c6f7", "#1a9de6", "#5ed2ff")};
    border: 1px solid #0b72b5; color: #ffffff; font-weight: bold; }}
QScrollArea {{ background: transparent; border: none; }}
QScrollArea > QWidget > QWidget {{ background: transparent; }}
QScrollBar:vertical {{ width: 12px; background: rgba(255,255,255,90); border-radius: 6px; margin: 2px; }}
QScrollBar::handle:vertical {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #9fe0ff, stop:0.5 #3eb1ef, stop:1 #1c8fd6);
    border: 1px solid #1a7fc0; border-radius: 5px; min-height: 30px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
QMenu {{ background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #ffffff, stop:1 #e4f4fd);
    border: 1px solid #7fb2d6; border-radius: 6px; padding: 4px; }}
QMenu::item {{ padding: 6px 22px 6px 12px; border: 1px solid transparent; border-radius: 4px; }}
QMenu::item:selected {{ background: {gloss("#f2fbff", "#d5effd", "#bfe5fb", "#dff3ff")}; border: 1px solid #7fc4ea; }}
QMenu::separator {{ height: 1px; background: #b8d9ee; margin: 4px 6px; }}
QDialog, QMessageBox, QInputDialog {{ background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #ffffff, stop:1 #d9f1fd); }}
QLineEdit, QSpinBox {{ border: 1px solid #7fb2d6; border-radius: 4px; padding: 4px 6px;
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #eef7fc, stop:0.3 #ffffff); }}
QLineEdit:focus, QSpinBox:focus {{ border-color: #2e9fe6; }}
QToolTip {{ background: #ffffe8; color: #0b3553; border: 1px solid #7fb2d6; padding: 3px 6px; }}
"""


# ----------------------------------------------------------------------------- painted widgets

class ThemeAware:
    win = None  # set by MainWindow

    @property
    def tname(self):
        return ThemeAware.win.theme_name if ThemeAware.win else "modern"

    @property
    def t(self):
        return THEME[self.tname]


def paint_orb(p: QPainter, rect: QRectF, color: QColor, aero: bool):
    if not aero:
        p.setPen(Qt.NoPen)
        p.setBrush(color)
        p.drawEllipse(rect)
        return
    g = QRadialGradient(rect.center() + QPointF(-rect.width() * 0.15, -rect.height() * 0.2), rect.width() * 0.65)
    g.setColorAt(0, color.lighter(150))
    g.setColorAt(0.6, color)
    g.setColorAt(1, color.darker(140))
    p.setPen(QPen(color.darker(160), 0.8))
    p.setBrush(g)
    p.drawEllipse(rect)
    hl = QRectF(rect.left() + rect.width() * 0.18, rect.top() + rect.height() * 0.06,
                rect.width() * 0.64, rect.height() * 0.45)
    lg = QLinearGradient(hl.topLeft(), hl.bottomLeft())
    lg.setColorAt(0, QColor(255, 255, 255, 220))
    lg.setColorAt(1, QColor(255, 255, 255, 0))
    p.setPen(Qt.NoPen)
    p.setBrush(lg)
    p.drawEllipse(hl)


class ColorDot(QWidget, ThemeAware):
    def __init__(self, color, size=16):
        super().__init__()
        self.color = QColor(color)
        self.setFixedSize(size + 2, size + 2)

    def set_color(self, c):
        self.color = QColor(c)
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        paint_orb(p, QRectF(1, 1, self.width() - 2, self.height() - 2), self.color, self.tname == "aero")


class PercentBar(QWidget, ThemeAware):
    def __init__(self, color):
        super().__init__()
        self.color = QColor(color)
        self.value = 0.0
        self.setFixedHeight(10)

    def set_value(self, v, color=None):
        if color:
            self.color = QColor(color)
        if abs(v - self.value) > 0.0005 or color:
            self.value = v
            self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        aero = self.tname == "aero"
        r = QRectF(0.5, 0.5, self.width() - 1, self.height() - 1)
        rad = r.height() / 2
        p.setPen(QPen(QColor(120, 175, 210, 160), 1) if aero else Qt.NoPen)
        p.setBrush(self.t["track"])
        p.drawRoundedRect(r, rad, rad)
        if self.value <= 0:
            return
        f = QRectF(r.left(), r.top(), max(r.height(), r.width() * min(1.0, self.value)), r.height())
        if aero:
            g = QLinearGradient(f.topLeft(), f.bottomLeft())
            g.setColorAt(0, self.color.lighter(160))
            g.setColorAt(0.49, self.color.lighter(115))
            g.setColorAt(0.5, self.color)
            g.setColorAt(1, self.color.lighter(125))
            p.setBrush(g)
            p.setPen(QPen(self.color.darker(130), 0.8))
        else:
            p.setBrush(self.color)
            p.setPen(Qt.NoPen)
        p.drawRoundedRect(f, rad, rad)


class DonutChart(QWidget, ThemeAware):
    def __init__(self):
        super().__init__()
        self.slices = []  # (QColor, secs)
        self.caption = "today"
        self.setMinimumSize(200, 200)

    def set_data(self, slices, caption):
        self.slices = [(QColor(c), s) for c, s in slices if s > 0]
        self.caption = caption
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        aero = self.tname == "aero"
        side = min(self.width(), self.height()) - 8
        outer = QRectF((self.width() - side) / 2, (self.height() - side) / 2, side, side)
        thick = side * 0.17
        inner = outer.adjusted(thick, thick, -thick, -thick)
        total = sum(s for _, s in self.slices)

        ring = QPainterPath()
        ring.addEllipse(outer)
        ring.addEllipse(inner)
        ring.setFillRule(Qt.OddEvenFill)

        if total <= 0:
            p.setPen(Qt.NoPen)
            p.setBrush(self.t["track"])
            p.drawPath(ring)
        else:
            angle = 90.0
            for color, secs in self.slices:
                span = -360.0 * secs / total
                path = QPainterPath()
                path.arcMoveTo(outer, angle)
                path.arcTo(outer, angle, span)
                path.arcTo(inner, angle + span, -span)
                path.closeSubpath()
                if aero:
                    g = QRadialGradient(outer.center(), side / 2)
                    g.setColorAt(0.6, color.darker(115))
                    g.setColorAt(0.82, color.lighter(120))
                    g.setColorAt(1.0, color)
                    p.setBrush(g)
                    p.setPen(QPen(QColor(255, 255, 255, 230), 1.5))
                else:
                    p.setBrush(color)
                    p.setPen(QPen(self.t["panel"], 2.5) if len(self.slices) > 1 else Qt.NoPen)
                p.drawPath(path)
                angle += span
        if aero:  # glassy highlight across the upper half of the ring
            lg = QLinearGradient(outer.topLeft(), QPointF(outer.left(), outer.center().y()))
            lg.setColorAt(0, QColor(255, 255, 255, 150))
            lg.setColorAt(1, QColor(255, 255, 255, 0))
            p.setPen(QPen(QColor(255, 255, 255, 200), 1))
            p.setBrush(lg)
            p.drawPath(ring)

        # center text
        p.setPen(self.t["text"])
        f = QFont(self.t["font"])
        f.setPixelSize(int(side * 0.13))
        f.setWeight(QFont.Bold if aero else QFont.DemiBold)
        p.setFont(f)
        c = outer.center()
        p.drawText(QRectF(c.x() - side / 2, c.y() - side * 0.12, side, side * 0.16),
                   Qt.AlignCenter, fmt_short(total) if total > 0 else "0m")
        f2 = QFont(self.t["font"])
        f2.setPixelSize(max(10, int(side * 0.06)))
        p.setFont(f2)
        p.setPen(self.t["muted"])
        p.drawText(QRectF(c.x() - side / 2, c.y() + side * 0.05, side, side * 0.09), Qt.AlignCenter, self.caption)


class WeekChart(QWidget, ThemeAware):
    day_clicked = Signal(str)

    def __init__(self):
        super().__init__()
        self.series = []  # (daykey, [(QColor, secs)])
        self.selected = None
        self.setMinimumHeight(150)
        self.setCursor(Qt.PointingHandCursor)
        self.setToolTip("Click a day to see its breakdown")

    def set_data(self, series, selected=None):
        self.series = series
        self.selected = selected
        self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton and self.series:
            slot = (self.width() - 8) / len(self.series)
            i = int((e.position().x() - 4) // slot)
            if 0 <= i < len(self.series):
                self.day_clicked.emit(self.series[i][0])

    def paintEvent(self, e):
        if not self.series:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        aero = self.tname == "aero"
        t = self.t
        label_h, top_pad = 18, 16
        area = QRectF(4, top_pad, self.width() - 8, self.height() - label_h - top_pad)
        totals = [sum(s for _, s in segs) for _, segs in self.series]
        peak_h = max(1, int(-(-max(totals + [3600]) // 3600)))  # round up to whole hours
        scale = area.height() / (peak_h * 3600)

        small = QFont(t["font"])
        small.setPixelSize(10)
        p.setFont(small)
        # gridlines
        step = max(1, peak_h // 4)
        for h in range(0, peak_h + 1, step):
            y = area.bottom() - h * 3600 * scale
            p.setPen(QPen(t["grid"], 1))
            p.drawLine(QPointF(area.left(), y), QPointF(area.right(), y))

        n = len(self.series)
        slot = area.width() / n
        bw = min(30, slot * 0.55)
        today = day_key()
        for i, ((dkey, segs), tot) in enumerate(zip(self.series, totals)):
            x = area.left() + slot * i + (slot - bw) / 2
            if dkey == self.selected:  # highlight the day shown in the breakdown
                hl = QRectF(area.left() + slot * i + 2, 0, slot - 4, self.height())
                p.setPen(QPen(QColor(255, 255, 255, 230), 1) if aero else Qt.NoPen)
                p.setBrush(QColor(255, 255, 255, 120) if aero else QColor(0, 0, 0, 14))
                p.drawRoundedRect(hl, 7, 7)
            # day label
            is_today = dkey == today
            lf = QFont(t["font"])
            lf.setPixelSize(11)
            lf.setBold(is_today or dkey == self.selected)
            p.setFont(lf)
            p.setPen(t["text"] if is_today or dkey == self.selected else t["muted"])
            p.drawText(QRectF(area.left() + slot * i, area.bottom() + 2, slot, label_h),
                       Qt.AlignCenter, "Today" if is_today else date.fromisoformat(dkey).strftime("%a"))
            if tot <= 0:
                continue
            bar = QRectF(x, area.bottom() - tot * scale, bw, tot * scale)
            clip = QPainterPath()
            clip.addRoundedRect(bar, min(5, bw / 2), min(5, bw / 2))
            p.save()
            p.setClipPath(clip)
            y = area.bottom()
            for color, secs in segs:
                hgt = secs * scale
                seg = QRectF(x, y - hgt, bw, hgt)
                if aero:
                    g = QLinearGradient(seg.topLeft(), seg.topRight())
                    g.setColorAt(0, color.lighter(150))
                    g.setColorAt(0.45, color.lighter(110))
                    g.setColorAt(0.5, color)
                    g.setColorAt(1, color.darker(115))
                    p.fillRect(seg, g)
                else:
                    p.fillRect(seg, color)
                y -= hgt
            p.restore()
            if aero:
                p.setPen(QPen(QColor(255, 255, 255, 220), 1))
                p.setBrush(Qt.NoBrush)
                p.drawPath(clip)
            p.setFont(small)
            p.setPen(t["muted"])
            p.drawText(QRectF(area.left() + slot * i, bar.top() - 15, slot, 14), Qt.AlignCenter, fmt_short(tot))


class Background(QWidget, ThemeAware):
    """Root widget. Paints the flat modern background or the Frutiger Aero sky scene."""

    def __init__(self):
        super().__init__()
        self.setObjectName("root")
        rng = random.Random(11)
        self.bubbles = [(rng.random(), rng.uniform(0.05, 0.9), rng.uniform(10, 60), rng.uniform(0.35, 1.0))
                        for _ in range(28)]

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        if self.tname != "aero":
            p.fillRect(self.rect(), THEME["modern"]["bg"])
            return
        sky = QLinearGradient(0, 0, 0, h)
        sky.setColorAt(0, QColor("#1683cf"))
        sky.setColorAt(0.4, QColor("#5cc0f2"))
        sky.setColorAt(0.72, QColor("#c4ecfc"))
        sky.setColorAt(1, QColor("#effbff"))
        p.fillRect(self.rect(), sky)

        glow = QRadialGradient(QPointF(w * 0.85, -h * 0.05), max(w, h) * 0.6)
        glow.setColorAt(0, QColor(255, 255, 255, 190))
        glow.setColorAt(1, QColor(255, 255, 255, 0))
        p.fillRect(self.rect(), glow)

        # light swooshes
        p.setBrush(Qt.NoBrush)
        for i, (alpha, width, off) in enumerate([(45, 70, 0.0), (35, 28, 0.06), (60, 6, 0.11), (40, 3, 0.15)]):
            path = QPainterPath()
            path.moveTo(-50, h * (0.62 + off))
            path.cubicTo(w * 0.3, h * (0.38 + off), w * 0.65, h * (0.85 + off), w + 50, h * (0.48 + off))
            p.setPen(QPen(QColor(255, 255, 255, alpha), width, Qt.SolidLine, Qt.RoundCap))
            p.drawPath(path)

        # grassy hills
        back = QPainterPath()
        back.moveTo(0, h * 0.88)
        back.cubicTo(w * 0.25, h * 0.80, w * 0.55, h * 0.84, w, h * 0.80)
        back.lineTo(w, h)
        back.lineTo(0, h)
        back.closeSubpath()
        bg = QLinearGradient(0, h * 0.8, 0, h)
        bg.setColorAt(0, QColor("#bdf08a"))
        bg.setColorAt(1, QColor("#58b83a"))
        p.setPen(Qt.NoPen)
        p.setBrush(bg)
        p.drawPath(back)

        front = QPainterPath()
        front.moveTo(0, h * 0.90)
        front.cubicTo(w * 0.35, h * 0.97, w * 0.6, h * 0.84, w, h * 0.92)
        front.lineTo(w, h)
        front.lineTo(0, h)
        front.closeSubpath()
        fg = QLinearGradient(0, h * 0.86, 0, h)
        fg.setColorAt(0, QColor("#8fdc4f"))
        fg.setColorAt(0.5, QColor("#4fb52c"))
        fg.setColorAt(1, QColor("#2a8a22"))
        p.setBrush(fg)
        p.drawPath(front)
        edge = QPainterPath()
        edge.moveTo(0, h * 0.90)
        edge.cubicTo(w * 0.35, h * 0.97, w * 0.6, h * 0.84, w, h * 0.92)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor(255, 255, 255, 150), 2))
        p.drawPath(edge)

        # bubbles
        for bx, by, rad, a in self.bubbles:
            c = QPointF(bx * w, by * h)
            g = QRadialGradient(c, rad)
            g.setColorAt(0, QColor(255, 255, 255, int(8 * a)))
            g.setColorAt(0.75, QColor(255, 255, 255, int(35 * a)))
            g.setColorAt(1, QColor(255, 255, 255, int(110 * a)))
            p.setBrush(g)
            p.setPen(QPen(QColor(255, 255, 255, int(150 * a)), 1))
            p.drawEllipse(c, rad, rad)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(255, 255, 255, int(170 * a)))
            p.drawEllipse(c + QPointF(-rad * 0.38, -rad * 0.42), rad * 0.28, rad * 0.16)


# ----------------------------------------------------------------------------- composite widgets

def repolish(w):
    w.style().unpolish(w)
    w.style().polish(w)


class ClassCard(QFrame):
    toggle = Signal(str)
    menu_requested = Signal(str, object)

    def __init__(self, cls, index):
        super().__init__()
        self.cid = cls["id"]
        self.setObjectName("card")
        self.setProperty("running", False)
        self._running = False
        self.setMinimumWidth(250)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        v = QVBoxLayout(self)
        v.setContentsMargins(18, 14, 16, 14)
        v.setSpacing(4)

        top = QHBoxLayout()
        top.setSpacing(8)
        self.dot = ColorDot(cls["color"])
        self.name = QLabel(cls["name"])
        self.name.setObjectName("cardName")
        self.name.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.menu_btn = QPushButton("⋯")
        self.menu_btn.setObjectName("iconBtn")
        self.menu_btn.setFocusPolicy(Qt.NoFocus)
        self.menu_btn.setCursor(Qt.PointingHandCursor)
        self.menu_btn.clicked.connect(lambda: self.menu_requested.emit(self.cid, self.menu_btn))
        top.addWidget(self.dot)
        top.addWidget(self.name, 1)
        top.addWidget(self.menu_btn)
        v.addLayout(top)

        self.time = QLabel("0:00:00")
        self.time.setObjectName("cardTime")
        v.addWidget(self.time)
        self.sub = QLabel("")
        self.sub.setObjectName("cardSub")
        v.addWidget(self.sub)
        v.addSpacing(4)
        self.bar = PercentBar(cls["color"])
        v.addWidget(self.bar)
        v.addSpacing(6)

        bottom = QHBoxLayout()
        self.hint = QLabel("")
        self.hint.setObjectName("hint")
        self.btn = QPushButton("Start")
        self.btn.setObjectName("startBtn")
        self.btn.setProperty("running", False)
        self.btn.setFocusPolicy(Qt.NoFocus)
        self.btn.setCursor(Qt.PointingHandCursor)
        self.btn.clicked.connect(lambda: self.toggle.emit(self.cid))
        bottom.addWidget(self.hint)
        bottom.addStretch(1)
        bottom.addWidget(self.btn)
        v.addLayout(bottom)
        self.set_index(index)

    def set_index(self, i):
        self.hint.setText(f"Press {i + 1}" if i < 9 else "")

    def set_class(self, cls):
        self.name.setText(cls["name"])
        self.name.setToolTip(cls["name"])
        self.dot.set_color(cls["color"])
        self.bar.set_value(self.bar.value, cls["color"])

    def set_values(self, today, total, pct, running):
        self.time.setText(fmt_hms(today))
        self.sub.setText(f"{fmt_pct(pct)} of today  ·  {fmt_short(total)} all time")
        self.bar.set_value(pct)
        if running != self._running:
            self._running = running
            self.setProperty("running", running)
            self.btn.setProperty("running", running)
            self.btn.setText("Pause" if running else "Start")
            repolish(self)
            repolish(self.btn)


class LegendRow(QWidget):
    def __init__(self, cls):
        super().__init__()
        h = QHBoxLayout(self)
        h.setContentsMargins(0, 3, 0, 3)
        h.setSpacing(8)
        self.dot = ColorDot(cls["color"], 12)
        self.name = QLabel(cls["name"])
        self.name.setObjectName("legendName")
        self.name.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.time = QLabel("")
        self.time.setObjectName("legendTime")
        self.pct = QLabel("")
        self.pct.setObjectName("legendPct")
        self.pct.setMinimumWidth(40)
        self.pct.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        h.addWidget(self.dot)
        h.addWidget(self.name, 1)
        h.addWidget(self.time)
        h.addWidget(self.pct)

    def set_values(self, secs, pct):
        self.time.setText(fmt_short(secs))
        self.pct.setText(fmt_pct(pct))


def segmented(labels, on_change, checked=0):
    frame = QFrame()
    frame.setObjectName("seg")
    h = QHBoxLayout(frame)
    h.setContentsMargins(3, 3, 3, 3)
    h.setSpacing(2)
    group = QButtonGroup(frame)
    group.setExclusive(True)
    for i, text in enumerate(labels):
        b = QPushButton(text)
        b.setObjectName("segBtn")
        b.setCheckable(True)
        b.setFocusPolicy(Qt.NoFocus)
        b.setCursor(Qt.PointingHandCursor)
        b.setChecked(i == checked)
        group.addButton(b, i)
        h.addWidget(b)
    group.idClicked.connect(on_change)
    frame.group = group
    return frame


# ----------------------------------------------------------------------------- main window

RANGES = [("today", "Day", "today"),("week", "7 days", "last 7 days"), ("all", "All time", "all time")]


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        ThemeAware.win = self
        self.store = Store()
        self.theme_name = self.store.data.get("theme", "aero")
        self.range_idx = 0
        self.view_day = None  # None = follow today live; otherwise a day key like "2026-11-24"
        self.cards = {}
        self.legend_rows = {}
        self._cols = 0

        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(make_icon())
        self.resize(1180, 760)
        self.setMinimumSize(760, 560)

        root = Background()
        self.setCentralWidget(root)
        outer = QVBoxLayout(root)
        outer.setContentsMargins(22, 18, 22, 22)
        outer.setSpacing(16)

        # header
        header = QFrame()
        header.setObjectName("header")
        hl = QHBoxLayout(header)
        hl.setContentsMargins(18, 10, 18, 10)
        hl.setSpacing(18)
        tbox = QVBoxLayout()
        tbox.setSpacing(0)
        title = QLabel(APP_NAME)
        title.setObjectName("titleLabel")
        self.date_lbl = QLabel("")
        self.date_lbl.setObjectName("subtle")
        tbox.addWidget(title)
        tbox.addWidget(self.date_lbl)
        hl.addLayout(tbox)
        hl.addStretch(1)

        totbox = QVBoxLayout()
        totbox.setSpacing(0)
        cap = QLabel("STUDIED TODAY")
        cap.setObjectName("capLabel")
        self.big_total = QLabel("0:00:00")
        self.big_total.setObjectName("bigTotal")
        self.status = QLabel("Paused")
        self.status.setObjectName("status")
        self.status.setProperty("running", False)
        totbox.addWidget(cap)
        totbox.addWidget(self.big_total)
        totbox.addWidget(self.status)
        hl.addLayout(totbox)
        hl.addSpacing(10)

        right = QVBoxLayout()
        right.setSpacing(8)
        self.theme_seg = segmented(["Modern", "Aero"], self.set_theme_idx,
                                   1 if self.theme_name == "aero" else 0)
        add_btn = QPushButton("+  Add class")
        add_btn.setObjectName("primaryBtn")
        add_btn.setFocusPolicy(Qt.NoFocus)
        add_btn.setCursor(Qt.PointingHandCursor)
        add_btn.clicked.connect(self.add_class)
        more = QPushButton("⋯")
        more.setObjectName("iconBtn")
        more.setToolTip("Semester options")
        more.setFocusPolicy(Qt.NoFocus)
        more.setCursor(Qt.PointingHandCursor)
        more.clicked.connect(lambda: self.show_app_menu(more))
        top_right = QHBoxLayout()
        top_right.setSpacing(8)
        top_right.addStretch(1)
        top_right.addWidget(more)
        top_right.addWidget(self.theme_seg)
        right.addLayout(top_right)
        right.addWidget(add_btn, 0, Qt.AlignRight)
        hl.addLayout(right)
        outer.addWidget(header)

        # body
        body = QHBoxLayout()
        body.setSpacing(16)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        holder = QWidget()
        hv = QVBoxLayout(holder)
        hv.setContentsMargins(4, 4, 8, 4)
        self.grid = QGridLayout()
        self.grid.setSpacing(14)
        hv.addLayout(self.grid)
        self.empty = QLabel("Add a class for each final you're studying for,\nthen press Start when you begin studying it.")
        self.empty.setObjectName("empty")
        self.empty.setAlignment(Qt.AlignCenter)
        hv.addWidget(self.empty)
        hv.addStretch(1)
        self.scroll.setWidget(holder)
        body.addWidget(self.scroll, 1)

        panel = QFrame()
        panel.setObjectName("panel")
        panel.setFixedWidth(340)
        pv = QVBoxLayout(panel)
        pv.setContentsMargins(18, 16, 18, 16)
        pv.setSpacing(10)
        ptop = QHBoxLayout()
        pt = QLabel("Breakdown")
        pt.setObjectName("panelTitle")
        ptop.addWidget(pt)
        ptop.addStretch(1)
        self.range_seg = segmented([r[1] for r in RANGES], self.set_range, 0)
        ptop.addWidget(self.range_seg)
        pv.addLayout(ptop)

        # day navigator (only shown on the "Day" tab)
        self.day_nav = QWidget()
        nl = QHBoxLayout(self.day_nav)
        nl.setContentsMargins(0, 0, 0, 0)
        self.prev_btn = QPushButton("◀")
        self.next_btn = QPushButton("▶")
        self.day_btn = QPushButton("Today")
        self.day_btn.setObjectName("linkBtn")
        self.day_btn.setToolTip("Jump back to today")
        for b in (self.prev_btn, self.next_btn):
            b.setObjectName("iconBtn")
            b.setFixedWidth(34)
        for b in (self.prev_btn, self.next_btn, self.day_btn):
            b.setFocusPolicy(Qt.NoFocus)
            b.setCursor(Qt.PointingHandCursor)
        self.prev_btn.clicked.connect(lambda: self.shift_day(-1))
        self.next_btn.clicked.connect(lambda: self.shift_day(1))
        self.day_btn.clicked.connect(lambda: self.show_day(None))
        nl.addWidget(self.prev_btn)
        nl.addWidget(self.day_btn, 1)
        nl.addWidget(self.next_btn)
        pv.addWidget(self.day_nav)

        self.donut = DonutChart()
        pv.addWidget(self.donut, 1)
        self.legend = QVBoxLayout()
        self.legend.setSpacing(0)
        pv.addLayout(self.legend)
        pv.addSpacing(6)
        wt = QLabel("Last 7 days")
        wt.setObjectName("panelTitle")
        pv.addWidget(wt)
        self.week = WeekChart()
        self.week.day_clicked.connect(self.show_day)
        pv.addWidget(self.week)
        body.addWidget(panel)
        outer.addLayout(body, 1)

        self.panels = [header, panel]

        # shortcuts
        for i in range(1, 10):
            QShortcut(QKeySequence(str(i)), self, activated=lambda i=i: self.toggle_index(i - 1))
        QShortcut(QKeySequence("Space"), self, activated=self.space_pressed)
        QShortcut(QKeySequence("Ctrl+N"), self, activated=self.add_class)

        self.rebuild()
        self.apply_theme()

        self.timer = QTimer(self, interval=250, timeout=self.refresh)
        self.timer.start()
        self.autosave = QTimer(self, interval=15000, timeout=self.periodic_save)
        self.autosave.start()

    # ----- theme
    def set_theme_idx(self, idx):
        self.theme_name = "aero" if idx == 1 else "modern"
        self.store.data["theme"] = self.theme_name
        self.store.save()
        self.apply_theme()

    def apply_theme(self):
        aero = self.theme_name == "aero"
        self.setStyleSheet(QSS_AERO if aero else QSS_MODERN)
        for w in list(self.cards.values()) + self.panels:
            if aero:
                fx = QGraphicsDropShadowEffect(blurRadius=22, xOffset=0, yOffset=4)
                fx.setColor(QColor(0, 60, 110, 70))
                w.setGraphicsEffect(fx)
            else:
                w.setGraphicsEffect(None)
        for w in self.findChildren(QWidget):
            if isinstance(w, ThemeAware):
                w.update()
        self.centralWidget().update()

    # ----- structure
    def rebuild(self):
        classes = self.store.classes
        ids = {c["id"] for c in classes}
        for cid in list(self.cards):
            if cid not in ids:
                for w in (self.cards.pop(cid), self.legend_rows.pop(cid)):
                    w.hide()
                    w.setParent(None)
                    w.deleteLater()
        for i, c in enumerate(classes):
            if c["id"] not in self.cards:
                card = ClassCard(c, i)
                card.toggle.connect(self.toggle)
                card.menu_requested.connect(self.show_menu)
                self.cards[c["id"]] = card
                self.legend_rows[c["id"]] = LegendRow(c)
            self.cards[c["id"]].set_class(c)
            self.cards[c["id"]].set_index(i)
            row = self.legend_rows[c["id"]]
            row.dot.set_color(c["color"])
            row.name.setText(c["name"])
        self.empty.setVisible(not classes)
        self.layout_cards(force=True)
        if self.theme_name == "aero":
            self.apply_theme()
        self.refresh()

    def layout_cards(self, force=False):
        cols = max(1, min(3, (self.scroll.viewport().width() - 12) // 270))
        if cols == self._cols and not force:
            return
        self._cols = cols
        while self.grid.count():
            self.grid.takeAt(0)
        for i, c in enumerate(self.store.classes):
            self.grid.addWidget(self.cards[c["id"]], i // cols, i % cols)
        for i in range(3):
            self.grid.setColumnStretch(i, 1 if i < cols else 0)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.layout_cards()

    def showEvent(self, e):
        super().showEvent(e)
        QTimer.singleShot(0, lambda: self.layout_cards(force=True))

    # ----- refresh
    def refresh(self):
        st = self.store
        st.tick()
        today = st.totals("today")
        alltime = st.totals("all")
        tday = sum(today.values())
        for c in st.classes:
            cid = c["id"]
            self.cards[cid].set_values(today[cid], alltime[cid], today[cid] / tday if tday else 0, st.is_running(cid))

        self.big_total.setText(fmt_hms(tday))
        running = [st.get(cid) for cid in st.running]
        is_run = bool(running)
        self.status.setText(f"● Studying {running[0]['name']}" if is_run else "Paused")
        if self.status.property("running") != is_run:
            self.status.setProperty("running", is_run)
            repolish(self.status)
        self.date_lbl.setText(date.fromisoformat(day_key()).strftime("%A, %B %d").replace(" 0", " "))

        key, _, caption = RANGES[self.range_idx]
        cur = day_key()
        if self.view_day and self.view_day >= cur:
            self.view_day = None
        shown = self.view_day or cur
        self.day_nav.setVisible(key == "today")
        if key == "today":
            if self.view_day:
                caption = date.fromisoformat(shown).strftime("%a, %b %d").replace(" 0", " ")
                self.day_btn.setText(caption + "  ·  back to today ↩")
                rt = st.totals("today", shown)
            else:
                self.day_btn.setText("Today")
                rt = today
            self.prev_btn.setEnabled(shown > st.first_day())
            self.next_btn.setEnabled(self.view_day is not None)
        else:
            rt = alltime if key == "all" else st.totals(key)
        rtot = sum(rt.values())
        self.donut.set_data([(c["color"], rt[c["id"]]) for c in st.classes], caption)

        # legend sorted by time
        while self.legend.count():
            self.legend.takeAt(0)
        for c in sorted(st.classes, key=lambda c: -rt[c["id"]]):
            row = self.legend_rows[c["id"]]
            row.set_values(rt[c["id"]], rt[c["id"]] / rtot if rtot else 0)
            self.legend.addWidget(row)

        colors = {c["id"]: QColor(c["color"]) for c in st.classes}
        order = [c["id"] for c in st.classes]
        self.week.set_data([(d, [(colors[k], segs[k]) for k in order if segs.get(k, 0) > 0])
                            for d, segs in st.daily_series(7)],
                           shown if key == "today" else None)

    def periodic_save(self):
        if self.store.running:
            self.store.tick()
            self.store.save()

    # ----- actions
    def toggle(self, cid):
        if self.store.is_running(cid):
            self.store.stop(cid)
        else:
            self.store.start(cid)
        self.refresh()

    def toggle_index(self, i):
        if i < len(self.store.classes):
            self.toggle(self.store.classes[i]["id"])

    def space_pressed(self):
        if self.store.running:
            self.store.stop_all()
        elif self.store.last_id and self.store.get(self.store.last_id):
            self.store.start(self.store.last_id)
        self.refresh()

    def set_range(self, idx):
        self.range_idx = idx
        self.refresh()

    def show_day(self, dkey):
        """Show one day's breakdown (None = today)."""
        self.view_day = None if dkey is None or dkey >= day_key() else dkey
        self.range_idx = 0
        self.range_seg.group.button(0).setChecked(True)
        self.refresh()

    def shift_day(self, delta):
        cur = date.fromisoformat(self.view_day or day_key())
        target = cur + timedelta(days=delta)
        first = date.fromisoformat(self.store.first_day())
        if target < first:
            target = first
        self.show_day(target.isoformat())

    def add_class(self):
        name, ok = QInputDialog.getText(self, "Add class", "Class name (e.g. Calculus II):")
        name = name.strip()
        if ok and name:
            self.store.add_class(name)
            self.rebuild()

    def show_menu(self, cid, anchor):
        cls = self.store.get(cid)
        m = QMenu(self)
        m.addAction("Rename…", lambda: self.rename(cid))
        m.addAction("Adjust today's time…", lambda: self.adjust(cid))
        colors = m.addMenu("Color")
        for col in CLASS_COLORS:
            pm = QPixmap(14, 14)
            pm.fill(Qt.transparent)
            p = QPainter(pm)
            p.setRenderHint(QPainter.Antialiasing)
            paint_orb(p, QRectF(1, 1, 12, 12), QColor(col), self.theme_name == "aero")
            p.end()
            act = QAction(QIcon(pm), "✓" if col == cls["color"] else " ", colors)
            act.triggered.connect(lambda _=False, col=col: self.recolor(cid, col))
            colors.addAction(act)
        m.addSeparator()
        m.addAction("Reset today", lambda: self.reset_today(cid))
        m.addAction("Delete class…", lambda: self.delete(cid))
        m.exec(anchor.mapToGlobal(anchor.rect().bottomLeft()))

    def show_app_menu(self, anchor):
        m = QMenu(self)
        m.addAction("New semester…", self.new_semester)
        restore = m.addAction("Restore a past semester…", self.restore_semester)
        restore.setEnabled(bool(self.store.archives()))
        m.addSeparator()
        m.addAction("Open saved data folder", lambda: os.startfile(app_dir()))
        m.exec(anchor.mapToGlobal(anchor.rect().bottomLeft()))

    def new_semester(self):
        if not self.store.classes and not self.store.data["log"]:
            QMessageBox.information(self, "New semester", "The app is already empty.")
            return
        label, ok = QInputDialog.getText(
            self, "New semester",
            "This saves all your current classes and time to the\n"
            "\"past semesters\" folder, then starts the app empty.\n\n"
            "Name for the semester you're finishing:",
            text=f"Semester ending {datetime.now():%b %Y}")
        if not ok:
            return
        path = self.store.archive(label)
        self.view_day = None
        self.rebuild()
        QMessageBox.information(self, "New semester",
                                f"Saved as \"{path.stem}\".\nYou can bring it back from ⋯ → Restore a past semester.")

    def restore_semester(self):
        archives = self.store.archives()
        names = [p.stem for p in archives]
        name, ok = QInputDialog.getItem(self, "Restore a past semester",
                                        "Semester to restore:", names, 0, False)
        if not ok:
            return
        note = ("\n\nYour current classes will be saved to \"past semesters\" first."
                if self.store.classes else "")
        if QMessageBox.question(self, "Restore a past semester",
                                f"Restore \"{name}\"?{note}") != QMessageBox.Yes:
            return
        self.store.restore(archives[names.index(name)])
        self.view_day = None
        self.rebuild()

    def rename(self, cid):
        cls = self.store.get(cid)
        name, ok = QInputDialog.getText(self, "Rename class", "New name:", text=cls["name"])
        if ok and name.strip():
            cls["name"] = name.strip()
            self.store.save()
            self.rebuild()

    def recolor(self, cid, color):
        self.store.get(cid)["color"] = color
        self.store.save()
        self.rebuild()

    def adjust(self, cid):
        cls = self.store.get(cid)
        mins, ok = QInputDialog.getInt(
            self, "Adjust time",
            f"Minutes to add to today's time for {cls['name']}\n(use a negative number to subtract):",
            15, -1440, 1440, 5)
        if ok and mins:
            self.store.tick()
            self.store.add_seconds(cid, mins * 60)
            self.store.save()
            self.refresh()

    def reset_today(self, cid):
        cls = self.store.get(cid)
        if QMessageBox.question(self, "Reset today",
                                f"Reset today's time for {cls['name']} to zero?") == QMessageBox.Yes:
            self.store.tick()
            self.store.data["log"].get(day_key(), {}).pop(cid, None)
            self.store.save()
            self.refresh()

    def delete(self, cid):
        cls = self.store.get(cid)
        if QMessageBox.question(self, "Delete class",
                                f"Delete {cls['name']} and all of its recorded time?") == QMessageBox.Yes:
            self.store.delete_class(cid)
            self.rebuild()

    def closeEvent(self, e):
        self.store.stop_all()
        super().closeEvent(e)


def make_icon():
    pm = QPixmap(256, 256)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    # crown button
    p.setPen(Qt.NoPen)
    p.setBrush(QColor("#1a8fd6"))
    p.drawRoundedRect(QRectF(108, 10, 40, 30), 8, 8)
    paint_orb(p, QRectF(20, 32, 216, 216), QColor("#1ea3ea"), True)
    p.setBrush(QColor(255, 255, 255, 235))
    p.drawEllipse(QRectF(52, 64, 152, 152))
    pen = QPen(QColor("#0b5d92"), 14, Qt.SolidLine, Qt.RoundCap)
    p.setPen(pen)
    p.drawLine(QPointF(128, 140), QPointF(128, 88))
    p.setPen(QPen(QColor("#3fbf2a"), 14, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(QPointF(128, 140), QPointF(166, 160))
    p.setPen(Qt.NoPen)
    p.setBrush(QColor("#0b5d92"))
    p.drawEllipse(QPointF(128, 140), 10, 10)
    p.end()
    return QIcon(pm)


def main():
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("StudyTimer.App")
        except Exception:
            pass
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    w = MainWindow()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
