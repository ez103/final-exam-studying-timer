"""Themes for Study Timer: stylesheets, chart colors and painted background scenes."""
import math
import random

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen,
                           QPolygonF, QRadialGradient, QTransform)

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


# ============================================================================ theme table
# Colors used by the custom-painted widgets (charts, bars, dots). Stylesheets are below.

THEME_ORDER = ["modern", "aero", "christmas", "synthwave", "surreal", "ut"]

THEME = {
    "modern": dict(label="Modern", font="Segoe UI", text=QColor("#1c1c1e"), muted=QColor("#8a8a8e"),
                   track=QColor("#ececea"), grid=QColor("#efefed"), panel=QColor("#ffffff"),
                   hl=QColor(0, 0, 0, 14), gloss=False, shadow=None),
    "aero": dict(label="Frutiger Aero", font="Trebuchet MS", text=QColor("#0b3553"), muted=QColor("#3d6d8c"),
                 track=QColor(150, 200, 230, 110), grid=QColor(110, 170, 210, 80), panel=QColor(255, 255, 255),
                 hl=QColor(255, 255, 255, 120), gloss=True, shadow=((0, 60, 110, 70), 22, 0, 4)),
    "christmas": dict(label="Christmas", font="Georgia", text=QColor("#3a1f14"), muted=QColor("#8a6a55"),
                      track=QColor(179, 32, 42, 38), grid=QColor(120, 60, 40, 40), panel=QColor("#fffaf2"),
                      hl=QColor(179, 32, 42, 22), gloss=True, shadow=((10, 15, 40, 120), 22, 0, 5)),
    "synthwave": dict(label="Night Drive", font="Bahnschrift", text=QColor("#f3e8ff"), muted=QColor("#a98fd0"),
                      track=QColor(255, 255, 255, 28), grid=QColor(255, 79, 216, 50), panel=QColor("#1b0b33"),
                      hl=QColor(45, 226, 255, 30), gloss=False, shadow=((255, 40, 200, 160), 30, 0, 0)),
    "surreal": dict(label="Surrealist", font="Palatino Linotype", text=QColor("#3b2a1a"), muted=QColor("#8a7055"),
                    track=QColor(90, 60, 30, 35), grid=QColor(90, 60, 30, 35), panel=QColor("#f7eedb"),
                    hl=QColor(31, 94, 102, 25), gloss=False, shadow=((50, 30, 10, 110), 18, 14, 10)),
    "ut": dict(label="UT Austin", font="Franklin Gothic Medium", text=QColor("#333f48"), muted=QColor("#7b858e"),
               track=QColor("#efe6de"), grid=QColor("#eee7e0"), panel=QColor("#ffffff"),
               hl=QColor(191, 87, 0, 22), gloss=False, shadow=((0, 0, 0, 70), 18, 0, 3)),
}


def make_qss(c):
    r2 = max(0, c["btn_radius"] - 2)
    return f"""
* {{ font-family: {c['font']}; color: {c['text']}; font-size: 13px; }}
QWidget#root {{ background: transparent; }}
QLabel {{ background: transparent; }}
QFrame#card, QFrame#panel {{ background: {c['card_bg']}; border: {c['card_border']}; border-radius: {c['radius']}px; }}
QFrame#card[running="true"] {{ background: {c['run_bg']}; border: {c['run_border']}; }}
QFrame#header {{ background: {c['header_bg']}; border: {c['header_border']}; border-radius: {c['radius']}px; }}
QLabel#titleLabel {{ font-family: {c['title_font']}; font-size: {c['title_size']}px; font-weight: bold;
    font-style: {c.get('title_style', 'normal')}; color: {c['title']}; }}
QLabel#subtle, QLabel#status {{ color: {c['header_muted']}; font-size: 12px; }}
QLabel#status {{ font-style: italic; }}
QLabel#status[running="true"] {{ color: {c['status_run']}; font-weight: bold; font-style: normal; }}
QLabel#cardSub, QLabel#hint, QLabel#legendTime {{ color: {c['muted']}; font-size: 12px; }}
QLabel#empty {{ font-family: {c['head_font']}; color: {c['empty']}; font-size: 17px; font-weight: bold; }}
QLabel#bigTotal {{ font-family: {c['time_font']}; font-size: 30px; font-weight: bold; color: {c['total']}; }}
QLabel#capLabel {{ font-family: {c['head_font']}; color: {c['cap']}; font-size: 11px; font-weight: bold; }}
QLabel#cardName, QLabel#panelTitle {{ font-family: {c['head_font']}; font-size: 16px; font-weight: bold;
    font-style: {c.get('head_style', 'normal')}; color: {c['heading']}; }}
QLabel#cardTime {{ font-family: {c['time_font']}; font-size: 36px; font-weight: {c['time_weight']}; color: {c['time']}; }}
QLabel#legendPct {{ font-weight: bold; }}
QPushButton {{ background: {c['btn_bg']}; border: 1px solid {c['btn_border']}; border-radius: {c['btn_radius']}px;
    padding: 6px 14px; color: {c['btn_text']}; }}
QPushButton:hover {{ background: {c['btn_hover']}; }}
QPushButton#primaryBtn {{ background: {c['primary_bg']}; border: 1px solid {c['primary_border']}; color: {c['primary_text']};
    font-weight: bold; font-family: {c['head_font']}; font-size: 14px; padding: 7px 18px; }}
QPushButton#primaryBtn:hover {{ background: {c['primary_hover']}; }}
QPushButton#startBtn {{ background: {c['start_bg']}; border: 1px solid {c['start_border']}; color: {c['start_text']};
    font-weight: bold; font-family: {c['head_font']}; font-size: 14px; min-width: 84px; padding: 7px 16px; }}
QPushButton#startBtn:hover {{ background: {c['start_hover']}; }}
QPushButton#startBtn[running="true"] {{ background: {c['pause_bg']}; border-color: {c['pause_border']}; color: {c['pause_text']}; }}
QPushButton#startBtn[running="true"]:hover {{ background: {c['pause_hover']}; }}
QPushButton#iconBtn {{ background: transparent; border: 1px solid transparent; font-size: 16px; padding: 0px 7px; color: {c['muted']}; }}
QPushButton#iconBtn:hover {{ background: {c['icon_hover']}; color: {c['text']}; }}
QPushButton#iconBtn:disabled {{ color: {c['disabled']}; background: transparent; }}
QFrame#header QPushButton#iconBtn {{ color: {c['header_muted']}; }}
QPushButton#linkBtn {{ background: transparent; border: 1px solid transparent; font-family: {c['head_font']};
    font-weight: bold; padding: 4px; color: {c['heading']}; }}
QPushButton#linkBtn:hover {{ background: {c['icon_hover']}; }}
QFrame#seg {{ background: {c['seg_bg']}; border: 1px solid {c['seg_border']}; border-radius: {c['btn_radius']}px; }}
QPushButton#segBtn {{ background: transparent; border: 1px solid transparent; border-radius: {r2}px; padding: 4px 12px; color: {c['muted']}; }}
QPushButton#segBtn:hover {{ color: {c['text']}; }}
QPushButton#segBtn:checked {{ background: {c['segc_bg']}; border: 1px solid {c['segc_border']}; color: {c['segc_text']}; font-weight: bold; }}
QScrollArea {{ background: transparent; border: none; }}
QScrollArea > QWidget > QWidget {{ background: transparent; }}
QScrollBar:vertical {{ width: 10px; background: transparent; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {c['accent']}; border-radius: 4px; min-height: 30px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
QMenu {{ background: {c['menu_bg']}; border: 1px solid {c['menu_border']}; padding: 4px; }}
QMenu::item {{ padding: 6px 22px 6px 12px; }}
QMenu::item:selected {{ background: {c['menu_sel']}; color: {c['menu_sel_text']}; }}
QMenu::item:disabled {{ color: {c['disabled']}; }}
QMenu::separator {{ height: 1px; background: {c['menu_border']}; margin: 4px 6px; }}
QDialog, QMessageBox, QInputDialog {{ background: {c['dialog_bg']}; }}
QLineEdit, QSpinBox, QComboBox {{ border: 1px solid {c['input_border']}; padding: 4px 6px; background: {c['input_bg']};
    color: {c['text']}; selection-background-color: {c['accent']}; }}
QComboBox QAbstractItemView {{ background: {c['input_bg']}; color: {c['text']}; selection-background-color: {c['menu_sel']}; }}
QToolTip {{ background: {c['dialog_bg']}; color: {c['text']}; border: 1px solid {c['menu_border']}; padding: 3px 6px; }}
"""


_xmas_red = gloss("#ff9a9a", "#e2343e", "#c21d27", "#e5474f")
_xmas_red_h = gloss("#ffb3b3", "#ec4a53", "#d0252f", "#f0626a")
_xmas_green = gloss("#a6e8b0", "#30a94b", "#1d8a37", "#3fbb58")
_xmas_green_h = gloss("#bdf0c5", "#3bbb57", "#239a40", "#55cc6c")

