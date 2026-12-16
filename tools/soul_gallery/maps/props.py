"""Original Gen 4 style overworld props for Soul Gallery, drawn as ASCII pixel art.

Each prop is a grid of characters; every character maps to a colour in
COLORS ('.' is transparent). Props are drawn on the top layer over a
normal ground metatile, so they need only their own colours.
"""
from PIL import Image

COLORS = {
    '.': None,
    'o': (58, 41, 33),      # dark outline
    'L': (230, 181, 115),   # light wood
    'M': (198, 140, 82),    # mid wood
    'D': (140, 90, 49),     # dark wood
    'k': (41, 41, 49),      # black / iron
    'g': (99, 99, 115),     # dark grey
    'G': (156, 156, 173),   # grey
    'w': (230, 230, 238),   # white / light grey
    'r': (222, 74, 66),     # red
    'R': (156, 41, 41),     # dark red
    'b': (74, 140, 222),    # blue
    'B': (41, 82, 156),     # dark blue
    'y': (247, 222, 99),    # yellow
    'Y': (214, 165, 41),    # dark yellow
    's': (49, 123, 74),     # grass shadow
    'e': (238, 214, 156),   # sand light
    'E': (205, 172, 106),   # sand dark
    'p': (240, 120, 160),   # pink
    'P': (176, 56, 112),    # dark pink
}


def art(rows):
    h = len(rows)
    w = max(len(r) for r in rows)
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            c = COLORS[ch]
            if c is not None:
                px[x, y] = c + (255,)
    return img


