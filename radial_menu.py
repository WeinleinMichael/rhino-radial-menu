# -*- coding: utf-8 -*-
"""
RADIAL - a radial (pie) menu for Rhino 7 / 8 (Windows & Mac)

The commands live in menu.txt next to this script.
Edit menu.txt, save, open the menu again - no restart needed.

Usage
- Move the mouse towards a node -> its submenu steps out
- Click a bar / node -> runs the Rhino command
- Keys: node letter (e.g. T), then W A S D Q E R for the entry
- Click the centre, right-click, Esc or Backspace -> back / close

Start (put this on a shortcut, alias or the Rhino startup commands):
  ! _-RunPythonScript "/path/to/radial_menu.py"
"""

import io
import os
import math
import time
import Rhino
import Eto.Forms as ef
import Eto.Drawing as ed

# ============================================================
#  MENU FILE
# ============================================================
# Leave empty to use menu.txt next to this script,
# or put a full path here to use a menu file somewhere else.
MENU_FILE = ""

DEFAULTS = {
    "radius": 95, "stagger": 14, "labels": True, "animate": True,
    "backplate": False, "backplate_alpha": 238, "auto_flip": True,
    "click_trigger": True, "sub_keys": "WASDQER",
}
_INT_KEYS = ("radius", "stagger", "backplate_alpha")
_BOOL_KEYS = ("labels", "animate", "backplate", "auto_flip", "click_trigger")
PALETTE = ["#8ab6ff", "#c6ef3b", "#ff5a3c", "#57c26a", "#e170d6",
           "#8fded2", "#ff8a2b", "#cfcfc9", "#b6a4ff", "#ffe14a"]

# Used when menu.txt is missing (it is then written next to the script).
DEFAULT_MENU_TXT = u'''# ==============================================================
#  RADIAL MENU for Rhino  -  menu.txt
#  Edit this file, save, open the menu again. No restart needed.
#  Datei bearbeiten, speichern, Menue neu oeffnen. Kein Neustart.
# ==============================================================
#
#  Lines starting with # are comments.
#
#  MAIN NODE (on the ring) with a submenu:
#      [A] English name | German subtitle | #color
#
#  SUBMENU ENTRY (belongs to the node above it):
#      - English name | German subtitle | _RhinoCommand
#
#  MAIN NODE that runs a command directly (no submenu):
#      [F] English name | German subtitle | #color | _RhinoCommand
#
#  - The letter in [ ] is the keyboard key for the node.
#  - Submenu keys are assigned automatically: W A S D Q E R
#    (first entry = W, second = A, ...). More than 7 entries
#    still work, but only with the mouse.
#  - German subtitle and #color are optional.
#  - The command is anything you could type into Rhino's
#    command line, including macros:  _-SetView _World _Top
#    Use the underscore (_Line) so it works in every Rhino language.
#  - Order on the ring: first node at the top, then clockwise.
#
# --------------------------------------------------------------
#  SETTINGS  (optional, delete a line to use the default)
# --------------------------------------------------------------
radius = 95             # ring size in px
stagger = 14            # how far the submenu bars step sideways
labels = on             # names next to the ring nodes
animate = on            # submenu slides in
backplate = off         # light disc behind the ring
backplate_alpha = 238   # disc opacity 0-255
auto_flip = on          # submenu flips side if it does not fit on screen
click_trigger = on      # Cmd+Shift+Click (Mac) / Ctrl+Shift+Click (Win) opens the menu
sub_keys = WASDQER      # keys for submenu entries, in order

# --------------------------------------------------------------
#  MENU
# --------------------------------------------------------------

[A] Analysis | Analyse | #8ab6ff
    - Zebra | Zebra | _Zebra
    - Environment Map | Umgebungs-Map | _EMap
    - Curvature Graph | Krümmungsgraph | _CurvatureGraph
    - Draft Angle | Entformungsschräge | _DraftAngleAnalysis

[C] Curve | Kurve | #c6ef3b
    - Control Point Curve | Kontrollpunktkurve | _Curve
    - Match Curve | Kurve anpassen | _MatchCrv
    - Adjustable Curve Blend | Anpassbare Kurvenüberblendung | _BlendCrv
    - Project to Surface | Auf Fläche projizieren | _Project
    - Rebuild | Neu aufbauen | _Rebuild
    - Duplicate Border | Rand duplizieren | _DupBorder
    - Extract Isocurve | Isokurve extrahieren | _ExtractIsoCurve

[T] Trim | Trimmen | #ff5a3c
    - Trim | Trimmen | _Trim
    - Untrim | Trimmung aufheben | _Untrim
    - Split | Teilen | _Split

[B] Build | Flächen erstellen | #57c26a
    - Loft | Loft | _Loft
    - Sweep 2 Rails | Extrusion entlang 2 Leitkurven | _Sweep2
    - Network Surface | Fläche aus Kurvennetz | _NetworkSrf
    - Extrude Curve | Kurve extrudieren | _ExtrudeCrv
    - Edge Surface | Fläche aus 2, 3 oder 4 Randkurven | _EdgeSrf

[D] Dimension | Bemaßen | #e170d6
    - Dimension | Bemaßung | _Dim
    - Text | Text | _Text

[H] Visibility | Sichtbarkeit | #8fded2
    - Hide | Ausblenden | _Hide
    - Show | Anzeigen | _Show
    - Show Selected | Ausgewählte anzeigen | _ShowSelected
    - Swap Hidden | Ausgeblendete und sichtbare tauschen | _HideSwap

[P] Clipping Plane | Schnittebene | #ff8a2b | _ClippingPlane

[F] Flip | Richtung umkehren | #cfcfc9 | _Flip

[S] Show Edges | Kanten anzeigen | #b6a4ff | _ShowEdges

[E] Edit | Bearbeiten | #ffe14a
    - Move | Verschieben | _Move
    - Join | Verbinden | _Join
    - Explode | Zerlegen | _Explode
    - Group | Gruppieren | _Group
    - Ungroup | Gruppe auflösen | _Ungroup
    - Mirror | Spiegeln | _Mirror
'''