PALETTES = {
    "christmas": dict(
        font='"Segoe UI"', head_font='"Georgia"', title_font='"Segoe Script", "Georgia"', time_font='"Georgia"',
        text="#3a1f14", muted="#8a6a55",
        card_bg="qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(255,252,246,238), stop:1 rgba(255,240,226,222))",
        card_border="2px solid #b3202a", radius=14,
        run_bg="qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(255,255,252,250), stop:1 rgba(236,250,238,240))",
        run_border="3px solid #1f7a3a",
        header_bg="qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(255,252,246,238), stop:1 rgba(255,240,226,222))",
        header_border="2px solid #1f7a3a",
        title="#b3202a", title_size=30, total="#1f7a3a", cap="#b3202a", header_muted="#7a5a48", status_run="#1f7a3a",
        heading="#b3202a", time="#2a1810", time_weight="bold", empty="#ffffff",
        btn_bg="#fff8ee", btn_hover="#ffeeda", btn_border="#c9a88a", btn_text="#3a1f14", btn_radius=12,
        primary_bg=_xmas_red, primary_hover=_xmas_red_h, primary_border="#8e1219", primary_text="#ffffff",
        start_bg=_xmas_green, start_hover=_xmas_green_h, start_border="#145c26", start_text="#ffffff",
        pause_bg=_xmas_red, pause_hover=_xmas_red_h, pause_border="#8e1219", pause_text="#ffffff",
        icon_hover="rgba(179,32,42,30)", disabled="#d8c6b6",
        seg_bg="rgba(179,32,42,16)", seg_border="rgba(179,32,42,60)",
        segc_bg=_xmas_red, segc_border="#8e1219", segc_text="#ffffff",
        menu_bg="#fffaf2", menu_border="#b3202a", menu_sel="#f6dcd6", menu_sel_text="#3a1f14",
        dialog_bg="#fffaf2", input_bg="#ffffff", input_border="#c9a88a", accent="#b3202a"),
    "synthwave": dict(
        font='"Bahnschrift"', head_font='"Bahnschrift SemiBold", "Bahnschrift"', title_font='"Bahnschrift SemiBold", "Bahnschrift"',
        time_font='"Bahnschrift"', text="#f3e8ff", muted="#a98fd0",
        card_bg="rgba(20,4,42,205)", card_border="1px solid rgba(255,79,216,190)", radius=4,
        run_bg="rgba(24,6,54,228)", run_border="2px solid #2de2ff",
        header_bg="qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(24,4,50,215), stop:1 rgba(58,10,82,205))",
        header_border="1px solid rgba(45,226,255,190)",
        title="#ff4fd8", title_size=30, total="#2de2ff", cap="#ff9a3c", header_muted="#c3a6ea", status_run="#2de2ff",
        heading="#ff7ae0", time="#2de2ff", time_weight="normal", empty="#ff9be9",
        btn_bg="rgba(255,255,255,14)", btn_hover="rgba(255,79,216,50)", btn_border="rgba(255,79,216,160)",
        btn_text="#f3e8ff", btn_radius=3,
        primary_bg="qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ff2fb4, stop:1 #ff8a2f)",
        primary_hover="qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ff5cc6, stop:1 #ffa45c)",
        primary_border="#ffb0e8", primary_text="#ffffff",
        start_bg="rgba(45,226,255,30)", start_hover="rgba(45,226,255,75)", start_border="#2de2ff", start_text="#2de2ff",
        pause_bg="rgba(255,79,216,45)", pause_hover="rgba(255,79,216,90)", pause_border="#ff4fd8", pause_text="#ffb3ef",
        icon_hover="rgba(255,255,255,25)", disabled="#5a4580",
        seg_bg="rgba(255,255,255,10)", seg_border="rgba(255,79,216,100)",
        segc_bg="qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ff2fb4, stop:1 #ff8a2f)", segc_border="#ffb0e8",
        segc_text="#ffffff",
        menu_bg="#1b0b33", menu_border="#ff4fd8", menu_sel="#3a1466", menu_sel_text="#ffffff",
        dialog_bg="#1b0b33", input_bg="#12062a", input_border="#7a3fbf", accent="#ff4fd8"),
    "surreal": dict(
        font='"Palatino Linotype", "Georgia"', head_font='"Palatino Linotype", "Georgia"',
        title_font='"Palatino Linotype", "Georgia"', title_style="italic", head_style="italic",
        time_font='"Palatino Linotype", "Georgia"', text="#3b2a1a", muted="#7f6549",
        card_bg="qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(250,242,222,222), stop:1 rgba(236,220,186,212))",
        card_border="1px solid #6b4f2e", radius=2,
        run_bg="qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(255,249,232,245), stop:1 rgba(226,238,230,235))",
        run_border="2px solid #1f5e66",
        header_bg="qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(250,242,222,222), stop:1 rgba(236,220,186,212))",
        header_border="1px solid #6b4f2e",
        title="#1f3f66", title_size=32, total="#1f5e66", cap="#a0522d", header_muted="#7a6045", status_run="#1f5e66",
        heading="#5a2e14", time="#3b2a1a", time_weight="normal", empty="#3b2a1a",
        btn_bg="rgba(255,250,235,210)", btn_hover="#f3e6c8", btn_border="#6b4f2e", btn_text="#3b2a1a", btn_radius=2,
        primary_bg="#1f5e66", primary_hover="#2a7782", primary_border="#123c42", primary_text="#fdf6e3",
        start_bg="#1f5e66", start_hover="#2a7782", start_border="#123c42", start_text="#fdf6e3",
        pause_bg="#a0522d", pause_hover="#b5643a", pause_border="#6e3518", pause_text="#fdf6e3",
        icon_hover="rgba(107,79,46,28)", disabled="#cdbb98",
        seg_bg="rgba(107,79,46,15)", seg_border="rgba(107,79,46,70)",
        segc_bg="#1f5e66", segc_border="#123c42", segc_text="#fdf6e3",
        menu_bg="#f7eedb", menu_border="#6b4f2e", menu_sel="#e8d8b4", menu_sel_text="#3b2a1a",
        dialog_bg="#f7eedb", input_bg="#fffaf0", input_border="#6b4f2e", accent="#1f5e66"),
    "ut": dict(
        font='"Segoe UI"', head_font='"Franklin Gothic Medium", "Arial"', title_font='"Franklin Gothic Medium", "Arial"',
        time_font='"Franklin Gothic Medium", "Arial"', text="#333f48", muted="#7b858e",
        card_bg="rgba(255,255,255,226)", card_border="1px solid rgba(191,87,0,70)", radius=6,
        run_bg="rgba(255,255,255,246)", run_border="2px solid #bf5700",
        header_bg="qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(204,98,12,240), stop:1 rgba(170,76,0,235))",
        header_border="1px solid #8c3f00",
        title="#ffffff", title_size=30, total="#ffffff", cap="#ffd9b8", header_muted="#ffe2c9", status_run="#ffffff",
        heading="#bf5700", time="#333f48", time_weight="normal", empty="#ffffff",
        btn_bg="#ffffff", btn_hover="#fbf1e9", btn_border="#d9c7b8", btn_text="#333f48", btn_radius=4,
        primary_bg="#ffffff", primary_hover="#fbe9dc", primary_border="#ffffff", primary_text="#bf5700",
        start_bg="#bf5700", start_hover="#d1660f", start_border="#9c4700", start_text="#ffffff",
        pause_bg="#333f48", pause_hover="#46545f", pause_border="#222b31", pause_text="#ffffff",
        icon_hover="rgba(191,87,0,24)", disabled="#d8cfc7",
        seg_bg="#f4ece5", seg_border="#e6d8cc", segc_bg="#bf5700", segc_border="#9c4700", segc_text="#ffffff",
        menu_bg="#ffffff", menu_border="#bf5700", menu_sel="#fbe9dc", menu_sel_text="#333f48",
        dialog_bg="#ffffff", input_bg="#ffffff", input_border="#d9c7b8", accent="#bf5700"),
}


def qss_for(name):
    if name == "modern":
        return QSS_MODERN
    if name == "aero":
        return QSS_AERO
    return make_qss(PALETTES[name])


# ============================================================================ painting helpers

def C(x, a=None):
    c = QColor(x)
    if a is not None:
        c.setAlpha(a)
    return c


def P(x, y):
    return QPointF(x, y)


def rpen(color, width, cap=Qt.RoundCap):
    return QPen(color, width, Qt.SolidLine, cap, Qt.RoundJoin)


def paint_orb(p: QPainter, rect: QRectF, color: QColor, glossy: bool):
    if not glossy:
        p.setPen(Qt.NoPen)
        p.setBrush(color)
        p.drawEllipse(rect)
        return
    g = QRadialGradient(rect.center() + P(-rect.width() * 0.15, -rect.height() * 0.2), rect.width() * 0.65)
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


def star_path(cx, cy, r_out, r_in, n=5):
    path = QPainterPath()
    for i in range(n * 2):
        r = r_out if i % 2 == 0 else r_in
        a = -math.pi / 2 + i * math.pi / n
        pt = P(cx + r * math.cos(a), cy + r * math.sin(a))
        path.moveTo(pt) if i == 0 else path.lineTo(pt)
    path.closeSubpath()
    return path


def vgrad(y0, y1, *stops):
    g = QLinearGradient(0, y0, 0, y1)
    for pos, col in stops:
        g.setColorAt(pos, C(col) if not isinstance(col, QColor) else col)
    return g


def glow(p, center, radius, color, alpha):
    g = QRadialGradient(center, radius)
    g.setColorAt(0, C(color, alpha))
    g.setColorAt(1, C(color, 0))
    p.setPen(Qt.NoPen)
    p.setBrush(g)
    p.drawEllipse(center, radius, radius)


def stars(p, rng, w, h_max, n, alpha=(90, 230), size=(0.6, 1.8)):
    p.setPen(Qt.NoPen)
    for _ in range(n):
        r = rng.uniform(*size)
        p.setBrush(C("#ffffff", rng.randint(*alpha)))
        p.drawEllipse(P(rng.random() * w, rng.random() * h_max), r, r)


# ============================================================================ backgrounds

def paint_background(name, p, w, h):
    p.setRenderHint(QPainter.Antialiasing)
    {"modern": _modern, "aero": _aero, "christmas": _christmas, "synthwave": _synthwave,
     "surreal": _surreal, "ut": _ut}.get(name, _modern)(p, w, h)


def _modern(p, w, h):
    p.fillRect(QRectF(0, 0, w, h), C("#f5f5f3"))


# ---------------------------------------------------------------- Frutiger Aero

