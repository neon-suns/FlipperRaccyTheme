# Raccy – Flipper Zero theme for Momentum

A 1-bit asset pack for [Momentum Firmware](https://github.com/Next-Flip/Momentum-Firmware):
Raccy, a cyber raccoon, on your desktop, passport and lock screen.

![Desktop animation](previews/desktop.gif)

## What's inside

- **Desktop animation** – a blinking terminal cursor, a glint across the visor
  and a wagging tail.
- **Passport** – three faces, one for each mood (happy, okay, angry).
- **Lock screen** – Raccy with a drink in front of a dimmed city, with room for
  the clock.

![Passport faces: happy, okay, angry](previews/passport.png)

![Lock screen](previews/lockscreen.png)

## Install

1. Download this repository (**Code → Download ZIP**) and unpack it.
2. Copy the folder `asset_packs/Raccy` to `asset_packs/` on the Flipper's SD
   card, using qFlipper or a card reader. The result is
   `SD/asset_packs/Raccy/Anims` and `SD/asset_packs/Raccy/Icons`.
3. On the Flipper, open **Momentum Settings**, choose **Raccy** as the asset pack
   (under **Interface → Graphics**) and back out. The Flipper restarts.

### Lock screen settings

In **Momentum Settings → Interface → Lockscreen**:

| Option | Value |
|---|---|
| Transparent (see animation) | off, otherwise the lock image is not drawn |
| Show Time | on |
| Show Statusbar | off, otherwise it covers Raccy's ears |

### Optional: name your Flipper Raccy

**Momentum Settings → Misc → Spoofing Options → Flipper Name** changes the name
shown in the passport.

## Repository layout

| Path | Content |
|---|---|
| `Raccy/` | pack sources as PNG, in the layout used by Momentum's `asset_packer.py` |
| `asset_packs/Raccy/` | packed files, ready for the SD card |
| `art/` | original color artwork |
| `tools/` | scripts that turn the artwork into the pack |
| `previews/` | images used in this README |

## Building

```sh
python3 tools/build.py
```

Needs only Python 3, no extra packages. It regenerates `Raccy/`,
`asset_packs/Raccy/`, `previews/` and a local `preview.html` that simulates the
screens in a browser. Do not edit files in the generated folders by hand; the
next build replaces them.

For the passport page of `preview.html`, the first build downloads Momentum's
passport background into `.cache/`. It is not part of this pack.

| To change | Edit |
|---|---|
| terminal text | `TEXT` in `tools/desktop.py` |
| animation timing | `TAIL_TIMELINE`, `GLINT_START`, `GLINT_X`, `FPS` in `tools/desktop.py` |
| passport faces | `apply_mood` in `tools/passport.py` |
| lock screen | `tools/lockscreen.py` |

The terminal font in `tools/font.py` contains only the characters currently in
use, so new text may need new glyphs. A line has about 67 px of room.

## License

Released under the [GNU General Public License v3.0](LICENSE).
