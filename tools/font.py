"""Tiny proportional font for the fake terminal.

Each glyph is 7 rows: rows 0-4 sit on the baseline, rows 5-6 are descenders.
Only the characters used by the screen texts are defined.
"""

GLYPHS = {
    " ": ". . . . . . .",
    "0": "### #.# #.# #.# ### ... ...",
    "1": ".#. ##. .#. .#. ### ... ...",
    "%": "#.# ..# .#. #.. #.# ... ...",
    "Y": "#.# #.# .#. .#. .#. ... ...",
    "a": "... .## #.# #.# .## ... ...",
    "c": "... .## #.. #.. .## ... ...",
    "d": "..# .## #.# #.# .## ... ...",
    "e": "... .#. #.# ##. .## ... ...",
    "f": ".## .#. ### .#. .#. ... ...",
    "h": "#.. ##. #.# #.# #.# ... ...",
    "i": "# . # # # . .",
    "j": ".# .. .# .# .# .# #.",
    "k": "#.. #.# ##. ##. #.# ... ...",
    "l": "# # # # # . .",
    "o": "... .#. #.# #.# .#. ... ...",
    "p": "... ##. #.# #.# ##. #.. #..",
    "r": "... #.# ##. #.. #.. ... ...",
    "s": "... .## ##. .## ##. ... ...",
    "u": "... #.# #.# #.# .## ... ...",
    "y": "... #.# #.# #.# .## ..# ##.",
    ":": ". # . # . . .",
    "/": "..# ..# .#. #.. #.. ... ...",
    "@": ".###. #...# #.### #.### .#... ..... .....",
    "#": ".#.#. ##### .#.#. ##### .#.#. ..... .....",
    # progress block and terminal cursor
    "▮": "## ## ## ## ## .. ..",
    "█": "### ### ### ### ### ### ...",
}


def draw(screen, x, y, text):
    """Draw text with its cap top at y; return the x just past the last pixel."""
    for char in text:
        rows = GLYPHS[char].split()
        width = 2 if char == " " else len(rows[0])
        for dy, row in enumerate(rows):
            for dx, pixel in enumerate(row):
                if pixel == "#":
                    screen[y + dy][x + dx] = 1  # IndexError = does not fit
        x += width if char == " " else width + 1
    return x - 1