def _aero(p, w, h):
    p.fillRect(QRectF(0, 0, w, h), vgrad(0, h, (0, "#1683cf"), (0.4, "#5cc0f2"), (0.72, "#c4ecfc"), (1, "#effbff")))
    g = QRadialGradient(P(w * 0.85, -h * 0.05), max(w, h) * 0.6)
    g.setColorAt(0, QColor(255, 255, 255, 190))
    g.setColorAt(1, QColor(255, 255, 255, 0))
    p.fillRect(QRectF(0, 0, w, h), g)

    p.setBrush(Qt.NoBrush)
    for alpha, width, off in [(45, 70, 0.0), (35, 28, 0.06), (60, 6, 0.11), (40, 3, 0.15)]:
        path = QPainterPath()
        path.moveTo(-50, h * (0.62 + off))
        path.cubicTo(w * 0.3, h * (0.38 + off), w * 0.65, h * (0.85 + off), w + 50, h * (0.48 + off))
        p.setPen(rpen(QColor(255, 255, 255, alpha), width))
        p.drawPath(path)

    back = QPainterPath()
    back.moveTo(0, h * 0.88)
    back.cubicTo(w * 0.25, h * 0.80, w * 0.55, h * 0.84, w, h * 0.80)
    back.lineTo(w, h)
    back.lineTo(0, h)
    back.closeSubpath()
    p.setPen(Qt.NoPen)
    p.setBrush(vgrad(h * 0.8, h, (0, "#bdf08a"), (1, "#58b83a")))
    p.drawPath(back)

    edge = QPainterPath()
    edge.moveTo(0, h * 0.90)
    edge.cubicTo(w * 0.35, h * 0.97, w * 0.6, h * 0.84, w, h * 0.92)
    front = QPainterPath(edge)
    front.lineTo(w, h)
    front.lineTo(0, h)
    front.closeSubpath()
    p.setBrush(vgrad(h * 0.86, h, (0, "#8fdc4f"), (0.5, "#4fb52c"), (1, "#2a8a22")))
    p.drawPath(front)
    p.setBrush(Qt.NoBrush)
    p.setPen(QPen(QColor(255, 255, 255, 150), 2))
    p.drawPath(edge)

    rng = random.Random(11)
    for _ in range(28):
        bx, by, rad, a = rng.random(), rng.uniform(0.05, 0.9), rng.uniform(10, 60), rng.uniform(0.35, 1.0)
        c = P(bx * w, by * h)
        g = QRadialGradient(c, rad)
        g.setColorAt(0, QColor(255, 255, 255, int(8 * a)))
        g.setColorAt(0.75, QColor(255, 255, 255, int(35 * a)))
        g.setColorAt(1, QColor(255, 255, 255, int(110 * a)))
        p.setBrush(g)
        p.setPen(QPen(QColor(255, 255, 255, int(150 * a)), 1))
        p.drawEllipse(c, rad, rad)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 255, 255, int(170 * a)))
        p.drawEllipse(c + P(-rad * 0.38, -rad * 0.42), rad * 0.28, rad * 0.16)


# ---------------------------------------------------------------- Christmas

def _christmas(p, w, h):
    rng = random.Random(5)
    p.fillRect(QRectF(0, 0, w, h), vgrad(0, h, (0, "#071331"), (0.5, "#1a3466"), (0.8, "#3f6aa6"), (1, "#6d93c7")))
    stars(p, rng, w, h * 0.75, 150)

    u = min(h * 0.24, w * 0.14)
    # big low moon with Santa's sleigh crossing it
    mc, mr = P(w * 0.47, h * 0.64), u * 0.42
    glow(p, mc, mr * 3, "#fff6d5", 110)
    g = QRadialGradient(mc + P(-mr * 0.3, -mr * 0.3), mr * 1.3)
    g.setColorAt(0, C("#fffbe8"))
    g.setColorAt(1, C("#f3e3a8"))
    p.setBrush(g)
    p.drawEllipse(mc, mr, mr)
    p.setBrush(C("#e6d394", 120))
    for dx, dy, rr in [(-0.35, -0.2, 0.16), (0.25, 0.3, 0.12), (0.1, -0.45, 0.08), (-0.1, 0.45, 0.07)]:
        p.drawEllipse(mc + P(dx * mr, dy * mr), rr * mr, rr * mr)
    _sleigh(p, mc, mr)

    # snowy hills
    ground = h * 0.84
    back = QPainterPath()
    back.moveTo(0, ground - h * 0.03)
    back.cubicTo(w * 0.3, ground - h * 0.09, w * 0.6, ground + h * 0.01, w, ground - h * 0.06)
    back.lineTo(w, h)
    back.lineTo(0, h)
    back.closeSubpath()
    p.setPen(Qt.NoPen)
    p.setBrush(vgrad(ground - h * 0.09, h, (0, "#e3eefa"), (1, "#a9c1e0")))
    p.drawPath(back)
    front = QPainterPath()
    front.moveTo(0, ground + h * 0.035)
    front.cubicTo(w * 0.25, ground - h * 0.01, w * 0.55, ground + h * 0.06, w, ground + h * 0.02)
    front.lineTo(w, h)
    front.lineTo(0, h)
    front.closeSubpath()
    p.setBrush(vgrad(ground, h, (0, "#ffffff"), (1, "#d3e2f4")))
    p.drawPath(front)

    base = h * 0.95
    for x, s in [(0.07, 1.0), (0.18, 0.7), (0.345, 0.75), (0.58, 0.6)]:  # snow mounds under things
        p.setPen(Qt.NoPen)
        p.setBrush(C("#ffffff"))
        p.drawEllipse(P(w * x, base), u * 0.45 * s, u * 0.07)
    _tree(p, w * 0.07, base, u * 1.55)
    _snowman(p, w * 0.18, base, u * 1.0)
    _candy_cane(p, w * 0.255, base, u * 0.62)
    _ginger_house(p, w * 0.345, base, u * 0.85)
    _cookies(p, w * 0.445, base, u * 0.42)
    _ginger_man(p, w * 0.505, base, u * 0.5)
    _santa(p, w * 0.585, base, u * 0.95)
    _candy_cane(p, w * 0.655, base, u * 0.55, flip=True)

    # falling snow
    p.setPen(Qt.NoPen)
    for _ in range(240):
        r = rng.uniform(1, 3.4)
        p.setBrush(C("#ffffff", rng.randint(110, 230)))
        p.drawEllipse(P(rng.random() * w, rng.random() * h), r, r)


def _sleigh(p, mc, mr):
    col = C("#1b2440", 235)
    s = mr * 0.16
    sx, sy = mc.x() + mr * 0.5, mc.y() + mr * 0.15
    p.setPen(Qt.NoPen)
    p.setBrush(col)
    p.drawEllipse(P(sx + 0.8 * s, sy - 1.1 * s), 0.55 * s, 0.5 * s)            # sack
    p.drawEllipse(P(sx, sy - 1.15 * s), 0.45 * s, 0.5 * s)                      # santa body
    p.drawEllipse(P(sx - 0.05 * s, sy - 1.8 * s), 0.27 * s, 0.27 * s)          # head
    hat = QPainterPath()
    hat.moveTo(sx - 0.3 * s, sy - 1.95 * s)
    hat.lineTo(sx + 0.25 * s, sy - 1.95 * s)
    hat.lineTo(sx + 0.55 * s, sy - 2.35 * s)
    hat.closeSubpath()
    p.drawPath(hat)
    body = QPainterPath()
    body.moveTo(sx - 1.3 * s, sy - 0.9 * s)
    body.lineTo(sx + 1.2 * s, sy - 0.9 * s)
    body.quadTo(sx + 1.7 * s, sy - 1.6 * s, sx + 1.4 * s, sy - 1.9 * s)
    body.quadTo(sx + 1.9 * s, sy - 1.5 * s, sx + 1.5 * s, sy - 0.1 * s)
    body.lineTo(sx - 1.0 * s, sy - 0.1 * s)
    body.quadTo(sx - 1.4 * s, sy - 0.3 * s, sx - 1.3 * s, sy - 0.9 * s)
    p.drawPath(body)
    runner = QPainterPath()
    runner.moveTo(sx + 1.5 * s, sy + 0.25 * s)
    runner.lineTo(sx - 1.4 * s, sy + 0.25 * s)
    runner.quadTo(sx - 2.0 * s, sy + 0.25 * s, sx - 1.9 * s, sy - 0.3 * s)
    p.setBrush(Qt.NoBrush)
    p.setPen(rpen(col, 0.16 * s))
    p.drawPath(runner)
    for dx in (-0.8, 0.9):
        p.drawLine(P(sx + dx * s, sy - 0.1 * s), P(sx + dx * s, sy + 0.25 * s))
    prev = P(sx - 0.4 * s, sy - 1.2 * s)
    for i in range(4):
        rx, ry = sx - 3.0 * s - i * 1.95 * s, sy - 0.9 * s - i * 0.75 * s
        p.setPen(rpen(col, 0.06 * s))
        p.drawLine(prev, P(rx - 0.6 * s, ry - 0.2 * s))
        p.setPen(Qt.NoPen)
        p.setBrush(col)
        p.drawEllipse(P(rx, ry), 0.72 * s, 0.3 * s)
        p.drawEllipse(P(rx - 1.0 * s, ry - 0.62 * s), 0.27 * s, 0.15 * s)
        p.setPen(rpen(col, 0.24 * s))
        p.drawLine(P(rx - 0.5 * s, ry - 0.1 * s), P(rx - 0.85 * s, ry - 0.55 * s))
        p.setPen(rpen(col, 0.1 * s))
        p.drawLine(P(rx - 0.45 * s, ry + 0.15 * s), P(rx - 0.95 * s, ry + 0.5 * s))
        p.drawLine(P(rx - 0.3 * s, ry + 0.2 * s), P(rx - 0.6 * s, ry + 0.65 * s))
        p.drawLine(P(rx + 0.45 * s, ry + 0.15 * s), P(rx + 0.95 * s, ry + 0.45 * s))
        p.drawLine(P(rx + 0.35 * s, ry + 0.2 * s), P(rx + 0.7 * s, ry + 0.6 * s))
        p.setPen(rpen(col, 0.06 * s))
        hx, hy = rx - 0.95 * s, ry - 0.75 * s
        p.drawLine(P(hx, hy), P(hx + 0.1 * s, hy - 0.45 * s))
        p.drawLine(P(hx + 0.05 * s, hy - 0.25 * s), P(hx + 0.3 * s, hy - 0.35 * s))
        p.drawLine(P(hx + 0.08 * s, hy - 0.42 * s), P(hx - 0.15 * s, hy - 0.55 * s))
        prev = P(rx + 0.6 * s, ry - 0.1 * s)


