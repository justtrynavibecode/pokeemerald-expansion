"""Small building blocks shared by the area scripts."""


def deck(p, x, y0, stem, left=0, right=0):
    """A wooden boardwalk going south from the shore into water.

    (x, y0) is the top-left of the 2-wide stem, on the first water row.
    `stem` is how many plain stem rows follow the top piece. With left/right
    planks the deck becomes a T: planks start on the last stem row.
    Needs `p` to use gTileset_SgTown (boardwalk stamps)."""
    st = p.meta['stamps']
    top, vrow = st['boardwalk_top']['blocks'][0], st['boardwalk_v']['blocks'][0]
    turn = st['boardwalk_turn']['blocks']
    plank_top, plank_bot, plank_shadow = turn[0][2], turn[1][2], turn[2][2]
    end_l, end_r = turn[1][0], turn[1][1]
    sh_l, sh_r = turn[2][0], turn[2][1]
    p.put_raw(x, y0, top[0]); p.put_raw(x + 1, y0, top[1])
    for i in range(1, stem + 1):
        p.put_raw(x, y0 + i, vrow[0]); p.put_raw(x + 1, y0 + i, vrow[1])
    ye = y0 + stem + 1
    p.put_raw(x, ye, end_l); p.put_raw(x + 1, ye, end_r)
    p.put_raw(x, ye + 1, sh_l); p.put_raw(x + 1, ye + 1, sh_r)
    if left or right:
        xs = list(range(x - left, x)) + list(range(x + 2, x + 2 + right))
        for xx in xs:
            p.put_raw(xx, ye - 1, plank_top)
            p.put_raw(xx, ye, plank_bot)
            p.put_raw(xx, ye + 1, plank_shadow)
    return ye  # the row the player can stand on at the far end


def flowers(p, cells, mid=0x004):
    for (x, y) in cells:
        p.put(x, y, mid)


def link_door(outside, door, inside, exits, dest_warp=0):
    """Warp from an outdoor door into `inside`, and back from each exit tile."""
    wi = outside.warp(door[0], door[1], inside.id, dest_warp)
    for (x, y) in exits:
        inside.warp(x, y, outside.id, wi)
    return wi