def _script_dir():
    try:
        return os.path.dirname(os.path.abspath(__file__))
    except NameError:
        return os.path.expanduser("~")

SCRIPT_DIR = _script_dir()


def menu_path():
    return MENU_FILE or os.path.join(SCRIPT_DIR, "menu.txt")


def _is_color(f):
    if not f.startswith("#") or len(f) != 7:
        return False
    try:
        int(f[1:], 16)
        return True
    except ValueError:
        return False


def _fill(target, fields):
    """Sort the fields after the name into subtitle / color / command."""
    for f in fields:
        if not f:
            continue
        if _is_color(f):
            target["g"] = f
        elif f[0] in "_!-'":
            target["cmd"] = f
        elif not target.get("de"):
            target["de"] = f


def parse_menu(text):
    cfg = dict(DEFAULTS)
    menu = []
    warn = []
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.split(" #")[0].strip() if "=" in raw and not raw.strip().startswith(("[", "-")) else raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("["):
            close = line.find("]")
            if close < 2:
                warn.append(u"line %d: missing key, use [X] Name" % n)
                continue
            fields = [f.strip() for f in line[close + 1:].split("|")]
            node = {"k": line[1:close].strip().upper()[:1], "label": fields[0], "de": u"", "g": None}
            _fill(node, fields[1:])
            if "cmd" not in node:
                node["items"] = []
            menu.append(node)
        elif line.startswith("-"):
            if not menu or "items" not in menu[-1]:
                warn.append(u"line %d: entry without a [X] group above it" % n)
                continue
            fields = [f.strip() for f in line[1:].split("|")]
            it = {"label": fields[0], "de": u""}
            _fill(it, fields[1:])
            it.pop("g", None)
            if "cmd" not in it:
                warn.append(u"line %d: no command (it must start with _ ! or -)" % n)
                continue
            menu[-1]["items"].append(it)
        elif "=" in line:
            k, v = [p.strip() for p in line.split("=", 1)]
            k = k.lower()
            try:
                if k in _INT_KEYS:
                    cfg[k] = int(v)
                elif k in _BOOL_KEYS:
                    cfg[k] = v.lower() in ("1", "true", "yes", "on", "ja", "an")
                elif k == "sub_keys":
                    cfg[k] = v.replace(" ", "").upper() or DEFAULTS["sub_keys"]
                else:
                    warn.append(u"line %d: unknown setting '%s'" % (n, k))
            except ValueError:
                warn.append(u"line %d: '%s' needs a number" % (n, k))
        else:
            warn.append(u"line %d: not understood: %s" % (n, line))

    clean = []
    seen = set()
    for i, m in enumerate(menu):
        if "items" in m and not m["items"]:
            warn.append(u"group '%s' has no entries and was skipped" % m["label"])
            continue
        if m["k"] in seen:
            warn.append(u"key [%s] is used twice" % m["k"])
        seen.add(m["k"])
        if not m.get("g"):
            m["g"] = PALETTE[len(clean) % len(PALETTE)]
        for j, it in enumerate(m.get("items", [])):
            it["k"] = cfg["sub_keys"][j] if j < len(cfg["sub_keys"]) else u""
        clean.append(m)
    return cfg, clean, warn