def _tree(p, cx, base, H):
    p.setPen(Qt.NoPen)
    p.setBrush(C("#6b3e1f"))
    p.drawRect(QRectF(cx - H * 0.05, base - H * 0.12, H * 0.1, H * 0.12))
    tiers = [(0.08, 0.55, 0.40), (0.32, 0.78, 0.31), (0.55, 1.0, 0.22)]
    for b, t, hw in tiers:
        path = QPainterPath()
        path.moveTo(cx, base - H * t)
        path.lineTo(cx + H * hw, base - H * b)
        path.quadTo(cx, base - H * b + H * 0.06, cx - H * hw, base - H * b)
        path.closeSubpath()
        g = QLinearGradient(cx - H * hw, 0, cx + H * hw, 0)
        g.setColorAt(0, C("#1f7a3a"))
        g.setColorAt(0.45, C("#2e9a4a"))
        g.setColorAt(1, C("#125426"))
        p.setPen(Qt.NoPen)
        p.setBrush(g)
        p.drawPath(path)
        snow = QPainterPath()
        snow.moveTo(cx + H * hw, base - H * b)
        snow.quadTo(cx, base - H * b + H * 0.06, cx - H * hw, base - H * b)
        p.setBrush(Qt.NoBrush)
        p.setPen(rpen(C("#ffffff", 220), H * 0.02))
        p.drawPath(snow)
        gar = QPainterPath()
        y_hi, y_lo = base - H * (b + (t - b) * 0.55), base - H * (b + (t - b) * 0.2)
        gar.moveTo(cx - H * hw * 0.42, y_hi)
        gar.quadTo(cx, y_lo + H * 0.02, cx + H * hw * 0.72, y_lo - H * 0.03)
        p.setPen(rpen(C("#f5c542"), H * 0.012))
        p.drawPath(gar)
    for (dx, f), col in zip([(-0.25, 0.12), (0.2, 0.16), (0.0, 0.26), (-0.15, 0.38), (0.17, 0.42),
                             (0.05, 0.6), (-0.08, 0.7), (0.07, 0.82), (-0.02, 0.48), (0.28, 0.1)],
                            ["#e53935", "#fbc02d", "#1e88e5", "#e53935", "#c0c0d0", "#fbc02d", "#e53935",
                             "#1e88e5", "#8e24aa", "#fbc02d"]):
        r = H * 0.03
        paint_orb(p, QRectF(cx + dx * H - r, base - f * H - r, 2 * r, 2 * r), C(col), True)
    top = P(cx, base - H * 1.03)
    glow(p, top, H * 0.16, "#fff3a0", 150)
    sg = QLinearGradient(top.x(), top.y() - H * 0.07, top.x(), top.y() + H * 0.07)
    sg.setColorAt(0, C("#fff7b0"))
    sg.setColorAt(1, C("#f2a900"))
    p.setPen(QPen(C("#c88a00"), 1))
    p.setBrush(sg)
    p.drawPath(star_path(top.x(), top.y(), H * 0.075, H * 0.032))


def _snowman(p, cx, base, S):
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(60, 90, 140, 50))
    p.drawEllipse(P(cx + S * 0.05, base), S * 0.25, S * 0.04)
    for cyf, rf in [(0.2, 0.19), (0.52, 0.145), (0.77, 0.105)]:
        c, r = P(cx, base - S * cyf), S * rf
        g = QRadialGradient(c - P(r * 0.3, r * 0.35), r * 1.35)
        g.setColorAt(0, C("#ffffff"))
        g.setColorAt(0.7, C("#eef4fb"))
        g.setColorAt(1, C("#b4c7e0"))
        p.setBrush(g)
        p.setPen(QPen(C("#9fb4d1"), 1))
        p.drawEllipse(c, r, r)
    hc, hr = P(cx, base - S * 0.77), S * 0.105
    # stick arms
    p.setPen(rpen(C("#5a3a1e"), S * 0.018))
    p.drawLine(P(cx - S * 0.12, base - S * 0.55), P(cx - S * 0.36, base - S * 0.70))
    p.drawLine(P(cx - S * 0.29, base - S * 0.655), P(cx - S * 0.33, base - S * 0.74))
    p.drawLine(P(cx + S * 0.12, base - S * 0.55), P(cx + S * 0.35, base - S * 0.45))
    p.drawLine(P(cx + S * 0.28, base - S * 0.48), P(cx + S * 0.33, base - S * 0.40))
    # scarf
    p.setPen(Qt.NoPen)
    p.setBrush(C("#c62828"))
    p.drawRoundedRect(QRectF(cx - hr * 1.05, hc.y() + hr * 0.72, hr * 2.1, hr * 0.42), hr * 0.2, hr * 0.2)
    p.drawRoundedRect(QRectF(cx + hr * 0.3, hc.y() + hr * 0.9, hr * 0.42, hr * 1.15), hr * 0.15, hr * 0.15)
    p.setBrush(C("#2e7d32"))
    for i in range(3):
        p.drawRect(QRectF(cx + hr * 0.3, hc.y() + hr * (1.3 + i * 0.25), hr * 0.42, hr * 0.1))
    # face
    p.setBrush(C("#1a1a1a"))
    for dx in (-0.35, 0.35):
        p.drawEllipse(hc + P(dx * hr, -0.18 * hr), hr * 0.1, hr * 0.1)
    for i in range(-2, 3):
        p.drawEllipse(hc + P(i * 0.17 * hr, 0.42 * hr - abs(i) * 0.06 * hr), hr * 0.055, hr * 0.055)
    for dy in (0.42, 0.52, 0.62):
        p.drawEllipse(P(cx, base - S * dy), S * 0.016, S * 0.016)
    nose = QPainterPath()
    nose.moveTo(hc.x(), hc.y() - 0.06 * hr)
    nose.lineTo(hc.x(), hc.y() + 0.18 * hr)
    nose.lineTo(hc.x() + hr * 0.95, hc.y() + 0.1 * hr)
    nose.closeSubpath()
    p.setBrush(C("#f57c00"))
    p.drawPath(nose)
    # top hat
    p.setBrush(C("#1a1a1a"))
    p.drawRect(QRectF(cx - hr * 1.0, hc.y() - hr * 0.95, hr * 2.0, hr * 0.2))
    p.drawRect(QRectF(cx - hr * 0.65, hc.y() - hr * 1.9, hr * 1.3, hr * 1.0))
    p.setBrush(C("#c62828"))
    p.drawRect(QRectF(cx - hr * 0.65, hc.y() - hr * 1.1, hr * 1.3, hr * 0.18))


def _candy_cane(p, x, base, H, flip=False):
    d = -1 if flip else 1
    r = H * 0.14
    top = base - H * 0.75
    path = QPainterPath()
    path.moveTo(x, base)
    path.lineTo(x, top)
    rect = QRectF(x + d * r - r, top - r, 2 * r, 2 * r)
    if d == 1:
        path.arcTo(rect, 180, -180)
    else:
        path.arcTo(rect, 0, 180)
    path.lineTo(x + d * 2 * r, top + r * 0.6)
    wdt = H * 0.09
    p.setBrush(Qt.NoBrush)
    p.setPen(rpen(C("#9b1b22"), wdt + 2))
    p.drawPath(path)
    p.setPen(rpen(C("#ffffff"), wdt))
    p.drawPath(path)
    pen = QPen(C("#d0202a"), wdt, Qt.CustomDashLine, Qt.FlatCap, Qt.RoundJoin)
    pen.setDashPattern([0.55, 0.55])
    p.setPen(pen)
    p.drawPath(path)
    p.setPen(rpen(C("#ffffff", 120), wdt * 0.18))
    p.drawLine(P(x - d * wdt * 0.2, base - H * 0.05), P(x - d * wdt * 0.2, top))


def _ginger_house(p, cx, base, W):
    bh = W * 0.62
    left, top = cx - W / 2, base - bh
    p.setPen(Qt.NoPen)
    p.setBrush(C("#7a3e14"))
    p.drawRect(QRectF(cx + W * 0.2, top - W * 0.42, W * 0.12, W * 0.32))
    p.setBrush(C("#ffffff"))
    p.drawRoundedRect(QRectF(cx + W * 0.185, top - W * 0.45, W * 0.15, W * 0.06), W * 0.03, W * 0.03)
    p.setBrush(vgrad(top, base, (0, "#c98040"), (1, "#9a5a26")))
    p.drawRect(QRectF(left, top, W, bh))
    roof = QPainterPath()
    l, peak, rr = P(left - W * 0.09, top + W * 0.05), P(cx, top - W * 0.5), P(left + W + W * 0.09, top + W * 0.05)
    roof.moveTo(l)
    roof.lineTo(peak)
    roof.lineTo(rr)
    roof.closeSubpath()
    p.setBrush(vgrad(peak.y(), l.y(), (0, "#9c5420"), (1, "#7a3e14")))
    p.drawPath(roof)
    # gumdrops on the roof
    for i, col in enumerate(["#e53935", "#43a047", "#fdd835", "#1e88e5", "#e53935", "#43a047"]):
        t = 0.2 + (i % 3) * 0.25
        a, b = (l, peak) if i < 3 else (rr, peak)
        pt = P(a.x() + (b.x() - a.x()) * t, a.y() + (b.y() - a.y()) * t + W * 0.07)
        paint_orb(p, QRectF(pt.x() - W * 0.03, pt.y() - W * 0.03, W * 0.06, W * 0.06), C(col), True)
    # icing on roof edges with drips
    edge = QPainterPath()
    edge.moveTo(l)
    edge.lineTo(peak)
    edge.lineTo(rr)
    p.setBrush(Qt.NoBrush)
    p.setPen(rpen(C("#ffffff"), W * 0.05))
    p.drawPath(edge)
    p.setPen(Qt.NoPen)
    p.setBrush(C("#ffffff"))
    for a, b in ((l, peak), (rr, peak)):
        for i in range(1, 7):
            t = i / 7
            pt = P(a.x() + (b.x() - a.x()) * t, a.y() + (b.y() - a.y()) * t)
            p.drawEllipse(pt + P(0, W * 0.035), W * 0.018, W * 0.03)
    # door
    door = QPainterPath()
    dw, dh = W * 0.2, W * 0.32
    door.moveTo(cx - dw / 2, base)
    door.lineTo(cx - dw / 2, base - dh + dw / 2)
    door.arcTo(QRectF(cx - dw / 2, base - dh, dw, dw), 180, -180)
    door.lineTo(cx + dw / 2, base)
    door.closeSubpath()
    p.setBrush(C("#5c2c0c"))
    p.setPen(rpen(C("#ffffff"), W * 0.016))
    p.drawPath(door)
    p.setPen(Qt.NoPen)
    p.setBrush(C("#fdd835"))
    p.drawEllipse(P(cx + dw * 0.25, base - dh * 0.4), W * 0.015, W * 0.015)
    # windows
    for wx in (left + W * 0.1, left + W - W * 0.28):
        rect = QRectF(wx, top + bh * 0.18, W * 0.18, W * 0.18)
        g = QRadialGradient(rect.center(), W * 0.14)
        g.setColorAt(0, C("#fff1b0"))
        g.setColorAt(1, C("#f5b942"))
        p.setPen(rpen(C("#ffffff"), W * 0.016))
        p.setBrush(g)
        p.drawRect(rect)
        p.drawLine(P(rect.center().x(), rect.top()), P(rect.center().x(), rect.bottom()))
        p.drawLine(P(rect.left(), rect.center().y()), P(rect.right(), rect.center().y()))
    # candy row along the base
    p.setPen(Qt.NoPen)
    n = 9
    for i in range(n):
        col = ["#e53935", "#ffffff", "#43a047"][i % 3]
        x = left + W * (i + 0.5) / n
        if abs(x - cx) < dw * 0.6:
            continue
        p.setBrush(C(col))
        p.drawEllipse(P(x, base - W * 0.035), W * 0.028, W * 0.028)


