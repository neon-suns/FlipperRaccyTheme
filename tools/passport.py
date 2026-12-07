"""Raccy bust for the 46x49 passport portrait slot."""
import desktop

WIDTH, HEIGHT = 46, 49
# The firmware picks the portrait by the dolphin's mood.
MOODS = ("happy", "okay", "bad")


def fill(portrait, x0, x1, y0, y1, value=1):
    """Paint an inclusive rectangle."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            portrait[y][x] = value


def apply_mood(portrait, mood):
    """Change the visor and mouth. "happy" is the unmodified face."""
    if mood == "happy":
        return
    fill(portrait, 17, 28, 28, 31, 0)  # erase the smile

    if mood == "okay":
        fill(portrait, 9, 36, 18, 19)   # half-closed visor
        fill(portrait, 17, 28, 30, 31)  # flat mouth
    else:
        for x in range(9, 37):          # lid slanting down to the middle
            depth = min(3, round(min(x - 9, 36 - x) / 4))
            if depth:
                fill(portrait, x, x, 18, 17 + depth)
        fill(portrait, 19, 26, 29, 29)  # frown
        fill(portrait, 17, 20, 30, 30)
        fill(portrait, 25, 28, 30, 30)


def build_portrait(mood="happy"):
    native = desktop.load_native()

    # Shoulders: drop paws and tail, then mirror the clean left half.
    for y in range(19, 27):
        row = native[y]
        row[:5] = [(0, 0, 0, 0)] * 5
        if y >= 25:
            row[5] = (11, 8, 18, 255)  # paw pixel becomes the body outline
        row[16:] = row[15::-1]

    # Native rows 3-26 and columns 4-27 at 2x, trimmed by 1 px on each side.
    portrait = []
    for y in range(6, 54):
        line = []
        for x in range(9, 9 + WIDTH):
            r, g, b, a = native[y // 2][x // 2]
            color = r << 16 | g << 8 | b
            ink = a and color not in desktop.WHITE
            line.append(((x + y) % 2 if color in desktop.GREY else 1) if ink else 0)
        portrait.append(line)

    # Last row closes the bust at the bottom.
    filled = [x for x in range(WIDTH) if portrait[-1][x] or portrait[-2][x]]
    portrait.append([int(filled[0] <= x <= filled[-1]) for x in range(WIDTH)])
    apply_mood(portrait, mood)
    return portrait
