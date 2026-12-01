# Radialmenü für Rhino

Ein schnelles Radialmenü für Rhino 7 und 8, auf Mac und Windows.
Maus in Richtung eines Knotens bewegen, das Untermenü klappt seitlich auf, klicken. Oder per Tastatur: Buchstabe des Knotens, dann `W A S D Q E R`.

Öffnet sich mit **Cmd+Shift+Klick** (Mac) / **Ctrl+Shift+Klick** (Windows) im Viewport. Dafür braucht es kein Tastenkürzel, nur eine Zeile in Rhinos Startbefehlen (siehe Installieren).

Alle Befehle stehen in einer einfachen Textdatei (`menu.txt`). Du passt das Menü an, ohne Code anzufassen.

<img width="1417" height="850" alt="preview" src="https://github.com/user-attachments/assets/4e37350c-e059-4ffa-864e-104486ccd9e0" />


## Installieren

1. Repository herunterladen (grüner Button **Code** → **Download ZIP**) und entpacken.
2. `radial_menu.py` und `menu.txt` **in denselben Ordner** legen, an einen festen Ort, z. B.
   - Mac: `/Users/DEINNAME/Documents/Rhino/RadialMenu/`
   - Windows: `C:\Users\DEINNAME\Documents\Rhino\RadialMenu\`
3. Das Skript bei jedem Rhino-Start einmal ausführen lassen, damit Cmd/Ctrl+Shift+Klick funktioniert:
   - Mac: *Rhino → Einstellungen → Allgemein → „Diese Befehle bei jedem Start ausführen"*
   - Windows: *Werkzeuge → Optionen → Allgemein → „Diese Befehle bei jedem Start ausführen"*

   ```
   _-RunPythonScript "/Users/DEINNAME/Documents/Rhino/RadialMenu/radial_menu.py"
   ```
4. Rhino neu starten. In der Befehlszeile steht `Radial: Cmd+Shift+Klick … aktiv`.

### Optional: Tastenkürzel oder Alias

Für Cmd/Ctrl+Shift+Klick nicht nötig. Nur anlegen, wenn du das Menü zusätzlich per Tastatur öffnen willst.

*Einstellungen → Tastatur* (oder *Aliase*), neuen Eintrag mit diesem Makro anlegen:

```
! _-RunPythonScript "/Users/DEINNAME/Documents/Rhino/RadialMenu/radial_menu.py"
```

Der erste Aufruf schaltet nur den Klick ein. Ab dem zweiten öffnet das Kürzel das Menü.

## Bedienen

| Was | Wie |
|---|---|
| Öffnen | Cmd+Shift+Klick (Mac) / Ctrl+Shift+Klick (Win) oder dein Kürzel |
| Knoten wählen | Maus in die Richtung bewegen oder Buchstaben drücken |
| Eintrag wählen | Balken anklicken oder `W A S D Q E R` (von oben nach unten) |
| Zurück | Esc, Backspace, Rechtsklick oder Mitte anklicken |
| Schließen | Esc auf dem Hauptring oder weit daneben klicken |

## Menü anpassen

`menu.txt` in einem beliebigen Texteditor öffnen. Jede Zeile ist ein Eintrag:

```
[A] Analysis | Analyse | #8ab6ff          ← Knoten am Ring mit Untermenü
    - Zebra | Zebra | _Zebra             ← Eintrag im Untermenü
    - Draft Angle | Entformungsschräge | _DraftAngleAnalysis

[F] Flip | Richtung umkehren | #cfcfc9 | _Flip   ← Knoten, der direkt einen Befehl ausführt
```

- `[A]`: die Taste für den Knoten. Jeder Buchstabe nur einmal.
- **Name | Untertitel | Farbe | Befehl**. Untertitel und Farbe sind optional.
- Der Befehl ist alles, was du auch in die Rhino-Befehlszeile tippen würdest. Makros gehen auch: `_-SetView _World _Top`.
- Befehle mit Unterstrich schreiben (`_Line` statt `Line`). Dann laufen sie in jeder Rhino-Sprache.
- Reihenfolge am Ring: der erste Knoten oben, dann im Uhrzeigersinn.
- Untermenü-Tasten werden von oben nach unten vergeben: `W A S D Q E R`. Einträge ab dem 8. gehen nur per Maus.
- Zeilen mit `#` am Anfang sind Kommentare.

Datei speichern, Menü neu öffnen, fertig.

**Befehlsnamen finden:** in Rhino eintippen, oder Shift+Rechtsklick auf einen Toolbar-Button → *Bearbeiten* und das Makro kopieren.

**Tippfehler?** Das Menü öffnet trotzdem. In der Befehlszeile steht, welche Zeile in `menu.txt` nicht gelesen werden konnte.

### Einstellungen

Oben in `menu.txt`:

| Einstellung | Standard | Wirkung |
|---|---|---|
| `radius` | `95` | Größe des Rings in px |
| `stagger` | `14` | Versatz der Treppe |
| `labels` | `on` | Namen neben den Knoten |
| `animate` | `on` | Treppe fährt ein |
| `backplate` | `off` | helle Scheibe hinter dem Ring |
| `backplate_alpha` | `238` | Deckkraft der Scheibe, 0–255 |
| `auto_flip` | `on` | Treppe klappt um, wenn sie nicht auf den Bildschirm passt |
| `click_trigger` | `on` | Cmd/Ctrl+Shift+Klick öffnet das Menü (Rhino-Neustart nötig) |
| `sub_keys` | `WASDQER` | Tasten für die Untermenü-Einträge |

### Ein Menü fürs ganze Team

Soll ein Team dieselbe `menu.txt` nutzen, z. B. von einem Netzlaufwerk, trag den Pfad oben in `radial_menu.py` ein:

```python
MENU_FILE = "/Volumes/Studio/Rhino/menu.txt"
```

## Hinweise

- **Cmd/Ctrl+Shift+Klick** wählt in Rhino normalerweise Teilobjekte (Kanten, Flächen). Solange der Klick aktiv ist, übernimmt das Menü diesen Klick. Mit `click_trigger = off` bekommst du ihn zurück und nutzt stattdessen ein Kürzel.
- **macOS fragt nach Zugriff auf „Dokumente":** erlauben, sonst kann Rhino das Skript nicht lesen.
- **Windows zeigt ein schwarzes Quadrat statt eines durchsichtigen Fensters:** bitte ein Issue mit Screenshot aufmachen.

## Lizenz

MIT, siehe [LICENSE](LICENSE).
