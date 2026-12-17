"""Twinleaf Town: quiet hometown, five years later.

New since Platinum: three more houses, a community garden, a playground,
a lakeside promenade with an observation deck and a fishing pier,
a welcome board, lamps and benches.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from painter import Painter, copy_layout, layout_id
from mapdef import MapDef
import regiondata as R

GROUP_OUT = 'gMapGroup_SoulGallery_Overworld'
GROUP_IN = 'gMapGroup_SoulGallery_Twinleaf'
TS = 'gTileset_SgTown'


def build_exterior():
    p = Painter('TwinleafTown', 36, 32, 'gTileset_General', TS)
    st = p.meta['stamps']
    # --- borders: trees left/right/top, lake to the south
    p.forest(0, 0, 4, 32)
    p.forest(32, 0, 4, 32)
    p.forest(4, 0, 12, 2)
    p.forest(20, 0, 12, 2)
    p.tree(4, 2)            # a couple of old trees inside town
    p.tree(30, 2)
    p.forest(4, 31, 28, 1)  # far lake shore (crowns only)

    # --- dirt paths
    p.sand_rect(17, 0, 2, 13)      # road north to Route 201
    p.sand_rect(6, 11, 24, 2)      # main street
    p.sand_rect(10, 9, 2, 2)       # player's front path
    p.sand_rect(24, 9, 2, 2)       # rival's front path
    p.sand_rect(17, 13, 2, 8)      # down to the lake
    p.sand_rect(5, 21, 26, 2)      # lakeside promenade

    # --- the lake (waterfront)
    p.pond_rect(4, 24, 28, 6)

    # --- garden flowers / gathering-area grass details
    for (x, y) in [(5, 9), (6, 9), (5, 10), (13, 5), (13, 6), (14, 7), (20, 6), (21, 7),
                   (30, 7), (31, 8), (29, 9), (11, 18), (12, 18), (13, 18), (14, 18),
                   (11, 19), (12, 19), (13, 19), (14, 19), (16, 15), (19, 16), (20, 15),
                   (31, 13), (5, 16), (4, 20), (31, 20)]:
        p.put(x, y, 0x004)
    p.resolve()

    # --- buildings
    doors = {}
    doors['player'] = p.stamp('house2f_r', 7, 4)       # door (10, 8)
    doors['rival'] = p.stamp('house2f_l', 24, 4)       # door (25, 8)
    doors['house1'] = p.stamp('house_red4', 6, 17)     # door (7, 20)
    doors['house2'] = p.stamp('house_red4b', 21, 17)   # door (22, 20)
    doors['house3'] = p.stamp('house_red5', 26, 17)    # door (28, 20)

    # --- welcome board by the north road, mailboxes, lamps
    p.stamp('welcome', 20, 2)
    p.stamp('mailbox', 12, 8)
    p.stamp('mailbox', 23, 8)
    for (x, y) in [(15, 9), (20, 9), (15, 19), (20, 19), (9, 21 - 2)]:
        p.stamp('lamp', x, y)

    # --- community garden: fence along the top, planter boxes, flower rows
    for x in range(10, 16):
        p.stamp('fence_h', x, 15)
    for x in range(11, 15):
        p.stamp('planter', x, 16)

    # --- gathering area: picnic table and benches
    p.stamp('picnic', 5, 13)
    p.stamp('bench', 8, 14)
    p.stamp('bench', 13, 13)

    # --- playground
    p.stamp('slide', 21, 14)
    p.stamp('swings', 25, 14)
    p.stamp('bench', 29, 15)

    # --- observation deck (T shaped boardwalk) and fishing pier
    top, vrow = st['boardwalk_top']['blocks'][0], st['boardwalk_v']['blocks'][0]
    turn = st['boardwalk_turn']['blocks']
    plank_top, plank_bot, plank_shadow = turn[0][2], turn[1][2], turn[2][2]
    end_l, end_r = turn[1][0], turn[1][1]
    sh_l, sh_r = turn[2][0], turn[2][1]
    # main deck at x=17..18
    p.put_raw(17, 24, top[0]); p.put_raw(18, 24, top[1])
    p.put_raw(17, 25, vrow[0]); p.put_raw(18, 25, vrow[1])
    p.put_raw(17, 26, vrow[0]); p.put_raw(18, 26, vrow[1])
    p.put_raw(17, 27, end_l); p.put_raw(18, 27, end_r)
    p.put_raw(17, 28, sh_l); p.put_raw(18, 28, sh_r)
    for x in list(range(13, 17)) + list(range(19, 23)):
        p.put_raw(x, 26, plank_top)
        p.put_raw(x, 27, plank_bot)
        p.put_raw(x, 28, plank_shadow)
    # fishing pier at x=8..9
    p.put_raw(8, 24, top[0]); p.put_raw(9, 24, top[1])
    p.put_raw(8, 25, vrow[0]); p.put_raw(9, 25, vrow[1])
    p.put_raw(8, 26, end_l); p.put_raw(9, 26, end_r)
    p.put_raw(8, 27, sh_l); p.put_raw(9, 27, sh_r)
    p.save()
    return p, doors


def build():
    p, doors = build_exterior()
    mapsec = 'MAPSEC_TWINLEAF_TOWN'
    R.add_mapsec(mapsec, 'TWINLEAF TOWN', 4, 12)

    # ---------------------------------------------------------------- interiors
    l_p1 = copy_layout('LAYOUT_LITTLEROOT_TOWN_BRENDANS_HOUSE_1F', 'TwinleafTown_PlayersHouse_1F')
    l_p2 = copy_layout('LAYOUT_LITTLEROOT_TOWN_BRENDANS_HOUSE_2F', 'TwinleafTown_PlayersHouse_2F')
    l_r1 = copy_layout('LAYOUT_LITTLEROOT_TOWN_MAYS_HOUSE_1F', 'TwinleafTown_RivalsHouse_1F')
    l_r2 = copy_layout('LAYOUT_LITTLEROOT_TOWN_MAYS_HOUSE_2F', 'TwinleafTown_RivalsHouse_2F')

    town = MapDef('TwinleafTown', 'LAYOUT_TWINLEAF_TOWN', mapsec, music='MUS_LITTLEROOT',
                  weather='WEATHER_SUNNY')
    p1 = MapDef('TwinleafTown_PlayersHouse_1F', l_p1, mapsec, music='MUS_LITTLEROOT', indoor=True)
    p2 = MapDef('TwinleafTown_PlayersHouse_2F', l_p2, mapsec, music='MUS_LITTLEROOT', indoor=True)
    r1 = MapDef('TwinleafTown_RivalsHouse_1F', l_r1, mapsec, music='MUS_LITTLEROOT', indoor=True)
    r2 = MapDef('TwinleafTown_RivalsHouse_2F', l_r2, mapsec, music='MUS_LITTLEROOT', indoor=True)
    h1 = MapDef('TwinleafTown_House1', 'LAYOUT_HOUSE1', mapsec, music='MUS_LITTLEROOT', indoor=True)
    h2 = MapDef('TwinleafTown_House2', 'LAYOUT_RUSTBORO_CITY_HOUSE1', mapsec, music='MUS_LITTLEROOT', indoor=True)
    h3 = MapDef('TwinleafTown_House3', 'LAYOUT_HOUSE_WITH_BED', mapsec, music='MUS_LITTLEROOT', indoor=True)

    # ---------------------------------------------------------------- warps
    def link(ext_door, interior, exits):
        wi = town.warp(ext_door[0], ext_door[1], interior.id, 0)
        for (x, y) in exits:
            interior.warp(x, y, town.id, wi)
    link(doors['player'], p1, [(8, 8), (9, 8)])
    link(doors['rival'], r1, [(1, 8), (2, 8)])
    link(doors['house1'], h1, [(3, 8), (4, 8)])
    link(doors['house2'], h2, [(5, 7), (6, 7)])
    link(doors['house3'], h3, [(3, 7), (4, 7)])
    # stairs (exits are warp 0/1 of each 1F, stairs are warp 2)
    p1.warp(8, 2, p2.id, 0)
    p2.warp(7, 1, p1.id, 2)
    r1.warp(2, 2, r2.id, 0)
    r2.warp(1, 1, r1.id, 2)

    # ---------------------------------------------------------------- town events
    lbl = town.sign(20, 3, 'WelcomeBoard',
                    'WELCOME TO TWINLEAF TOWN\n\nFresh-Air Hometown of the Lakeside Breeze')
    town.bg(21, 3, lbl)
    town.sign(12, 8, 'PlayersMailbox', "{PLAYER}'s house")
    town.sign(23, 8, 'RivalsMailbox', "It's the house next door.")
    town.sign(10, 15, 'GardenSign',
              'TWINLEAF COMMUNITY GARDEN\n\nPlease leave the flowers for everyone to enjoy!')

    town.npc('OBJ_EVENT_GFX_TWIN', 23, 16, 'PlaygroundGirl',
             "The playground is the best thing they ever built in Twinleaf!\n\n"
             "My big brother says there was nothing but grass here when he was little.",
             rx=2, ry=1)
    town.npc('OBJ_EVENT_GFX_WOMAN_2', 12, 17, 'Gardener',
             "We started this community garden a few springs ago.\n\n"
             "Everyone in town takes turns watering it. My Pokemon loves playing in the flowers!",
             movement='MOVEMENT_TYPE_FACE_UP', rx=0, ry=0)
    town.npc('OBJ_EVENT_GFX_FISHERMAN', 9, 25, 'Fisherman',
             "They put in this little pier so we could fish without getting our boots wet.\n\n"
             "The Pokemon in this lake seem to get bigger every year!",
             movement='MOVEMENT_TYPE_FACE_DOWN', rx=0, ry=0)
    town.npc('OBJ_EVENT_GFX_OLD_MAN', 20, 26, 'DeckOldMan',
             "Five years ago this was just a muddy bank.\n\n"
             "Now there's a deck to watch the sunset from. Twinleaf has changed... but only a little.",
             movement='MOVEMENT_TYPE_FACE_DOWN', rx=0, ry=0)
    town.npc('OBJ_EVENT_GFX_MAN_3', 19, 5, 'NorthRoadMan',
             "This town has gotten a lot bigger since I was a kid!\n\n"
             "Three new houses, a playground, even streetlights. The road to Route 201 is still the same old dirt path, though.",
             rx=1, ry=2)
    town.npc('OBJ_EVENT_GFX_WOMAN_1', 26, 12, 'ComputerWoman',
             "I bought a new computer from Giggleswick.\n\n"
             "Their technology is everywhere these days! Even out here in Twinleaf.",
             rx=2, ry=0)
    town.npc('OBJ_EVENT_GFX_YOUNGSTER', 7, 16, 'PicnicBoy',
             "Have you heard about that new computer company?\n\n"
             "My dad says Giggleswick has stores in every big city now.",
             movement='MOVEMENT_TYPE_LOOK_AROUND', rx=0, ry=0)
    town.npc('OBJ_EVENT_GFX_SPECIES(BIDOOF)', 6, 16, 'Bidoof',
             "Bidoof: Bidooo!",
             movement='MOVEMENT_TYPE_FACE_RIGHT', rx=0, ry=0)
    town.hidden_item(31, 23, 'ITEM_POTION', 'FLAG_SG_HIDDEN_TWINLEAF_POTION')
    R.alloc_flag('FLAG_SG_HIDDEN_TWINLEAF_POTION')

    # ---------------------------------------------------------------- player's house
    p1.obj('OBJ_EVENT_GFX_MOM', 2, 6, local_id='LOCALID_PLAYERS_HOUSE_1F_MOM',
           script='TwinleafTown_PlayersHouse_1F_EventScript_Mom', movement='MOVEMENT_TYPE_FACE_DOWN')
    p1.add_script('''@ FUTURE CUSTOM NPC: the player's mom. Replace this dialogue later.
TwinleafTown_PlayersHouse_1F_EventScript_Mom::
	lock
	faceplayer
	msgbox TwinleafTown_PlayersHouse_1F_Text_Mom, MSGBOX_DEFAULT
	call Common_EventScript_OutOfCenterPartyHeal
	msgbox TwinleafTown_PlayersHouse_1F_Text_MomRested, MSGBOX_DEFAULT
	release
	end

TwinleafTown_PlayersHouse_1F_OnTransition:
	setrespawn HEAL_LOCATION_TWINLEAF_TOWN_PLAYERS_HOUSE
	end

TwinleafTown_PlayersHouse_1F_Text_Mom:
	.string "MOM: {PLAYER}, you look tired!\\n"
	.string "Take a little rest.$"

TwinleafTown_PlayersHouse_1F_Text_MomRested:
	.string "MOM: There, all better.\\n"
	.string "Be careful out there, okay?$"
''')
    p1.on('MAP_SCRIPT_ON_TRANSITION', 'TwinleafTown_PlayersHouse_1F_OnTransition')
    p1.npc('OBJ_EVENT_GFX_SPECIES(SKITTY)', 5, 5, 'Skitty', 'Skitty: Mew!', rx=1, ry=1)

    p2.add_script('''TwinleafTown_PlayersHouse_2F_OnTransition:
	setrespawn HEAL_LOCATION_TWINLEAF_TOWN_PLAYERS_HOUSE
	end

TwinleafTown_PlayersHouse_2F_EventScript_PC::
	lockall
	setvar VAR_0x8004, PC_LOCATION_BRENDANS_HOUSE
	special DoPCTurnOnEffect
	playse SE_PC_ON
	msgbox gText_PlayerHouseBootPC, MSGBOX_DEFAULT
	special BedroomPC
	waitstate
	releaseall
	end

TwinleafTown_PlayersHouse_2F_EventScript_WallClock::
	lockall
	goto_if_set FLAG_SET_WALL_CLOCK, PlayersHouse_2F_EventScript_CheckWallClock
	msgbox PlayersHouse_2F_Text_ClockIsStopped, MSGBOX_DEFAULT
	call PlayersHouse_2F_EventScript_SetWallClock
	delay 30
	setflag FLAG_SET_WALL_CLOCK
	releaseall
	end
''')
    p2.on('MAP_SCRIPT_ON_TRANSITION', 'TwinleafTown_PlayersHouse_2F_OnTransition')
    p2.bg(0, 1, 'TwinleafTown_PlayersHouse_2F_EventScript_PC')
    p2.bg(1, 1, 'PlayersHouse_2F_EventScript_Notebook')
    p2.bg(3, 1, 'PlayersHouse_2F_EventScript_GameCube')
    p2.bg(5, 1, 'TwinleafTown_PlayersHouse_2F_EventScript_WallClock')

    # ---------------------------------------------------------------- rival's house
    # FUTURE RIVAL ENCOUNTER: the rival's family lives here. Keep it simple for now.
    r1.npc('OBJ_EVENT_GFX_WOMAN_4', 8, 6, 'RivalsMom',
           "Oh, hello, {PLAYER}! My kid just ran off somewhere again.\n\n"
           "Always in such a hurry... Just like when you two were little.",
           movement='MOVEMENT_TYPE_FACE_DOWN', rx=0, ry=0,
           comment='FUTURE CUSTOM NPC: rival\'s parent. Replace dialogue later.')
    r1.npc('OBJ_EVENT_GFX_SPECIES(STARLY)', 5, 5, 'Starly', 'Starly: Chirp chirp!', rx=1, ry=1)
    r2.sign(5, 1, 'RivalsGameCube', "It's a game console. The save file says 112 hours played.")
    r2.sign(3, 1, 'RivalsClock', "The clock is ticking away.")
    r2.sign(8, 1, 'RivalsPC', "It's the rival's PC. Better not snoop!")
    r2.sign(7, 1, 'RivalsNotebook', "A notebook full of battle plans... It says \"BEAT {PLAYER}!\" on every page.")

    # ---------------------------------------------------------------- houses
    h1.npc('OBJ_EVENT_GFX_OLD_WOMAN', 1, 4, 'Grandma',
           "We moved here from Jubilife last year.\n\n"
           "The city kept getting bigger and louder. Twinleaf is so peaceful!",
           movement='MOVEMENT_TYPE_FACE_RIGHT', rx=0, ry=0)
    h1.npc('OBJ_EVENT_GFX_LITTLE_BOY', 6, 5, 'Grandson',
           "Grandma says the lake is home to a legendary Pokemon.\n\n"
           "I go look every day but I never see anything...",
           rx=1, ry=1)
    h2.npc('OBJ_EVENT_GFX_MAN_1', 2, 4, 'Builder',
           "I helped build the three new houses here in town!\n\n"
           "They finally finished the last one this spring. Good, sturdy work, if I do say so.",
           movement='MOVEMENT_TYPE_FACE_RIGHT', rx=0, ry=0)
    h2.npc('OBJ_EVENT_GFX_WOMAN_5', 8, 5, 'BuildersWife',
           "My husband built the playground too. The kids love it!",
           rx=1, ry=1)
    h3.npc('OBJ_EVENT_GFX_GIRL_3', 5, 4, 'Teen',
           "I'm saving up for a Giggleswick gaming PC.\n\n"
           "Everyone at school has one now. I don't want to fall behind!",
           movement='MOVEMENT_TYPE_FACE_LEFT', rx=0, ry=0)

    # ---------------------------------------------------------------- save
    header = 'Twinleaf Town (generated by tools/soul_gallery/maps/areas/twinleaf.py).\nAll dialogue here is placeholder and safe to replace.'
    town.save(GROUP_OUT, header)
    for m in (p1, p2, r1, r2, h1, h2, h3):
        m.save(GROUP_IN, header)

    R.add_heal_location('HEAL_LOCATION_TWINLEAF_TOWN_PLAYERS_HOUSE', p2.id, 4, 2,
                        p1.id, 'LOCALID_PLAYERS_HOUSE_1F_MOM', 2, 7)
    return town


if __name__ == '__main__':
    build()
    import painter
    painter.Painter  # noqa
