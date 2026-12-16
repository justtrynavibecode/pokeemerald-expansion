#!/usr/bin/env python3
"""Soul Gallery: black, gray and white UI.

Turns the game's interface palettes (battle boxes, text boxes, window frames,
menus, party, bag, summary, Pokedex, PC, naming screen, shop) into grays.
Colours that carry meaning stay as they are: HP bar green / yellow / red,
the blue and pink gender colours and the red / green / blue text colours.
A few pieces get a hand-picked design instead of a straight conversion: the
battle message box and the field message box are dark gray with white text,
like the intro's text box.

Reads the original palettes from git (BASE), so running it again always
gives the same result:

  python3 tools/soul_gallery/mono_ui.py
"""
import os, struct, subprocess, zlib

BASE = '91a2da9a'
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# ------------------------------------------------------------------ colours
KEEP = {
    # HP bars
    (115, 255, 172), (90, 213, 131), (255, 230, 57), (205, 172, 8), (255, 90, 57), (172, 65, 74),
    # gender symbols
    (65, 205, 255), (0, 139, 189), (255, 156, 148), (189, 90, 82),
    (139, 246, 255), (24, 164, 213), (255, 189, 180), (213, 115, 106),
    # red / green / blue text and their shadows
    (230, 8, 8), (255, 189, 115), (32, 156, 8), (148, 246, 148), (49, 82, 205), (164, 197, 246),
    (224, 8, 8), (248, 184, 112), (32, 152, 8), (144, 240, 144), (48, 80, 200), (160, 192, 240),
}
MAGENTA = (255, 0, 255)

def gray(c):
    r, g, b = c
    y = 0.299 * r + 0.587 * g + 0.114 * b
    y = int(round(min(255, max(0, (y - 128) * 1.08 + 128))))
    return (y, y, min(255, y + 3))

def convert(pal, keep_idx=(), sets=None, keep_colors=True):
    out = []
    for i, c in enumerate(pal):
        if sets and i in sets:
            out.append(sets[i])
        elif i in keep_idx or (keep_colors and c in KEEP) or c == MAGENTA:
            out.append(c)
        else:
            out.append(gray(c))
    return out

# ------------------------------------------------------------------ file io
def git_bytes(path):
    return subprocess.run(['git', '-C', ROOT, 'show', '%s:%s' % (BASE, path)],
                          check=True, capture_output=True).stdout

def read_jasc(path):
    text = git_bytes(path).decode()
    nl = '\r\n' if '\r\n' in text else '\n'
    lines = text.split(nl)
    n = int(lines[2])
    return [tuple(map(int, lines[3 + i].split())) for i in range(n)], lines, nl

def write_jasc(path, pal, lines, nl):
    for i, c in enumerate(pal):
        lines[3 + i] = '%d %d %d' % c
    open(os.path.join(ROOT, path), 'w', newline='').write(nl.join(lines))

def png_chunks(data):
    i, out = 8, []
    while i < len(data):
        ln, = struct.unpack('>I', data[i:i + 4])
        out.append((data[i + 4:i + 8], data[i + 8:i + 8 + ln]))
        i += 12 + ln
    return out

def read_png_pal(path):
    data = git_bytes(path)
    for t, d in png_chunks(data):
        if t == b'PLTE':
            return [tuple(d[i:i + 3]) for i in range(0, len(d), 3)], data
    raise SystemExit('no palette in ' + path)

def write_png_pal(path, pal, data):
    """Swap only the PLTE chunk, leaving the pixels and everything else as is."""
    out = [data[:8]]
    for t, d in png_chunks(data):
        if t == b'PLTE':
            d = bytes(v for c in pal for v in c)
        out.append(struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff))
    open(os.path.join(ROOT, path), 'wb').write(b''.join(out))

def restyle(path, **kw):
    if path.endswith('.pal'):
        pal, lines, nl = read_jasc(path)
        write_jasc(path, convert(pal, **kw), lines, nl)
    else:
        pal, data = read_png_pal(path)
        write_png_pal(path, convert(pal, **kw), data)

# ------------------------------------------------------------------ designs
DARK_BOX = (36, 36, 40)       # same as the intro text box
DARK_BOX_EDGE = (20, 20, 24)
WHITE = (248, 248, 248)
SHADOW = (104, 104, 112)
LIGHT_EDGE = (176, 176, 180)