def load_config():
    """(Re)read menu.txt and update the settings. Runs every time the menu opens."""
    global MENU, N, STEP, RADIUS, STAGGER, SHOW_LABELS, ANIMATE
    global BACKPLATE, PLATE, AUTO_FLIP, CLICK_TRIGGER, SUB_KEYS
    path = menu_path()
    text = None
    try:
        with io.open(path, "r", encoding="utf-8-sig") as f:
            text = f.read()
    except (IOError, OSError):
        text = DEFAULT_MENU_TXT
        try:
            with io.open(path, "w", encoding="utf-8") as f:
                f.write(DEFAULT_MENU_TXT)
            print(u"Radial: created " + path)
        except Exception:
            print(u"Radial: menu.txt not found, using the built-in menu")
    cfg, menu, warn = parse_menu(text)
    for w in warn:
        print(u"Radial menu.txt: " + w)
    if not menu:
        print(u"Radial: menu.txt has no usable entries, using the built-in menu")
        cfg, menu, _ = parse_menu(DEFAULT_MENU_TXT)
    MENU = menu
    N = len(MENU)
    STEP = 360.0 / N
    RADIUS = cfg["radius"]
    STAGGER = cfg["stagger"]
    SHOW_LABELS = cfg["labels"]
    ANIMATE = cfg["animate"]
    BACKPLATE = cfg["backplate"]
    PLATE = hexc("e9e8e3", max(0, min(255, cfg["backplate_alpha"])))
    AUTO_FLIP = cfg["auto_flip"]
    CLICK_TRIGGER = cfg["click_trigger"]
    SUB_KEYS = cfg["sub_keys"]