def _cookies(p, cx, base, S):
    p.setPen(QPen(C("#7fa6d6"), 1.5))
    p.setBrush(vgrad(base - S * 0.2, base, (0, "#ffffff"), (1, "#dfe9f6")))
    p.drawEllipse(P(cx, base - S * 0.06), S * 0.85, S * 0.15)
    tops = [("#c9894a", "#a86a32"), ("#f6c1d0", "#c98a5a"), ("#d79b5c", "#a86a32")]
    y = base - S * 0.1
    for i, (top_col, side_col) in enumerate(tops):
        rx, ry, th = S * 0.55, S * 0.13, S * 0.09
        c = P(cx + (i - 1) * S * 0.04, y)
        p.setPen(Qt.NoPen)
        p.setBrush(C(side_col))
        p.drawEllipse(c + P(0, th * 0.5), rx, ry)
        p.drawRect(QRectF(c.x() - rx, c.y(), rx * 2, th * 0.5))
        p.setBrush(C(top_col))
        p.drawEllipse(c, rx, ry)
        y -= th
    top_c = P(cx + S * 0.04, y + S * 0.09)
    rng = random.Random(9)
    for _ in range(14):
        a, rr = rng.uniform(0, 2 * math.pi), rng.uniform(0, 0.8)
        pt = top_c + P(math.cos(a) * rr * S * 0.45, math.sin(a) * rr * S * 0.1)
        p.setBrush(C(rng.choice(["#e53935", "#43a047", "#fdd835", "#1e88e5", "#ffffff"])))
        p.drawEllipse(pt, S * 0.025, S * 0.018)


def _ginger_man(p, cx, base, H):
    col = C("#b8732e")
    p.setPen(rpen(col, H * 0.17))
    p.drawLine(P(cx - H * 0.07, base - H * 0.40), P(cx - H * 0.19, base - H * 0.08))
    p.drawLine(P(cx + H * 0.07, base - H * 0.40), P(cx + H * 0.19, base - H * 0.08))
    p.drawLine(P(cx - H * 0.05, base - H * 0.64), P(cx - H * 0.31, base - H * 0.52))
    p.drawLine(P(cx + H * 0.05, base - H * 0.64), P(cx + H * 0.31, base - H * 0.76))
    p.setPen(Qt.NoPen)
    p.setBrush(col)
    p.drawRoundedRect(QRectF(cx - H * 0.15, base - H * 0.72, H * 0.30, H * 0.40), H * 0.12, H * 0.12)
    p.drawEllipse(P(cx, base - H * 0.85), H * 0.15, H * 0.15)
    p.setPen(rpen(C("#ffffff"), H * 0.025))
    for x0, y0, x1, y1 in [(-0.36, -0.58, -0.28, -0.46), (0.28, -0.82, 0.36, -0.70),
                           (-0.27, -0.12, -0.13, -0.06), (0.13, -0.06, 0.27, -0.12)]:
        p.drawLine(P(cx + x0 * H, base + y0 * H), P(cx + x1 * H, base + y1 * H))
    p.setBrush(Qt.NoBrush)
    p.drawArc(QRectF(cx - H * 0.07, base - H * 0.88, H * 0.14, H * 0.1), 200 * 16, 140 * 16)
    p.setPen(Qt.NoPen)
    p.setBrush(C("#3a1f0e"))
    for dx in (-0.05, 0.05):
        p.drawEllipse(P(cx + dx * H, base - H * 0.88), H * 0.02, H * 0.02)
    for i, c in enumerate(["#e53935", "#43a047", "#e53935"]):
        p.setBrush(C(c))
        p.drawEllipse(P(cx, base - H * (0.64 - i * 0.1)), H * 0.03, H * 0.03)


def _santa(p, cx, base, H):
    red = C("#c8102e")
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(60, 90, 140, 50))
    p.drawEllipse(P(cx, base), H * 0.28, H * 0.04)
    p.setBrush(C("#1a1a1a"))
    p.drawRoundedRect(QRectF(cx - H * 0.19, base - H * 0.09, H * 0.17, H * 0.09), H * 0.03, H * 0.03)
    p.drawRoundedRect(QRectF(cx + H * 0.02, base - H * 0.09, H * 0.17, H * 0.09), H * 0.03, H * 0.03)
    p.setBrush(red.darker(115))
    p.drawRect(QRectF(cx - H * 0.15, base - H * 0.28, H * 0.12, H * 0.2))
    p.drawRect(QRectF(cx + H * 0.03, base - H * 0.28, H * 0.12, H * 0.2))
    # arms behind body
    p.setPen(rpen(red, H * 0.1))
    p.drawLine(P(cx - H * 0.17, base - H * 0.6), P(cx - H * 0.31, base - H * 0.42))
    p.drawLine(P(cx + H * 0.17, base - H * 0.6), P(cx + H * 0.32, base - H * 0.8))
    p.setPen(Qt.NoPen)
    for hx, hy in ((-0.31, -0.42), (0.32, -0.8)):
        p.setBrush(C("#ffffff"))
        p.drawEllipse(P(cx + hx * H, base + hy * H), H * 0.055, H * 0.055)
        p.setBrush(C("#1a1a1a"))
        p.drawEllipse(P(cx + hx * H * 1.08, base + hy * H * 1.06), H * 0.045, H * 0.045)
    g = QRadialGradient(P(cx - H * 0.08, base - H * 0.5), H * 0.35)
    g.setColorAt(0, red.lighter(125))
    g.setColorAt(1, red.darker(120))
    p.setBrush(g)
    p.drawRoundedRect(QRectF(cx - H * 0.19, base - H * 0.68, H * 0.38, H * 0.3), H * 0.12, H * 0.12)
    p.drawEllipse(P(cx, base - H * 0.44), H * 0.25, H * 0.2)
    p.setBrush(C("#ffffff"))
    p.drawRoundedRect(QRectF(cx - H * 0.25, base - H * 0.31, H * 0.5, H * 0.07), H * 0.035, H * 0.035)
    p.drawRect(QRectF(cx - H * 0.03, base - H * 0.62, H * 0.06, H * 0.32))
    p.setBrush(C("#1a1a1a"))
    p.drawRect(QRectF(cx - H * 0.245, base - H * 0.45, H * 0.49, H * 0.055))
    p.setBrush(Qt.NoBrush)
    p.setPen(QPen(C("#f2c230"), H * 0.012))
    p.drawRect(QRectF(cx - H * 0.04, base - H * 0.455, H * 0.08, H * 0.065))
    # head
    p.setPen(Qt.NoPen)
    fc = P(cx, base - H * 0.78)
    p.setBrush(C("#f5c6a5"))
    p.drawEllipse(fc, H * 0.11, H * 0.11)
    p.setBrush(C("#ffffff"))
    p.drawEllipse(P(cx, base - H * 0.69), H * 0.14, H * 0.12)
    p.drawEllipse(P(cx, base - H * 0.63), H * 0.09, H * 0.08)
    p.drawEllipse(P(cx - H * 0.045, base - H * 0.745), H * 0.05, H * 0.025)
    p.drawEllipse(P(cx + H * 0.045, base - H * 0.745), H * 0.05, H * 0.025)
    p.setBrush(C("#ff8a80", 110))
    for dx in (-0.065, 0.065):
        p.drawEllipse(P(cx + dx * H, base - H * 0.775), H * 0.022, H * 0.016)
    p.setBrush(C("#e98f7a"))
    p.drawEllipse(P(cx, base - H * 0.77), H * 0.022, H * 0.02)
    p.setBrush(C("#1a1a1a"))
    for dx in (-0.04, 0.04):
        p.drawEllipse(P(cx + dx * H, base - H * 0.805), H * 0.013, H * 0.016)
    hat = QPainterPath()
    hat.moveTo(cx - H * 0.12, base - H * 0.85)
    hat.quadTo(cx - H * 0.02, base - H * 1.08, cx + H * 0.18, base - H * 0.99)
    hat.quadTo(cx + H * 0.08, base - H * 0.95, cx + H * 0.12, base - H * 0.85)
    hat.closeSubpath()
    p.setBrush(red)
    p.drawPath(hat)
    p.setBrush(C("#ffffff"))
    p.drawRoundedRect(QRectF(cx - H * 0.135, base - H * 0.88, H * 0.27, H * 0.06), H * 0.03, H * 0.03)
    p.drawEllipse(P(cx + H * 0.18, base - H * 0.99), H * 0.035, H * 0.035)


# ---------------------------------------------------------------- Night drive (synthwave)