BATTLE_TEXTBOX_0 = {
    # message box: dark gray with a light gray rim, white text
    15: DARK_BOX, 13: LIGHT_EDGE, 12: (136, 136, 140), 14: (96, 96, 100), 11: DARK_BOX_EDGE,
    6: SHADOW,
    # action / move menu: white with gray frame and black text
    3: (112, 112, 116), 4: (168, 168, 172), 8: (56, 56, 60), 9: (40, 40, 44),
    7: (208, 208, 212), 10: (144, 144, 148),
}
FIELD_MESSAGE_BOX = {
    1: DARK_BOX, 2: WHITE, 3: SHADOW,
    10: DARK_BOX, 12: DARK_BOX, 11: (120, 120, 124), 13: DARK_BOX_EDGE, 14: LIGHT_EDGE, 15: (88, 88, 92),
}
OPTION_TEXT = {
    2: (56, 56, 60), 3: (200, 200, 204),      # option names
    4: (112, 112, 116), 5: (16, 16, 20),      # selected choice: black
    6: (148, 148, 152), 7: (224, 224, 228),   # other choices: light gray
}

PNG_ALL = [
    'graphics/battle_interface/level_up_banner.png',
    'graphics/party_menu/pokeball.png',
    'graphics/summary_screen/move_select.png',
    'graphics/bag/rotating_ball.png',
    'graphics/bag/select_button.png',
    'graphics/interface/mon_markings_menu.png',
    'graphics/interface/swap_line.png',
    'graphics/shop/menu.png',
    'graphics/text_window/signpost.png',
    'graphics/text_window/name_box.png',
    'graphics/text_window/std.png',
    'graphics/summary_screen/tiles.png',
] + ['graphics/text_window/%d.png' % i for i in range(1, 21)]

PAL_ALL = [
    'graphics/battle_interface/textbox_1.pal',
    'graphics/battle_interface/battle_status_menu.pal',
    'graphics/battle_interface/battle_status_text.pal',
    'graphics/battle_interface/ability_pop_up.pal',
    'graphics/text_window/text_pal1.pal',
    'graphics/text_window/text_pal2.pal',
    'graphics/text_window/text_pal3.pal',
    'graphics/text_window/text_pal4.pal',
    'graphics/bag/menu_male.pal',
    'graphics/bag/menu_female.pal',
    'graphics/summary_screen/markings.pal',
    'graphics/pokedex/bg_hoenn.pal',
    'graphics/pokedex/bg_national.pal',
    'graphics/pokedex/search_menu.pal',
    'graphics/pokedex/search_results_bg.pal',
    'graphics/interface/menu_info1.pal',
    'graphics/interface/menu_info2.pal',
    'graphics/interface/menu_info3.pal',
    'graphics/interface/hof_pc_topbar.pal',
    'graphics/pokemon_storage/interface.pal',
    'graphics/pokemon_storage/box_selection_popup.pal',
    'graphics/pokemon_storage/party_menu.pal',
    'graphics/pokemon_storage/pkmn_data_gray.pal',
    'graphics/pokemon_storage/text_windows.pal',
    'graphics/pokemon_storage/display_menu.pal',
    'graphics/pokemon_storage/scrolling_bg.pal',
    'graphics/pokemon_storage/scrolling_bg_move_items.pal',
    'graphics/naming_screen/menu.pal',
    'graphics/naming_screen/page_swap_upper.pal',
    'graphics/naming_screen/page_swap_lower.pal',
    'graphics/naming_screen/page_swap_others.pal',
    'graphics/naming_screen/buttons.pal',
    'graphics/naming_screen/cursor.pal',
    'graphics/naming_screen/keyboard.pal',
]

def main():
    restyle('graphics/battle_interface/textbox_0.pal', sets=BATTLE_TEXTBOX_0)
    # health boxes: grays, but keep gender colours and the bar colours (9-15)
    restyle('graphics/battle_interface/ball_status_bar.png', keep_idx=range(9, 16))
    # HP bar palette: gray "HP" label and frame, keep the green/yellow/red bar
    restyle('graphics/battle_interface/ball_display.png', keep_idx=range(10, 16))
    restyle('graphics/text_window/message_box.png', sets=FIELD_MESSAGE_BOX)
    restyle('graphics/interface/option_menu_text.pal', sets=OPTION_TEXT)
    # list scroll arrows and other small "red interface" pieces: dark gray
    restyle('graphics/interface/red.pal', sets={1: (96, 96, 100), 2: (24, 24, 28)})
    # party menu: its red HP bar (palette 5, colours 9-10) is also the orange
    # of the selection border elsewhere, so keep it by position
    restyle('graphics/party_menu/bg.png', keep_idx=(5 * 16 + 9, 5 * 16 + 10))
    for p in PNG_ALL:
        restyle(p)
    for p in PAL_ALL:
        restyle(p)

if __name__ == '__main__':
    main()
