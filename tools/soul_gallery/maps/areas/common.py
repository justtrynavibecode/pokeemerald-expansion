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


def clone_chain(chain, mapsec, music, outside=None, remap=None, **mapdef_kw):
    """Copy a chain of linked Emerald maps (their layouts and stairs) as new maps.

    chain:   [(emerald map folder, new map name), ...]
    outside: {(emerald folder, warp index): (dest map const, dest warp index)} for the
             warps that leave the chain. Every such warp must be given here.
    remap:   {(emerald folder, warp index): (emerald folder, warp index)} to send a warp
             inside the chain somewhere else (e.g. past a floor that needs the Mach Bike).
    Warps keep their order, so warp indices match the Emerald map. Returns {new name: MapDef}."""
    import json
    import os
    from mapdef import MapDef, map_const
    from sgmap import ROOT
    outside = outside or {}
    remap = remap or {}
    new_of = {map_const(src): name for src, name in chain}
    out = {}
    for src, name in chain:
        js = json.load(open(os.path.join(ROOT, 'data/maps', src, 'map.json')))
        kw = dict(indoor=True, show_name=True, map_type='MAP_TYPE_UNDERGROUND')
        kw.update(mapdef_kw)
        m = MapDef(name, js['layout'], mapsec, music=music, **kw)
        for i, w in enumerate(js['warp_events']):
            dest, di = w['dest_map'], int(w['dest_warp_id'])
            if (src, i) in remap:
                s2, di = remap[(src, i)]
                dest = map_const(s2)
            if (src, i) in outside:
                dest, di = outside[(src, i)]
            elif dest in new_of:
                dest = map_const(new_of[dest])
            else:
                raise ValueError('%s warp %d leaves the chain (to %s): give it in outside' % (src, i, dest))
            m.warp(w['x'], w['y'], dest, di, elevation=w.get('elevation', 0))
        out[name] = m
    return out


def on_floor(m, obj):
    """Give an object the elevation of the floor it stands on (copied layouts mix 3 and 4)."""
    import sgmap
    L = sgmap.Layout.load(m.layout)
    e = L.blocks[obj['y']][obj['x']] >> 12
    if e not in (0, 15):
        obj['elevation'] = e
    return obj


def populate(f, trainers=(), items=(), hidden=()):
    """Trainers and items for a dungeon floor.
    trainers: (gfx, x, y, movement, const, name, class, pic, gender, mons, intro, defeat, after)
    items / hidden: (x, y, item). Flags are named after the map and the item."""
    import regiondata as R
    for gfx, x, y, mv, const, name, cls, pic, gender, mons, a, b, c in trainers:
        t = R.add_trainer(const, name, cls, pic, gender, mons)
        on_floor(f, f.trainer(gfx, x, y, name.capitalize(), t, a, b, c, movement=mv, sight=3))
    for x, y, item in items:
        flag = 'FLAG_SG_ITEM_%s_%s' % (f.name.upper(), item.replace('ITEM_', ''))
        R.alloc_flag(flag)
        on_floor(f, f.item_ball(x, y, item, flag))
    for x, y, item in hidden:
        flag = 'FLAG_SG_HIDDEN_%s_%s' % (f.name.upper(), item.replace('ITEM_', ''))
        R.alloc_flag(flag)
        f.hidden_item(x, y, item, flag)