def _synthwave(p, w, h):
    rng = random.Random(8)
    hy, vx = h * 0.64, w * 0.40
    p.fillRect(QRectF(0, 0, w, hy + 1), vgrad(0, hy, (0, "#090021"), (0.45, "#2b0a4f"), (0.78, "#7a1a7a"), (1, "#ff4f9a")))
    stars(p, rng, w, hy * 0.7, 120, alpha=(60, 200))

    # striped sun
    r = h * 0.21
    sc = P(vx, hy - r * 0.32)
    glow(p, sc, r * 2.3, "#ff3fa4", 120)
    sun = QPainterPath()
    sun.addEllipse(sc, r, r)
    for i in range(7):
        y = sc.y() + r * (-0.02 + i * 0.15)
        cut = QPainterPath()
        cut.addRect(QRectF(vx - r - 2, y, 2 * r + 4, r * (0.025 + i * 0.02)))
        sun = sun.subtracted(cut)
    above = QPainterPath()
    above.addRect(QRectF(0, 0, w, hy))
    sun = sun.intersected(above)
    p.setPen(Qt.NoPen)
    p.setBrush(vgrad(sc.y() - r, sc.y() + r * 0.6, (0, "#fff27a"), (0.5, "#ff9e3d"), (1, "#ff2a8a")))
    p.drawPath(sun)

    # wireframe mountains
    for side in (-1, 1):
        pts = [P(vx + side * w * 0.12, hy)]
        x = vx + side * w * 0.12
        while 0 <= x <= w:
            x += side * rng.uniform(w * 0.03, w * 0.07)
            pts.append(P(x, hy - rng.uniform(h * 0.03, h * 0.13)))
        pts.append(P(x, hy))
        path = QPainterPath()
        path.moveTo(pts[0])
        for pt in pts[1:]:
            path.lineTo(pt)
        path.closeSubpath()
        p.setBrush(vgrad(hy - h * 0.13, hy, (0, "#2a0a52"), (1, "#12032b")))
        p.setPen(QPen(C("#ff4fd8", 170), 1.3))
        p.drawPath(path)

    # city skyline
    x = 0.0
    while x < w:
        bw = rng.uniform(w * 0.018, w * 0.045)
        dist = abs(x + bw / 2 - vx) / w
        maxh = h * (0.05 + 0.2 * min(1.0, dist * 2.4))
        bh = rng.uniform(0.35, 1.0) * maxh
        if dist < 0.07:
            bh *= 0.3
        rect = QRectF(x, hy - bh, bw, bh)
        p.setPen(QPen(C("#ff4fd8", 70), 1))
        p.setBrush(C("#12032b"))
        p.drawRect(rect)
        p.setPen(Qt.NoPen)
        wy = rect.top() + 5
        while wy < hy - 5:
            wx = rect.left() + 3
            while wx < rect.right() - 4:
                if rng.random() < 0.22:
                    p.setBrush(C(rng.choice(["#ff4fd8", "#2de2ff", "#ffd36b"]), rng.randint(120, 230)))
                    p.drawRect(QRectF(wx, wy, 2.5, 3))
                wx += 6
            wy += 8
        if rng.random() < 0.2:
            p.setPen(QPen(C("#ff4fd8", 160), 1))
            p.drawLine(P(rect.center().x(), rect.top()), P(rect.center().x(), rect.top() - h * 0.03))
        x += bw + rng.uniform(0, w * 0.006)

    # grid floor
    p.fillRect(QRectF(0, hy, w, h - hy), vgrad(hy, h, (0, "#1a0236"), (1, "#05000f")))
    for width, alpha in ((5, 35), (1.3, 210)):
        pen = QPen(C("#ff2fb4", alpha), width)
        p.setPen(pen)
        for i in range(1, 24):
            t = (i / 24) ** 2.2
            y = hy + (h - hy) * t
            p.drawLine(P(0, y), P(w, y))
        for k in range(-30, 31):
            xb = vx + k * w * 0.075
            p.drawLine(P(vx + (xb - vx) * 0.015, hy), P(xb, h))
    glow(p, P(vx, hy), w * 0.5, "#ff4fd8", 40)
    p.setPen(QPen(C("#ffb3ef"), 2))
    p.drawLine(P(0, hy), P(w, hy))

    # road
    road = QPainterPath()
    road.moveTo(vx - w * 0.006, hy)
    road.lineTo(vx + w * 0.006, hy)
    road.lineTo(vx + w * 0.19, h)
    road.lineTo(vx - w * 0.19, h)
    road.closeSubpath()
    p.setPen(Qt.NoPen)
    p.setBrush(vgrad(hy, h, (0, "#1a0638"), (1, "#0a0118")))
    p.drawPath(road)
    for width, alpha in ((6, 50), (1.8, 240)):
        p.setPen(QPen(C("#2de2ff", alpha), width))
        p.drawLine(P(vx - w * 0.006, hy), P(vx - w * 0.19, h))
        p.drawLine(P(vx + w * 0.006, hy), P(vx + w * 0.19, h))
    p.setPen(Qt.NoPen)
    p.setBrush(C("#ffd36b", 230))
    for i in range(14):
        a, b = (i / 14) ** 2, ((i + 0.45) / 14) ** 2
        y0, y1 = hy + (h - hy) * a, hy + (h - hy) * b
        w0, w1 = 0.5 + 6 * a, 0.5 + 6 * b
        dash = QPolygonF([P(vx - w0, y0), P(vx + w0, y0), P(vx + w1, y1), P(vx - w1, y1)])
        p.drawPolygon(dash)

    for x, base, H, lean in [(w * 0.04, h * 1.02, h * 0.5, 1), (w * 0.12, h * 1.0, h * 0.36, -1),
                             (w * 0.63, h * 1.0, h * 0.34, -1), (w * 0.25, hy + h * 0.03, h * 0.13, 1),
                             (w * 0.55, hy + h * 0.02, h * 0.11, -1)]:
        _palm(p, x, base, H, lean)
    _car(p, vx, h * 0.965, w * 0.15)


def _palm(p, x, base, H, lean=1):
    col = C("#0a0016")
    trunk = QPainterPath()
    trunk.moveTo(x, base)
    top = P(x + lean * H * 0.1, base - H)
    trunk.quadTo(x + lean * H * 0.2, base - H * 0.5, top.x(), top.y())
    p.setBrush(Qt.NoBrush)
    p.setPen(rpen(col, H * 0.045))
    p.drawPath(trunk)
    p.setPen(Qt.NoPen)
    p.setBrush(col)
    for ang in (-170, -145, -115, -80, -50, -20, 10, 170):
        a = math.radians(ang)
        d = P(math.cos(a), math.sin(a))
        L = H * 0.4
        end = top + d * L + P(0, H * 0.12)
        ctrl = top + d * L * 0.5 + P(0, -H * 0.08)
        nrm = P(-d.y(), d.x()) * H * 0.045
        leaf = QPainterPath()
        leaf.moveTo(top)
        leaf.quadTo(ctrl + nrm, end)
        leaf.quadTo(ctrl - nrm, top)
        p.drawPath(leaf)


def _car(p, cx, base, W):
    H = W * 0.42
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(0, 0, 0, 170))
    p.drawEllipse(P(cx, base), W * 0.6, H * 0.12)
    p.setBrush(C("#05000c"))
    p.drawRoundedRect(QRectF(cx - W * 0.47, base - H * 0.26, W * 0.17, H * 0.28), 3, 3)
    p.drawRoundedRect(QRectF(cx + W * 0.30, base - H * 0.26, W * 0.17, H * 0.28), 3, 3)
    cab = QPolygonF([P(cx - W * 0.37, base - H * 0.62), P(cx - W * 0.27, base - H),
                     P(cx + W * 0.27, base - H), P(cx + W * 0.37, base - H * 0.62)])
    p.setBrush(C("#1c0838"))
    p.drawPolygon(cab)
    win = QPolygonF([P(cx - W * 0.31, base - H * 0.66), P(cx - W * 0.24, base - H * 0.94),
                     P(cx + W * 0.24, base - H * 0.94), P(cx + W * 0.31, base - H * 0.66)])
    p.setBrush(vgrad(base - H, base - H * 0.62, (0, "#3a1a6a"), (1, "#a0307e")))
    p.drawPolygon(win)
    p.setBrush(vgrad(base - H * 0.65, base - H * 0.2, (0, "#2e0f52"), (1, "#12042a")))
    p.drawRoundedRect(QRectF(cx - W * 0.5, base - H * 0.65, W, H * 0.45), H * 0.08, H * 0.08)
    p.setPen(QPen(C("#ff4fd8", 200), 1.2))
    p.drawLine(P(cx - W * 0.48, base - H * 0.645), P(cx + W * 0.48, base - H * 0.645))
    bar = QRectF(cx - W * 0.46, base - H * 0.55, W * 0.92, H * 0.08)
    p.setPen(Qt.NoPen)
    for i in range(6, 0, -1):
        p.setBrush(C("#ff1e4d", 22))
        p.drawRoundedRect(bar.adjusted(-i * 3, -i * 2.5, i * 3, i * 2.5), 6, 6)
    g = QLinearGradient(bar.topLeft(), bar.topRight())
    g.setColorAt(0, C("#ff5c7a"))
    g.setColorAt(0.5, C("#c4002e"))
    g.setColorAt(1, C("#ff5c7a"))
    p.setBrush(g)
    p.drawRect(bar)
    plate = QRectF(cx - W * 0.09, base - H * 0.4, W * 0.18, H * 0.12)
    p.setBrush(C("#f0e6ff"))
    p.drawRect(plate)
    f = QFont("Bahnschrift")
    f.setPixelSize(max(6, int(H * 0.09)))
    f.setBold(True)
    p.setFont(f)
    p.setPen(C("#3a0a5a"))
    p.drawText(plate, Qt.AlignCenter, "4.0 GPA")


# ---------------------------------------------------------------- Surrealist

