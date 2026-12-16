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


def pokemon_center(town, door, prefix, mapsec, heal_id, group, nurse_id, npcs=()):
    """Standard Pokemon Center 1F/2F linked to `door`. Returns (pc1, pc2)."""
    from mapdef import MapDef
    import regiondata as R
    pc1 = MapDef(prefix + '_PokemonCenter_1F', 'LAYOUT_POKEMON_CENTER_1F', mapsec,
                 music='MUS_POKE_CENTER', indoor=True)
    pc2 = MapDef(prefix + '_PokemonCenter_2F', 'LAYOUT_POKEMON_CENTER_2F', mapsec,
                 music='MUS_POKE_CENTER', indoor=True)
    wi = town.warp(door[0], door[1], pc1.id, 0)
    pc1.warp(7, 8, town.id, wi, elevation=3)
    pc1.warp(6, 8, town.id, wi, elevation=3)
    pc1.warp(1, 6, pc2.id, 0, elevation=4)
    pc2.warp(1, 6, pc1.id, 2, elevation=4)
    pc2.warp(5, 1, 'MAP_UNION_ROOM', 0, elevation=3)
    pc2.warp(9, 1, 'MAP_TRADE_CENTER', 0, elevation=3)
    n = pc1.name
    pc1.obj('OBJ_EVENT_GFX_NURSE', 7, 2, script=n + '_EventScript_Nurse', local_id=nurse_id)
    pc1.add_script('''%(n)s_OnTransition:
	setrespawn %(h)s
	end

%(n)s_EventScript_Nurse::
	setvar VAR_0x800B, %(id)s
	call Common_EventScript_PkmnCenterNurse
	waitmessage
	waitbuttonpress
	release
	end
''' % {'n': n, 'h': heal_id, 'id': nurse_id})
    pc1.on('MAP_SCRIPT_ON_TRANSITION', n + '_OnTransition')
    pc1.on('MAP_SCRIPT_ON_RESUME', 'CableClub_OnResume')
    for args in npcs:
        pc1.npc(*args[:5], **args[5] if len(args) > 5 else {})
    pc2.on('MAP_SCRIPT_ON_FRAME_TABLE', 'CableClub_OnFrame')
    pc2.on('MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE', 'CableClub_OnWarp')
    pc2.on('MAP_SCRIPT_ON_LOAD', 'CableClub_OnLoad')
    pc2.on('MAP_SCRIPT_ON_TRANSITION', 'CableClub_OnTransition')
    pc2.obj('OBJ_EVENT_GFX_TEALA', 6, 2, script='Common_EventScript_UnionRoomAttendant')
    pc2.obj('OBJ_EVENT_GFX_TEALA', 2, 2, script='Common_EventScript_WirelessClubAttendant')
    pc2.obj('OBJ_EVENT_GFX_TEALA', 10, 2, script='Common_EventScript_DirectCornerAttendant')
    pc2.obj('OBJ_EVENT_GFX_MYSTERY_GIFT_MAN', 1, 2, script='CableClub_EventScript_MysteryGiftMan')
    R.add_heal_location(heal_id, town.id, door[0], door[1] + 1, pc1.id, nurse_id)
    return pc1, pc2


def poke_mart(town, door, prefix, mapsec, clerk_id, items):
    from mapdef import MapDef
    mart = MapDef(prefix + '_Mart', 'LAYOUT_MART', mapsec, music='MUS_POKE_MART', indoor=True)
    link_door(town, door, mart, [(3, 7), (4, 7)])
    n = mart.name
    mart.obj('OBJ_EVENT_GFX_MART_EMPLOYEE', 1, 3, script=n + '_EventScript_Clerk',
             movement='MOVEMENT_TYPE_FACE_RIGHT', local_id=clerk_id)
    mart.add_script('%s_EventScript_Clerk::\n\tlock\n\tfaceplayer\n\tmessage gText_HowMayIServeYou\n\twaitmessage\n'
                    '\tpokemart %s_Items\n\tmsgbox gText_PleaseComeAgain, MSGBOX_DEFAULT\n\trelease\n\tend\n\n'
                    '\t.align 2\n%s_Items:\n%s\tpokemartlistend\n' % (
                        n, n, n, ''.join('\t.2byte %s\n' % i for i in items)))
    return mart
