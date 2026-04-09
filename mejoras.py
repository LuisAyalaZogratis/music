"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                   COMPOSITOR PRO - EDICIÓN MEJORADA ULTIMATE                  ║
║                   Versión: 2.0 con Validaciones Musicales                     ║
║                   Interfaz Rediseñada & Amigable                              ║
╚═══════════════════════════════════════════════════════════════════════════════╝

Requisitos:
  pip install PyQt6 mido reportlab
"""

import sys
import os
import subprocess
import tempfile
import time
import json
import copy
from dataclasses import dataclass, asdict, field
from typing import List, Optional, Tuple, Dict, Set, Callable
from PyQt6.QtWebEngineWidgets import QWebEngineView 
from PyQt6.QtCore import QUrl, Qt, QRectF  
from PyQt6.QtCore import Qt, QRectF, QPointF, QTimer, QMarginsF, pyqtSignal, QThread
from PyQt6.QtGui import (
    QPainter, QPen, QBrush, QColor, QFont, QAction, QKeySequence,
    QPixmap, QPainterPath, QCursor
)
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QComboBox, QLabel, QStatusBar, QMessageBox, QCheckBox, QFileDialog, QScrollArea,
    QSpinBox, QLineEdit, QDialog, QFormLayout, QDialogButtonBox, QSlider, QSplitter,
    QTabWidget, QFrame, QToolTip
)

try:
    import mido
    MIDO_AVAILABLE = True
except ImportError:
    MIDO_AVAILABLE = False

try:
    from reportlab.lib.pagesizes import A4, landscape as rl_landscape
    from reportlab.pdfgen import canvas as rl_canvas
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

# ══════════════════════════════════════════════════════════════════════════════
#  CONSTANTES Y CONFIGURACIÓN MEJORADA
# ══════════════════════════════════════════════════════════════════════════════

LS              = 13        # Mejorado: mejor espaciado
MARGIN_X        = 125       # Mejorado: márgenes profesionales
MARGIN_Y        = 180
STAFF_LINES     = 5
STAFF_HEIGHT    = (STAFF_LINES - 1) * LS
SYSTEM_SPACING  = 200       # Mejorado: separación profesional
MEASURE_WIDTH   = 280       # Mejorado: más espacio
DEFAULT_MEASURES = 8
BEAM_THICKNESS  = 4.0
BEAM_GAP        = 5.5
ZOOM_MIN, ZOOM_MAX, ZOOM_STEP = 0.4, 2.5, 0.1
LINE_WIDTH_STAFF = 1.1      # Líneas del pentagrama elegantes
LINE_WIDTH_ACCENT = 2.5    # Líneas de acento
PAGE_WIDTH      = 1400  

# NUEVOS COLORES MEJORADOS - Paleta más profesional
VOICE_COLORS    = ["#1F1F1F", "#3498DB", "#27AE60", "#E74C3C"]  # Gris más oscuro  # Gris, Azul, Verde, Rojo
STAFF_COLOR     = "#1F1F1F"      # Más oscuro y elegante
BG_COLOR        = "#F5F5F0"      # Beige cálido  # Gris claro más moderno
PAGE_COLOR      = "#FEFDF8"      # Marfil suave
NOTE_COLOR      = "#1A1A1A"
PREVIEW_COLOR   = "#F39C12"  # Naranja
SELECT_COLOR    = "#E8741E"  # Naranja-rojo
ERROR_COLOR     = "#E74C3C"  # Rojo
WARNING_COLOR   = "#F39C12"  # Naranja (advertencia)
SUCCESS_COLOR   = "#27AE60"  # Verde
FILL_OK_COLOR   = "#27AE60"
HIGHLIGHT_COLOR = "#FFF9E6"
MUTE_COLOR      = "#95A5A6"  # Gris (silenciado)
SOLO_COLOR      = "#F39C12"  # Naranja
SHADOW_COLOR    = QColor(0, 0, 0, 55)

# COLORES DE INTERFAZ NUEVOS
PRIMARY_COLOR   = "#3498DB"   # Azul principal
SECONDARY_COLOR = "#2C3E50"   # Gris oscuro
ACCENT_COLOR    = "#F39C12"   # Naranja
SUCCESS_BG      = "#D5F4E6"   # Verde claro
WARNING_BG      = "#FADBD8"   # Rojo claro
INFO_BG         = "#D6EAF8"   # Azul claro

MIDI_NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

TIME_SIGNATURES: Dict[str, Tuple[int, int]] = {
    "4/4": (4, 4), "3/4": (3, 4), "2/4": (2, 4), "6/8": (6, 8), "2/2": (2, 2),
    "3/8": (3, 8), "5/4": (5, 4), "7/8": (7, 8), "12/8": (12, 8),
}

CLEFS = ["Clave de Sol", "Clave de Fa", "Clave de Do", "Clave de Percusión"]

KEY_SIGNATURES_COMPLETE = {
    # TONALIDADES MAYORES
    "C Mayor": {"sharps": 0, "flats": 0, "relative_minor": "A menor"},
    "G Mayor": {"sharps": 1, "flats": 0, "relative_minor": "E menor", "order": ["F#"]},
    "D Mayor": {"sharps": 2, "flats": 0, "relative_minor": "B menor", "order": ["F#", "C#"]},
    "A Mayor": {"sharps": 3, "flats": 0, "relative_minor": "F# menor", "order": ["F#", "C#", "G#"]},
    "E Mayor": {"sharps": 4, "flats": 0, "relative_minor": "C# menor", "order": ["F#", "C#", "G#", "D#"]},
    "B Mayor": {"sharps": 5, "flats": 0, "relative_minor": "G# menor", "order": ["F#", "C#", "G#", "D#", "A#"]},
    "F# Mayor": {"sharps": 6, "flats": 0, "relative_minor": "D# menor"},
    "C# Mayor": {"sharps": 7, "flats": 0, "relative_minor": "A# menor"},
    
    "F Mayor": {"sharps": 0, "flats": 1, "relative_minor": "D menor", "order": ["Bb"]},
    "Bb Mayor": {"sharps": 0, "flats": 2, "relative_minor": "G menor", "order": ["Bb", "Eb"]},
    "Eb Mayor": {"sharps": 0, "flats": 3, "relative_minor": "C menor", "order": ["Bb", "Eb", "Ab"]},
    "Ab Mayor": {"sharps": 0, "flats": 4, "relative_minor": "F menor", "order": ["Bb", "Eb", "Ab", "Db"]},
    "Db Mayor": {"sharps": 0, "flats": 5, "relative_minor": "Bb menor"},
    "Gb Mayor": {"sharps": 0, "flats": 6, "relative_minor": "Eb menor"},
    "Cb Mayor": {"sharps": 0, "flats": 7, "relative_minor": "Ab menor"},
    
    # TONALIDADES MENORES
    "A menor": {"sharps": 0, "flats": 0, "relative_major": "C Mayor"},
    "E menor": {"sharps": 1, "flats": 0, "relative_major": "G Mayor"},
    "B menor": {"sharps": 2, "flats": 0, "relative_major": "D Mayor"},
    "F# menor": {"sharps": 3, "flats": 0, "relative_major": "A Mayor"},
    "C# menor": {"sharps": 4, "flats": 0, "relative_major": "E Mayor"},
    "D menor": {"sharps": 0, "flats": 1, "relative_major": "F Mayor"},
    "G menor": {"sharps": 0, "flats": 2, "relative_major": "Bb Mayor"},
    "C menor": {"sharps": 0, "flats": 3, "relative_major": "Eb Mayor"},
}

INSTRUMENT_RANGES = {
    "Flauta": {"lowest": 60, "highest": 96, "icon": "🪶"},
    "Oboe": {"lowest": 58, "highest": 91, "icon": "🪶"},
    "Clarinete": {"lowest": 50, "highest": 94, "icon": "🪶"},
    "Fagot": {"lowest": 34, "highest": 82, "icon": "🪶"},
    "Saxofón Soprano": {"lowest": 64, "highest": 100, "icon": "🪶"},
    "Saxofón Alto": {"lowest": 49, "highest": 85, "icon": "🪶"},
    "Saxofón Tenor": {"lowest": 44, "highest": 80, "icon": "🪶"},
    "Trompeta": {"lowest": 55, "highest": 96, "icon": "🎺"},
    "Corno Francés": {"lowest": 34, "highest": 91, "icon": "🎺"},
    "Trombón": {"lowest": 40, "highest": 85, "icon": "🎺"},
    "Tuba": {"lowest": 28, "highest": 73, "icon": "🎺"},
    "Violín": {"lowest": 55, "highest": 103, "icon": "🎻"},
    "Viola": {"lowest": 48, "highest": 96, "icon": "🎻"},
    "Violonchelo": {"lowest": 36, "highest": 84, "icon": "🎻"},
    "Contrabajo": {"lowest": 28, "highest": 76, "icon": "🎻"},
    "Piano Acústico": {"lowest": 21, "highest": 108, "icon": "🎹"},
    "Arpa": {"lowest": 23, "highest": 103, "icon": "🎵"},
    "Guitarra Acústica": {"lowest": 40, "highest": 84, "icon": "🎸"},
    "Bajo Eléctrico": {"lowest": 28, "highest": 72, "icon": "🎸"},
}

MIDI_INSTRUMENTS = {
    "Piano Acústico": 0, "Celesta": 8, "Glockenspiel": 9, "Vibráfono": 11, "Marimba": 12, 
    "Timbales Sinfónicos": 47, "Campanas": 14, 
    "Violín": 40, "Viola": 41, "Violonchelo": 42, "Contrabajo": 43, "Arpa": 46,
    "Flauta": 73, "Oboe": 68, "Clarinete": 71, "Fagot": 70,
    "Saxofón Soprano": 64, "Saxofón Alto": 65, "Saxofón Tenor": 66, "Saxofón Barítono": 67,
    "Trompeta": 56, "Corno Francés": 60, "Trombón": 57, "Tuba": 58,
    "Guitarra Acústica": 24, "Bajo Eléctrico": 33,
    "Voz (Soprano)": 52, "Voz (Tenor)": 54,
    
    "Set de Percusión (Múltiple)": -1,
    "Bombo": -35, "Redoblante / Caja": -38, "Tambor Tenor / Militar": -41,
    "Platos": -49, "Gong / Tam-tam": -52, "Triángulo": -81,
    "Maracas": -70, "Pandereta": -54, "Castañuelas": -75,
    "Bongós": -60, "Congas": -64, "Cencerro": -56,
    "Woodblock": -76, "Redobas": -77
}

PERCUSSION_MAP = {
    -1: (35, 'oval', 'Bombo 2'), 0: (35, 'oval', 'Bombo'),
     1: (41, 'oval', 'Tom Base'), 2: (64, 'oval', 'Conga Baja'),
     3: (63, 'oval', 'Conga Alta'), 4: (38, 'oval', 'Redoblante / Caja'),
     5: (76, 'x', 'Woodblock'), 6: (56, 'x', 'Cencerro'),
     7: (54, 'x', 'Pandereta'), 8: (49, 'x', 'Platos'),
     9: (81, 'triangle', 'Triángulo')
}

def get_percussion_visuals(inst_val: int, pitch: int) -> Tuple[str, str]:
    if inst_val == -1: 
        data = PERCUSSION_MAP.get(pitch, (38, 'oval', 'Redoblante / Caja'))
        return data[1], data[2]
    midi_note = abs(inst_val)
    style = 'oval'
    if midi_note in [49, 52, 54, 56, 70, 75, 76, 77]: style = 'x'
    elif midi_note == 81: style = 'triangle'
    name = next((k for k, v in MIDI_INSTRUMENTS.items() if v == inst_val), "Percusión")
    return style, name

KEY_SIG_STEPS = {
    "C Mayor": {}, "G Mayor": {3: "sharp"}, "D Mayor": {3: "sharp", 0: "sharp"},
    "A Mayor": {3: "sharp", 0: "sharp", 4: "sharp"}, "F Mayor": {6: "flat"}, "Bb Mayor": {6: "flat", 2: "flat"},
}

KEY_SIG_DRAW = {
    "Clave de Sol": { "C Mayor": [], "G Mayor": [(8, "sharp")], "D Mayor": [(8, "sharp"), (5, "sharp")], "A Mayor": [(8, "sharp"), (5, "sharp"), (9, "sharp")], "F Mayor": [(4, "flat")], "Bb Mayor": [(4, "flat"), (7, "flat")]},
    "Clave de Fa": { "C Mayor": [], "G Mayor": [(6, "sharp")], "D Mayor": [(6, "sharp"), (3, "sharp")], "A Mayor": [(6, "sharp"), (3, "sharp"), (7, "sharp")], "F Mayor": [(2, "flat")], "Bb Mayor": [(2, "flat"), (5, "flat")]},
    "Clave de Do": { "C Mayor": [], "G Mayor": [(7, "sharp")], "D Mayor": [(7, "sharp"), (4, "sharp")], "A Mayor": [(7, "sharp"), (4, "sharp"), (8, "sharp")], "F Mayor": [(3, "flat")], "Bb Mayor": [(3, "flat"), (6, "flat")]},
}

DURATIONS: Dict[str, float] = {
    "Semifusa (1/64)": 0.0625, "Fusa (1/32)": 0.125, "Semicorchea (1/16)": 0.25,
    "Corchea ♪": 0.5, "Negra ♩": 1.0, "Blanca ♩-": 2.0, "Redonda o": 4.0,
}

ACCIDENTALS: Dict[str, Optional[str]] = {"♯": "sharp", "♭": "flat", "♮": "natural", "—": None}
ARTICULATIONS: List[str] = ["—", "Staccato", "Acento", "Calderón", "Lig. Prolongación"]

TUPLET_RATIOS = {
    "Normal": 1.0, "Dosillo (2:3)": 1.5, "Tresillo (3:2)": 0.6666,
    "Cuatrillo (4:3)": 0.75, "Quintillo (5:4)": 0.8,
    "Sextillo (6:4)": 0.6666, "Septillo (7:4)": 0.5714,
}

TUPLET_TEXT = {
    "Dosillo (2:3)": "2", "Tresillo (3:2)": "3", "Cuatrillo (4:3)": "4",
    "Quintillo (5:4)": "5", "Sextillo (6:4)": "6", "Septillo (7:4)": "7",
}

C_MAJOR_OFFSETS = [0, 2, 4, 5, 7, 9, 11]

KEY_NOTE_MAP = {
    Qt.Key.Key_A: 'A', Qt.Key.Key_B: 'B', Qt.Key.Key_C: 'C',
    Qt.Key.Key_D: 'D', Qt.Key.Key_E: 'E', Qt.Key.Key_F: 'F', Qt.Key.Key_G: 'G',
}
NOTE_NAME_TO_STEP = {'C':0, 'D':1, 'E':2, 'F':3, 'G':4, 'A':5, 'B':6}

NUMPAD_TOOL_MAP = {
    Qt.Key.Key_1: "Insertar Notas",
    Qt.Key.Key_2: "Texto Dinámico",
    Qt.Key.Key_3: "Crescendo (<)",
    Qt.Key.Key_4: "Decrescendo (>)",
    Qt.Key.Key_5: "Trino (tr ~)",
    Qt.Key.Key_6: "Casilla 1",
    Qt.Key.Key_7: "Casilla 2",
    Qt.Key.Key_8: "Ligadura (Expresión)",
    Qt.Key.Key_9: "Marca Respiración (')",
    Qt.Key.Key_0: "Armadura Manual (♯)",
}

# ══════════════════════════════════════════════════════════════════════════════
#  VALIDADORES MUSICALES
# ══════════════════════════════════════════════════════════════════════════════

class MusicValidator:
    """Validador completo de reglas musicales"""
    
    @staticmethod
    def validate_key_signature(key_name: str) -> Tuple[bool, str]:
        if key_name in KEY_SIGNATURES_COMPLETE:
            return True, f"✓ {key_name} válida"
        return False, f"✗ {key_name} no existe"
    
    @staticmethod
    def validate_instrument_range(instrument: str, midi_note: int) -> Tuple[bool, str]:
        if instrument not in INSTRUMENT_RANGES:
            return True, "Instrumento desconocido"
        
        range_data = INSTRUMENT_RANGES[instrument]
        lowest = range_data["lowest"]
        highest = range_data["highest"]
        
        if lowest <= midi_note <= highest:
            return True, f"✓ En rango ({MIDI_NOTE_NAMES[midi_note % 12]}{(midi_note // 12) - 1})"
        else:
            note_name = MIDI_NOTE_NAMES[midi_note % 12]
            octave = (midi_note // 12) - 1
            return False, f"✗ {note_name}{octave} fuera de rango ({MIDI_NOTE_NAMES[lowest % 12]}-{MIDI_NOTE_NAMES[highest % 12]})"
    
    @staticmethod
    def validate_tritone(semitones: int) -> Tuple[bool, str]:
        if semitones % 12 == 6:
            return True, "⚠️ Tritono detectado - requiere resolución"
        return False, ""
    
    @staticmethod
    def validate_voice_spacing(soprano: int, alto: int, tenor: int, bass: int) -> List[str]:
        errors = []
        if soprano < alto: errors.append("⚠️ Cruzamiento S-A")
        if alto < tenor: errors.append("⚠️ Cruzamiento A-T")
        if tenor < bass: errors.append("⚠️ Cruzamiento T-B")
        if soprano - alto > 7: errors.append("⚠️ Distancia S-A > 5ª")
        if alto - tenor > 7: errors.append("⚠️ Distancia A-T > 5ª")
        return errors

def get_clef_base(clef: str) -> Tuple[int, int]:
    if clef == "Clave de Sol": return (60, 2)
    elif clef == "Clave de Fa": return (36, 4)
    elif clef == "Clave de Do": return (48, 3)
    return (60, 2)

def pitch_to_midi(pitch: int, accidental: Optional[str], clef: str, is_percussion: bool = False) -> int:
    if is_percussion:
        return PERCUSSION_MAP.get(pitch, (38, 'oval', 'Caja'))[0]
        
    base_c_midi, base_step = get_clef_base(clef)
    abs_step = (pitch + base_step) % 7
    octave_shift = (pitch + base_step) // 7
    midi = base_c_midi + (octave_shift * 12) + C_MAJOR_OFFSETS[abs_step]
    if accidental == "sharp": midi += 1
    elif accidental == "flat": midi -= 1
    return max(0, min(127, midi))

def get_musical_step(pitch: int, clef: str) -> int:
    _, base_step = get_clef_base(clef)
    return (pitch + base_step) % 7

def _safe_midi_channel(t_idx: int) -> int:
    ch = t_idx % 15
    if ch >= 9: ch += 1  
    return ch

def midi_to_canvas_pitch(midi_note: int, clef: str) -> int:
    base_c_midi, base_step = get_clef_base(clef)
    best_pitch, best_dist = 0, 999
    for p in range(-20, 30):
        m = pitch_to_midi(p, None, clef)
        dist = abs(m - midi_note)
        if dist < best_dist:
            best_dist, best_pitch = dist, p
    return best_pitch

# ══════════════════════════════════════════════════════════════════════════════
#  LIVE SYNTH Y PIANO VIRTUAL
# ══════════════════════════════════════════════════════════════════════════════

class LiveSynth:
    def __init__(self):
        self.port = None
        self.port_name = None
        if MIDO_AVAILABLE:
            try:
                outputs = mido.get_output_names()
                if outputs: self.port_name = outputs[0]
            except: pass
                
    def _ensure_open(self):
        if self.port_name and not self.port:
            try: self.port = mido.open_output(self.port_name)
            except: pass
                
    def close(self):
        if self.port:
            try: self.port.close()
            except: pass
            self.port = None
            
    def audition(self, program: int, note: int = 60, duration_ms: int = 400, is_percussion: bool = False, velocity: int = 85):
        self._ensure_open()
        if not self.port: return
        channel = 9 if is_percussion else 0
        try:
            if not is_percussion:
                self.port.send(mido.Message('program_change', program=program, channel=channel))
            self.port.send(mido.Message('note_on', note=note, velocity=velocity, channel=channel))
            QTimer.singleShot(duration_ms, lambda: self._note_off(note, channel))
        except: pass
            
    def _note_off(self, note: int, channel: int):
        if not self.port: return
        try: self.port.send(mido.Message('note_off', note=note, velocity=0, channel=channel))
        except: pass

class PianoKeyboardWidget(QWidget):
    note_pressed = pyqtSignal(int)

    WHITE_SEMI  = [0, 2, 4, 5, 7, 9, 11]            
    BLACK_SEMI  = {1: 0.65, 3: 1.65, 6: 3.65, 8: 4.65, 10: 5.65}

    def __init__(self, start_octave: int = 2, num_octaves: int = 5, parent=None):
        super().__init__(parent)
        self.start_octave = start_octave
        self.num_octaves  = num_octaves
        self.setFixedHeight(90)
        self.setMinimumWidth(400)
        self.setMouseTracking(True)
        self._white_rects: Dict[int, QRectF] = {}
        self._black_rects: Dict[int, QRectF] = {}
        self.pressed_midi: Optional[int] = None
        self.hover_midi:   Optional[int] = None

    def _rebuild(self):
        w = self.width()
        h = self.height()
        n_whites = 7 * self.num_octaves
        ww = w / n_whites
        bw = ww * 0.58
        bh = h * 0.60
        self._white_rects.clear()
        self._black_rects.clear()
        wi = 0
        for o in range(self.num_octaves):
            oct_n = self.start_octave + o
            for semi in self.WHITE_SEMI:
                midi = 12 * (oct_n + 1) + semi
                self._white_rects[midi] = QRectF(wi * ww, 0, ww - 1, h)
                wi += 1
            for semi, xoff in self.BLACK_SEMI.items():
                midi = 12 * (oct_n + 1) + semi
                self._black_rects[midi] = QRectF((o * 7 + xoff) * ww, 0, bw, bh)

    def _midi_at(self, x: float, y: float) -> Optional[int]:
        for m, r in self._black_rects.items():
            if r.contains(QPointF(x, y)): return m
        for m, r in self._white_rects.items():
            if r.contains(QPointF(x, y)): return m
        return None

    def paintEvent(self, event):
        self._rebuild()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QColor("#1A1A2E"))

        for midi in sorted(self._white_rects):
            r = self._white_rects[midi]
            if   midi == self.pressed_midi: c = QColor(ACCENT_COLOR)
            elif midi == self.hover_midi:   c = QColor("#F5F5F5")
            else:                           c = QColor(PAGE_COLOR)
            p.fillRect(r, c)
            p.setPen(QPen(QColor("#CCCCCC"), 1))
            p.drawRect(r)
            if midi % 12 == 0:
                f = QFont("Courier", 7)
                p.setFont(f)
                p.setPen(QPen(QColor("#888")))
                octave = (midi // 12) - 1
                p.drawText(r.adjusted(2, r.height() - 16, -2, -2), Qt.AlignmentFlag.AlignCenter, f"C{octave}")

        for midi in sorted(self._black_rects):
            r = self._black_rects[midi]
            if   midi == self.pressed_midi: c = QColor(ACCENT_COLOR)
            elif midi == self.hover_midi:   c = QColor("#333344")
            else:                           c = QColor("#1A1A1A")
            p.fillRect(r, c)
            p.setPen(QPen(QColor("#000"), 1))
            p.drawRect(r)

    def resizeEvent(self, e):
        self._rebuild()
        super().resizeEvent(e)

    def mouseMoveEvent(self, e):
        self.hover_midi = self._midi_at(e.position().x(), e.position().y())
        self.update()

    def leaveEvent(self, e):
        self.hover_midi = None
        self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            m = self._midi_at(e.position().x(), e.position().y())
            if m is not None:
                self.pressed_midi = m
                self.note_pressed.emit(m)
                self.update()

    def mouseReleaseEvent(self, e):
        self.pressed_midi = None
        self.update()

# ══════════════════════════════════════════════════════════════════════════════
#  MIXER ROW MEJORADO
# ══════════════════════════════════════════════════════════════════════════════

class TrackMixerRow(QWidget):
    mute_changed   = pyqtSignal(int, bool)
    solo_changed   = pyqtSignal(int, bool)
    volume_changed = pyqtSignal(int, int)
    select_requested = pyqtSignal(int)

    def __init__(self, t_idx: int, track, color: str, parent=None):
        super().__init__(parent)
        self.t_idx = t_idx
        self.setFixedHeight(40)
        self.setStyleSheet("QWidget { background: transparent; }")

        lay = QHBoxLayout(self)
        lay.setContentsMargins(6, 3, 8, 3)
        lay.setSpacing(6)

        dot = QLabel("●")
        dot.setStyleSheet(f"color: {color}; font-size: 16px; font-weight: bold;")
        dot.setFixedWidth(16)
        dot.setToolTip(f"Pista {t_idx + 1}")

        self.name_lbl = QPushButton(track.name[:16])
        self.name_lbl.setFlat(True)
        self.name_lbl.setFixedWidth(120)
        self.name_lbl.setStyleSheet(f"""
            QPushButton {{
                text-align: left;
                color: #DDD5C0;
                font-size: 11px;
                font-weight: bold;
                padding: 2px 6px;
                border: 1px solid #3C3C4A;
                border-radius: 3px;
                background: transparent;
            }}
            QPushButton:hover {{
                background: #252530;
                border-color: {ACCENT_COLOR};
            }}
        """)
        self.name_lbl.clicked.connect(lambda: self.select_requested.emit(self.t_idx))
        self.name_lbl.setToolTip("Click para seleccionar esta pista")

        self.mute_btn = QPushButton("🔊")
        self.mute_btn.setFixedSize(28, 28)
        self.mute_btn.setCheckable(True)
        self.mute_btn.setChecked(track.mute)
        self.mute_btn.setToolTip("Silenciar pista (M)")
        self.mute_btn.setStyleSheet(self._btn_style_mute(track.mute))
        self.mute_btn.toggled.connect(lambda c: self._on_mute_toggle(c))

        self.solo_btn = QPushButton("✓")
        self.solo_btn.setFixedSize(28, 28)
        self.solo_btn.setCheckable(True)
        self.solo_btn.setChecked(track.solo)
        self.solo_btn.setToolTip("Solo de esta pista (S)")
        self.solo_btn.setStyleSheet(self._btn_style_solo(track.solo))
        self.solo_btn.toggled.connect(lambda c: self.solo_changed.emit(self.t_idx, c))

        self.vol_slider = QSlider(Qt.Orientation.Horizontal)
        self.vol_slider.setRange(0, 127)
        self.vol_slider.setValue(track.volume)
        self.vol_slider.setFixedWidth(90)
        self.vol_slider.setToolTip(f"Volumen: {track.volume}")
        self.vol_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                height: 5px;
                background: #2C2C3A;
                border-radius: 2px;
                margin: 2px 0;
            }
            QSlider::handle:horizontal {
                width: 12px;
                height: 12px;
                margin: -3px 0;
                background: #F39C12;
                border-radius: 6px;
                border: 1px solid #E8741E;
            }
            QSlider::handle:horizontal:hover {
                background: #F5AD3F;
            }
            QSlider::sub-page:horizontal {
                background: #F39C12;
                border-radius: 2px;
            }
        """)
        self.vol_slider.valueChanged.connect(self._on_volume_change)

        vol_lbl = QLabel("VOL")
        vol_lbl.setStyleSheet("color: #8A8070; font-size: 9px; font-weight: bold;")
        self.vol_value = QLabel(str(track.volume))
        self.vol_value.setStyleSheet("color: #F39C12; font-size: 10px; font-weight: bold; min-width: 30px;")

        for w in [dot, self.name_lbl, self.mute_btn, self.solo_btn, vol_lbl, self.vol_slider, self.vol_value]:
            lay.addWidget(w)
        lay.addStretch()

    def _on_mute_toggle(self, checked):
        self.mute_btn.setStyleSheet(self._btn_style_mute(checked))
        self.mute_changed.emit(self.t_idx, checked)

    def _on_volume_change(self, value):
        self.vol_value.setText(str(value))
        self.vol_slider.setToolTip(f"Volumen: {value}")
        self.volume_changed.emit(self.t_idx, value)

    @staticmethod
    def _btn_style_mute(muted: bool) -> str:
        bg = "#E74C3C" if muted else "#18181F"
        color = "#FFF" if muted else "#8A8070"
        return f"""
            QPushButton {{
                background: {bg};
                color: {color};
                border: 1px solid #2C2C3A;
                border-radius: 4px;
                font-size: 11px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                border-color: {ACCENT_COLOR};
                background: {'#F55555' if muted else '#252530'};
            }}
        """

    @staticmethod
    def _btn_style_solo(soloed: bool) -> str:
        bg = "#F39C12" if soloed else "#18181F"
        color = "#000" if soloed else "#8A8070"
        return f"""
            QPushButton {{
                background: {bg};
                color: {color};
                border: 1px solid #2C2C3A;
                border-radius: 4px;
                font-size: 11px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                border-color: {ACCENT_COLOR};
                background: {'#F5AD3F' if soloed else '#252530'};
            }}
        """

    def set_selected(self, sel: bool):
        bg = "#1C1C28" if sel else "#0E0E16"
        border = f"2px solid {ACCENT_COLOR}" if sel else "none"
        self.setStyleSheet(f"QWidget {{ background: {bg}; border-left: {border}; border-radius: 4px; padding-left: 4px; }}")

