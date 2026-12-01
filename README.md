# Radial Menu for Rhino

A fast radial (pie) menu for Rhino 7 and 8, on Mac and Windows.
Move the mouse towards a node, its submenu steps out, click. Or use the keyboard: node letter, then `W A S D Q E R`.

All commands live in a plain text file (`menu.txt`), so you can make the menu your own without touching any code.

<img width="1417" height="850" alt="preview" src="https://github.com/user-attachments/assets/bfbb25c4-a5e0-4184-af30-a6ee1ea54165" />


## Features

- Opens at the mouse with **Cmd+Shift+Click** (Mac) / **Ctrl+Shift+Click** (Windows) in any viewport. No shortcut needed, just one line in Rhino's startup commands (see Install). A keyboard shortcut is optional.
- 10 nodes on the ring, submenus step out sideways
- English names with a small German subtitle
- Submenu keys always `W A S D Q E R`, so your left hand stays in one place
- Submenus flip to the other side when they don't fit on screen
- Edit `menu.txt`, save, open the menu again. No restart.

## Install

1. Download this repository (green **Code** button → **Download ZIP**) and unzip it.
2. Put `radial_menu.py` and `menu.txt` **in the same folder**, somewhere they can stay, e.g.
   - Mac: `/Users/YOU/Documents/Rhino/RadialMenu/`
   - Windows: `C:\Users\YOU\Documents\Rhino\RadialMenu\`
3. In Rhino, run the script once at every start, so Cmd/Ctrl+Shift+Click works:
   - Mac: *Rhino → Settings → General → Command Lists → "Run these commands every time Rhino starts"*
   - Windows: *Tools → Options → General → "Run these commands every time Rhino starts"*

   ```
   _-RunPythonScript "/Users/YOU/Documents/Rhino/RadialMenu/radial_menu.py"
   ```
4. Restart Rhino. The command line shows `Radial: Cmd+Shift+Klick … aktiv`.

### Optional: keyboard shortcut or alias

Not needed for Cmd/Ctrl+Shift+Click. Add one only if you also want to open the menu from the keyboard.

*Settings → Keyboard* (or *Aliases*), add a new entry with this macro:

```
! _-RunPythonScript "/Users/YOU/Documents/Rhino/RadialMenu/radial_menu.py"
```

The first run only switches on the click trigger. From the second run on, the shortcut opens the menu.

## Using it

| Action | How |
|---|---|
| Open | Cmd+Shift+Click (Mac) / Ctrl+Shift+Click (Win), or your shortcut |
| Choose a node | Move the mouse towards it, or press its letter |
| Choose an entry | Click the bar, or press `W A S D Q E R` (top to bottom) |
| Back | Esc, Backspace, right-click, or click the centre |
| Close | Esc on the main ring, or click far outside |

## Customize the menu

Open `menu.txt` in any text editor. Each line is one thing:

```
[A] Analysis | Analyse | #8ab6ff          ← node on the ring with a submenu
    - Zebra | Zebra | _Zebra             ← entry in that submenu
    - Draft Angle | Entformungsschräge | _DraftAngleAnalysis

[F] Flip | Richtung umkehren | #cfcfc9 | _Flip   ← node that runs a command directly
```

- `[A]`: the key for the node. Each letter only once.
- **Name | Subtitle | Color | Command**. Subtitle and color are optional.
- The command is whatever you would type into Rhino's command line. Macros work too: `_-SetView _World _Top`.
- Write commands with an underscore (`_Line`, not `Line`). Then they work in every Rhino language.
- Order on the ring: the first node sits at the top, the rest follow clockwise.
- Submenu keys are assigned from top to bottom: `W A S D Q E R`. Entries after the 7th still work with the mouse.
- Lines starting with `#` are comments.

Save the file and open the menu again. Your changes are there.

**Find a command name:** type it into Rhino, or Shift+right-click a toolbar button → *Edit* and copy the macro.

**Typo?** The menu still opens. The command line tells you which line in `menu.txt` it could not read.

### Settings

At the top of `menu.txt`:

| Setting | Default | What it does |
|---|---|---|
| `radius` | `95` | Ring size in px |
| `stagger` | `14` | How far the submenu bars step sideways |
| `labels` | `on` | Names next to the ring nodes |
| `animate` | `on` | Submenu slides in |
| `backplate` | `off` | Light disc behind the ring |
| `backplate_alpha` | `238` | Disc opacity, 0–255 |
| `auto_flip` | `on` | Submenu flips side if it doesn't fit on screen |
| `click_trigger` | `on` | Cmd/Ctrl+Shift+Click opens the menu (needs a Rhino restart) |
| `sub_keys` | `WASDQER` | Keys for submenu entries, in order |

### Keep your menu somewhere else

To use one `menu.txt` for a whole team (e.g. on a shared drive), set the path at the top of `radial_menu.py`:

```python
MENU_FILE = "/Volumes/Studio/Rhino/menu.txt"
```

## Notes

- **Cmd/Ctrl+Shift+Click** normally selects sub-objects (edges, faces) in Rhino. While the click trigger is on, the menu takes over that click. Set `click_trigger = off` to get it back and use a shortcut instead.
- **macOS asks for access to Documents:** allow it, otherwise Rhino can't read the script.
- **Windows shows a black square instead of a transparent window:** please open an issue with a screenshot.

## License

MIT, see [LICENSE](LICENSE).