def _surreal(p, w, h):
    rng = random.Random(21)
    hy = h * 0.6
    p.fillRect(QRectF(0, 0, w, hy + 1), vgrad(0, hy, (0, "#1d4e6e"), (0.5, "#6fa6b4"), (0.85, "#e9d6a4"), (1, "#f6e3b0")))
    # pale daytime crescent
    moon = QPainterPath()
    moon.addEllipse(P(w * 0.3, h * 0.26), h * 0.05, h * 0.05)
    bite = QPainterPath()
    bite.addEllipse(P(w * 0.3 + h * 0.022, h * 0.25), h * 0.046, h * 0.046)
    p.setPen(Qt.NoPen)
    p.setBrush(C("#fdf6e3", 200))
    p.drawPath(moon.subtracted(bite))

    for cx, cy, s in [(0.12, 0.3, 1.0), (0.58, 0.2, 1.3), (0.85, 0.36, 0.9), (0.4, 0.45, 0.7)]:
        _cloud(p, w * cx, h * cy, h * 0.05 * s)

    # cliffs
    for pts, col in [([(0, hy - h * 0.09), (w * 0.05, hy - h * 0.1), (w * 0.09, hy - h * 0.06), (w * 0.16, hy - h * 0.05),
                       (w * 0.22, hy - h * 0.015), (w * 0.26, hy)], "#b07a43"),
                     ([(w * 0.62, hy), (w * 0.66, hy - h * 0.12), (w * 0.74, hy - h * 0.13), (w * 0.78, hy - h * 0.08),
                       (w * 0.9, hy - h * 0.09), (w, hy - h * 0.16)], "#a86f3a")]:
        path = QPainterPath()
        path.moveTo(pts[0][0], hy)
        for x, y in pts:
            path.lineTo(x, y)
        path.lineTo(pts[-1][0], hy)
        path.closeSubpath()
        p.setBrush(vgrad(hy - h * 0.16, hy, (0, C(col).lighter(118)), (1, C(col).darker(125))))
        p.drawPath(path)

    p.fillRect(QRectF(0, hy, w, h - hy), vgrad(hy, h, (0, "#e7bd78"), (1, "#a86f3a")))
    # receding checkerboard
    vx, N, tile = w * 0.45, 16, w * 0.075
    ys = [hy + (h - hy) * (i / N) ** 1.7 for i in range(N + 1)]
    for r in range(N):
        y0, y1 = ys[r], ys[r + 1]
        k0, k1 = (y0 - hy) / (h - hy), (y1 - hy) / (h - hy)
        a = int(15 + 40 * k1)
        p.setBrush(C("#3b2a1a", a))
        for c in range(-22, 22):
            if (r + c) % 2:
                continue
            quad = QPolygonF([P(vx + c * tile * k0, y0), P(vx + (c + 1) * tile * k0, y0),
                              P(vx + (c + 1) * tile * k1, y1), P(vx + c * tile * k1, y1)])
            p.drawPolygon(quad)

    _elephant(p, w * 0.47, hy + 2, h * 0.24)
    _elephant(p, w * 0.58, hy + 2, h * 0.19)
    # floating sphere and its far-off shadow
    p.setBrush(C("#000000", 50))
    p.drawEllipse(P(w * 0.47, h * 0.93), h * 0.035, h * 0.008)
    sg = QRadialGradient(P(w * 0.435, h * 0.765), h * 0.05)
    sg.setColorAt(0, C("#f2f2f2"))
    sg.setColorAt(1, C("#7a8a99"))
    p.setBrush(sg)
    p.drawEllipse(P(w * 0.44, h * 0.77), h * 0.032, h * 0.032)

    _dead_tree(p, w * 0.1, h * 0.97, h * 0.44)
    _block_clock(p, w * 0.3, h * 0.95, h * 0.12)
    _door(p, w * 0.58, h * 0.95, h * 0.27)


def _cloud(p, cx, cy, s):
    p.setPen(Qt.NoPen)
    p.setBrush(C("#ffffff", 170))
    for dx, dy, r in [(-1.4, 0.2, 0.8), (-0.6, -0.3, 1.0), (0.4, -0.45, 1.15), (1.3, 0.0, 0.85), (0.2, 0.25, 0.9)]:
        p.drawEllipse(P(cx + dx * s, cy + dy * s), r * s * 1.1, r * s * 0.75)
    p.setBrush(C("#c9d9dc", 120))
    p.drawEllipse(P(cx, cy + s * 0.55), s * 2.1, s * 0.25)


def _melting_clock(p, x, y, R, flip=False):
    sx = -1 if flip else 1
    def Q(dx, dy):
        return P(x + sx * dx * R, y + dy * R)
    path = QPainterPath()
    path.moveTo(Q(-1, 0))
    path.cubicTo(Q(-1, -0.55), Q(0.3, -0.62), Q(0.55, -0.1))
    path.cubicTo(Q(0.78, 0.3), Q(0.62, 1.3), Q(0.36, 1.48))
    path.cubicTo(Q(0.14, 1.55), Q(0.08, 0.6), Q(-0.06, 0.12))
    path.cubicTo(Q(-0.4, 0.2), Q(-0.92, 0.16), Q(-1, 0))
    path.closeSubpath()
    p.setPen(QPen(C("#5a3a12"), max(1.0, R * 0.04)))
    p.setBrush(vgrad(y - R * 0.6, y + R * 1.5, (0, "#e8c76a"), (1, "#b08530")))
    p.drawPath(path)
    face = QTransform()
    cx, cy = x + sx * -0.1 * R, y + 0.15 * R
    face.translate(cx, cy)
    face.scale(0.8, 0.78)
    face.translate(-cx, -cy)
    p.setPen(Qt.NoPen)
    p.setBrush(C("#f6efd8"))
    p.drawPath(face.map(path))
    p.setPen(rpen(C("#3b2a1a"), max(1.0, R * 0.035)))
    fc = Q(-0.25, -0.12)
    for i in range(12):
        a = i * math.pi / 6
        pt = fc + P(math.cos(a) * R * 0.52, math.sin(a) * R * 0.26)
        if math.sin(a) > 0.5:
            continue
        p.drawPoint(pt)
    p.drawLine(fc, fc + P(sx * R * 0.3, -R * 0.05))
    p.drawLine(fc, fc + P(-sx * R * 0.08, -R * 0.2))


def _dead_tree(p, x, base, H):
    p.setPen(Qt.NoPen)
    p.setBrush(C("#000000", 45))
    shadow = QPolygonF([P(x - H * 0.03, base), P(x + H * 0.03, base), P(x + H * 1.2, base - H * 0.05), P(x + H * 1.17, base - H * 0.07)])
    p.drawPolygon(shadow)
    col = C("#4a3523")
    p.setBrush(Qt.NoBrush)
    trunk = QPainterPath()
    trunk.moveTo(x, base)
    trunk.quadTo(x - H * 0.04, base - H * 0.4, x + H * 0.02, base - H * 0.66)
    p.setPen(rpen(col, H * 0.06))
    p.drawPath(trunk)
    br = QPainterPath()
    br.moveTo(x + H * 0.01, base - H * 0.6)
    br.quadTo(x + H * 0.2, base - H * 0.7, x + H * 0.46, base - H * 0.66)
    p.setPen(rpen(col, H * 0.028))
    p.drawPath(br)
    p.setPen(rpen(col, H * 0.02))
    p.drawLine(P(x + H * 0.01, base - H * 0.64), P(x - H * 0.13, base - H * 0.92))
    p.drawLine(P(x - H * 0.08, base - H * 0.83), P(x - H * 0.02, base - H * 0.95))
    p.setPen(rpen(col, H * 0.012))
    p.drawLine(P(x + H * 0.38, base - H * 0.665), P(x + H * 0.45, base - H * 0.76))
    _melting_clock(p, x + H * 0.24, base - H * 0.665, H * 0.14)


def _block_clock(p, x, base, S):
    p.setPen(Qt.NoPen)
    p.setBrush(C("#000000", 50))
    p.drawPolygon(QPolygonF([P(x - S * 0.6, base), P(x + S * 0.6, base), P(x + S * 2.6, base - S * 0.15), P(x + S * 1.2, base - S * 0.25)]))
    p.setBrush(C("#8e5a2f"))
    p.drawRect(QRectF(x - S * 0.6, base - S, S * 1.2, S))
    p.setBrush(C("#6e4220"))
    p.drawPolygon(QPolygonF([P(x + S * 0.6, base), P(x + S * 0.6, base - S), P(x + S * 0.85, base - S * 1.15), P(x + S * 0.85, base - S * 0.15)]))
    p.setBrush(C("#b47a45"))
    p.drawPolygon(QPolygonF([P(x - S * 0.6, base - S), P(x + S * 0.6, base - S), P(x + S * 0.85, base - S * 1.15), P(x - S * 0.35, base - S * 1.15)]))
    _melting_clock(p, x + S * 0.1, base - S * 1.02, S * 0.55, flip=True)


def _door(p, x, base, H):
    W = H * 0.45
    p.setPen(Qt.NoPen)
    p.setBrush(C("#000000", 45))
    p.drawPolygon(QPolygonF([P(x - W / 2, base), P(x + W / 2, base), P(x + W / 2 + H * 1.1, base - H * 0.12),
                             P(x - W / 2 + H * 1.1, base - H * 0.12)]))
    outer = QRectF(x - W / 2, base - H, W, H)
    inner = outer.adjusted(W * 0.12, W * 0.12, -W * 0.12, 0)
    p.setBrush(vgrad(inner.top(), inner.bottom(), (0, "#0b1636"), (1, "#2b3f78")))
    p.drawRect(inner)
    rng = random.Random(4)
    p.setBrush(C("#ffffff", 200))
    for _ in range(18):
        p.drawEllipse(P(inner.left() + rng.random() * inner.width(), inner.top() + rng.random() * inner.height()), 0.9, 0.9)
    m = QPainterPath()
    m.addEllipse(P(inner.center().x() + W * 0.08, inner.top() + H * 0.2), H * 0.05, H * 0.05)
    b = QPainterPath()
    b.addEllipse(P(inner.center().x() + W * 0.12, inner.top() + H * 0.19), H * 0.045, H * 0.045)
    p.setBrush(C("#fdf6e3"))
    p.drawPath(m.subtracted(b))
    frame = QPainterPath()
    frame.addRect(outer)
    hole = QPainterPath()
    hole.addRect(inner)
    p.setBrush(vgrad(outer.top(), outer.bottom(), (0, "#7a5232"), (1, "#4a301c")))
    p.drawPath(frame.subtracted(hole))


