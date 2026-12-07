"""Desktop animation: front-view Raccy plus a fake terminal, 128x64.

Screens are lists of 64 rows with 128 values each, 1 = black pixel.
"""
import font
import images

X0 = -6  # screen x of the sprite canvas; leftmost opaque column is X0 + 6

TEXT_X = 60
TEXT = ((22, "▮▮▮▮▮ 100 % uploaded"),
        (33, "Your chip is flashed"),
        (44, "lajka@raccy:/# █"))

# Source colors drawn white or as a 50% checker; every other color is black.
WHITE = {0x22f3ff, 0xcfc7de, 0xd6cfe3, 0x9b95a6, 0xa8a0bc, 0xd495a1, 0xff8aa0,
         0xff2448}
GREY = {0x524b63, 0x5b5762, 0x5a5670, 0x5e596d, 0x645e74, 0x6a637c, 0x6a6572,
        0x6a647c, 0x6e6485, 0x716a83, 0x716d7c, 0x77708a, 0x7d7691, 0x857c98,
        0x4a4458, 0x3c8192, 0x2d7380, 0x559ba9, 0x418893, 0x448b95, 0x478d98,
        0xa0142f, 0xa25369, 0xbc5a6d, 0x893852, 0x8f3f53, 0x914255, 0x944558,
        0x75243c, 0x135a63}


FPS = 4

# One entry per second: tail pose (0 = rest, 1 = out, -1 = in). The cursor
# blinks every second, so keep the length even for a seamless loop.
TAIL_TIMELINE = (0, 0, 0, 0, 0, 1, -1, 1)

# Visor glint: starts at this second and moves one position per frame.
GLINT_START = 2
GLINT_X = (0, 6, 12, 18, 23)


def state_at(tick):
    """Return (cursor, tail, glint) for one frame of the loop."""
    second = tick // FPS
    step = tick - GLINT_START * FPS
    glint = GLINT_X[step] if 0 <= step < len(GLINT_X) else None
    return second % 2 == 0, TAIL_TIMELINE[second], glint


SEQUENCE = tuple(map(state_at, range(len(TAIL_TIMELINE) * FPS)))


def load_native():
    """The 32x32 sprite with the antenna removed and the paw closed."""
    source = images.read_png(images.ART / "raccy_front.png")
    native = [row[::4] for row in source[::4]]

    # Drop the antenna: native rows 1-5, columns 13-14.
    for y in range(1, 6):
        for x in (13, 14):
            native[y][x] = (0, 0, 0, 0)

    # Close the outline of the left paw.
    for x, y in ((4, 24), (4, 27), (5, 27)):
        native[y][x] = (11, 8, 18, 255)
    return native


def build_screen(cursor=True, tail=0, glint=None):
    native = load_native()

    # Wag: shift the upper half of the tail by one native pixel. Two spare
    # columns give it room to swing out.
    clear = (0, 0, 0, 0)
    native = [row + [clear, clear] for row in native]
    if tail:
        for y in range(18, 22):
            part = native[y][27:32]
            native[y][27:32] = [clear] * 5
            for x, pixel in enumerate(part, start=27 + tail):
                if pixel[3]:
                    native[y][x] = pixel

    screen = [[0] * 128 for _ in range(64)]
    for y in range(64):
        for x in range(2 * len(native[0])):
            r, g, b, a = native[y // 2][x // 2]
            color = r << 16 | g << 8 | b
            if not a or color in WHITE or not 0 <= X0 + x < 128:
                continue
            screen[y][X0 + x] = (x + y) % 2 if color in GREY else 1
    # Glint: a slanted white stripe clipped to the visor glass (28 x 4 px).
    if glint is not None:
        for row in range(4):
            start = glint + 3 - row
            for x in range(start, min(start + 4, 28)):
                screen[24 + row][X0 + 18 + x] = 0

    for y, line in TEXT:
        font.draw(screen, TEXT_X, y, line if cursor else line.rstrip("█"))
    return screen
