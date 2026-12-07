#!/usr/bin/env python3
"""Build everything from art/: pack sources, packed pack and previews.

    python3 tools/build.py

Standard library only. Output:
  Raccy/              PNG sources in the layout used by asset_packer.py
  asset_packs/Raccy/  ready to copy to the SD card
  previews/           images for the README
  preview.html        interactive local preview (not committed)
"""
import itertools
import shutil
import struct
import sys
import urllib.request

sys.dont_write_bytecode = True

import desktop
import images
import lockscreen
import passport

PACK = "Raccy"
ANIM = "Raccy_128x64"
SOURCE_DIR = images.ROOT / PACK
PACKED_DIR = images.ROOT / "asset_packs" / PACK
PREVIEW_DIR = images.ROOT / "previews"

# Drawn by Momentum itself, so it is only cached for preview.html.
PASSPORT_BG = images.ROOT / ".cache" / "passport_128x64.png"
PASSPORT_BG_URL = ("https://raw.githubusercontent.com/Next-Flip/"
                   "Momentum-Firmware/dev/assets/icons/Passport/"
                   "passport_128x64.png")

MANIFEST = f"""Filetype: Flipper Animation Manifest
Version: 1

Name: {ANIM}
Min butthurt: 0
Max butthurt: 14
Min level: 1
Max level: 30
Weight: 8
"""


def meta(order):
    return f"""Filetype: Flipper Animation
Version: 1

Width: 128
Height: 64
Passive frames: {len(order)}
Active frames: 0
Frames order: {" ".join(map(str, order))}
Active cycles: 0
Frame rate: {desktop.FPS}
Duration: 3600
Active cooldown: 0

Bubble slots: 0
"""


def to_bm(screen):
    """0x00 = uncompressed, then XBM bits: LSB is the leftmost pixel."""
    data = bytearray(b"\0")
    for row in screen:
        for x in range(0, len(row), 8):
            data.append(sum(on << bit for bit, on in enumerate(row[x:x + 8])))
    return bytes(data)


def to_bmx(screen):
    """Width and height (uint32 little-endian) followed by .bm data."""
    return struct.pack("<II", len(screen[0]), len(screen)) + to_bm(screen)


def write_pack(frames, order, icons):
    for folder in (SOURCE_DIR, PACKED_DIR):
        shutil.rmtree(folder, ignore_errors=True)
        anim = folder / "Anims" / ANIM
        anim.mkdir(parents=True)
        (folder / "Anims" / "manifest.txt").write_text(MANIFEST, newline="\n")
        (anim / "meta.txt").write_text(meta(order), newline="\n")
        for name in icons:
            (folder / "Icons" / name).parent.mkdir(parents=True, exist_ok=True)

    for index, screen in enumerate(frames):
        path = f"Anims/{ANIM}/frame_{index}"
        images.write_bitmap(SOURCE_DIR / f"{path}.png", screen)
        (PACKED_DIR / f"{path}.bm").write_bytes(to_bm(screen))
    for name, screen in icons.items():
        images.write_bitmap(SOURCE_DIR / "Icons" / f"{name}.png", screen)
        (PACKED_DIR / "Icons" / f"{name}.bmx").write_bytes(to_bmx(screen))


def write_previews(screens, portraits, lock):
    PREVIEW_DIR.mkdir(exist_ok=True)
    step = 1000 // desktop.FPS
    animation = []
    for _, group in itertools.groupby(screens):
        group = list(group)
        animation.append((group[0], step * len(group)))
    images.write_gif(PREVIEW_DIR / "desktop.gif", animation)
    images.write_preview(PREVIEW_DIR / "lockscreen.png", lock)
    gap = [0] * 6
    side_by_side = [gap + sum((p[y] + gap for p in portraits.values()), [])
                    for y in range(passport.HEIGHT)]
    images.write_preview(PREVIEW_DIR / "passport.png", side_by_side)


def passport_background():
    if not PASSPORT_BG.exists():
        try:
            with urllib.request.urlopen(PASSPORT_BG_URL, timeout=10) as reply:
                body = reply.read()
            PASSPORT_BG.parent.mkdir(exist_ok=True)
            PASSPORT_BG.write_bytes(body)
        except OSError as error:
            print(f"preview.html: no passport background ({error})")
            return [[0] * 128 for _ in range(64)]
    return [[int(a > 127 and r + g + b < 384) for r, g, b, a in row]
            for row in images.read_png(PASSPORT_BG)]


def write_html(screens, portraits, lock):
    def text(screen):
        return ["".join(map(str, row)) for row in screen]

    background = passport_background()
    pages = {}
    for mood, portrait in portraits.items():
        page = [row[:] for row in background]
        for y, row in enumerate(portrait):
            for x, on in enumerate(row):
                page[2 + y][11 + x] |= on  # position used by passport.c
        pages[mood] = text(page)

    template = images.ROOT / "tools" / "preview_template.html"
    html = (template.read_text(encoding="utf-8")
            .replace("__FRAMES__", str([text(s) for s in screens]))
            .replace("__PERIOD__", str(1000 // desktop.FPS))
            .replace("__PASSPORTS__", str(pages))
            .replace("__LOCK__", str(text(lock))))
    (images.ROOT / "preview.html").write_text(html, encoding="utf-8")


def main():
    states = list(dict.fromkeys(desktop.SEQUENCE))  # distinct pictures
    frames = [desktop.build_screen(*state) for state in states]
    order = [states.index(state) for state in desktop.SEQUENCE]
    screens = [frames[index] for index in order]
    portraits = {mood: passport.build_portrait(mood) for mood in passport.MOODS}
    lock = lockscreen.build_lockscreen()

    icons = {f"Passport/passport_{mood}_46x49": portrait
             for mood, portrait in portraits.items()}
    icons["Interface/Lockscreen"] = lock

    write_pack(frames, order, icons)
    write_previews(screens, portraits, lock)
    write_html(screens, portraits, lock)


if __name__ == "__main__":
    main()