def split(img):
    """Split art into 16x16 cells -> {(cx, cy): image}."""
    out = {}
    for cy in range(img.size[1] // 16):
        for cx in range(img.size[0] // 16):
            out[(cx, cy)] = img.crop((cx * 16, cy * 16, cx * 16 + 16, cy * 16 + 16))
    return out


# 2x1 park bench facing the viewer
BENCH = art([
    '................................',
    '..oooooooooooooooooooooooooooo..',
    '..oLLLLLLLLLLLLLLLLLLLLLLLLLLo..',
    '..oMMMMMMMMMMMMMMMMMMMMMMMMMMo..',
    '..oooooooooooooooooooooooooooo..',
    '..oLLLLLLLLLLLLLLLLLLLLLLLLLLo..',
    '..oMMMMMMMMMMMMMMMMMMMMMMMMMMo..',
    '..oookoooooooooooooooooookooo...',
    '.oLLLLLLLLLLLLLLLLLLLLLLLLLLLLo.',
    '.oLLLLLLLLLLLLLLLLLLLLLLLLLLLLo.',
    '.oMMMMMMMMMMMMMMMMMMMMMMMMMMMMo.',
    '.oDDDDDDDDDDDDDDDDDDDDDDDDDDDDo.',
    '..oooooooooooooooooooooooooooo..',
    '...okgo................okgo.....',
    '...okgosssssssssssssssssokgos...',
    '....sss................sss......',
])

# 2x2 playground slide (ladder on the left, chute going down-right)
SLIDE = art([
    '................................',
    '....ooooooo.....................',
    '....orrrrro.....................',
    '...okrrrrrko....................',
    '...ok.....ko....................',
    '...okoooooko....................',
    '...ok.....koooo.................',
    '...okoooooko.ybbo...............',
    '...ok.....ko.oybbo..............',
    '...okoooooko..oybbo.............',
    '...ok.....ko...oybbo............',
    '...okoooooko....oybbo...........',
    '...ok.....ko.....oybbo..........',
    '...okoooooko......oybbo.........',
    '...ok.....ko.......oybbo........',
    '...okoooooko........oybbo.......',
    '...ok.....ko.........oybbo......',
    '...okoooooko..........oybbo.....',
    '...ok.....ko...........oybbo....',
    '...okoooooko............oybbbo..',
    '...ok.....ko.............oyyyo..',
    '...ok.....ko..............ooo...',
    '...okss...kos.............sss...',
    '....sss....ss...................',
    '................................',
    '................................',
    '................................',
    '................................',
    '................................',
    '................................',
    '................................',
    '................................',
])

# 3x2 swing set
SWINGS = art([
    '................................................',
    '..oooooooooooooooooooooooooooooooooooooooooooo..',
    '..okkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkko..',
    '..okooooooooooooooooooooooooooooooooooooooooko..',
    '..oko.......g.......g..........g.......g...oko..',
    '..oko.......g.......g..........g.......g...oko..',
    '..oko.......g.......g..........g.......g...oko..',
    '..oko.......g.......g..........g.......g...oko..',
    '..oko.......g.......g..........g.......g...oko..',
    '..oko.......g.......g..........g.......g...oko..',
    '..oko.......g.......g..........g.......g...oko..',
    '..oko.......g.......g..........g.......g...oko..',
    '..oko.......g.......g..........g.......g...oko..',
    '..oko.......g.......g..........g.......g...oko..',
    '..oko......ooooooooooo........ooooooooooo..oko..',
    '..oko......obbbbbbbbbo........orrrrrrrrro..oko..',
    '..oko......oBBBBBBBBBo........oRRRRRRRRRo..oko..',
    '..oko......ooooooooooo........ooooooooooo..oko..',
    '..oko........sssssss............sssssss....oko..',
    '..oko......................................oko..',
    '..oko......................................oko..',
    '..oko......................................oko..',
    '.okkko....................................okkko.',
    '.ooooos...................................ooooos.',
    '..ssss.....................................ssss.',
    '................................................',
    '................................................',
    '................................................',
    '................................................',
    '................................................',
    '................................................',
    '................................................',
])

# 2x2 big wooden welcome board on two posts
WELCOME = art([
    '................................',
    '................................',
    '.oooooooooooooooooooooooooooooo.',
    '.oLLLLLLLLLLLLLLLLLLLLLLLLLLLLo.',
    '.oLMMMMMMMMMMMMMMMMMMMMMMMMMMLo.',
    '.oLMwwwwwwwwwwwwwwwwwwwwwwwwMLo.',
    '.oLMwrrrrwbbbbwbbbbbwrrrrrrwMLo.',
    '.oLMwwwwwwwwwwwwwwwwwwwwwwwwMLo.',
    '.oLMwbbbbbbwrrrrrrwbbbbwbbbwMLo.',
    '.oLMwwwwwwwwwwwwwwwwwwwwwwwwMLo.',
    '.oLMwbbbbwbbbbbbbwbbbbbwbbbwMLo.',
    '.oLMwwwwwwwwwwwwwwwwwwwwwwwwMLo.',
    '.oLMMMMMMMMMMMMMMMMMMMMMMMMMMLo.',
    '.oDDDDDDDDDDDDDDDDDDDDDDDDDDDDo.',
    '.oooooooooooooooooooooooooooooo.',
    '.....oMDo..............oMDo.....',
    '.....oMDo..............oMDo.....',
    '.....oMDo..............oMDo.....',
    '.....oMDo..............oMDo.....',
    '.....oMDo..............oMDo.....',
    '.....oMDos.............oMDos....',
    '.....oooss.............oooss....',
    '......sss...............sss.....',
    '................................',
    '................................',
    '................................',
    '................................',
    '................................',
    '................................',
    '................................',
    '................................',
    '................................',
])

# 1x2 lamp post (Gen 4 style: black post, white globe)
LAMP = art([
    '................',
    '.....oooooo.....',
    '....owwwwwwo....',
    '...owwyyyywwo...',
    '...owyyyyyywo...',
    '...owwyyyywwo...',
    '....owwwwwwo....',
    '.....okkkko.....',
    '......okko......',
    '......okko......',
    '......okko......',
    '......okko......',
    '......okko......',
    '......okko......',
    '......okko......',
    '......okko......',
    '......okko......',
    '......okko......',
    '......okko......',
    '......okko......',
    '......okko......',
    '......okko......',
    '......okko......',
    '......okko......',
    '.....okkkko.....',
    '....okggggko....',
    '....oooooooos...',
    '.....sssssss....',
    '................',
    '................',
    '................',
    '................',
])

# 1x1 flower planter box
PLANTER = art([
    '................',
    '....r.....p.....',
    '...rrr.y.ppp....',
    '..r.ryyyy.p.r...',
    '.s.Rsyys.sP.rrr.',
    '.ssss.sss.ss.r..',
    '.oooooooooooooo.',
    '.oLLLLLLLLLLLLo.',
    '.oMMMMMMMMMMMMo.',
    '.oMMMMMMMMMMMMo.',
    '.oDDDDDDDDDDDDo.',
    '.oooooooooooooo.',
    '..ssssssssssss..',
    '................',
    '................',
    '................',
])

# 1x1 mailbox
MAILBOX = art([
    '................',
    '................',
    '.....oooooo.....',
    '....orrrrrro....',
    '...orrrrrrrro...',
    '...orrrrrrrrok..',
    '...oRRRRRRRRok..',
    '...oRRRRRRRRo...',
    '....oooooooo....',
    '......oMDo......',
    '......oMDo......',
    '......oMDo......',
    '......oMDo......',
    '......oMDos.....',
    '......ooooss....',
    '.......sss......',
])

# 1x1 wooden fence post rail (horizontal)
FENCE_H = art([
    '................',
    '................',
    '................',
    '..oo........oo..',
    '.oLLo......oLLo.',
    'ooMMoooooooMMooo',
    'LLMMLLLLLLLMMLLL',
    'DDMMDDDDDDDMMDDD',
    'ooMMoooooooMMooo',
    'LLMMLLLLLLLMMLLL',
    'DDMMDDDDDDDMMDDD',
    'ooMMoooooooMMooo',
    '.oDDo......oDDo.',
    '.oDDos.....oDDos',
    '..oosss.....ooss',
    '...ss........ss.',
])

# 1x1 fence (vertical run)
FENCE_V = art([
    '......oo........',
    '.....oLLo.......',
    '.....oMMo.......',
    '.....oMMo.......',
    '.....oMMo.......',
    '.....oMMo.......',
    '.....oMMo.......',
    '.....oMMo.......',
    '.....oMMo.......',
    '.....oMMo.......',
    '.....oMMo.......',
    '.....oMMo.......',
    '.....oMMo.......',
    '.....oDDos......',
    '.....oDDos......',
    '.....oDDos......',
])

# 2x2 picnic table
PICNIC = art([
    '................................',
    '................................',
    '..oooooooooooooooooooooooooooo..',
    '..oLLLLLLLLLLLLLLLLLLLLLLLLLLo..',
    '..oMMMMMMMMMMMMMMMMMMMMMMMMMMo..',
    '..oooooooooooooooooooooooooooo..',
    '.oLLLLLLLLLLLLLLLLLLLLLLLLLLLLo.',
    '.oLLLLLLLLLLLLLLLLLLLLLLLLLLLLo.',
    '.oLLLLLLLLLLLLLLLLLLLLLLLLLLLLo.',
    '.oLLLLLLLLLLLLLLLLLLLLLLLLLLLLo.',
    '.oMMMMMMMMMMMMMMMMMMMMMMMMMMMMo.',
    '.oMMMMMMMMMMMMMMMMMMMMMMMMMMMMo.',
    '.oDDDDDDDDDDDDDDDDDDDDDDDDDDDDo.',
    '.oooooooooooooooooooooooooooooo.',
    '...oDo..................oDo.....',
    '..ooooooooooooooooooooooooooo...',
    '..oLLLLLLLLLLLLLLLLLLLLLLLLLo...',
    '..oMMMMMMMMMMMMMMMMMMMMMMMMMo...',
    '..oDDDDDDDDDDDDDDDDDDDDDDDDDo...',
    '..ooooooooooooooooooooooooooo...',
    '...oDosssssssssssssssssssoDos...',
    '...ooo.................ooo......',
    '....sss.................sss.....',
    '................................',
    '................................',
    '................................',
    '................................',
    '................................',
    '................................',
    '................................',
    '................................',
    '................................',
])

SWINGS = SWINGS.crop((0, 0, 48, 32))