def passage(m, x, y, name, text, dest_map, dx, dy, elevation=0, need_flag=None, locked_text=None):
    """A spot you face and press A on to go somewhere else (a sealed door, a gap in the trees,
    stairs the layout doesn't have). `text` is asked as a yes/no question. With need_flag,
    `locked_text` is shown instead until that flag is set."""
    from mapdef import text_block
    lbl = m.label('EventScript', name)
    tl = m.label('Text', name)
    gate = ''
    if need_flag:
        gate = '\tgoto_if_unset %s, %s_Locked\n' % (need_flag, lbl)
    body = ('%s::\n\tlockall\n%s\tmsgbox %s, MSGBOX_YESNO\n\tgoto_if_eq VAR_RESULT, NO, %s_No\n'
            '\tclosemessage\n\tplayse SE_EXIT\n\twarp %s, %d, %d\n\twaitstate\n\treleaseall\n\tend\n\n'
            '%s_No::\n\treleaseall\n\tend\n\n%s' % (lbl, gate, tl, lbl, dest_map, dx, dy, lbl, text_block(tl, text)))
    if need_flag:
        body += ('\n%s_Locked::\n\tmsgbox %s_LockedText, MSGBOX_DEFAULT\n\treleaseall\n\tend\n\n%s'
                 % (lbl, tl, text_block(tl + '_LockedText', locked_text)))
    m.add_script(body)
    m.bg(x, y, lbl, elevation=elevation)


def shop_clerk(m, x, y, name, items, gfx='OBJ_EVENT_GFX_WOMAN_3', movement='MOVEMENT_TYPE_FACE_DOWN'):
    """A shop counter clerk that opens a Poke Mart menu with `items`."""
    lbl = '%s_EventScript_%s' % (m.name, name)
    m.obj(gfx, x, y, script=lbl, movement=movement)
    m.add_script('%s::\n\tlock\n\tfaceplayer\n\tmessage gText_HowMayIServeYou\n\twaitmessage\n'
                 '\tpokemart %s_Items\n\tmsgbox gText_PleaseComeAgain, MSGBOX_DEFAULT\n\trelease\n\tend\n\n'
                 '\t.align 2\n%s_Items:\n%s\tpokemartlistend\n' % (
                     lbl, lbl, lbl, ''.join('\t.2byte %s\n' % i for i in items)))


def devon_floors(first, name2, name3, mapsec, music):
    """Give a map on LAYOUT_RUSTBORO_CITY_DEVON_CORP_1F its two upper floors (Devon's 2F and 3F).
    `first` must already have the two exit warps (0 and 1), as interior()/link_door make them."""
    assert len(first.warps) == 2, first.name
    D = 'RustboroCity_DevonCorp_'
    from mapdef import map_const
    first.warp(14, 1, map_const(name2), 0)
    fl = clone_chain([(D + '2F', name2), (D + '3F', name3)], mapsec, music, map_type='MAP_TYPE_INDOOR',
                     show_name=False, outside={(D + '2F', 0): (first.id, 2)})
    return fl[name2], fl[name3]


def ferry(m, x, y, name, question, dest_map, dx, dy, need_flag=None, locked_text=None,
          gfx='OBJ_EVENT_GFX_SAILOR', movement='MOVEMENT_TYPE_FACE_DOWN'):
    """A person who takes you somewhere (a ship, a boat) after a yes/no question.
    With need_flag, `locked_text` is all they say until that flag is set."""
    from mapdef import text_block
    lbl = m.label('EventScript', name)
    tl = m.label('Text', name)
    gate = ''
    if need_flag:
        gate = '\tgoto_if_unset %s, %s_Locked\n' % (need_flag, lbl)
    body = ('%s::\n\tlock\n\tfaceplayer\n%s\tmsgbox %s, MSGBOX_YESNO\n\tgoto_if_eq VAR_RESULT, NO, %s_No\n'
            '\tclosemessage\n\tplayse SE_EXIT\n\twarp %s, %d, %d\n\twaitstate\n\trelease\n\tend\n\n'
            '%s_No::\n\trelease\n\tend\n\n%s' % (lbl, gate, tl, lbl, dest_map, dx, dy, lbl, text_block(tl, question)))
    if need_flag:
        body += ('\n%s_Locked::\n\tmsgbox %s_LockedText, MSGBOX_DEFAULT\n\trelease\n\tend\n\n%s'
                 % (lbl, tl, text_block(tl + '_LockedText', locked_text)))
    m.add_script(body)
    return m.obj(gfx, x, y, script=lbl, movement=movement)