def _elephant(p, x, ground, H):
    col = C("#3b2a1a", 215)
    leg = H * 0.72
    by = ground - leg - H * 0.06
    p.setPen(Qt.NoPen)
    p.setBrush(C("#000000", 35))
    p.drawPolygon(QPolygonF([P(x - H * 0.1, ground), P(x + H * 0.1, ground), P(x + H * 1.3, ground - H * 0.03), P(x + H * 1.15, ground - H * 0.04)]))
    p.setPen(rpen(col, max(1.0, H * 0.012)))
    for dx, kx in ((-0.11, -0.13), (-0.06, -0.03), (0.07, 0.1), (0.12, 0.15)):
        p.drawLine(P(x + dx * H, by + H * 0.05), P(x + kx * H, ground))
    p.setPen(Qt.NoPen)
    p.setBrush(col)
    p.drawEllipse(P(x, by), H * 0.17, H * 0.11)
    p.drawEllipse(P(x - H * 0.18, by - H * 0.03), H * 0.075, H * 0.08)
    p.setPen(rpen(col, H * 0.025))
    p.drawLine(P(x - H * 0.235, by + H * 0.0), P(x - H * 0.27, by + H * 0.2))
    p.setPen(Qt.NoPen)
    p.drawRect(QRectF(x - H * 0.06, by - H * 0.11, H * 0.12, H * 0.04))
    ob = QPolygonF([P(x - H * 0.018, by - H * 0.11), P(x + H * 0.018, by - H * 0.11), P(x + H * 0.01, by - H * 0.3), P(x, by - H * 0.33),
                    P(x - H * 0.01, by - H * 0.3)])
    p.drawPolygon(ob)


# ---------------------------------------------------------------- UT Austin

def _ut(p, w, h):
    rng = random.Random(13)
    gy = h * 0.86
    p.fillRect(QRectF(0, 0, w, gy + 1), vgrad(0, gy, (0, "#141c36"), (0.4, "#3b3463"), (0.7, "#c4623a"),
                                             (0.86, "#f08a3c"), (1, "#ffc07a")))
    stars(p, rng, w, h * 0.3, 60, alpha=(60, 160))
    tx = w * 0.50
    glow(p, P(tx, gy - h * 0.3), h * 0.45, "#ff8a1f", 70)

    # bats streaming out at dusk
    p.setPen(Qt.NoPen)
    for i in range(70):
        t = rng.random()
        cx = w * (0.12 + 0.6 * t) + rng.gauss(0, w * 0.02)
        cy = h * (0.5 - 0.3 * t) + rng.gauss(0, h * 0.03)
        _bat(p, cx, cy, h * rng.uniform(0.006, 0.014), C("#17121f", rng.randint(170, 240)))

    # distant skyline
    x = 0.0
    while x < w:
        bw = rng.uniform(w * 0.02, w * 0.05)
        bh = rng.uniform(h * 0.06, h * 0.22) if abs(x - tx) > w * 0.08 else rng.uniform(h * 0.03, h * 0.08)
        rect = QRectF(x, gy - bh, bw, bh)
        p.setBrush(C("#2b2540"))
        p.drawRect(rect)
        for _ in range(int(bh * bw / 400)):
            if rng.random() < 0.35:
                p.setBrush(C("#ffcf8a", rng.randint(90, 200)))
                p.drawRect(QRectF(rect.left() + rng.random() * (bw - 3), rect.top() + rng.random() * (bh - 4), 2.5, 3))
        p.setBrush(C("#2b2540"))
        x += bw + rng.uniform(0, w * 0.01)

    _tower(p, tx, gy, h * 0.5)

    # lawn, oaks and bluebonnets
    lawn = QPainterPath()
    lawn.moveTo(0, gy + h * 0.015)
    lawn.cubicTo(w * 0.3, gy - h * 0.01, w * 0.6, gy + h * 0.03, w, gy)
    lawn.lineTo(w, h)
    lawn.lineTo(0, h)
    lawn.closeSubpath()
    p.setBrush(vgrad(gy, h, (0, "#3d6b2f"), (1, "#1d3b1b")))
    p.drawPath(lawn)
    for ox, s in [(0.06, 1.2), (0.13, 0.75), (0.25, 0.9), (0.74, 1.0)]:
        p.setBrush(C("#1b3519"))
        for dx, dy, r in [(-0.9, 0.1, 0.7), (0, -0.3, 0.9), (0.9, 0.05, 0.75), (0.3, 0.3, 0.7), (-0.4, 0.35, 0.6)]:
            p.drawEllipse(P(w * ox + dx * h * 0.04 * s, gy - h * 0.035 * s + dy * h * 0.04 * s), r * h * 0.05 * s, r * h * 0.035 * s)
    for _ in range(420):
        x = rng.random() * w
        y = h * (0.9 + 0.1 * rng.random() ** 0.6)
        s = h * 0.012 * (0.6 + (y - h * 0.9) / (h * 0.1))
        p.setPen(rpen(C("#2e5a24"), 1.2))
        p.drawLine(P(x, y), P(x, y + s * 2))
        p.setPen(Qt.NoPen)
        blue = C(rng.choice(["#3f5fd0", "#4b62d8", "#5a6fe0", "#3550b8"]))
        for k in range(4):
            p.setBrush(blue)
            p.drawEllipse(P(x + (k % 2 - 0.5) * s * 0.5, y + s * 1.6 - k * s * 0.45), s * 0.32, s * 0.26)
        p.setBrush(C("#ffffff"))
        p.drawEllipse(P(x, y - s * 0.15), s * 0.18, s * 0.18)


def _bat(p, cx, cy, s, col):
    path = QPainterPath()
    path.moveTo(cx, cy - 0.1 * s)
    path.quadTo(cx - 0.5 * s, cy - 0.55 * s, cx - s, cy - 0.25 * s)
    path.quadTo(cx - 0.8 * s, cy - 0.05 * s, cx - 0.62 * s, cy + 0.02 * s)
    path.quadTo(cx - 0.45 * s, cy - 0.05 * s, cx - 0.3 * s, cy + 0.12 * s)
    path.quadTo(cx - 0.15 * s, cy + 0.05 * s, cx, cy + 0.2 * s)
    path.quadTo(cx + 0.15 * s, cy + 0.05 * s, cx + 0.3 * s, cy + 0.12 * s)
    path.quadTo(cx + 0.45 * s, cy - 0.05 * s, cx + 0.62 * s, cy + 0.02 * s)
    path.quadTo(cx + 0.8 * s, cy - 0.05 * s, cx + s, cy - 0.25 * s)
    path.quadTo(cx + 0.5 * s, cy - 0.55 * s, cx, cy - 0.1 * s)
    p.setBrush(col)
    p.drawPath(path)


def _tower(p, tx, ground, H):
    """A lit-up campus clock tower above a long limestone main building."""
    tw = H * 0.15
    shaft_top = ground - H * 0.72
    lit = QLinearGradient(tx - tw / 2, 0, tx + tw / 2, 0)
    lit.setColorAt(0, C("#c75a0a"))
    lit.setColorAt(0.45, C("#ffa043"))
    lit.setColorAt(1, C("#b54f05"))
    p.setPen(Qt.NoPen)
    p.setBrush(lit)
    p.drawRect(QRectF(tx - tw / 2, shaft_top, tw, ground - shaft_top))
    p.setBrush(C("#9a4300", 150))
    for i in range(1, 4):
        xx = tx - tw / 2 + tw * i / 4
        p.drawRect(QRectF(xx - tw * 0.03, shaft_top + tw * 1.4, tw * 0.06, ground - shaft_top - tw * 1.6))
    # clock band
    band = QRectF(tx - tw * 0.56, shaft_top - tw * 0.05, tw * 1.12, tw * 1.05)
    p.setBrush(lit)
    p.drawRect(band)
    p.setBrush(C("#fff3dc"))
    cc = P(tx, band.center().y())
    p.drawEllipse(cc, tw * 0.3, tw * 0.3)
    p.setPen(rpen(C("#3a2a1a"), max(1.0, tw * 0.04)))
    p.drawLine(cc, cc + P(0, -tw * 0.2))
    p.drawLine(cc, cc + P(tw * 0.14, tw * 0.05))
    p.setPen(Qt.NoPen)
    # observation colonnade
    p.setBrush(C("#e47a1c"))
    ledge_y = band.top() - tw * 0.08
    p.drawRect(QRectF(tx - tw * 0.62, ledge_y, tw * 1.24, tw * 0.1))
    col_top = ledge_y - tw * 0.6
    p.setBrush(C("#5a2800"))
    p.drawRect(QRectF(tx - tw * 0.5, col_top, tw * 1.0, tw * 0.6))
    p.setBrush(C("#ffb35c"))
    for i in range(7):
        p.drawRect(QRectF(tx - tw * 0.5 + i * tw * 0.155, col_top, tw * 0.07, tw * 0.6))
    p.setBrush(C("#e47a1c"))
    p.drawRect(QRectF(tx - tw * 0.58, col_top - tw * 0.1, tw * 1.16, tw * 0.12))
    # stepped top and small dome
    y = col_top - tw * 0.1
    for frac, hh in ((0.8, 0.3), (0.6, 0.25), (0.42, 0.22)):
        p.setBrush(lit)
        p.drawRect(QRectF(tx - tw * frac / 2, y - tw * hh, tw * frac, tw * hh))
        y -= tw * hh
    p.setBrush(C("#ffb35c"))
    p.drawEllipse(P(tx, y), tw * 0.18, tw * 0.14)
    p.setPen(rpen(C("#ffb35c"), max(1.0, tw * 0.035)))
    p.drawLine(P(tx, y - tw * 0.1), P(tx, y - tw * 0.4))
    p.setPen(Qt.NoPen)
    # main building in front of the tower base
    mw, mh = H * 0.9, H * 0.16
    mb = QRectF(tx - mw / 2, ground - mh, mw, mh)
    p.setBrush(vgrad(mb.top(), mb.bottom(), (0, "#f0d9b5"), (1, "#c9a77c")))
    p.drawRect(mb)
    p.setBrush(C("#a8432a"))
    roof = QPolygonF([P(mb.left() - H * 0.01, mb.top()), P(mb.left() + H * 0.02, mb.top() - H * 0.035),
                      P(mb.right() - H * 0.02, mb.top() - H * 0.035), P(mb.right() + H * 0.01, mb.top())])
    p.drawPolygon(roof)
    p.setBrush(C("#ffd08a", 210))
    n = 18
    for i in range(n):
        x = mb.left() + mw * (i + 0.5) / n
        p.drawRect(QRectF(x - mw * 0.008, mb.top() + mh * 0.2, mw * 0.016, mh * 0.22))
    p.setBrush(C("#e7cda4"))
    for i in range(8):
        x = tx - mw * 0.16 + i * mw * 0.045
        p.drawRect(QRectF(x, mb.top() + mh * 0.5, mw * 0.014, mh * 0.5))