# ══════════════════════════════════════════════════════════════════════════════
#  DATACLASSES
# ══════════════════════════════════════════════════════════════════════════════

@dataclass
class Note:
    pitch: int
    duration: float
    is_rest: bool = False
    accidental: Optional[str] = None
    articulation: Optional[str] = None
    dotted: bool = False
    tuplet: str = "Normal"
    lyric: str = ""
    voice: int = 0
    x_shift: float = 0.0

@dataclass
class Expression:
    extype: str
    text: str
    x: float
    y: float
    length: float = 40.0

@dataclass
class Track:
    name: str
    instrument: int
    clef: str
    measures: List[List[Note]] = field(default_factory=list)
    expressions: List[Expression] = field(default_factory=list)
    custom_key_sig: List[Tuple[int, str]] = field(default_factory=list)
    mute: bool = False
    solo: bool = False
    volume: int = 100

# ══════════════════════════════════════════════════════════════════════════════
#  DIÁLOGO MEJORADO DE PISTAS
# ══════════════════════════════════════════════════════════════════════════════

class TrackDialog(QDialog):
    def __init__(self, parent=None, title="Nueva Pista", name="", inst="Piano Acústico", clef="Clave de Sol", synth=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(420)
        self.synth = synth
        self.setStyleSheet(f"""
            QDialog {{
                background-color: #111118;
                color: #DDD5C0;
            }}
            QLineEdit, QComboBox {{
                background-color: #18181F;
                color: #DDD5C0;
                border: 2px solid #2C2C3A;
                padding: 8px;
                border-radius: 5px;
                font-size: 11px;
            }}
            QLineEdit:focus, QComboBox:focus {{
                border: 2px solid {PRIMARY_COLOR};
                background-color: #1A1A2E;
            }}
            QLabel {{
                color: #A8A070;
                font-weight: bold;
                font-size: 11px;
            }}
            QPushButton {{
                background-color: {PRIMARY_COLOR};
                color: white;
                padding: 8px 20px;
                border-radius: 5px;
                font-weight: bold;
                border: none;
                font-size: 11px;
            }}
            QPushButton:hover {{
                background-color: #3BA5D3;
            }}
            QPushButton:pressed {{
                background-color: #2980B9;
            }}
        """)

        layout = QFormLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        self.name_edit = QLineEdit(name)
        self.name_edit.setPlaceholderText("Ej: Violín I")
        self.name_edit.setMinimumWidth(250)

        self.inst_combo = QComboBox()
        self.inst_combo.addItems(list(MIDI_INSTRUMENTS.keys()))
        self.inst_combo.setCurrentText(inst)

        self.clef_combo = QComboBox()
        self.clef_combo.addItems(CLEFS)
        self.clef_combo.setCurrentText(clef)

        if not name: 
            self.name_edit.setText(inst)
        
        self.inst_combo.currentTextChanged.connect(self._on_inst_changed)

        layout.addRow("📝 Nombre en Partitura:", self.name_edit)
        layout.addRow("🎧 Sonido (Prueba):", self.inst_combo)
        layout.addRow("🎼 Clave Musical:", self.clef_combo)

        self.range_label = QLabel("Rango: —")
        self.range_label.setStyleSheet("color: #F39C12; font-size: 10px;")
        layout.addRow("📊 Rango Instrumental:", self.range_label)

        self.buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        layout.addWidget(self.buttons)

        self._on_inst_changed(inst)

    def _on_inst_changed(self, text: str):
        inst_val = MIDI_INSTRUMENTS.get(text, 0)
        is_perc = inst_val < 0
        
        if is_perc: 
            self.clef_combo.setCurrentText("Clave de Percusión")
        elif text in ["Bajo Eléctrico", "Contrabajo", "Trombón", "Tuba", "Fagot", "Violonchelo", "Timbales Sinfónicos"]:
            self.clef_combo.setCurrentText("Clave de Fa")
        elif text in ["Viola"]: 
            self.clef_combo.setCurrentText("Clave de Do")
        else: 
            self.clef_combo.setCurrentText("Clave de Sol")

        if text in INSTRUMENT_RANGES:
            range_data = INSTRUMENT_RANGES[text]
            lowest = range_data["lowest"]
            highest = range_data["highest"]
            lowest_note = f"{MIDI_NOTE_NAMES[lowest % 12]}{(lowest // 12) - 1}"
            highest_note = f"{MIDI_NOTE_NAMES[highest % 12]}{(highest // 12) - 1}"
            self.range_label.setText(f"{lowest_note} a {highest_note}")

        current_name = self.name_edit.text()
        if not current_name or current_name in MIDI_INSTRUMENTS:
            clean_name = text.split("/")[0].strip()
            if "(Múltiple)" in clean_name: 
                clean_name = "Percusión"
            self.name_edit.setText(clean_name)
            
        if self.synth:
            if is_perc:
                midi_note = 38 if inst_val == -1 else abs(inst_val)
                self.synth.audition(program=0, note=midi_note, duration_ms=250, is_percussion=True)
            else:
                midi_note = pitch_to_midi(4, None, self.clef_combo.currentText())
                self.synth.audition(program=inst_val, note=midi_note, duration_ms=500)

# ══════════════════════════════════════════════════════════════════════════════
#  CANVAS PRINCIPAL (SCORESCANVAS)
# ══════════════════════════════════════════════════════════════════════════════

class ScoreCanvas(QWidget):
    status_hint = pyqtSignal(str)
    tool_requested = pyqtSignal(str) 

    def __init__(self, measures_count: int = DEFAULT_MEASURES, parent=None):
        super().__init__(parent)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.synth = LiveSynth()

        self.score_title    = "Nueva Sinfonía"
        self.score_composer = "Compositor"
        self.score_arranger = "Arreglista"

        self.tracks: List[Track] = [Track("Piano", 0, "Clave de Sol", [[] for _ in range(measures_count)])]
        self.active_track_idx = 0
        self.repeat_starts: Set[int] = set()
        self.repeat_ends:   Set[int] = set()

        self.on_track_changed:        Optional[Callable[[int], None]] = None
        self.on_edit_track_requested: Optional[Callable[[], None]]    = None
        self.on_lyric_consumed:       Optional[Callable[[], None]]    = None
        self.on_modified_changed:     Optional[Callable[[bool], None]] = None
        self.on_key_sig_changed:      Optional[Callable[[str], None]] = None 
        self.on_tracks_rebuilt:       Optional[Callable[[], None]] = None

        self.is_modified = False
        self.undo_stack: List[str] = []
        self.redo_stack: List[str] = []

        self.current_tool:         str             = "notes"
        self.current_dyn_text:     str             = "mf"
        self.current_bpm:          int             = 120
        self.current_voice:        int             = 0
        self.current_duration:     float           = 1.0
        self.current_accidental:  Optional[str]  = None
        self.current_articulation: Optional[str] = None
        self.current_dotted:       bool            = False
        self.current_tuplet:       str             = "Normal"
        self.current_lyric:        str             = ""
        self.insert_rest:          bool            = False
        self.time_signature:       Tuple[int, int] = (4, 4)
        self.key_sig_name:         str             = "C Mayor"
        self.input_octave:         int             = 4

        self.zoom:                 float           = 1.0
        self.show_measure_nums:    bool            = True
        self.metronome_on:         bool            = False

        self.hover_pos:        Optional[Tuple[float, float]]    = None
        self.selected_measure: int                              = 0
        self.selected_note:    Optional[Tuple[int, int, int]]  = None
        self.active_expr:      Optional[Tuple[int, Expression]] = None
        self.dragging:         bool                             = False

        self._note_positions: Dict[Tuple[int, int, int], Tuple[float, float]] = {}
        self._rhythm_error_measure: Optional[int] = None
        self._last_error: Optional[str] = None
        self._last_warning: Optional[str] = None
        self._copy_buffer: Optional[List[Note]] = None
        self._copied_measure_idx: Optional[int] = None
        self._copied_track_idx: Optional[int] = None

        self.is_playing      = False
        self.play_start_time = 0
        self.playback_events: List[dict] = []
        self.playing_notes:   List       = []
        self.cursor_x    = 0
        self.cursor_rect: Optional[QRectF] = None

        self._play_timer: Optional[QTimer] = None
        self._metro_timer: Optional[QTimer] = None
        self._error_timer: Optional[QTimer] = None

        self.validator = MusicValidator()
        
    def set_duration(self, dur: float): self.current_duration = dur
    def set_accidental(self, acc): self.current_accidental = acc
    def set_articulation(self, art): self.current_articulation = art if art != "—" else None
    def set_insert_rest(self, enabled: bool): self.insert_rest = enabled

    def set_time_signature(self, sig: str):
        self.save_state()
        self.time_signature = TIME_SIGNATURES.get(sig, (4, 4))
        bpm = self._beats_per_measure()
        for t in self.tracks:
            for m in t.measures:
                for v in range(4):
                    total = 0.0
                    to_keep = []
                    for n in m:
                        if getattr(n, 'voice', 0) != v:
                            to_keep.append(n)
                            continue
                        dur  = n.duration * 1.5 if n.dotted else n.duration
                        dur *= TUPLET_RATIOS.get(n.tuplet, 1.0)
                        if total + dur <= bpm + 1e-9:
                            to_keep.append(n)
                            total += dur
                    m[:] = to_keep
        self.update()

    def set_key_signature(self, key: str):
        if getattr(self, 'key_sig_name', None) == key: return
        self.save_state()
        is_valid, msg = self.validator.validate_key_signature(key)
        if not is_valid:
            self._last_error = msg
            return
        
        self.key_sig_name = key
        if key != "Personalizada (Manual)": self.active_track().custom_key_sig.clear()
        self.update()
        if self.on_key_sig_changed:
            self.on_key_sig_changed(key)

    def set_clef(self, clef: str):
        self.save_state()
        self.active_track().clef = clef
        self.update()

    def clear(self, record_undo: bool = True):
        if record_undo: self.save_state()
        for t in self.tracks:
            t.measures      = [[] for _ in range(len(t.measures))]
            t.expressions.clear()
            t.custom_key_sig.clear()
        self.repeat_starts.clear()
        self.repeat_ends.clear()
        self.hover_pos     = None
        self.selected_note = None
        self.active_expr   = None
        self._note_positions.clear()
        self._rhythm_error_measure = None
        self.stop_visual_playback()
        self._update_size()
        self.update()

    def active_track(self) -> Track: return self.tracks[self.active_track_idx]

    def set_modified(self, val: bool):
        self.is_modified = val
        if self.on_modified_changed: self.on_modified_changed(val)

    def _canvas_xy(self, event) -> Tuple[float, float]:
        return event.position().x() / self.zoom, event.position().y() / self.zoom

    def save_state(self):
        state = json.dumps(self.get_project_data(), ensure_ascii=False)
        if not self.undo_stack or self.undo_stack[-1] != state:
            self.undo_stack.append(state)
            self.redo_stack.clear()
        self.set_modified(True)

    def undo(self) -> bool:
        if len(self.undo_stack) < 1: return False
        current = json.dumps(self.get_project_data(), ensure_ascii=False)
        self.redo_stack.append(current)
        prev = self.undo_stack.pop()
        self.load_project_data(json.loads(prev), record_undo=False)
        self.set_modified(True)
        return True

    def redo(self) -> bool:
        if not self.redo_stack: return False
        current = json.dumps(self.get_project_data(), ensure_ascii=False)
        self.undo_stack.append(current)
        nxt = self.redo_stack.pop()
        self.load_project_data(json.loads(nxt), record_undo=False)
        self.set_modified(True)
        return True

    def get_project_data(self) -> dict:
        tracks_data = []
        for t in self.tracks:
            td = asdict(t)
            td['measures']       = [[asdict(n) for n in m] for m in t.measures]
            td['expressions']    = [asdict(e) for e in t.expressions]
            td['custom_key_sig'] = list(t.custom_key_sig)
            tracks_data.append(td)
        return {
            "score_title":    self.score_title,
            "score_composer": self.score_composer,
            "score_arranger": self.score_arranger,
            "tracks":         tracks_data,
            "repeat_starts":  list(self.repeat_starts),
            "repeat_ends":    list(self.repeat_ends),
            "time_signature": list(self.time_signature),
            "key_sig_name":   self.key_sig_name,
            "current_bpm":    self.current_bpm,
        }

    def load_project_data(self, data: dict, record_undo: bool = True):
        if record_undo:
            self.undo_stack.clear()
            self.redo_stack.clear()

        self.score_title    = data.get("score_title", "Obra")
        self.score_composer = data.get("score_composer", "Compositor")
        self.score_arranger = data.get("score_arranger", "Arreglista")
        self.time_signature = tuple(data.get("time_signature", (4, 4)))
        self.key_sig_name   = data.get("key_sig_name",  "C Mayor")
        self.current_bpm    = data.get("current_bpm",   120)
        self.repeat_starts  = set(data.get("repeat_starts", []))
        self.repeat_ends    = set(data.get("repeat_ends",   []))

        self.tracks = []
        for td in data.get("tracks", []):
            measures    = [[Note(**n) for n in m] for m in td.get("measures", [])]
            expressions = [Expression(**e) for e in td.get("expressions", [])]
            cks = [tuple(x) for x in td.get("custom_key_sig", [])]
            t   = Track(td.get("name", "Instr"), td.get("instrument", 0), td.get("clef", "Clave de Sol"), measures, expressions, cks, td.get("mute", False), td.get("solo", False), td.get("volume", 100))
            self.tracks.append(t)

        if not self.tracks:
            self.tracks = [Track("Piano", 0, "Clave de Sol", [[] for _ in range(DEFAULT_MEASURES)])]

        self.active_track_idx = 0
        if self.on_track_changed: self.on_track_changed(0)
        if self.on_tracks_rebuilt: self.on_tracks_rebuilt()

        self._update_size()
        self.update()

    def add_track(self, name: str, inst: int, clef: str):
        self.save_state()
        mc = len(self.tracks[0].measures) if self.tracks else DEFAULT_MEASURES
        self.tracks.append(Track(name, inst, clef, [[] for _ in range(mc)]))
        self.active_track_idx = len(self.tracks) - 1
        if self.on_track_changed: self.on_track_changed(self.active_track_idx)
        if self.on_tracks_rebuilt: self.on_tracks_rebuilt()
        self._update_size()
        self.update()

    def remove_track(self):
        if len(self.tracks) > 1:
            self.save_state()
            self.tracks.pop(self.active_track_idx)
            self.active_track_idx = min(self.active_track_idx, len(self.tracks) - 1)
            if self.on_track_changed: self.on_track_changed(self.active_track_idx)
            if self.on_tracks_rebuilt: self.on_tracks_rebuilt()
            self._update_size()
            self.update()

    def add_measure(self):
        self.save_state()
        for t in self.tracks: t.measures.append([])
        self._update_size()
        self.update()

    def remove_measure(self):
        if self.tracks and len(self.tracks[0].measures) > 1:
            self.save_state()
            idx = len(self.tracks[0].measures) - 1
            for t in self.tracks: t.measures.pop()
            self.repeat_starts.discard(idx)
            self.repeat_ends.discard(idx)
            self.selected_note = None
            if self.selected_measure >= len(self.tracks[0].measures):
                self.selected_measure = len(self.tracks[0].measures) - 1
            self._update_size()
            self.update()

    def toggle_repeat_start(self):
        self.save_state()
        if self.selected_measure in self.repeat_starts: self.repeat_starts.discard(self.selected_measure)
        else: self.repeat_starts.add(self.selected_measure)
        self.update()

    def toggle_repeat_end(self):
        self.save_state()
        if self.selected_measure in self.repeat_ends: self.repeat_ends.discard(self.selected_measure)
        else: self.repeat_ends.add(self.selected_measure)
        self.update()

    def _get_layout_cols(self) -> int:
        canvas_w = PAGE_WIDTH - 2 * MARGIN_X
        return max(1, int(canvas_w / MEASURE_WIDTH))

    def _system_height(self) -> float: return max(1, len(self.tracks)) * SYSTEM_SPACING

    def _update_size(self):
        cols    = self._get_layout_cols()
        m_count = len(self.tracks[0].measures) if self.tracks else 1
        rows    = max(1, (m_count + cols - 1) // cols)
        lh      = MARGIN_Y + rows * (self._system_height() + 100) + 100
        self.setMinimumSize(int(PAGE_WIDTH * self.zoom), max(500, int(lh * self.zoom)))

    def resizeEvent(self, e):
        self._update_size()
        super().resizeEvent(e)

    def _measure_rect(self, t_idx: int, m_idx: int) -> QRectF:
        cols = self._get_layout_cols()
        w    = (PAGE_WIDTH - 2 * MARGIN_X) / cols
        row  = m_idx // cols
        col  = m_idx % cols
        x    = MARGIN_X + col * w
        sys_y = MARGIN_Y + row * (self._system_height() + 100)
        y     = sys_y + t_idx * SYSTEM_SPACING
        return QRectF(x, y, w, STAFF_HEIGHT)

    def _staff_y_base(self, t_idx: int, m_idx: int) -> float:
        return self._measure_rect(t_idx, m_idx).top() + (STAFF_LINES - 1) * LS

    def _pitch_from_y(self, y: float, t_idx: int, m_idx: int) -> int:
        return round((self._staff_y_base(t_idx, m_idx) - y) / (LS / 2))

    def _y_from_pitch(self, pitch: int, t_idx: int, m_idx: int) -> float:
        return self._staff_y_base(t_idx, m_idx) - pitch * (LS / 2)

    def _measure_index_from_pos(self, x: float, y: float) -> Optional[Tuple[int, int]]:
        for ti in range(len(self.tracks)):
            if not self.tracks[ti].measures: continue
            for mi in range(len(self.tracks[ti].measures)):
                r = self._measure_rect(ti, mi)
                if r.left() <= x <= r.right() and r.top() - 40 <= y <= r.bottom() + 60: return ti, mi
        return None

    def _beats_per_measure(self) -> float: return self.time_signature[0] * (4.0 / self.time_signature[1])

    def _measure_beats(self, t_idx: int, m_idx: int, voice: int) -> float:
        total = 0.0
        for n in self.tracks[t_idx].measures[m_idx]:
            if getattr(n, 'voice', 0) == voice:
                dur  = n.duration * 1.5 if n.dotted else n.duration
                dur *= TUPLET_RATIOS.get(n.tuplet, 1.0)
                total += dur
        return total

    def _can_add_note(self, t_idx: int, m_idx: int, duration: float, is_dotted: bool, tuplet: str, voice: int) -> bool:
        eff  = duration * 1.5 if is_dotted else duration
        eff *= TUPLET_RATIOS.get(tuplet, 1.0)
        return self._measure_beats(t_idx, m_idx, voice) + eff <= self._beats_per_measure() + 1e-9

    def _clef_offset(self, t_idx: int, m_idx: int) -> float:
        cols = self._get_layout_cols()
        col  = m_idx % cols
        if col == 0:
            track = self.tracks[t_idx]
            if track.clef == "Clave de Percusión": return 40 
            if self.key_sig_name == "Personalizada (Manual)": key_marks = len(track.custom_key_sig)
            else: key_marks = len(KEY_SIG_DRAW.get(track.clef, {}).get(self.key_sig_name, []))
            return 50 + key_marks * 10 + (20 if m_idx == 0 else 0)
        return 16

    def _note_x(self, t_idx: int, m_idx: int, n_idx: int, rect: QRectF, ignore_shift: bool = False) -> float:
        offset    = self._clef_offset(t_idx, m_idx)
        available = rect.width() - offset - 18
        total_b   = self._beats_per_measure()
        measure     = self.tracks[t_idx].measures[m_idx]
        target_note = measure[n_idx]
        target_v    = getattr(target_note, 'voice', 0)
        accumulated = 0.0
        for n in measure[:n_idx]:
            if getattr(n, 'voice', 0) == target_v:
                dur  = n.duration * 1.5 if n.dotted else n.duration
                dur *= TUPLET_RATIOS.get(n.tuplet, 1.0)
                accumulated += dur
        base_x = (rect.left() + offset + (accumulated / total_b) * available if total_b else rect.left() + offset)
        if ignore_shift: return base_x
        return min(max(rect.left(), base_x + getattr(target_note, 'x_shift', 0.0)), rect.right())

    def _note_at_pos(self, x: float, y: float) -> Optional[Tuple[int, int, int]]:
        for key, (nx, ny) in self._note_positions.items():
            if abs(x - nx) < 22 and abs(y - ny) < 22: return key
        return None

    def _expr_at_pos(self, x: float, y: float) -> Optional[Tuple[int, Expression]]:
        for t_idx, track in enumerate(self.tracks):
            for expr in reversed(track.expressions):
                if expr.extype in ('text', 'breath'):
                    if abs(expr.x - x) < 20 and abs(expr.y - y) < 20: return (t_idx, expr)
                else:
                    length = max(10, expr.length)
                    if expr.extype in ['cresc', 'decresc', 'trill', 'volta1', 'volta2', 'slur']:
                        if expr.x <= x <= expr.x + length and abs(expr.y - y) < 25: return (t_idx, expr)
        return None

    def _get_beam_groups(self, t_idx: int, m_idx: int, voice: int, rect: QRectF) -> List[List[dict]]:
        measure = self.tracks[t_idx].measures[m_idx]
        groups, current = [], []
        for n_idx, note in enumerate(measure):
            if getattr(note, 'voice', 0) != voice: continue
            if note.is_rest or note.duration >= 0.5:
                if len(current) >= 2: groups.append(current)
                current = []
                continue
            nx = self._note_x(t_idx, m_idx, n_idx, rect)
            ny = self._y_from_pitch(note.pitch, t_idx, m_idx)
            current.append({'n_idx': n_idx, 'x': nx, 'y': ny, 'note': note})
        if len(current) >= 2: groups.append(current)
        return groups

    def _draw_beam_group(self, painter: QPainter, group: List[dict], voice: int, t_idx: int, m_idx: int):
        if len(group) < 2: return
        stem_up = voice in [0, 2]
        hw = 12.0; STEM_LEN = 28
        color = QColor(VOICE_COLORS[voice])

        def stem_x(item): return item['x'] + (hw/2-1) if stem_up else item['x'] - (hw/2-1)

        first, last = group[0], group[-1]
        sx1, sy1 = stem_x(first), first['y'] - STEM_LEN if stem_up else first['y'] + STEM_LEN
        sx2, sy2 = stem_x(last),  last['y']  - STEM_LEN if stem_up else last['y']  + STEM_LEN

        painter.setPen(QPen(color, 1.6))
        for item in group:
            sx = stem_x(item)
            if sx2 == sx1: by = sy1
            else:
                t  = (sx - sx1) / (sx2 - sx1)
                by = sy1 + t*(sy2-sy1)
            
            track = self.tracks[t_idx]
            is_perc = track.clef == "Clave de Percusión"
            n_style = 'oval'
            if is_perc: n_style, _ = get_percussion_visuals(track.instrument, item['note'].pitch)
            y_stem_off = 5 if is_perc and n_style != 'oval' else 0
            
            painter.drawLine(QPointF(sx, item['y'] - y_stem_off if stem_up else item['y'] + y_stem_off), QPointF(sx, by))

        painter.setPen(QPen(color, BEAM_THICKNESS, Qt.PenStyle.SolidLine, Qt.PenCapStyle.FlatCap))
        painter.drawLine(QPointF(sx1, sy1), QPointF(sx2, sy2))

        min_dur = min(item['note'].duration for item in group)
        if min_dur <= 0.25:
            g = BEAM_GAP if stem_up else -BEAM_GAP
            painter.drawLine(QPointF(sx1, sy1+g), QPointF(sx2, sy2+g))
        if min_dur <= 0.125:
            g = BEAM_GAP*2 if stem_up else -BEAM_GAP*2
            painter.drawLine(QPointF(sx1, sy1+g), QPointF(sx2, sy2+g))
        if min_dur <= 0.0625:
            g = BEAM_GAP*3 if stem_up else -BEAM_GAP*3
            painter.drawLine(QPointF(sx1, sy1+g), QPointF(sx2, sy2+g))

    def paintEvent(self, event):
        painter = QPainter(self)
        # MEJORADO: Rendering avanzado para máxima calidad profesional
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.fillRect(self.rect(), QColor(BG_COLOR))

        painter.scale(self.zoom, self.zoom)
        self._note_positions.clear()

        self._draw_page_background(painter)
        self._draw_headers(painter)

        if not self.tracks: return

        m_count = len(self.tracks[0].measures)
        cols    = self._get_layout_cols()

        for row in range((m_count + cols - 1) // cols):
            start_m = row * cols
            end_m   = min(start_m + cols, m_count)

            if len(self.tracks) > 1:
                top_r = self._measure_rect(0, start_m)
                bot_r = self._measure_rect(len(self.tracks) - 1, start_m)
                painter.setPen(QPen(QColor(STAFF_COLOR), 3.5))
                painter.drawLine(int(top_r.left() - 4), int(top_r.top()), int(bot_r.left() - 4), int(bot_r.bottom()))
                painter.setPen(QPen(QColor(STAFF_COLOR), 1.5))
                painter.drawLine(int(top_r.left() - 10), int(top_r.top()), int(top_r.left() - 4),  int(top_r.top()))
                painter.drawLine(int(bot_r.left() - 10), int(bot_r.bottom()), int(bot_r.left() - 4),  int(bot_r.bottom()))

            for t_idx in range(len(self.tracks)):
                if t_idx == self.active_track_idx and not self.is_playing:
                    r_first = self._measure_rect(t_idx, start_m)
                    painter.setPen(QPen(QColor(SELECT_COLOR), 4.0))
                    painter.drawLine(int(r_first.left() - 18), int(r_first.top()), int(r_first.left() - 18), int(r_first.bottom()))

                rf = self._measure_rect(t_idx, start_m)
                muted = self.tracks[t_idx].mute
                name_color = QColor("#B08888") if muted else QColor(STAFF_COLOR)
                fn = QFont("Georgia", 10, QFont.Weight.Bold)
                if muted: fn.setStrikeOut(True)
                painter.setFont(fn)
                painter.setPen(QPen(name_color))
                painter.drawText(QRectF(0, rf.top(), MARGIN_X - 28, rf.height()), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, self.tracks[t_idx].name)

                for m_idx in range(start_m, end_m):
                    self._draw_measure(painter, t_idx, m_idx)
                self._draw_expressions(painter, t_idx)

        if self.hover_pos and not self.dragging and self.current_tool == "notes" and not self.is_playing:
            self._draw_preview(painter)

        if self.is_playing and self.cursor_rect:
            painter.setPen(QPen(QColor(FILL_OK_COLOR), 2.5))
            painter.drawLine(QPointF(self.cursor_x, self.cursor_rect.top() - 20), QPointF(self.cursor_x, self.cursor_rect.bottom() + 20))

    def _draw_page_background(self, painter: QPainter):
        cw = PAGE_WIDTH
        ch = max(self.height() / self.zoom, MARGIN_Y + ((len(self.tracks[0].measures) + self._get_layout_cols() - 1) // self._get_layout_cols()) * (self._system_height() + 100) + 100)
        page = QRectF(MARGIN_X - 30, MARGIN_Y - 90, cw - 2*(MARGIN_X - 30), ch - (MARGIN_Y - 90) - 10)
        shadow = page.adjusted(6, 6, 6, 6)
        painter.fillRect(shadow, SHADOW_COLOR)
        painter.fillRect(page, QColor(PAGE_COLOR))
        painter.setPen(QPen(QColor("#D0C8B0"), 0.8))
        painter.drawRect(page)

    def _draw_headers(self, painter: QPainter):
        cw = PAGE_WIDTH
        
        # Título principal - MEJORADO con tipografía profesional
        title_font = QFont("Georgia", 32, QFont.Weight.Bold)
        title_font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
        title_font.setLetterSpacing(QFont.SpacingType.PercentageSpacing, 110)
        painter.setFont(title_font)
        painter.setPen(QPen(QColor(STAFF_COLOR)))
        painter.drawText(QRectF(0, 10, cw, 55), Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter, self.score_title)

        # Subtítulos - MEJORADOS
        sub_font = QFont("Georgia", 11)
        sub_font.setItalic(True)
        sub_font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
        sub_font.setLetterSpacing(QFont.SpacingType.PercentageSpacing, 105)
        painter.setFont(sub_font)
        painter.setPen(QPen(QColor("#4A4A4A")))
        painter.drawText(QRectF(MARGIN_X, 70, cw/2, 20), Qt.AlignmentFlag.AlignLeft, f"Arreglista: {self.score_arranger}")
        painter.drawText(QRectF(cw/2, 70, cw/2-MARGIN_X, 20), Qt.AlignmentFlag.AlignRight, f"Compositor: {self.score_composer}")

        # Línea divisoria - MEJORADA
        painter.setPen(QPen(QColor(STAFF_COLOR), 1.0))
        painter.drawLine(int(MARGIN_X), 100, int(cw-MARGIN_X), 100)

    def _draw_measure(self, painter: QPainter, t_idx: int, m_idx: int):
        rect  = self._measure_rect(t_idx, m_idx)
        cols  = self._get_layout_cols()
        col   = m_idx % cols
        track = self.tracks[t_idx]
        muted = track.mute

        if m_idx == self._copied_measure_idx and t_idx == self._copied_track_idx:
            painter.fillRect(rect.adjusted(0, -6, 0, 6), QColor(46, 204, 113, 40)) 
        elif m_idx == self.selected_measure and t_idx == self.active_track_idx and not self.is_playing:
            painter.fillRect(rect.adjusted(0, -6, 0, 6), QColor(52, 152, 219, 25)) 

        staff_pen = QPen(QColor("#B08888" if muted else STAFF_COLOR), 1.5)
        painter.setPen(staff_pen)
        for i in range(STAFF_LINES):
            y = int(rect.top() + i * LS)
            painter.drawLine(int(rect.left()), y, int(rect.right()), y)

        if self.show_measure_nums and t_idx == 0 and (m_idx == 0 or col == 0):
            fn = QFont("Georgia", 8)
            painter.setFont(fn)
            painter.setPen(QPen(QColor("#8899AA")))
            painter.drawText(QPointF(rect.left(), rect.top()-6), str(m_idx+1))

        is_last_measure = m_idx == len(self.tracks[0].measures)-1
        if is_last_measure and t_idx == len(self.tracks)-1:
            painter.setPen(QPen(QColor(STAFF_COLOR), 1.5))
            painter.drawLine(int(rect.right()-6), int(rect.top()), int(rect.right()-6), int(rect.bottom()))
            painter.setPen(QPen(QColor(STAFF_COLOR), 3.5))
            painter.drawLine(int(rect.right()), int(rect.top()), int(rect.right()), int(rect.bottom()))
        else:
            painter.setPen(staff_pen)
            painter.drawLine(int(rect.right()), int(rect.top()), int(rect.right()), int(rect.bottom()))

        if col == 0:
            painter.setPen(staff_pen)
            painter.drawLine(int(rect.left()), int(rect.top()), int(rect.left()), int(rect.bottom()))
            self._draw_clef(painter, rect, track.clef)
            self._draw_key_signature(painter, rect, t_idx)
            if m_idx == 0:
                self._draw_time_signature(painter, rect, t_idx)

        if m_idx in self.repeat_starts:
            painter.setPen(QPen(QColor(STAFF_COLOR), 3.0))
            painter.drawLine(int(rect.left() + 4), int(rect.top()), int(rect.left() + 4), int(rect.bottom()))
            painter.setPen(QPen(QColor(STAFF_COLOR), 1.0))
            painter.drawLine(int(rect.left() + 8), int(rect.top()), int(rect.left() + 8), int(rect.bottom()))
            painter.setBrush(QBrush(QColor(STAFF_COLOR)))
            painter.drawEllipse(QRectF(rect.left() + 11, rect.top() + LS * 1.5 - 2, 4, 4))
            painter.drawEllipse(QRectF(rect.left() + 11, rect.top() + LS * 2.5 - 2, 4, 4))

        if m_idx in self.repeat_ends:
            painter.setPen(QPen(QColor(STAFF_COLOR), 3.0))
            painter.drawLine(int(rect.right() - 4), int(rect.top()), int(rect.right() - 4), int(rect.bottom()))
            painter.setPen(QPen(QColor(STAFF_COLOR), 1.0))
            painter.drawLine(int(rect.right() - 8), int(rect.top()), int(rect.right() - 8), int(rect.bottom()))
            painter.setBrush(QBrush(QColor(STAFF_COLOR)))
            painter.drawEllipse(QRectF(rect.right() - 15, rect.top() + LS * 1.5 - 2, 4, 4))
            painter.drawEllipse(QRectF(rect.right() - 15, rect.top() + LS * 2.5 - 2, 4, 4))

        if t_idx == self.active_track_idx:
            used  = self._measure_beats(t_idx, m_idx, self.current_voice)
            total = self._beats_per_measure()
            ratio = min(1.0, used / max(total, 1))
            is_err    = m_idx == self._rhythm_error_measure
            bar_color = QColor(ERROR_COLOR if is_err else (FILL_OK_COLOR if ratio >= 1.0 else PREVIEW_COLOR))
            bar_color.setAlpha(50)
            painter.fillRect(QRectF(rect.left(), rect.bottom() + 4, rect.width() * ratio, 5), bar_color)

        beam_groups: Dict[int, List[List[dict]]] = {}
        beamed_set: Set[Tuple[int,int,int]] = set()
        for v in range(4):
            groups = self._get_beam_groups(t_idx, m_idx, v, rect)
            beam_groups[v] = groups
            for grp in groups:
                for item in grp: beamed_set.add((t_idx, m_idx, item['n_idx']))

        for ni, note in enumerate(track.measures[m_idx]):
            nx  = self._note_x(t_idx, m_idx, ni, rect)
            ny  = self._y_from_pitch(4 if note.is_rest else note.pitch, t_idx, m_idx)
            self._note_positions[(t_idx, m_idx, ni)] = (nx, ny)

            is_sel  = self.selected_note == (t_idx, m_idx, ni)
            is_play = self.is_playing and (t_idx, m_idx, ni) in self.playing_notes
            v_idx   = getattr(note, 'voice', 0)

            if is_play: color = QColor(FILL_OK_COLOR)
            elif is_sel: color = QColor(SELECT_COLOR)
            elif muted: color = QColor("#A09090")
            else: color = QColor(VOICE_COLORS[v_idx])

            painter.setPen(QPen(color, 1.6))
            painter.setBrush(QBrush(color))
            suppress_flags = (t_idx, m_idx, ni) in beamed_set
            self._draw_note(painter, nx, ny, note, t_idx, m_idx, color, is_sel, v_idx, suppress_flags)

        for v in range(4):
            for grp in beam_groups[v]:
                self._draw_beam_group(painter, grp, v, t_idx, m_idx)

        self._draw_tuplet_brackets(painter, track.measures[m_idx], t_idx, m_idx, rect)

    def _draw_tuplet_brackets(self, painter: QPainter, measure: List[Note], t_idx: int, m_idx: int, rect: QRectF):
        for v in range(4):
            group: List[Tuple[int, Note]] = []
            for n_idx, note in enumerate(measure):
                if getattr(note, 'voice', 0) == v:
                    if getattr(note, 'tuplet', 'Normal') != "Normal":
                        group.append((n_idx, note))
                    else:
                        if group:
                            self._draw_single_tuplet_bracket(painter, group, t_idx, m_idx, rect, v)
                            group = []
            if group:
                self._draw_single_tuplet_bracket(painter, group, t_idx, m_idx, rect, v)

    def _draw_single_tuplet_bracket(self, painter: QPainter, group: List[Tuple[int, Note]], t_idx: int, m_idx: int, rect: QRectF, voice: int):
        if not group: return
        first_idx, first_note = group[0]
        last_idx,  _          = group[-1]

        x1 = self._note_x(t_idx, m_idx, first_idx, rect)
        x2 = self._note_x(t_idx, m_idx, last_idx,  rect)
        if len(group) == 1:
            x1 -= 8; x2 += 8

        stem_up = voice in [0, 2]
        y_points = [self._y_from_pitch(n.pitch, t_idx, m_idx) - 45 if stem_up else self._y_from_pitch(n.pitch, t_idx, m_idx) + 45 for _, n in group]
        y_pos = min(y_points) if stem_up else max(y_points)

        color = QColor(VOICE_COLORS[voice])
        painter.setPen(QPen(color, 1.5))
        font = QFont("Georgia", 10, QFont.Weight.Bold)
        font.setItalic(True)
        painter.setFont(font)

        text  = TUPLET_TEXT.get(first_note.tuplet, "3")
        mid_x = (x1 + x2) / 2
        painter.drawText(QPointF(mid_x - 4, y_pos + 4), text)
        h = 6 if stem_up else -6
        painter.drawLine(QPointF(x1, y_pos + h), QPointF(x1, y_pos))
        painter.drawLine(QPointF(x1, y_pos), QPointF(mid_x - 8, y_pos))
        painter.drawLine(QPointF(mid_x + 10, y_pos), QPointF(x2, y_pos))
        painter.drawLine(QPointF(x2, y_pos), QPointF(x2, y_pos + h))

    def _draw_expressions(self, painter: QPainter, t_idx: int):
        for expr in self.tracks[t_idx].expressions:
            if expr.extype == 'text':
                font = QFont("Georgia", 13, QFont.Weight.Bold)
                font.setItalic(True)
                painter.setFont(font)
                painter.setPen(QPen(QColor(NOTE_COLOR)))
                painter.drawText(QPointF(expr.x - 8, expr.y + 6), expr.text)
            elif expr.extype == 'breath':
                font = QFont("Georgia", 22, QFont.Weight.Bold)
                painter.setFont(font)
                painter.setPen(QPen(QColor(NOTE_COLOR)))
                painter.drawText(QPointF(expr.x, expr.y), "'")
            elif expr.extype == 'trill':
                font = QFont("Georgia", 12, QFont.Weight.Bold)
                font.setItalic(True)
                painter.setFont(font)
                painter.setPen(QPen(QColor(NOTE_COLOR)))
                painter.drawText(QPointF(expr.x - 8, expr.y + 6), "tr")
                pen = QPen(QColor(NOTE_COLOR), 1.2)
                pen.setStyle(Qt.PenStyle.DashLine)
                painter.setPen(pen)
                painter.drawLine(QPointF(expr.x + 12, expr.y), QPointF(expr.x + expr.length, expr.y))
            elif expr.extype in ['cresc', 'decresc']:
                painter.setPen(QPen(QColor(NOTE_COLOR), 1.5))
                h  = 5.0
                x1, y1 = expr.x, expr.y
                x2 = expr.x + expr.length
                if expr.extype == 'cresc':
                    painter.drawLine(QPointF(x1, y1), QPointF(x2, y1 - h))
                    painter.drawLine(QPointF(x1, y1), QPointF(x2, y1 + h))
                else:
                    painter.drawLine(QPointF(x1, y1 - h), QPointF(x2, y1))
                    painter.drawLine(QPointF(x1, y1 + h), QPointF(x2, y1))
            elif expr.extype in ['volta1', 'volta2']:
                painter.setPen(QPen(QColor(STAFF_COLOR), 1.2))
                font = QFont("Georgia", 10, QFont.Weight.Bold)
                painter.setFont(font)
                x1, y1 = expr.x, expr.y
                x2     = expr.x + expr.length
                text   = "1." if expr.extype == 'volta1' else "2."
                painter.drawText(QPointF(x1 + 4, y1 + 12), text)
                painter.drawLine(QPointF(x1, y1 + 15), QPointF(x1, y1))
                painter.drawLine(QPointF(x1, y1), QPointF(x2, y1))
                painter.drawLine(QPointF(x2, y1), QPointF(x2, y1 + 15))
            elif expr.extype == 'slur':
                painter.setPen(QPen(QColor(NOTE_COLOR), 1.5))
                painter.setBrush(Qt.BrushStyle.NoBrush)
                path = QPainterPath()
                path.moveTo(expr.x, expr.y)
                path.quadTo(expr.x + expr.length / 2, expr.y - 25, expr.x + expr.length, expr.y)
                painter.drawPath(path)

    def _draw_clef(self, painter: QPainter, rect: QRectF, clef: str):
        font = QFont("Georgia", 10)
        if clef == "Clave de Sol": font.setPointSizeF(54); y_offset = 10; sym = "𝄞"
        elif clef == "Clave de Fa": font.setPointSizeF(52); y_offset = -6; sym = "𝄢"
        elif clef == "Clave de Do": font.setPointSizeF(52); y_offset = 5; sym = "𝄡"
        else:
            painter.setPen(QPen(QColor(STAFF_COLOR), 4.0))
            painter.drawLine(int(rect.left() + 5), int(rect.top() + LS), int(rect.left() + 5), int(rect.top() + LS * 3))
            painter.drawLine(int(rect.left() + 15), int(rect.top() + LS), int(rect.left() + 15), int(rect.top() + LS * 3))
            return
        painter.setFont(font)
        painter.setPen(QPen(QColor(STAFF_COLOR)))
        painter.drawText(QPointF(rect.left() + 3, rect.bottom() + y_offset), sym)

    def _draw_key_signature(self, painter: QPainter, rect: QRectF, t_idx: int):
        track = self.tracks[t_idx]
        if track.clef == "Clave de Percusión": return 
        
        if self.key_sig_name == "Personalizada (Manual)": marks = track.custom_key_sig
        else: marks = KEY_SIG_DRAW.get(track.clef, {}).get(self.key_sig_name, [])
        if not marks: return
        font = QFont("Georgia", 10)
        painter.setFont(font)
        painter.setPen(QPen(QColor(STAFF_COLOR)))
        for i, mark in enumerate(marks):
            if isinstance(mark, tuple): pitch, acc = mark
            else: continue
            symbol  = "♯" if acc == "sharp" else "♭"
            x       = rect.left() + 38 + i * 9
            dummy_y = rect.top() + (STAFF_LINES - 1) * LS - pitch * (LS / 2)
            painter.drawText(QPointF(x, dummy_y + 4), symbol)

    def _draw_time_signature(self, painter: QPainter, rect: QRectF, t_idx: int):
        num, denom = self.time_signature
        track      = self.tracks[t_idx]
        
        if track.clef == "Clave de Percusión": key_marks = 0
        elif self.key_sig_name == "Personalizada (Manual)": key_marks = len(track.custom_key_sig)
        else: key_marks = len(KEY_SIG_DRAW.get(track.clef, {}).get(self.key_sig_name, []))
        
        offset = 50 + key_marks * 10
        font   = QFont("Georgia", 13, QFont.Weight.Bold)
        painter.setFont(font)
        painter.setPen(QPen(QColor(STAFF_COLOR)))
        mid_y = rect.top() + STAFF_HEIGHT / 2
        painter.drawText(QPointF(rect.left() + offset, mid_y - 0.5), str(num))
        painter.drawText(QPointF(rect.left() + offset, mid_y + 14),  str(denom))

    def _draw_ledger_lines(self, painter: QPainter, x: float, pitch: int, t_idx: int, m_idx: int, color: QColor):
        if self.tracks[t_idx].clef == "Clave de Percusión": return 
        painter.setPen(QPen(color, 1.3))
        lo, hi = 0, 8
        p = lo - 2
        while p >= pitch - 1:
            painter.drawLine(QPointF(x - 9, self._y_from_pitch(p, t_idx, m_idx)), QPointF(x + 9, self._y_from_pitch(p, t_idx, m_idx)))
            p -= 2
        p = hi + 2
        while p <= pitch + 1:
            painter.drawLine(QPointF(x - 9, self._y_from_pitch(p, t_idx, m_idx)), QPointF(x + 9, self._y_from_pitch(p, t_idx, m_idx)))
            p += 2

    def _draw_rest(self, painter: QPainter, x: float, y_center: float, duration: float, voice: int):
        y_off = {0: -10, 1: 10, 2: -25, 3: 25}.get(voice, 0)
        bl    = y_center - LS + y_off

        if duration >= 4: painter.drawRect(QRectF(x - 9, bl - 3, 18, 6))
        elif duration >= 2: painter.drawRect(QRectF(x - 9, bl + LS - 3, 18, 6))
        elif duration >= 1: painter.drawPolyline([QPointF(x - 6, bl), QPointF(x - 2, bl + 8), QPointF(x + 2, bl), QPointF(x + 6, bl + 8)])
        else:
            flags = 1
            if duration <= 0.25:  flags = 2
            if duration <= 0.125: flags = 3
            if duration <= 0.0625: flags = 4
            stem_top = bl + 5 - (flags - 1) * 6
            painter.drawLine(QPointF(x, stem_top), QPointF(x, bl + 18))
            for i in range(flags):
                y_pos = stem_top + (i * 6)
                painter.drawEllipse(QRectF(x - 4, y_pos - 3, 5, 5))
                painter.drawArc(QRectF(x - 2, y_pos - 2, 7, 8), 20 * 16, 140 * 16)

    def _draw_note(self, painter: QPainter, x: float, y: float, note: Note, t_idx: int, m_idx: int, color: QColor, is_sel: bool, voice: int, suppress_flags: bool = False):
        is_perc = (self.tracks[t_idx].clef == "Clave de Percusión")
        inst_val = self.tracks[t_idx].instrument
        
        if note.lyric:
            font_l = QFont("Georgia", 12)
            painter.setFont(font_l)
            painter.setPen(QPen(QColor(NOTE_COLOR)))
            lyric_y = self._staff_y_base(t_idx, m_idx) + 40 + voice * 15
            painter.drawText(QPointF(x - 8, lyric_y), note.lyric)
            painter.setPen(QPen(color, 1.6))

        if note.is_rest:
            self._draw_rest(painter, x, self._y_from_pitch(4, t_idx, m_idx), note.duration, voice)
            if note.dotted:
                y_off = {0: -10, 1: 10, 2: -25, 3: 25}.get(voice, 0)
                painter.drawEllipse(QRectF(x + 10, self._y_from_pitch(4, t_idx, m_idx) - 6 + y_off, 4, 4))
            return

        if is_sel:
            painter.setPen(QPen(color, 2.0))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(QRectF(x - 10, y - 10, 20, 20))

        if note.accidental and not is_perc:
            font = QFont("Georgia", 9)
            painter.setFont(font)
            sym = {"sharp": "♯", "flat": "♭", "natural": "♮"}.get(note.accidental, "")
            painter.setPen(QPen(color))
            painter.drawText(QPointF(x - 15, y + 4), sym)

        stem_up = voice in [0, 2]
        hw, hh = 12.0, 8.5
        flags  = 0
        if note.duration <= 0.5:    flags = 1
        if note.duration <= 0.25:   flags = 2
        if note.duration <= 0.125:  flags = 3
        if note.duration <= 0.0625: flags = 4
        stem_len = 28 + max(0, flags - 2) * 6

        if note.articulation == "Staccato":
            staccato_y = y + 12 if stem_up else y - 12
            painter.setBrush(QBrush(color))
            painter.drawEllipse(QRectF(x - 2, staccato_y, 4, 4))
        elif note.articulation == "Acento":
            accent_y = y + 15 if stem_up else y - 15
            painter.setPen(QPen(color, 1.5))
            painter.drawLine(QPointF(x - 6, accent_y - 3), QPointF(x + 2, accent_y))
            painter.drawLine(QPointF(x - 6, accent_y + 3), QPointF(x + 2, accent_y))
        elif note.articulation == "Calderón":
            cy = y - 20 if stem_up else y + 20
            painter.setPen(QPen(color, 1.5))
            painter.drawArc(QRectF(x - 8, cy - 6, 16, 12), 0, 180 * 16 if stem_up else -180 * 16)
            painter.setBrush(QBrush(color))
            painter.drawEllipse(QRectF(x - 1.5, cy - 2 if stem_up else cy + 2, 3, 3))
        elif note.articulation == "Lig. Prolongación":
            painter.setPen(QPen(color, 1.5))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            path = QPainterPath()
            path.moveTo(x + 6, y + 2)
            path.quadTo(x + 15, y + (10 if stem_up else -6), x + 24, y + 2)
            painter.drawPath(path)

        if note.dotted:
            painter.setBrush(QBrush(color))
            painter.drawEllipse(QRectF(x + hw / 2 + 4, y - 2, 4, 4))

        n_style = 'oval'
        if is_perc: n_style, _ = get_percussion_visuals(inst_val, note.pitch)

        if n_style == 'x':
            painter.setPen(QPen(color, 2.0))
            painter.drawLine(QPointF(x - 5, y - 5), QPointF(x + 5, y + 5))
            painter.drawLine(QPointF(x - 5, y + 5), QPointF(x + 5, y - 5))
        elif n_style == 'triangle':
            painter.setPen(QPen(color, 2.0))
            painter.drawPolyline([QPointF(x, y - 5), QPointF(x - 6, y + 4), QPointF(x + 6, y + 4), QPointF(x, y - 5)])
        else:
            head_rect = QRectF(x - hw / 2, y - hh / 2, hw, hh)
            if note.duration >= 2:
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.setPen(QPen(color, 2.0))
            else:
                painter.setBrush(QBrush(color))
                painter.setPen(QPen(color, 1.6))
            painter.drawEllipse(head_rect)

        self._draw_ledger_lines(painter, x, note.pitch, t_idx, m_idx, color)

        if note.duration < 4:
            painter.setPen(QPen(color, 1.6))
            x_stem_off = 0 if is_perc and n_style != 'oval' else (hw / 2 - 1)
            y_stem_off = 5 if is_perc and n_style != 'oval' else 0
            
            if not suppress_flags:
                if stem_up:
                    xs = x + x_stem_off
                    painter.drawLine(QPointF(xs, y - y_stem_off), QPointF(xs, y - stem_len))
                    for i in range(flags):
                        fy = y - stem_len + 2 + i * 6
                        painter.drawArc(QRectF(xs - 2, fy, 16, 16), 40 * 16, -180 * 16)
                else:
                    xs = x - x_stem_off + (2 if is_perc and n_style != 'oval' else 0)
                    painter.drawLine(QPointF(xs, y + y_stem_off), QPointF(xs, y + stem_len))
                    for i in range(flags):
                        fy = y + stem_len - 18 - i * 6
                        painter.drawArc(QRectF(xs - 12, fy, 16, 16), 220 * 16, 180 * 16)

    def _draw_preview(self, painter: QPainter):
        if not self.hover_pos: return
        x, y    = self.hover_pos
        c_color = VOICE_COLORS[self.current_voice]
        painter.setOpacity(0.38)
        painter.setBrush(QBrush(QColor(c_color)))
        painter.setPen(QPen(QColor(c_color), 1.2))
        
        t_idx = self.active_track_idx
        track = self.tracks[t_idx]
        is_perc = track.clef == "Clave de Percusión"
        
        if self.insert_rest:
            m_idx = self.selected_measure
            self._draw_rest(painter, x, self._y_from_pitch(4, t_idx, m_idx), self.current_duration, self.current_voice)
        else:
            n_style = 'oval'
            if is_perc:
                pitch = self._pitch_from_y(y, t_idx, self.selected_measure)
                n_style, drum_name = get_percussion_visuals(track.instrument, pitch)
                
                font_t = QFont("Georgia", 10, QFont.Weight.Bold)
                painter.setFont(font_t)
                painter.drawText(QPointF(x + 15, y + 4), drum_name)

            if n_style == 'x':
                painter.setPen(QPen(QColor(c_color), 2.0))
                painter.drawLine(QPointF(x - 5, y - 5), QPointF(x + 5, y + 5))
                painter.drawLine(QPointF(x - 5, y + 5), QPointF(x + 5, y - 5))
            elif n_style == 'triangle':
                painter.setPen(QPen(QColor(c_color), 2.0))
                painter.drawPolyline([QPointF(x, y - 5), QPointF(x - 6, y + 4), QPointF(x + 6, y + 4), QPointF(x, y - 5)])
            else:
                painter.drawEllipse(QRectF(x - 6, y - 4.25, 12, 8.5))
                
        painter.setOpacity(1.0)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            x, y = self._canvas_xy(event)
            res = self._measure_index_from_pos(x, y)
            if res is not None:
                self.active_track_idx = res[0]
                if self.on_track_changed:
                    self.on_track_changed(res[0])
                if self.on_edit_track_requested:
                    self.on_edit_track_requested()

    def mouseMoveEvent(self, event):
        x, y = self._canvas_xy(event)

        if self.current_tool == "notes":
            hover_key = self._note_at_pos(x, y)
            if self.dragging and self.selected_note:
                self.setCursor(Qt.CursorShape.ClosedHandCursor)
            elif hover_key:
                self.setCursor(Qt.CursorShape.PointingHandCursor)
            else:
                self.setCursor(Qt.CursorShape.ArrowCursor)
        else:
            self.setCursor(Qt.CursorShape.CrossCursor)

        if self.dragging and self.active_expr and self.current_tool in ['cresc', 'decresc', 'trill', 'volta1', 'volta2', 'slur']:
            _, expr = self.active_expr
            expr.length = max(10.0, x - expr.x)
            self.update()
            return

        if self.dragging and self.selected_note and self.current_tool == "notes":
            t_idx, m_idx, n_idx = self.selected_note
            note       = self.tracks[t_idx].measures[m_idx][n_idx]
            new_pitch  = self._pitch_from_y(y, t_idx, m_idx)
            is_perc    = self.tracks[t_idx].clef == "Clave de Percusión"
            
            if new_pitch != note.pitch:
                note.pitch = new_pitch
                midi_note = pitch_to_midi(note.pitch, note.accidental, self.tracks[t_idx].clef, is_percussion=is_perc)
                if is_perc and self.tracks[t_idx].instrument < -1:
                    midi_note = abs(self.tracks[t_idx].instrument)
                self.synth.audition(program=self.tracks[t_idx].instrument, note=midi_note, duration_ms=150, is_percussion=is_perc, velocity=self.tracks[t_idx].volume)
            
            note.x_shift = 0.0
            base_x       = self._note_x(t_idx, m_idx, n_idx, self._measure_rect(t_idx, m_idx), ignore_shift=True)
            note.x_shift = x - base_x
            self.update()
            return

        res = self._measure_index_from_pos(x, y)
        if res is not None:
            t_idx, m_idx = res
            self.selected_measure = m_idx
            if self.active_track_idx != t_idx:
                self.active_track_idx = t_idx
                if self.on_track_changed:
                    self.on_track_changed(t_idx)
            pitch          = self._pitch_from_y(y, t_idx, m_idx)
            self.hover_pos = (x, self._y_from_pitch(pitch, t_idx, m_idx))
            
            note_name = ""
            if self.tracks[t_idx].clef != "Clave de Percusión":
                midi_n = pitch_to_midi(pitch, self.current_accidental, self.tracks[t_idx].clef)
                octave = (midi_n // 12) - 1
                note_name = f"{MIDI_NOTE_NAMES[midi_n % 12]}{octave}"
            else:
                _, note_name = get_percussion_visuals(self.tracks[t_idx].instrument, pitch)
                
            self.status_hint.emit(f"🎵 {note_name}  │  Compás {m_idx+1}  │  Pista: {self.tracks[t_idx].name}  │  Zoom: {self.zoom:.1f}x")
        else:
            self.hover_pos = None
            self.status_hint.emit("")
        self.update()

    def mousePressEvent(self, event):
        event.accept() # NUEVO FIX: Aceptar evento para liberar recursos UI
        x, y = self._canvas_xy(event)

        if event.button() == Qt.MouseButton.RightButton:
            self.save_state()
            if self.current_tool in ["key_sharp", "key_flat"]:
                if self.active_track().custom_key_sig:
                    self.active_track().custom_key_sig.pop()
                    self.update()
                return

            key = self._note_at_pos(x, y)
            if key:
                t_idx, m_idx, n_idx = key
                del self.tracks[t_idx].measures[m_idx][n_idx]
                if self.selected_note == key:
                    self.selected_note = None
                self.update()
                return

            expr_key = self._expr_at_pos(x, y)
            if expr_key:
                t_idx, expr = expr_key
                self.tracks[t_idx].expressions.remove(expr)
                self.update()
            return

        if event.button() != Qt.MouseButton.LeftButton: return

        self.save_state()
        self.setFocus() # NUEVO FIX: El Canvas reclama el foco inmediatamente

        if self.current_tool in ["key_sharp", "key_flat"]:
            res = self._measure_index_from_pos(x, y)
            if res is not None:
                t_idx, m_idx = res
                pitch = self._pitch_from_y(y, t_idx, m_idx)
                acc   = "sharp" if self.current_tool == "key_sharp" else "flat"
                self.tracks[t_idx].custom_key_sig.append((pitch, acc))
                self.key_sig_name = "Personalizada (Manual)"
                if self.on_key_sig_changed:
                    self.on_key_sig_changed("Personalizada (Manual)")
                self.update()
            return

        if self.current_tool == "text":
            self.active_track().expressions.append(Expression('text', self.current_dyn_text, x, y))
            self.update(); return
        elif self.current_tool == "breath":
            self.active_track().expressions.append(Expression('breath', "", x, y))
            self.update(); return
        elif self.current_tool in ["cresc", "decresc", "trill", "volta1", "volta2", "slur"]:
            expr = Expression(self.current_tool, "", x, y, 10.0)
            self.active_track().expressions.append(expr)
            self.active_expr = (self.active_track_idx, expr)
            self.dragging    = True
            self.update(); return

        key = self._note_at_pos(x, y)
        if key:
            self.selected_note = key
            self.dragging      = True
            self.hover_pos     = None
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            
            t_idx, m_idx, n_idx = key
            note = self.tracks[t_idx].measures[m_idx][n_idx]
            is_perc = self.tracks[t_idx].clef == "Clave de Percusión"
            midi_note = pitch_to_midi(note.pitch, note.accidental, self.tracks[t_idx].clef, is_percussion=is_perc)
            if is_perc and self.tracks[t_idx].instrument < -1:
                midi_note = abs(self.tracks[t_idx].instrument)
                
            self.synth.audition(program=self.tracks[t_idx].instrument, note=midi_note, duration_ms=200, is_percussion=is_perc, velocity=self.tracks[t_idx].volume)
            self.update()
            return

        res = self._measure_index_from_pos(x, y)
        if res is None: return
        t_idx, m_idx = res

        if not self._can_add_note(t_idx, m_idx, self.current_duration, self.current_dotted, self.current_tuplet, self.current_voice):
            self._rhythm_error_measure = m_idx
            QTimer.singleShot(600, self._clear_rhythm_error)
            self._last_error = f"⚠️ Compás lleno en Voz {self.current_voice + 1}"
            self.update()
            return

        pitch    = self._pitch_from_y(y, t_idx, m_idx)
        
        is_perc = self.tracks[t_idx].clef == "Clave de Percusión"
        midi_note = pitch_to_midi(pitch, self.current_accidental, self.tracks[t_idx].clef, is_percussion=is_perc)
        
        if not is_perc:
            is_valid, msg = self.validator.validate_instrument_range(self.tracks[t_idx].name, midi_note)
            if not is_valid:
                self._last_warning = msg
        
        new_note = Note(
            pitch=pitch, duration=self.current_duration,
            is_rest=self.insert_rest, accidental=self.current_accidental,
            articulation=self.current_articulation, dotted=self.current_dotted,
            tuplet=self.current_tuplet, lyric=self.current_lyric, voice=self.current_voice
        )
        self.tracks[t_idx].measures[m_idx].append(new_note)

        if not self.insert_rest:
            if is_perc and self.tracks[t_idx].instrument < -1:
                midi_note = abs(self.tracks[t_idx].instrument)
            self.synth.audition(program=self.tracks[t_idx].instrument, note=midi_note, duration_ms=400, is_percussion=is_perc, velocity=self.tracks[t_idx].volume)

        if self.current_lyric and self.on_lyric_consumed:
            self.on_lyric_consumed()

        self.selected_note = None
        self._last_error   = None
        self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging    = False
            self.active_expr = None
            if self.current_tool == "notes":
                self.setCursor(Qt.CursorShape.ArrowCursor)

    def wheelEvent(self, event):
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            delta = event.angleDelta().y()
            if delta > 0: self.zoom = min(ZOOM_MAX, round(self.zoom + ZOOM_STEP, 2))
            else:         self.zoom = max(ZOOM_MIN, round(self.zoom - ZOOM_STEP, 2))
            self._update_size()
            self.update()
            self.status_hint.emit(f"🔍 Zoom: {self.zoom:.1f}x")
        else:
            super().wheelEvent(event)

    def keyPressEvent(self, event):
        key = event.key()
        mod = event.modifiers()

        if Qt.Key.Key_0 <= key <= Qt.Key.Key_9:
            if mod & Qt.KeyboardModifier.KeypadModifier:
                tool_name = NUMPAD_TOOL_MAP.get(key)
                if tool_name:
                    self.tool_requested.emit(tool_name)
                    self.status_hint.emit(f"🎨 Herramienta: {tool_name}")
                return
            else:
                if Qt.Key.Key_2 <= key <= Qt.Key.Key_7:
                    self.input_octave = key - Qt.Key.Key_0
                    self.status_hint.emit(f"🎼 Octava: {self.input_octave}")
                return

        if mod & Qt.KeyboardModifier.ControlModifier:
            if key == Qt.Key.Key_Z:
                if mod & Qt.KeyboardModifier.ShiftModifier: self.redo()
                else: self.undo()
                return
            if key in (Qt.Key.Key_Y,): self.redo(); return
            if key == Qt.Key.Key_C: self._copy_measure(); return
            if key == Qt.Key.Key_V: self._paste_measure(); return
            if key in (Qt.Key.Key_Plus, Qt.Key.Key_Equal):
                self.zoom = min(ZOOM_MAX, round(self.zoom + ZOOM_STEP, 2))
                self._update_size(); self.update(); return
            if key == Qt.Key.Key_Minus:
                self.zoom = max(ZOOM_MIN, round(self.zoom - ZOOM_STEP, 2))
                self._update_size(); self.update(); return
            if key == Qt.Key.Key_Up: self.input_octave = min(7, self.input_octave + 1); return
            if key == Qt.Key.Key_Down: self.input_octave = max(1, self.input_octave - 1); return

        if key in KEY_NOTE_MAP and not self.is_playing:
            note_name = KEY_NOTE_MAP[key]
            self._insert_note_by_name(note_name)
            return

        if key == Qt.Key.Key_Space and not self.is_playing:
            old_rest = self.insert_rest
            self.insert_rest = True
            self._insert_note_at_selected_measure()
            self.insert_rest = old_rest
            return

        if key in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace) and not self.is_playing:
            self._delete_last_note()
            return

        super().keyPressEvent(event)

    def _insert_note_by_name(self, name: str):
        ti = self.active_track_idx
        mi = self.selected_measure
        if mi >= len(self.tracks[ti].measures): return
        if not self._can_add_note(ti, mi, self.current_duration, self.current_dotted, self.current_tuplet, self.current_voice):
            self._last_error = f"⚠️ Compás {mi+1} lleno"
            return

        self.save_state()
        
        is_perc = self.tracks[ti].clef == "Clave de Percusión"
        if is_perc:
            pitch = 4 
        else:
            pitch = midi_to_canvas_pitch(12 * (self.input_octave + 1) + C_MAJOR_OFFSETS[NOTE_NAME_TO_STEP[name]], self.tracks[ti].clef)
            
        new_note = Note(pitch=pitch, duration=self.current_duration, is_rest=False, accidental=self.current_accidental,
                        articulation=self.current_articulation, dotted=self.current_dotted,
                        tuplet=self.current_tuplet, lyric=self.current_lyric, voice=self.current_voice)
        self.tracks[ti].measures[mi].append(new_note)
        
        midi_note = pitch_to_midi(pitch, self.current_accidental, self.tracks[ti].clef, is_percussion=is_perc)
        if is_perc and self.tracks[ti].instrument < -1:
            midi_note = abs(self.tracks[ti].instrument)
        self.synth.audition(program=self.tracks[ti].instrument, note=midi_note, duration_ms=400, is_percussion=is_perc, velocity=self.tracks[ti].volume)
        self.update()

    def _insert_note_at_selected_measure(self):
        ti = self.active_track_idx; mi = self.selected_measure
        if not self._can_add_note(ti, mi, self.current_duration, self.current_dotted, self.current_tuplet, self.current_voice): return
        self.save_state()
        new_note = Note(pitch=4, duration=self.current_duration, is_rest=True, dotted=self.current_dotted, tuplet=self.current_tuplet, voice=self.current_voice)
        self.tracks[ti].measures[mi].append(new_note)
        self.update()

    def _delete_last_note(self):
        ti = self.active_track_idx; mi = self.selected_measure
        if not self.tracks[ti].measures[mi]: return
        self.save_state()
        self.tracks[ti].measures[mi].pop()
        self.update()

    def _copy_measure(self):
        ti = self.active_track_idx; mi = self.selected_measure
        if mi < len(self.tracks[ti].measures):
            self._copy_buffer = copy.deepcopy(self.tracks[ti].measures[mi])
            self._copied_measure_idx = mi
            self._copied_track_idx = ti
            self.status_hint.emit(f"📋 Compás {mi+1} copiado")
            self.update()

    def _paste_measure(self):
        if self._copy_buffer is None: return
        ti = self.active_track_idx
        target_mi = self.selected_measure
        if target_mi < len(self.tracks[ti].measures):
            self.save_state()
            self.tracks[ti].measures[target_mi] = copy.deepcopy(self._copy_buffer)
            self.status_hint.emit(f"📋 Pegado en compás {target_mi+1}")
            self.update()

    def _clear_rhythm_error(self):
        self._rhythm_error_measure = None
        self.update()

    def get_unrolled_measures(self, t_idx: int) -> List[Tuple[int, List[Note]]]:
        unrolled:  List[Tuple[int, List[Note]]] = []
        repeated:  Set[int] = set()
        track      = self.tracks[t_idx]
        i          = 0
        while i < len(track.measures):
            unrolled.append((i, track.measures[i]))
            if i in self.repeat_ends and i not in repeated:
                repeated.add(i)
                starts = [s for s in self.repeat_starts if s <= i]
                i = starts[-1] if starts else 0
                continue
            i += 1
        return unrolled

    def prepare_visual_playback(self):
        beat_ms = (60.0 / self.current_bpm) * 1000
        self.playback_events = []
        
        any_solo = any(t.solo for t in self.tracks)

        for t_idx, track_data in enumerate(self.tracks):
            if track_data.mute: continue
            if any_solo and not track_data.solo: continue
            
            unrolled      = self.get_unrolled_measures(t_idx)
            measure_start = 0.0

            for _, (m_idx, measure) in enumerate(unrolled):
                voice_time = [measure_start] * 4
                for n_idx, note in enumerate(measure):
                    v   = getattr(note, 'voice', 0)
                    dur = note.duration * 1.5 if note.dotted else note.duration
                    dur *= TUPLET_RATIOS.get(note.tuplet, 1.0)
                    if note.articulation == "Calderón": dur *= 2.0
                    dur_ms = dur * beat_ms

                    self.playback_events.append({
                        'start':   voice_time[v],
                        'end':     voice_time[v] + dur_ms,
                        't_idx':   t_idx,
                        'm_idx':   m_idx,
                        'n_idx':   n_idx,
                        'is_rest': note.is_rest,
                    })
                    voice_time[v] += dur_ms
                beats_ms = self._beats_per_measure() * beat_ms
                measure_start += beats_ms

    def start_visual_playback(self):
        self.is_playing      = True
        self.play_start_time = time.time() * 1000
        if self._play_timer is not None:
            self._play_timer.stop()
            try: self._play_timer.timeout.disconnect()
            except RuntimeError: pass
        self._play_timer = QTimer(self)
        self._play_timer.timeout.connect(self._update_playback)
        self._play_timer.start(25)
        
        if self.metronome_on:
            self._start_metronome()

    def stop_visual_playback(self):
        self.is_playing    = False
        self.playing_notes = []
        if self._play_timer is not None: self._play_timer.stop()
        if self._metro_timer is not None: self._metro_timer.stop()
        self.update()

    def _update_playback(self):
        elapsed      = (time.time() * 1000) - self.play_start_time
        self.playing_notes = []
        active_event = None

        for ev in self.playback_events:
            if ev['start'] <= elapsed <= ev['end']:
                if not ev['is_rest']:
                    self.playing_notes.append((ev['t_idx'], ev['m_idx'], ev['n_idx']))
                if active_event is None:
                    active_event = ev

        if active_event:
            t_idx = active_event['t_idx']
            m_idx = active_event['m_idx']
            n_idx = active_event['n_idx']

            top_rect = self._measure_rect(0, m_idx)
            bot_rect = self._measure_rect(len(self.tracks) - 1, m_idx)
            self.cursor_rect = QRectF(top_rect.left(), top_rect.top(), top_rect.width(), bot_rect.bottom() - top_rect.top())

            nx      = self._note_x(t_idx, m_idx, n_idx, top_rect, ignore_shift=True)
            measure = self.tracks[t_idx].measures[m_idx]
            if n_idx + 1 < len(measure):
                next_x = self._note_x(t_idx, m_idx, n_idx + 1, top_rect, ignore_shift=True)
                if next_x <= nx: next_x = nx + 20
            else:
                next_x = top_rect.right()

            span     = max(1, active_event['end'] - active_event['start'])
            progress = (elapsed - active_event['start']) / span
            self.cursor_x = nx + (next_x - nx) * progress

        if self.playback_events:
            max_end = max(e['end'] for e in self.playback_events)
            if elapsed > max_end + 500:
                self.stop_visual_playback()
                return
        self.update()
        
    def _start_metronome(self):
        beat_ms = int((60.0 / self.current_bpm) * 1000)
        if self._metro_timer: self._metro_timer.stop()
        self._metro_timer = QTimer(self)
        self._metro_timer.timeout.connect(self._metro_tick)
        self._metro_timer.start(beat_ms)

    def _metro_tick(self):
        self.synth.audition(program=0, note=76, duration_ms=50, is_percussion=True, velocity=90)

    def export_midi(self, filepath: str) -> bool:
        if not MIDO_AVAILABLE: return False
        
        self.synth.close() 
        
        tpb      = 480
        tempo_us = int(60_000_000 / self.current_bpm)
        mid      = mido.MidiFile(ticks_per_beat=tpb)

        meta_track = mido.MidiTrack()
        mid.tracks.append(meta_track)
        meta_track.append(mido.MetaMessage("set_tempo", tempo=tempo_us, time=0))

        any_solo = any(t.solo for t in self.tracks)

        for t_idx, track_data in enumerate(self.tracks):
            if track_data.mute: continue
            if any_solo and not track_data.solo: continue
            
            velocity_base = int((track_data.volume / 100) * 82)
            
            dyn_map = {}
            for expr in track_data.expressions:
                if expr.extype == 'text':
                    m_res = self._measure_index_from_pos(expr.x, expr.y)
                    if m_res is not None:
                        vols = {'ppp': 20, 'pp': 35, 'p': 50, 'mp': 65, 'mf': 82, 'f': 98, 'ff': 112, 'fff': 127}
                        if expr.text in vols: dyn_map[m_res[1]] = int((vols[expr.text] * track_data.volume) / 100)

            unrolled = self.get_unrolled_measures(t_idx)
            is_perc  = track_data.instrument < 0
            chan = 9 if is_perc else _safe_midi_channel(t_idx)

            for voice_id in range(4):
                track = mido.MidiTrack()
                mid.tracks.append(track)
                
                if not is_perc:
                    track.append(mido.Message('program_change', program=track_data.instrument, time=0, channel=chan))

                current_velocity = velocity_base
                tied_pitch       = None
                accumulated_ticks = 0

                custom_steps: Dict[int, str] = {}
                if self.key_sig_name == "Personalizada (Manual)":
                    for p, a in track_data.custom_key_sig:
                        s = get_musical_step(p, track_data.clef)
                        custom_steps[s] = a

                for m_idx, measure in unrolled:
                    if m_idx in dyn_map: current_velocity = dyn_map[m_idx]
                    measure_accs: Dict[int, str] = {}
                    voice_notes = [n for n in measure if getattr(n, 'voice', 0) == voice_id]

                    if not voice_notes:
                        ticks = int(self._beats_per_measure() * tpb)
                        track.append(mido.Message("note_on",  note=60, velocity=0, time=ticks, channel=chan))
                        track.append(mido.Message("note_off", note=60, velocity=0, time=0,     channel=chan))
                        continue

                    for note in voice_notes:
                        base_dur = note.duration
                        if note.dotted: base_dur *= 1.5
                        base_dur *= TUPLET_RATIOS.get(note.tuplet, 1.0)
                        if note.articulation == "Calderón": base_dur *= 2.0
                        ticks = int(base_dur * tpb)

                        if note.is_rest:
                            if tied_pitch is not None:
                                track.append(mido.Message("note_off", note=tied_pitch, velocity=current_velocity, time=accumulated_ticks, channel=chan))
                                tied_pitch = None; accumulated_ticks = 0
                            track.append(mido.Message("note_on",  note=60, velocity=0, time=ticks, channel=chan))
                            track.append(mido.Message("note_off", note=60, velocity=0, time=0,     channel=chan))
                        else:
                            step     = get_musical_step(note.pitch, track_data.clef)
                            eff_acc: Optional[str] = None
                            if note.accidental:
                                eff_acc = note.accidental
                                measure_accs[step] = eff_acc
                            elif step in measure_accs:
                                eff_acc = measure_accs[step]
                            else:
                                if self.key_sig_name == "Personalizada (Manual)": eff_acc = custom_steps.get(step)
                                else: eff_acc = KEY_SIG_STEPS.get(self.key_sig_name, {}).get(step)

                            midi_note  = pitch_to_midi(note.pitch, eff_acc, track_data.clef, is_percussion=is_perc)
                            if is_perc and track_data.instrument < -1:
                                midi_note = abs(track_data.instrument)
                                
                            real_ticks = ticks
                            vel        = current_velocity

                            if note.articulation == "Staccato": real_ticks = int(ticks * 0.5)
                            elif note.articulation == "Acento": vel = min(127, int(vel * 1.3))

                            if tied_pitch is not None:
                                if midi_note == tied_pitch:
                                    accumulated_ticks += ticks
                                    if note.articulation != "Lig. Prolongación":
                                        track.append(mido.Message("note_off", note=tied_pitch, velocity=vel, time=accumulated_ticks, channel=chan))
                                        tied_pitch = None; accumulated_ticks = 0
                                    continue
                                else:
                                    track.append(mido.Message("note_off", note=tied_pitch, velocity=vel, time=accumulated_ticks, channel=chan))
                                    tied_pitch = None; accumulated_ticks = 0

                            if note.articulation == "Lig. Prolongación":
                                track.append(mido.Message("note_on",  note=midi_note, velocity=vel, time=0, channel=chan))
                                tied_pitch        = midi_note
                                accumulated_ticks = real_ticks
                            else:
                                track.append(mido.Message("note_on",  note=midi_note, velocity=vel, time=0,          channel=chan))
                                track.append(mido.Message("note_off", note=midi_note, velocity=vel, time=real_ticks, channel=chan))
                                if note.articulation == "Staccato":
                                    gap = ticks - real_ticks
                                    track.append(mido.Message("note_on",  note=60, velocity=0, time=gap, channel=chan))
                                    track.append(mido.Message("note_off", note=60, velocity=0, time=0,   channel=chan))

                if tied_pitch is not None:
                    track.append(mido.Message("note_off", note=tied_pitch, velocity=current_velocity, time=accumulated_ticks, channel=chan))
        mid.save(filepath)
        return True

    def play_midi(self) -> bool:
        if not MIDO_AVAILABLE: return False
        self.synth.close()
        tmp = tempfile.NamedTemporaryFile(suffix=".mid", delete=False)
        tmp.close()
        if not self.export_midi(tmp.name): return False
        try:
            if   sys.platform == "darwin": subprocess.Popen(["open",     tmp.name])
            elif sys.platform == "win32":  os.startfile(tmp.name)
            else:                          subprocess.Popen(["xdg-open", tmp.name])
            self.prepare_visual_playback()
            QTimer.singleShot(1200, self.start_visual_playback)
            return True
        except Exception:
            return False

# ══════════════════════════════════════════════════════════════════════════════
#  VENTANA PRINCIPAL MEJORADA
# ══════════════════════════════════════════════════════════════════════════════

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎼 Compositor Pro 2.0 - ULTIMATE EDITION (Mejorado)")
        self._apply_style()

        self.canvas = ScoreCanvas(measures_count=DEFAULT_MEASURES)
        self.canvas.on_key_sig_changed   = self._sync_key_sig_combo
        self.canvas.on_modified_changed  = self._update_title
        self.canvas.on_track_changed     = self._sync_track_ui
        self.canvas.on_edit_track_requested = self._on_edit_track
        self.canvas.on_tracks_rebuilt    = self._rebuild_mixer
        self.canvas.status_hint.connect(self._on_status_hint)
        self.canvas.tool_requested.connect(self._on_tool_shortcut)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setWidget(self.canvas)
        self.scroll_area.setStyleSheet("QScrollArea { border: 1px solid #2C2C3A; background: #ECEFF1; }")

        self._err_timer = QTimer(self)
        self._err_timer.timeout.connect(self._poll_canvas_error)
        self._err_timer.start(150)

        main_widget = QWidget()
        main_lay    = QVBoxLayout(main_widget)
        main_lay.setSpacing(0)
        main_lay.setContentsMargins(0, 0, 0, 0)

        main_lay.addWidget(self._build_metadata_toolbar())
        main_lay.addWidget(self._build_toolbar_1())
        main_lay.addWidget(self._build_toolbar_3())
        main_lay.addWidget(self._build_toolbar_2())
        
        work_w = QWidget()
        work_lay = QHBoxLayout(work_w)
        work_lay.setContentsMargins(0, 0, 0, 0)
        work_lay.setSpacing(0)

        self._mixer_panel = QWidget()
        self._mixer_panel.setFixedWidth(300)
        self._mixer_panel.setStyleSheet("background: #0E0E16; border-right: 2px solid #2C2C3A;")
        self._mixer_layout = QVBoxLayout(self._mixer_panel)
        self._mixer_layout.setContentsMargins(6, 6, 6, 6)
        self._mixer_layout.setSpacing(2)

        mixer_title = QLabel("  🎛️  MIXER DE ORQUESTA")
        mixer_title.setStyleSheet(f"color: {ACCENT_COLOR}; font-size: 12px; font-weight: bold; padding: 6px 0; border-bottom: 1px solid #2C2C3A;")
        self._mixer_layout.addWidget(mixer_title)
        self._mixer_rows: List[TrackMixerRow] = []
        self._rebuild_mixer()
        self._mixer_layout.addStretch()

        work_lay.addWidget(self._mixer_panel)
        work_lay.addWidget(self.scroll_area, 1)
        main_lay.addWidget(work_w, 1)

       # Configuración del piano
        self._piano_visible = True
        self._piano_widget = PianoKeyboardWidget(start_octave=2, num_octaves=5)
        self._piano_widget.note_pressed.connect(self._on_piano_key_pressed)
        main_lay.addWidget(self._piano_widget)

        # --- SECCIÓN DE PUBLICIDAD ---
        self.ad_view = QWebEngineView()
        self.ad_view.setFixedHeight(100) 
        self.ad_view.setFocusPolicy(Qt.FocusPolicy.NoFocus) 
        self.ad_view.load(QUrl("https://www.google.com")) 
        main_lay.addWidget(self.ad_view)
        # ---------------------------------------------------

        # Asignar el layout principal
        self.setCentralWidget(main_widget)

        # Configurar la barra de estado
        self.status = QStatusBar()
        self.status.setStyleSheet("QStatusBar { background: #0C0C12; color: #9A9080; font-size: 11px; border-top: 1px solid #2C2C3A; }")
        self.setStatusBar(self.status)

        # Mensajes de inicio
        parts = []
        parts.append("✓ mido" if MIDO_AVAILABLE else "✗ mido (pip install mido)")
        parts.append("🎧 Synth: ON" if self.canvas.synth.port_name else "🔇 Synth: OFF")
        parts.append("✓ Validaciones Musicales Activas")
        self._flash_status("  │  ".join(parts), 8000)

        self._setup_shortcuts()
    def _rebuild_mixer(self):
        for row in self._mixer_rows:
            self._mixer_layout.removeWidget(row)
            row.deleteLater()
        self._mixer_rows.clear()

        colors = ["#3498DB", "#E74C3C", "#27AE60", "#F39C12"] + VOICE_COLORS
        for i, track in enumerate(self.canvas.tracks):
            c = colors[i % len(colors)]
            row = TrackMixerRow(i, track, c)
            row.mute_changed.connect(self._on_mixer_mute)
            row.solo_changed.connect(self._on_mixer_solo)
            row.volume_changed.connect(self._on_mixer_volume)
            row.select_requested.connect(self._on_mixer_select)
            self._mixer_layout.insertWidget(self._mixer_layout.count()-1, row)
            self._mixer_rows.append(row)

        self._sync_mixer_selection()

    def _sync_mixer_selection(self):
        for i, row in enumerate(self._mixer_rows):
            row.set_selected(i == self.canvas.active_track_idx)

    def _on_mixer_mute(self, t_idx: int, muted: bool):
        self.canvas.tracks[t_idx].mute = muted
        self.canvas.update()

    def _on_mixer_solo(self, t_idx: int, soloed: bool):
        self.canvas.tracks[t_idx].solo = soloed
        self.canvas.update()

    def _on_mixer_volume(self, t_idx: int, vol: int):
        self.canvas.tracks[t_idx].volume = vol

    def _on_mixer_select(self, t_idx: int):
        self.canvas.active_track_idx = t_idx
        if self.canvas.on_track_changed: self.canvas.on_track_changed(t_idx)
        self._sync_track_ui(t_idx)
        self._sync_mixer_selection()
        
        track = self.canvas.tracks[t_idx]
        is_perc = track.clef == "Clave de Percusión"
        if is_perc:
            mn = 38 if track.instrument == -1 else abs(track.instrument)
            self.canvas.synth.audition(0, mn, 200, True, track.volume)
        else:
            mn = pitch_to_midi(2, None, track.clef)
            self.canvas.synth.audition(track.instrument, mn, 400, False, track.volume)
        self.canvas.update()

    def _on_piano_key_pressed(self, midi_note: int):
        ti = self.canvas.active_track_idx
        track = self.canvas.tracks[ti]
        mi = self.canvas.selected_measure
        if mi >= len(track.measures): return
        if not self.canvas._can_add_note(ti, mi, self.canvas.current_duration, self.canvas.current_dotted, self.canvas.current_tuplet, self.canvas.current_voice):
            self.canvas._last_error = f"⚠️ Compás {mi+1} lleno"
            return
            
        self.canvas.save_state()
        
        is_perc = track.clef == "Clave de Percusión"
        if is_perc:
            pitch = 4
            self.canvas.synth.audition(program=0, note=midi_note, duration_ms=250, is_percussion=True, velocity=track.volume)
        else:
            pitch = midi_to_canvas_pitch(midi_note, track.clef)
            self.canvas.synth.audition(program=track.instrument, note=midi_note, duration_ms=400, is_percussion=False, velocity=track.volume)
            
        new_note = Note(pitch=pitch, duration=self.canvas.current_duration, is_rest=False,
                        accidental=self.canvas.current_accidental, articulation=self.canvas.current_articulation,
                        dotted=self.canvas.current_dotted, tuplet=self.canvas.current_tuplet,
                        lyric=self.canvas.current_lyric, voice=self.canvas.current_voice)
        track.measures[mi].append(new_note)
        self.canvas.update()

    def _sync_track_ui(self, t_idx: int):
        track = self.canvas.tracks[t_idx]
        self.clef_combo.blockSignals(True)
        self.clef_combo.setCurrentText(track.clef)
        self.clef_combo.blockSignals(False)

        self.inst_combo.blockSignals(True)
        inst_name = next((k for k, v in MIDI_INSTRUMENTS.items() if v == track.instrument), "Piano Acústico")
        self.inst_combo.setCurrentText(inst_name)
        self.inst_combo.blockSignals(False)
        self._sync_mixer_selection()

    def _update_title(self, is_mod: bool):
        base = "🎼 Compositor Pro 2.0 - ULTIMATE (Mejorado)"
        self.setWindowTitle(base + (" *" if is_mod else ""))

    def _on_status_hint(self, text: str):
        if text: 
            self.status.showMessage(text, 5000)

    def _on_tool_shortcut(self, tool_name: str):
        self.tool_combo.setCurrentText(tool_name)

    def closeEvent(self, event):
        self.canvas.synth.close()
        if self.canvas.is_modified:
            reply = QMessageBox.question(self, '💾 Guardar cambios', 
                '¿Deseas guardar el proyecto antes de salir?',
                QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel, 
                QMessageBox.StandardButton.Save)
            if reply == QMessageBox.StandardButton.Save:
                self._on_save_project()
                if self.canvas.is_modified: event.ignore()
                else: event.accept()
            elif reply == QMessageBox.StandardButton.Cancel: event.ignore()
            else: event.accept()
        else: event.accept()

    def _apply_style(self):
        self.setStyleSheet(f"""
            QMainWindow, QWidget {{
                background-color: #111118;
            }}
            QPushButton, QComboBox, QSpinBox, QLineEdit {{
                background-color: #18181F;
                color: #DDD5C0;
                border: 1px solid #2C2C3A;
                padding: 6px 10px;
                border-radius: 5px;
                font-size: 11px;
                font-weight: 500;
            }}
            QPushButton:hover, QComboBox:hover, QSpinBox:hover, QLineEdit:focus {{
                border: 1px solid {PRIMARY_COLOR};
                background-color: #1A1A2E;
            }}
            QPushButton:pressed {{
                background-color: #252530;
            }}
            QLabel {{
                color: #A8A070;
                font-size: 11px;
            }}
            QCheckBox {{
                color: #DDD5C0;
                font-size: 11px;
            }}
            QCheckBox::indicator {{
                width: 16px;
                height: 16px;
            }}
            QStatusBar {{
                background: #0C0C12;
                color: #9A9080;
                border-top: 1px solid #2C2C3A;
            }}
            QComboBox QAbstractItemView {{
                background: #18181F;
                color: #DDD5C0;
                selection-background-color: {PRIMARY_COLOR};
            }}
            QScrollBar:vertical {{
                border: none;
                background: #18181F;
                width: 14px;
                margin: 0px;
            }}
            QScrollBar::handle:vertical {{
                background: #4A4A5A;
                min-height: 30px;
                border-radius: 7px;
                margin: 2px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: {ACCENT_COLOR};
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
            QScrollBar:horizontal {{
                border: none;
                background: #18181F;
                height: 14px;
                margin: 0px;
            }}
            QScrollBar::handle:horizontal {{
                background: #4A4A5A;
                min-width: 30px;
                border-radius: 7px;
                margin: 2px;
            }}
            QScrollBar::handle:horizontal:hover {{
                background: {ACCENT_COLOR};
            }}
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
                width: 0px;
            }}
            QAbstractScrollArea::corner {{
                background: #111118;
            }}
        """)

    def _build_metadata_toolbar(self) -> QWidget:
        toolbar_widget = QWidget()
        toolbar_widget.setStyleSheet("background: #0C0C12; border-bottom: 1px solid #2C2C3A;")
        row = QHBoxLayout(toolbar_widget)
        row.setSpacing(8)
        row.setContentsMargins(8, 6, 8, 6)
        
        self.title_edit = QLineEdit(self.canvas.score_title)
        self.comp_edit  = QLineEdit(self.canvas.score_composer)
        self.arr_edit   = QLineEdit(self.canvas.score_arranger)
        self.title_edit.setPlaceholderText("📝 Título de la obra")
        self.comp_edit.setPlaceholderText("🎵 Compositor")
        self.arr_edit.setPlaceholderText("🎼 Arreglista")
        self.title_edit.setMaximumWidth(200)
        self.comp_edit.setMaximumWidth(150)
        self.arr_edit.setMaximumWidth(150)

        def update_meta(attr, t):
            self.canvas.save_state()
            setattr(self.canvas, attr, t)
            self.canvas.update()

        self.title_edit.editingFinished.connect(lambda: [update_meta('score_title', self.title_edit.text()), self.canvas.setFocus()])
        self.comp_edit.editingFinished.connect(lambda:  [update_meta('score_composer', self.comp_edit.text()), self.canvas.setFocus()])
        self.arr_edit.editingFinished.connect(lambda:   [update_meta('score_arranger', self.arr_edit.text()), self.canvas.setFocus()])

        row.addWidget(QLabel("📝")); row.addWidget(self.title_edit)
        row.addWidget(QLabel("🎵")); row.addWidget(self.comp_edit)
        row.addWidget(QLabel("🎼")); row.addWidget(self.arr_edit)
        row.addStretch()
        return toolbar_widget

    def _build_toolbar_1(self) -> QWidget:
        toolbar_widget = QWidget()
        toolbar_widget.setStyleSheet("background: #0E0E16; border-bottom: 1px solid #2C2C3A;")
        row = QHBoxLayout(toolbar_widget)
        row.setSpacing(6)
        row.setContentsMargins(8, 4, 8, 4)

        def combo(items, current=None, tooltip=""):
            cb = QComboBox()
            cb.addItems(items)
            if current: cb.setCurrentText(current)
            if tooltip: cb.setToolTip(tooltip)
            cb.setFocusPolicy(Qt.FocusPolicy.NoFocus) # NUEVO: Evita que el foco se robe del canvas
            return cb

        self.voice_combo = combo(["Voz 1", "Voz 2", "Voz 3", "Voz 4"], "Voz 1", "Selecciona la voz polifónica")
        self.voice_combo.setStyleSheet(f"color: {ACCENT_COLOR}; font-weight: bold;")
        self.clef_combo = combo(CLEFS, "Clave de Sol", "Clave musical del instrumento")
        self.inst_combo = combo(list(MIDI_INSTRUMENTS.keys()), "Piano Acústico", "Instrumento MIDI")
        self.dur_combo  = combo(list(DURATIONS.keys()), "Negra ♩", "Duración de la nota")
        self.acc_combo  = combo(list(ACCIDENTALS.keys()), "—", "Alteración (sostenido/bemol)")
        self.art_combo  = combo(ARTICULATIONS, "—", "Articulación de la nota")
        self.time_combo = combo(list(TIME_SIGNATURES.keys()), "4/4", "Compás de la obra")
        self.key_combo  = combo(list(KEY_SIGNATURES_COMPLETE.keys()), "C Mayor", "Tonalidad de la obra")
        self.tup_combo  = combo(list(TUPLET_RATIOS.keys()), "Normal", "Grupo rítmico")

        self.voice_combo.currentIndexChanged.connect(lambda idx: [setattr(self.canvas, 'current_voice', idx), self.canvas.setFocus()])

        def update_track_sound(text):
            inst_val = MIDI_INSTRUMENTS.get(text, 0)
            is_perc = inst_val < 0
            if is_perc: self.clef_combo.setCurrentText("Clave de Percusión")
            track = self.canvas.active_track()
            track.instrument = inst_val
            clean_name = text.split("/")[0].strip()
            if "(Múltiple)" in clean_name: clean_name = "Percusión"
            track.name = clean_name
            self.canvas.update()
            self._rebuild_mixer()
            
            if is_perc: mn = 38 if inst_val == -1 else abs(inst_val)
            else: mn = pitch_to_midi(4, None, self.clef_combo.currentText())
            self.canvas.synth.audition(inst_val, mn, 300, is_perc, track.volume)
            self.canvas.setFocus()

        self.clef_combo.currentTextChanged.connect(lambda c: [self.canvas.set_clef(c), self.canvas.setFocus()])
        self.inst_combo.currentTextChanged.connect(update_track_sound)
        self.dur_combo.currentTextChanged.connect(self._on_duration_changed)
        self.acc_combo.currentTextChanged.connect(self._on_accidental_changed)
        self.art_combo.currentTextChanged.connect(self._on_articulation_changed)
        self.time_combo.currentTextChanged.connect(self._on_time_sig_changed)
        self.key_combo.currentTextChanged.connect(lambda k: [self.canvas.set_key_signature(k), self.canvas.setFocus()])
        self.tup_combo.currentTextChanged.connect(lambda t: [setattr(self.canvas, 'current_tuplet', t), self.canvas.setFocus()])

        self.dot_check  = QCheckBox("Puntillo .")
        self.dot_check.setToolTip("Aumenta duración a 1.5x")
        self.dot_check.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.dot_check.toggled.connect(lambda c: [setattr(self.canvas, 'current_dotted', c), self.canvas.setFocus()])
        
        self.rest_check = QCheckBox("Silencio")
        self.rest_check.setToolTip("Insertar silencio en lugar de nota")
        self.rest_check.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.rest_check.toggled.connect(lambda c: [self.canvas.set_insert_rest(c), self.canvas.setFocus()])
        
        self.metro_chk = QCheckBox("🥁 Metrónomo")
        self.metro_chk.setToolTip("Activar metrónomo en reproducción")
        self.metro_chk.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.metro_chk.toggled.connect(lambda c: [setattr(self.canvas, 'metronome_on', c), self.canvas.setFocus()])

        labels_widgets = [
            ("🎼 VOZ", self.voice_combo),
            ("🎼 CLAVE", self.clef_combo),
            ("🎧 SONIDO", self.inst_combo),
            ("⏱️ DUR", self.dur_combo),
            ("🎼 COMPÁS", self.time_combo),
            ("🎵 TONALIDAD", self.key_combo),
        ]
        
        for lbl_text, widget in labels_widgets:
            row.addWidget(QLabel(lbl_text))
            row.addWidget(widget)
            row.addSpacing(4)

        row.addWidget(QLabel("📦 GRUPO"))
        row.addWidget(self.tup_combo)
        row.addSpacing(8)
        row.addWidget(self.dot_check)
        row.addWidget(self.rest_check)
        row.addWidget(self.metro_chk)
        
        row.addStretch()
        
        row.addWidget(QLabel("🔍 ZOOM"))
        btn_zm = QPushButton("−")
        btn_zm.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        btn_zm.setFixedSize(28, 28)
        btn_zp = QPushButton("+")
        btn_zp.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        btn_zp.setFixedSize(28, 28)
        self.zoom_lbl = QLabel("1.0x")
        self.zoom_lbl.setStyleSheet(f"color: {ACCENT_COLOR}; font-weight: bold; min-width: 40px; text-align: center;")
        btn_zm.clicked.connect(self._zoom_out)
        btn_zp.clicked.connect(self._zoom_in)
        btn_zm.setToolTip("Alejarse (Ctrl+−)")
        btn_zp.setToolTip("Acercarse (Ctrl++)")
        row.addWidget(btn_zm)
        row.addWidget(self.zoom_lbl)
        row.addWidget(btn_zp)
        row.addSpacing(8)

        btn_open = QPushButton("📁 Abrir")
        btn_save = QPushButton("💾 Guardar")
        btn_open.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        btn_save.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        btn_open.setToolTip("Abrir proyecto (Ctrl+O)")
        btn_save.setToolTip("Guardar proyecto (Ctrl+S)")
        btn_open.clicked.connect(self._on_open_project)
        btn_save.clicked.connect(self._on_save_project)
        row.addWidget(btn_open)
        row.addWidget(btn_save)
        
        return toolbar_widget

    def _build_toolbar_3(self) -> QWidget:
        toolbar_widget = QWidget()
        toolbar_widget.setStyleSheet("background: #0C0C12; border-bottom: 1px solid #2C2C3A;")
        row = QHBoxLayout(toolbar_widget)
        row.setSpacing(6)
        row.setContentsMargins(8, 4, 8, 4)

        self.tool_combo = QComboBox()
        self.tool_combo.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.tool_combo.addItems([
            "Insertar Notas", "Texto Dinámico", "Crescendo (<)", "Decrescendo (>)",
            "Trino (tr ~)", "Casilla 1", "Casilla 2", "Ligadura (Expresión)",
            "Marca Respiración (')", "Armadura Manual (♯)", "Armadura Manual (♭)",
        ])
        self.tool_combo.setToolTip("Herramienta de edición")
        self.tool_combo.currentTextChanged.connect(self._on_tool_changed)

        self.dyn_combo = QComboBox()
        self.dyn_combo.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.dyn_combo.addItems(["ppp", "pp", "p", "mp", "mf", "f", "ff", "fff"])
        self.dyn_combo.setCurrentText("mf")
        self.dyn_combo.setToolTip("Nivel dinámico")
        self.dyn_combo.currentTextChanged.connect(lambda t: [setattr(self.canvas, 'current_dyn_text', t), self.canvas.setFocus()])

        self.lyric_edit = QLineEdit()
        self.lyric_edit.setPlaceholderText("🎵 Sílaba (Ej: Dios, -a, -mos...)")
        self.lyric_edit.setMaximumWidth(150)
        self.lyric_edit.setToolTip("Escribir letra/sílaba")
        self.lyric_edit.textChanged.connect(lambda t: setattr(self.canvas, 'current_lyric', t))
        self.lyric_edit.editingFinished.connect(lambda: self.canvas.setFocus())
        self.canvas.on_lyric_consumed = lambda: self.lyric_edit.setText("")

        row.addWidget(QLabel("🎨 HERRAMIENTA"))
        row.addWidget(self.tool_combo)
        row.addSpacing(10)
        row.addWidget(QLabel("📊 DINÁMICA"))
        row.addWidget(self.dyn_combo)
        row.addWidget(self.acc_combo)
        row.addWidget(self.art_combo)
        row.addSpacing(10)
        row.addWidget(QLabel("🎵 LETRA"))
        row.addWidget(self.lyric_edit, 1)
        row.addStretch()
        
        row.addWidget(QLabel("🎼 OCTAVA"))
        self.oct_spin = QSpinBox()
        self.oct_spin.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.oct_spin.setRange(1, 7)
        self.oct_spin.setValue(4)
        self.oct_spin.setFixedWidth(50)
        self.oct_spin.setToolTip("Octava de entrada (2-7)")
        self.oct_spin.valueChanged.connect(lambda v: [setattr(self.canvas, 'input_octave', v), self.canvas.setFocus()])
        row.addWidget(self.oct_spin)
        
        return toolbar_widget

    def _build_toolbar_2(self) -> QWidget:
        toolbar_widget = QWidget()
        toolbar_widget.setStyleSheet("background: #0E0E16; border-bottom: 1px solid #2C2C3A;")
        row = QHBoxLayout(toolbar_widget)
        row.setSpacing(6)
        row.setContentsMargins(8, 4, 8, 4)

        row.addWidget(QLabel("🎼 ORQUESTA"))
        btn_add_track  = QPushButton("➕ Pista")
        btn_edit_track = QPushButton("⚙️ Editar")
        btn_del_track  = QPushButton("➖ Pista")
        for btn in [btn_add_track, btn_edit_track, btn_del_track]:
            btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            
        btn_add_track.setToolTip("Agregar nueva pista")
        btn_edit_track.setToolTip("Editar pista activa")
        btn_del_track.setToolTip("Eliminar pista activa")
        btn_add_track.clicked.connect(self._on_add_track)
        btn_edit_track.clicked.connect(self._on_edit_track)
        btn_del_track.clicked.connect(lambda: [self.canvas.remove_track(), self.canvas.setFocus()])
        row.addWidget(btn_add_track)
        row.addWidget(btn_edit_track)
        row.addWidget(btn_del_track)
        row.addSpacing(20)

        row.addWidget(QLabel("📏 COMPASES"))
        btn_add_measure = QPushButton("➕")
        btn_del_measure = QPushButton("➖")
        btn_rep_start   = QPushButton("|: REP")
        btn_rep_end     = QPushButton(":| FIN")
        for btn in [btn_add_measure, btn_del_measure, btn_rep_start, btn_rep_end]:
            btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        btn_add_measure.setToolTip("Agregar compás")
        btn_del_measure.setToolTip("Eliminar compás")
        btn_rep_start.setToolTip("Marcar inicio de repetición")
        btn_rep_end.setToolTip("Marcar fin de repetición")
        btn_add_measure.clicked.connect(lambda: [self.canvas.add_measure(), self.canvas.setFocus()])
        btn_del_measure.clicked.connect(lambda: [self.canvas.remove_measure(), self.canvas.setFocus()])
        btn_rep_start.clicked.connect(lambda: [self.canvas.toggle_repeat_start(), self.canvas.setFocus()])
        btn_rep_end.clicked.connect(lambda: [self.canvas.toggle_repeat_end(), self.canvas.setFocus()])
        row.addWidget(btn_add_measure)
        row.addWidget(btn_del_measure)
        row.addSpacing(10)
        row.addWidget(btn_rep_start)
        row.addWidget(btn_rep_end)
        row.addSpacing(20)

        self.bpm_spin = QSpinBox()
        self.bpm_spin.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.bpm_spin.setRange(30, 300)
        self.bpm_spin.setValue(120)
        self.bpm_spin.setSuffix(" BPM")
        self.bpm_spin.setToolTip("Tempo en pulsos por minuto")
        self.bpm_spin.valueChanged.connect(lambda v: setattr(self.canvas, 'current_bpm', v))
        self.bpm_spin.editingFinished.connect(self._on_bpm_editing_finished)

        row.addWidget(QLabel("⏱️ TEMPO"))
        row.addWidget(self.bpm_spin)
        row.addSpacing(10)

        btn_undo  = QPushButton("↶ Deshacer")
        btn_redo  = QPushButton("⮎ Rehacer")
        btn_clear = QPushButton("⊘ Limpiar")
        btn_play  = QPushButton("▶ Reproducir")
        btn_play.setStyleSheet(f"background-color:{ACCENT_COLOR}; color:#000; font-weight:bold;")
        btn_stop  = QPushButton("⏹ Detener")
        btn_midi  = QPushButton("⬇ MIDI")
        btn_png   = QPushButton("🖼 PNG")
        btn_pdf   = QPushButton("📄 PDF")

        for btn in (btn_undo, btn_redo, btn_clear, btn_play, btn_stop, btn_midi, btn_png, btn_pdf):
            btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        btn_undo.setToolTip("Deshacer (Ctrl+Z)")
        btn_redo.setToolTip("Rehacer (Ctrl+Shift+Z)")
        btn_clear.setToolTip("Limpiar partitura")
        btn_play.setToolTip("Reproducir (Espacio)")
        btn_stop.setToolTip("Detener reproducción")
        btn_midi.setToolTip("Exportar MIDI")
        btn_png.setToolTip("Exportar PNG")
        btn_pdf.setToolTip("Exportar PDF")

        btn_undo.clicked.connect(self._on_undo)
        btn_redo.clicked.connect(self._on_redo)
        btn_clear.clicked.connect(self._on_clear)
        btn_play.clicked.connect(self._on_play)
        btn_stop.clicked.connect(lambda: [self.canvas.stop_visual_playback(), self.canvas.setFocus()])
        btn_midi.clicked.connect(self._on_export_midi)
        btn_png.clicked.connect(self._on_export_png)
        btn_pdf.clicked.connect(self._on_export_pdf)

        for btn in (btn_undo, btn_redo, btn_clear, btn_play, btn_stop, btn_midi, btn_png, btn_pdf):
            row.addWidget(btn)
            
        row.addStretch()
        b_piano = QPushButton("🎹")
        b_piano.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        b_piano.setFixedSize(36, 36)
        b_piano.setToolTip("Mostrar/Ocultar teclado")
        b_piano.clicked.connect(self._toggle_piano)
        row.addWidget(b_piano)
        
        return toolbar_widget

    def _setup_shortcuts(self):
        act_undo = QAction("Deshacer", self)
        act_undo.setShortcut(QKeySequence.StandardKey.Undo)
        act_undo.triggered.connect(self._on_undo)
        self.addAction(act_undo)

        act_redo = QAction("Rehacer", self)
        act_redo.setShortcuts([QKeySequence("Ctrl+Y"), QKeySequence("Ctrl+Shift+Z")])
        act_redo.triggered.connect(self._on_redo)
        self.addAction(act_redo)

    def _toggle_piano(self):
        self._piano_visible = not self._piano_visible
        self._piano_widget.setVisible(self._piano_visible)
        self.canvas.setFocus()

    def _zoom_in(self):
        self.canvas.zoom = min(ZOOM_MAX, round(self.canvas.zoom + ZOOM_STEP, 2))
        self.canvas._update_size(); self.canvas.update()
        self.zoom_lbl.setText(f"{self.canvas.zoom:.1f}x")
        self.canvas.setFocus()

    def _zoom_out(self):
        self.canvas.zoom = max(ZOOM_MIN, round(self.canvas.zoom - ZOOM_STEP, 2))
        self.canvas._update_size(); self.canvas.update()
        self.zoom_lbl.setText(f"{self.canvas.zoom:.1f}x")
        self.canvas.setFocus()

    def _sync_key_sig_combo(self, text: str):
        self.key_combo.blockSignals(True)
        self.key_combo.setCurrentText(text)
        self.key_combo.blockSignals(False)

    def _on_bpm_editing_finished(self):
        self.canvas.save_state()
        self.canvas.setFocus()

    def _on_add_track(self):
        dlg = TrackDialog(self, title="➕ Agregar Nueva Pista", synth=self.canvas.synth)
        if dlg.exec():
            name = dlg.name_edit.text()
            inst = MIDI_INSTRUMENTS[dlg.inst_combo.currentText()]
            clef = dlg.clef_combo.currentText()
            self.canvas.add_track(name, inst, clef)
            self._rebuild_mixer()
        self.canvas.setFocus()

    def _on_edit_track(self):
        track     = self.canvas.active_track()
        inst_name = next((k for k, v in MIDI_INSTRUMENTS.items() if v == track.instrument), "Piano Acústico")
        dlg = TrackDialog(self, title="⚙️ Editar Pista Actual", name=track.name, inst=inst_name, clef=track.clef, synth=self.canvas.synth)
        if dlg.exec():
            self.canvas.save_state()
            track.name       = dlg.name_edit.text()
            track.instrument = MIDI_INSTRUMENTS[dlg.inst_combo.currentText()]
            track.clef       = dlg.clef_combo.currentText()
            self.canvas.update()
            self._sync_track_ui(self.canvas.active_track_idx)
            self._rebuild_mixer()
        self.canvas.setFocus()

    def _on_tool_changed(self, text: str):
        mapping = {
            "Insertar Notas":          "notes",
            "Texto Dinámico":          "text",
            "Crescendo (<)":           "cresc",
            "Decrescendo (>)":         "decresc",
            "Trino (tr ~)":            "trill",
            "Casilla 1":               "volta1",
            "Casilla 2":               "volta2",
            "Ligadura (Expresión)":    "slur",
            "Marca Respiración (')":   "breath",
            "Armadura Manual (♯)":     "key_sharp",
            "Armadura Manual (♭)":     "key_flat",
        }
        self.canvas.current_tool = mapping.get(text, "notes")
        self.canvas.setFocus()

    def _on_duration_changed(self, text: str):
        self.canvas.set_duration(DURATIONS.get(text, 1.0))
        self.canvas.setFocus()

    def _on_accidental_changed(self, symbol: str):
        self.canvas.set_accidental(ACCIDENTALS.get(symbol))
        self.canvas.setFocus()

    def _on_articulation_changed(self, text: str):
        self.canvas.set_articulation(text)
        self.canvas.setFocus()

    def _on_time_sig_changed(self, sig: str):
        num, den = TIME_SIGNATURES.get(sig, (4, 4))
        current  = f"{self.canvas.time_signature[0]}/{self.canvas.time_signature[1]}"
        if sig == current: 
            self.canvas.setFocus()
            return
        resp = QMessageBox.question(self, "⏱️ Cambiar compás", 
            f"Cambiar a {sig} puede eliminar notas que excedan la nueva duración.\n¿Continuar?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
        if resp == QMessageBox.StandardButton.Yes: 
            self.canvas.set_time_signature(sig)
        else:
            self.time_combo.blockSignals(True)
            self.time_combo.setCurrentText(current)
            self.time_combo.blockSignals(False)
        self.canvas.setFocus()

    def _on_undo(self):
        if self.canvas.undo(): self._flash_status("↶ Acción deshecha")
        else: self._flash_status("⚠️ Nada que deshacer")
        self.canvas.setFocus()

    def _on_redo(self):
        if self.canvas.redo(): self._flash_status("⮎ Acción rehecha")
        else: self._flash_status("⚠️ Nada que rehacer")
        self.canvas.setFocus()

    def _on_clear(self):
        resp = QMessageBox.question(self, "⊘ Confirmar", 
            "¿Limpiar TODA la partitura y reiniciar tonalidad?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
        if resp == QMessageBox.StandardButton.Yes:
            self.canvas.clear()
            self.key_combo.blockSignals(True)
            self.key_combo.setCurrentText("C Mayor")
            self.key_combo.blockSignals(False)
            self.canvas.set_key_signature("C Mayor")
            self._flash_status("✓ Partitura limpiada. Tonalidad reseteada a Do Mayor.")
        self.canvas.setFocus()

    def _on_play(self):
        total = sum(len(m) for t in self.canvas.tracks for m in t.measures)
        if total == 0: 
            self._flash_status("⚠️ No hay notas para reproducir")
            self.canvas.setFocus()
            return
        if not MIDO_AVAILABLE: 
            QMessageBox.warning(self, "⚠️ mido no disponible", "Instala: pip install mido")
            self.canvas.setFocus()
            return
        if self.canvas.play_midi(): 
            self._flash_status(f"▶ Reproduciendo {total} notas a {self.canvas.current_bpm} BPM")
        else: 
            self._flash_status("❌ Error al abrir el reproductor MIDI")
        self.canvas.setFocus()

    def _on_save_project(self):
        path, _ = QFileDialog.getSaveFileName(self, "💾 Guardar Proyecto", f"{self.canvas.score_title}.comp", "Compositor Pro (*.comp)")
        if not path: 
            self.canvas.setFocus()
            return
        if not path.lower().endswith(".comp"): path += ".comp"
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(self.canvas.get_project_data(), f, indent=4, ensure_ascii=False)
            self.canvas.set_modified(False)
            self._flash_status(f"✓ Proyecto guardado: {os.path.basename(path)}")
        except Exception as e: 
            self._flash_status(f"❌ Error: {e}")
        self.canvas.setFocus()

    def _on_open_project(self):
        if self.canvas.is_modified:
            reply = QMessageBox.question(self, '❓ Cambios sin guardar', 
                '¿Deseas continuar y perder los cambios?',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.No: 
                self.canvas.setFocus()
                return

        path, _ = QFileDialog.getOpenFileName(self, "📁 Abrir Proyecto", "", "Compositor Pro (*.comp)")
        if not path: 
            self.canvas.setFocus()
            return
        try:
            with open(path, 'r', encoding='utf-8') as f: 
                data = json.load(f)
            self.canvas.load_project_data(data)
            self.title_edit.setText(self.canvas.score_title)
            self.comp_edit.setText(self.canvas.score_composer)
            self.arr_edit.setText(self.canvas.score_arranger)
            self.time_combo.blockSignals(True)
            self.time_combo.setCurrentText(f"{self.canvas.time_signature[0]}/{self.canvas.time_signature[1]}")
            self.time_combo.blockSignals(False)
            self.key_combo.blockSignals(True)
            self.key_combo.setCurrentText(self.canvas.key_sig_name)
            self.key_combo.blockSignals(False)
            self.bpm_spin.setValue(self.canvas.current_bpm)
            self._sync_track_ui(self.canvas.active_track_idx)
            self._rebuild_mixer()
            self.canvas.set_modified(False)
            self._flash_status(f"✓ Proyecto cargado: {os.path.basename(path)}")
        except Exception as e: 
            self._flash_status(f"❌ Error al cargar: {e}")
        self.canvas.setFocus()

    def _on_export_midi(self):
        if not MIDO_AVAILABLE: 
            self.canvas.setFocus()
            return
        path, _ = QFileDialog.getSaveFileName(self, "⬇ Guardar MIDI", f"{self.canvas.score_title}.mid", "Archivos MIDI (*.mid)")
        if path and self.canvas.export_midi(path): 
            self._flash_status(f"✓ MIDI guardado → {os.path.basename(path)}")
        self.canvas.setFocus()

    def _on_export_png(self):
        path, _ = QFileDialog.getSaveFileName(self, "🖼 Guardar Imagen", f"{self.canvas.score_title}.png", "Imágenes PNG (*.png)")
        if path and self.canvas.grab().save(path, "PNG"): 
            self._flash_status(f"✓ PNG guardado → {os.path.basename(path)}")
        self.canvas.setFocus()

    def _on_export_pdf(self):
        path, _ = QFileDialog.getSaveFileName(self, "Guardar PDF", f"{self.canvas.score_title}.pdf", "Archivos PDF (*.pdf)")
        
        if path:
            if not REPORTLAB_AVAILABLE:
                QMessageBox.warning(self, "Error", "Instala reportlab para exportar: pip install reportlab")
                self.canvas.setFocus()
                return
            
            try:
                pixmap = self.canvas.grab()
                temp_path = os.path.join(tempfile.gettempdir(), "temp_print_score.png")
                pixmap.save(temp_path, "PNG")
                
                c = rl_canvas.Canvas(path, pagesize=rl_landscape(A4))
                width, height = rl_landscape(A4)
                
                c.drawImage(temp_path, 20, 20, width=width-40, height=height-40, preserveAspectRatio=True)
                c.save()
                
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                
                self._flash_status(f"✓ PDF guardado correctamente → {os.path.basename(path)}")
                
            except Exception as e:
                QMessageBox.critical(self, "Error al crear PDF", f"Detalles: {str(e)}")
        self.canvas.setFocus()

    def _poll_canvas_error(self):
        if hasattr(self.canvas, "_last_error") and self.canvas._last_error:
            self._flash_status(self.canvas._last_error, 3000)
            self.canvas._last_error = None
        
        if hasattr(self.canvas, "_last_warning") and self.canvas._last_warning:
            self._flash_status(self.canvas._last_warning, 2500)
            self.canvas._last_warning = None

    def _flash_status(self, text: str, msec: int = 3000):
        self.status.showMessage(text, msec)
        self.zoom_lbl.setText(f"{self.canvas.zoom:.1f}x")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MainWindow()
    win.resize(1600, 900)
    win.show()
    sys.exit(app.exec())