# ============================================================
#  TAPE-LOOK
# ============================================================
def hexc(h, a=255):
    h = h.lstrip("#")
    return ed.Color.FromArgb(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

INK = hexc("0d0d0d")
PAPER = hexc("f3f2ee")
MUTE = hexc("6e6d68")
CMD_DIM = hexc("0d0d0d", 140)
CATCH = ed.Color.FromArgb(0, 0, 0, 1)   # fast unsichtbar, faengt aber die Maus

FS_NONE = getattr(ed.FontStyle, "None")
FS_BOLD = ed.FontStyle.Bold

_names = None
def pick_font(cands, size, bold):
    global _names
    if _names is None:
        try:
            _names = set(f.Name for f in ed.Fonts.AvailableFontFamilies)
        except Exception:
            _names = set()
    style = FS_BOLD if bold else FS_NONE
    for c in cands:
        if c in _names:
            try:
                return ed.Font(c, size, style)
            except Exception:
                pass
    try:
        return ed.Fonts.Monospace(size, style)
    except Exception:
        return ed.Font(ed.SystemFont.Bold if bold else ed.SystemFont.Default, size)

MONO = ["JetBrains Mono", "SF Mono", "Menlo", "Consolas", "Courier New"]
COND = ["Archivo Condensed", "Archivo Narrow", "Bahnschrift SemiBold Condensed",
        "Bahnschrift Condensed", "Avenir Next Condensed", "Arial Narrow", "Helvetica Neue", "Arial"]

F_LABEL = pick_font(COND, 10.5, True)
F_KEY = pick_font(MONO, 8.0, True)
F_NODE = pick_font(MONO, 9.0, True)
F_SMALL = pick_font(MONO, 6.8, False)
F_DE = pick_font(COND, 7.5, False)
F_DE_RING = pick_font(COND, 6.5, False)

def fade(c, t):
    t = max(0.0, min(1.0, t))
    return ed.Color.FromArgb(c.Rb, c.Gb, c.Bb, int(c.Ab * t))

def tw(font, s):
    return font.MeasureString(s).Width

def th(font, s):
    return font.MeasureString(s).Height

# ============================================================
#  MENUE-FENSTER
# ============================================================
load_config()
DEAD = 18
NODE = 30.0
BAR_H = 36.0
KW = 26.0
GAP = 3.0


class Radial(object):
    def __init__(self):
        load_config()
        self.R = float(RADIUS)
        self.W = int(2 * (self.R + 26 + 5 * STAGGER + 320))
        self.H = int(2 * (self.R + 140))
        self.cx = self.W / 2.0
        self.cy = self.H / 2.0
        self.active = -1
        self.sub = -1
        self.dist = 0.0
        self.ang = None
        self.bars = []
        self.casc_t0 = 0.0
        self.fire = None
        self.fire_t0 = 0.0
        self.result = None
        self.closing = False
        self._build()

    # ---------- Geometrie ----------
    def node_pos(self, i):
        a = math.radians(i * STEP - 90)
        return self.cx + math.cos(a) * self.R, self.cy + math.sin(a) * self.R

    def compute_bars(self):
        self.bars = []
        if self.active < 0:
            return
        m = MENU[self.active]
        items = m.get("items")
        if not items:
            return
        px, py = self.node_pos(self.active)
        side = -1 if px < self.cx - 1 else 1
        bars = self._layout_bars(items, px, py, side)
        if AUTO_FLIP and self._overflow(bars) > 0:
            other = self._layout_bars(items, px, py, -side)
            if self._overflow(other) < self._overflow(bars):
                bars = other
        # vertikal ins Fenster schieben
        top = min(b["y"] for b in bars)
        bottom = max(b["y"] for b in bars) + BAR_H
        dy = 0.0
        if top < 4:
            dy = 4 - top
        elif bottom > self.H - 4:
            dy = (self.H - 4) - bottom
        for b in bars:
            b["y"] += dy
        self.bars = bars

    def _overflow(self, bars):
        o = 0.0
        for b in bars:
            o += max(0.0, 4 - b["x0"]) + max(0.0, b["x0"] + b["w"] - (self.W - 4))
        return o

    def _layout_bars(self, items, px, py, side):
        out = []
        n = len(items)
        for j, it in enumerate(items):
            lw = max(tw(F_LABEL, it["label"]), tw(F_DE, it.get("de", u"")))
            cw = tw(F_SMALL, it["cmd"])
            tbw = max(118.0, 9 + lw + 12 + cw + 10)
            ax = px + side * (26 + j * STAGGER)
            y = py - BAR_H / 2 + (j - (n - 1) / 2.0) * (BAR_H + 4)
            if side > 0:
                kx = ax
                tx = ax + KW + GAP
                x0 = ax
            else:
                kx = ax - KW
                tx = kx - GAP - tbw
                x0 = tx
            out.append({"kx": kx, "tx": tx, "tw": tbw, "y": y, "x0": x0,
                        "w": KW + GAP + tbw, "side": side, "item": it})
        return out

    def hit(self, x, y):
        for j, b in enumerate(self.bars):
            if b["x0"] <= x <= b["x0"] + b["w"] and b["y"] <= y <= b["y"] + BAR_H:
                return ("bar", j)
        if self.dist < DEAD:
            return ("center", None)
        if self.dist < self.R + 28:
            return ("node", int(round(self.ang / STEP)) % N)
        return ("out", None)

    def set_active(self, i):
        if i == self.active:
            return
        self.active = i
        self.sub = -1
        self.compute_bars()
        self.casc_t0 = time.time()
        if ANIMATE and self.bars:
            self.timer.Start()

    # ---------- Fenster ----------
    def _build(self):
        dlg = ef.Dialog()
        dlg.WindowStyle = getattr(ef.WindowStyle, "None")
        dlg.Resizable = False
        dlg.ShowInTaskbar = False
        dlg.Topmost = True
        dlg.BackgroundColor = ed.Colors.Transparent
        dlg.ClientSize = ed.Size(self.W, self.H)

        cv = ef.Drawable()
        cv.Size = ed.Size(self.W, self.H)
        cv.BackgroundColor = ed.Colors.Transparent
        cv.CanFocus = True

        cv.Paint += self.on_paint
        cv.MouseMove += self.on_move
        cv.MouseDown += self.on_down
        cv.KeyDown += self.on_key
        dlg.KeyDown += self.on_key
        dlg.Shown += self.on_shown
        dlg.LostFocus += self.on_lost

        timer = ef.UITimer()
        timer.Interval = 0.016
        timer.Elapsed += self.on_tick

        dlg.Content = cv
        self.dlg, self.cv, self.timer = dlg, cv, timer

    def show(self):
        mp = ef.Mouse.Position
        left = mp.X - self.W / 2.0
        top = mp.Y - self.H / 2.0
        try:
            wa = ef.Screen.FromPoint(mp).WorkingArea
            left = min(max(left, wa.X), wa.X + wa.Width - self.W)
            top = min(max(top, wa.Y), wa.Y + wa.Height - self.H)
        except Exception:
            pass
        # Ring bleibt an der Maus, solange er ins Fenster passt
        m = self.R + 70
        self.cx = min(max(mp.X - left, m), self.W - m)
        self.cy = min(max(mp.Y - top, m), self.H - m)
        self.dlg.Location = ed.Point(int(left), int(top))
        self.dlg.ShowModal(Rhino.UI.RhinoEtoApp.MainWindow)
        self.timer.Stop()
        if self.result:
            Rhino.RhinoApp.RunScript(self.result, False)

    def close(self):
        if self.closing:
            return
        self.closing = True
        self.timer.Stop()
        self.dlg.Close()

    def back(self):
        if self.active >= 0:
            self.set_active(-1)
            self.cv.Invalidate()
        else:
            self.close()

    def run(self, item, kind, idx):
        self.result = item["cmd"]
        self.fire = (kind, idx)
        self.fire_t0 = time.time()
        self.timer.Start()

    # ---------- Events ----------
    def on_shown(self, s, e):
        self.cv.Focus()

    def on_lost(self, s, e):
        if not self.fire:
            self.close()

    def on_tick(self, s, e):
        now = time.time()
        if self.fire:
            if now - self.fire_t0 > 0.17:
                self.close()
                return
        elif now - self.casc_t0 > 0.45:
            self.timer.Stop()
        self.cv.Invalidate()

    def on_move(self, s, e):
        if self.fire:
            return
        x, y = e.Location.X, e.Location.Y
        dx, dy = x - self.cx, y - self.cy
        self.dist = math.hypot(dx, dy)
        self.ang = (math.degrees(math.atan2(dy, dx)) + 90.0) % 360.0
        kind, v = self.hit(x, y)
        if kind == "bar":
            self.sub = v
        elif kind == "center":
            self.set_active(-1)
        elif kind == "node":
            self.set_active(v)
            self.sub = -1
        else:
            self.sub = -1
        self.cv.Invalidate()

    def on_down(self, s, e):
        if self.fire:
            return
        if e.Buttons == ef.MouseButtons.Alternate:
            self.back()
            return
        if e.Buttons != ef.MouseButtons.Primary:
            return
        self.on_move(s, e)
        kind, v = self.hit(e.Location.X, e.Location.Y)
        if kind == "bar":
            self.sub = v
            self.run(self.bars[v]["item"], "bar", v)
        elif kind == "center":
            self.back()
        elif kind == "node":
            self.set_active(v)
            if not MENU[v].get("items"):
                self.run(MENU[v], "node", v)
        elif self.dist > self.R + 60:
            self.close()
        self.cv.Invalidate()

    def on_key(self, s, e):
        if self.fire:
            return
        k = e.Key
        if k == ef.Keys.Escape or k == ef.Keys.Backspace:
            e.Handled = True
            self.back()
            return
        name = str(k)
        if len(name) != 1 or not name.isalpha():
            return
        L = name.upper()
        e.Handled = True
        m = MENU[self.active] if self.active >= 0 else None
        if m and m.get("items"):
            for j, it in enumerate(m["items"]):
                if it["k"] == L:
                    self.sub = j
                    self.run(it, "bar", j)
                    self.cv.Invalidate()
                    return
        for i, it in enumerate(MENU):
            if it["k"] == L:
                self.set_active(i)
                if not it.get("items"):
                    self.run(it, "node", i)
                self.cv.Invalidate()
                return

    # ---------- Zeichnen ----------
    def tag(self, g, font, text, x, y, fg, bg=PAPER, pad=3.0, avoid_bars=False):
        w, h = tw(font, text), th(font, text)
        if avoid_bars:
            for b in self.bars:
                if x - pad < b["x0"] + b["w"] and x + w + pad > b["x0"] and y < b["y"] + BAR_H and y + h > b["y"]:
                    return
        g.FillRectangle(bg, float(x - pad), float(y), float(w + 2 * pad), float(h))
        g.DrawText(font, fg, float(x), float(y), text)

    def flashing(self, kind, idx):
        if not self.fire or self.fire != (kind, idx):
            return False
        return int((time.time() - self.fire_t0) / 0.045) % 2 == 0

    def on_paint(self, s, e):
        g = e.Graphics
        g.AntiAlias = True
        R, cx, cy = self.R, self.cx, self.cy

        g.FillRectangle(CATCH, 0.0, 0.0, float(self.W), float(self.H))

        # Scheibe, Punktring, Skala
        if BACKPLATE:
            rp = R + 54
            g.FillEllipse(PLATE, float(cx - rp), float(cy - rp), float(2 * rp), float(2 * rp))
        dots = int(2 * math.pi * R / 6)
        for d in range(dots):
            a = 2 * math.pi * d / dots
            g.FillRectangle(fade(INK, 0.7), float(cx + math.cos(a) * R - 0.6), float(cy + math.sin(a) * R - 0.6), 1.2, 1.2)
        for d in range(0, 360, 15):
            a = math.radians(d)
            maj = d % 45 == 0
            r1 = R + 40
            r2 = r1 + (7 if maj else 3)
            g.DrawLine(fade(INK, 0.8 if maj else 0.35),
                       float(cx + math.cos(a) * r1), float(cy + math.sin(a) * r1),
                       float(cx + math.cos(a) * r2), float(cy + math.sin(a) * r2))

        # Zeiger
        if self.active >= 0:
            px, py = self.node_pos(self.active)
            k = (R - 17) / R
            g.DrawLine(ed.Pen(INK, 1.5), float(cx), float(cy),
                       float(cx + (px - cx) * k), float(cy + (py - cy) * k))

        # Fadenkreuz + Punkt
        g.DrawLine(INK, float(cx - 12), float(cy), float(cx + 12), float(cy))
        g.DrawLine(INK, float(cx), float(cy - 12), float(cx), float(cy + 12))
        g.FillEllipse(INK, float(cx - 3.5), float(cy - 3.5), 7.0, 7.0)

        # Labels
        if SHOW_LABELS:
            for i, m in enumerate(MENU):
                if i == self.active and m.get("items"):
                    continue
                txt = m["label"].upper() + (u" +" if m.get("items") else u"")
                de = m.get("de", u"")
                a = math.radians(i * STEP - 90)
                c, sn = math.cos(a), math.sin(a)
                lx, ly = cx + c * (R + 26), cy + sn * (R + 26)
                w1, h1 = tw(F_SMALL, txt), th(F_SMALL, txt)
                w2, h2 = (tw(F_DE_RING, de), th(F_DE_RING, de)) if de else (0.0, 0.0)
                w, h = max(w1, w2), h1 + h2
                if abs(c) < 0.3:
                    x = lx - w / 2
                    y = ly - h if sn < 0 else ly
                    x1, x2 = lx - w1 / 2, lx - w2 / 2
                else:
                    x = lx if c > 0 else lx - w
                    y = ly - h / 2
                    x1 = x if c > 0 else lx - w1
                    x2 = x if c > 0 else lx - w2
                fg = INK if i == self.active else MUTE
                g.FillRectangle(PAPER, float(x - 3), float(y), float(w + 6), float(h))
                g.DrawText(F_SMALL, fg, float(x1), float(y), txt)
                if de:
                    g.DrawText(F_DE_RING, fg, float(x2), float(y + h1), de)

        # Knoten
        for i, m in enumerate(MENU):
            px, py = self.node_pos(i)
            on = (i == self.active)
            if self.flashing("node", i):
                on = not on
            col = hexc(m["g"])
            sz = NODE * (1.14 if i == self.active else 1.0)
            x, y = px - sz / 2, py - sz / 2
            g.FillRectangle(INK if on else col, float(x), float(y), float(sz), float(sz))
            g.DrawRectangle(INK, float(x), float(y), float(sz), float(sz))
            fg = col if on else INK
            w, h = tw(F_NODE, m["k"]), th(F_NODE, m["k"])
            g.DrawText(F_NODE, fg, float(px - w / 2), float(py - h / 2), m["k"])
            if m.get("items"):
                g.FillRectangle(fg, float(x + sz - 6), float(y + 2), 4.0, 4.0)

        # Treppe
        if self.bars:
            gcol = hexc(MENU[self.active]["g"])
            el = time.time() - self.casc_t0
            for j, b in enumerate(self.bars):
                t = 1.0
                if ANIMATE:
                    t = max(0.0, min(1.0, (el - j * 0.028) / 0.14))
                if t <= 0:
                    continue
                off = (1 - t) * -10 * b["side"]
                on = (j == self.sub)
                if self.flashing("bar", j):
                    on = not on
                it = b["item"]
                y = b["y"]
                kx = b["kx"] + off
                tx = b["tx"] + off
                # Taste
                g.FillRectangle(fade(INK, t), float(kx), float(y), KW, BAR_H)
                kw_, kh_ = tw(F_KEY, it["k"]), th(F_KEY, it["k"])
                g.DrawText(F_KEY, fade(gcol, t), float(kx + (KW - kw_) / 2), float(y + (BAR_H - kh_) / 2), it["k"])
                # Label-Streifen
                g.FillRectangle(fade(INK if on else gcol, t), float(tx), float(y), float(b["tw"]), BAR_H)
                g.DrawRectangle(fade(INK, t), float(tx), float(y), float(b["tw"]), BAR_H)
                lh = th(F_LABEL, it["label"])
                de = it.get("de", u"")
                dh = th(F_DE, de) if de else 0.0
                ty = y + (BAR_H - lh - dh) / 2
                g.DrawText(F_LABEL, fade(gcol if on else INK, t), float(tx + 9), float(ty), it["label"])
                if de:
                    g.DrawText(F_DE, fade(gcol if on else CMD_DIM, t), float(tx + 9), float(ty + lh - 1), de)
                cw, ch = tw(F_SMALL, it["cmd"]), th(F_SMALL, it["cmd"])
                g.DrawText(F_SMALL, fade(gcol if on else CMD_DIM, t),
                           float(tx + b["tw"] - 10 - cw), float(y + (BAR_H - ch) / 2), it["cmd"])

        # Telemetrie
        self.tag(g, F_SMALL, u"RDL·%02d" % N, cx - (R + 50), cy - (R + 64), MUTE, avoid_bars=True)
        deg = u"---" if self.ang is None else u"%03d" % int(round(self.ang))
        self.tag(g, F_SMALL, u"\u03b8 " + deg + u"°", cx + R + 14, cy + R + 52, MUTE, avoid_bars=True)


# ============================================================
#  CMD+SHIFT+KLICK IM VIEWPORT
# ============================================================
import scriptcontext as sc

_HOOK_KEY = "radial_menu_hook"
_NS = "RadialMenu%d" % int(time.time() * 1000)   # eindeutig, damit Neu-Laden klappt


def open_later():
    """Menue erst im naechsten Idle oeffnen, nicht mitten im Mausklick."""
    state = {"done": False}

    def handler(s, e):
        if state["done"]:
            return
        state["done"] = True
        Rhino.RhinoApp.Idle -= handler
        Radial().show()

    Rhino.RhinoApp.Idle += handler


def _mods_ok(e):
    try:
        mods = ef.Keyboard.Modifiers
        cmd = mods.HasFlag(ef.Keys.Application) or mods.HasFlag(ef.Keys.Control)
        shift = mods.HasFlag(ef.Keys.Shift)
    except Exception:
        cmd, shift = False, False
    return (cmd or e.CtrlKeyDown) and (shift or e.ShiftKeyDown)


class RadialHook(Rhino.UI.MouseCallback):
    __namespace__ = _NS

    def OnMouseDown(self, e):
        try:
            if e.MouseButton == Rhino.UI.MouseButton.Left and _mods_ok(e):
                e.Cancel = True          # Rhino soll nicht selektieren
                open_later()
        except Exception as ex:
            print("Radial: " + str(ex))


def install_hook():
    """Haengt den Klick-Hook ein (ersetzt einen alten). Gibt zurueck, ob schon einer lief."""
    old = sc.sticky.get(_HOOK_KEY)
    if old is not None:
        try:
            old.Enabled = False
        except Exception:
            pass
    hook = RadialHook()
    hook.Enabled = True
    sc.sticky[_HOOK_KEY] = hook
    return old is not None


if __name__ == "__main__":
    if CLICK_TRIGGER:
        was_running = install_hook()
        if was_running:
            Radial().show()      # zweiter Aufruf (z.B. per Taste) oeffnet das Menue
        else:
            print("Radial: Cmd+Shift+Klick (Mac) / Ctrl+Shift+Klick (Win) aktiv.")
    else:
        Radial().show()
