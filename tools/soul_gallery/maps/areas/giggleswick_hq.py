"""Team Giggleswick HQ, behind the Giggleswick warehouse in Veilstone City.

Called from areas/veilstone.py, because the warehouse door and its guard live
on the Veilstone map.

Story flow (PLACEHOLDER, safe to replace):
- Before the Cobble Badge (FLAG_BADGE04_GET) the guard blocks the door.
- After it, the guard panics and runs inside (FLAG_SG_GIGGLESWICK_HQ_OPEN).
- 1F "warehouse floor": 3 grunts. Stairs up to 2F.
- 2F "the Fun Lab": 1 grunt, the admin, and the boss at the back.
- Beating the boss sets FLAG_SG_DEFEATED_GIGGLESWICK_HQ and the boss leaves.

Team Giggleswick has no sprites of its own yet: grunts use Team Magma's
overworld and battle pics. The trainer class names are renamed to
GIGGLESWICK / GIGGLE ADMIN / GIGGLE BOSS in src/battle_main.c.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from mapdef import MapDef
import regiondata as R
from areas.common import link_door

GRUNT_M = 'OBJ_EVENT_GFX_MAGMA_MEMBER_M'
GRUNT_F = 'OBJ_EVENT_GFX_MAGMA_MEMBER_F'


def grunt(const, name, gender, mons):
    pic = 'Magma Grunt M' if gender == 'Male' else 'Magma Grunt F'
    return R.add_trainer(const, name, 'Team Magma', pic, gender, mons, music='Magma')


def build_hq(city, door, mapsec, group, header):
    """Adds the guard to `city` and builds both HQ floors. Returns the new maps."""
    R.alloc_flag('FLAG_SG_GIGGLESWICK_HQ_OPEN', pool='giggleswick')
    R.alloc_flag('FLAG_SG_DEFEATED_GIGGLESWICK_HQ', pool='giggleswick')
    R.alloc_flag('FLAG_SG_HIDE_GIGGLESWICK_BOSS', pool='giggleswick')

    f1 = MapDef('VeilstoneCity_GiggleswickHQ_1F', 'LAYOUT_ROUTE119_WEATHER_INSTITUTE_1F', mapsec,
                music='MUS_AQUA_MAGMA_HIDEOUT', indoor=True, show_name=True)
    f2 = MapDef('VeilstoneCity_GiggleswickHQ_2F', 'LAYOUT_ROUTE119_WEATHER_INSTITUTE_2F', mapsec,
                music='MUS_AQUA_MAGMA_HIDEOUT', indoor=True, show_name=True)
    link_door(city, door, f1, [(9, 12), (10, 12)])
    up = f1.warp(17, 1, f2.id, 0)
    f2.warp(17, 1, f1.id, up)

    # --- the guard outside -------------------------------------------------------------
    g = 'VeilstoneCity_EventScript_HQGuard'
    city.obj(GRUNT_M, door[0], door[1] + 1, script=g, flag='FLAG_SG_GIGGLESWICK_HQ_OPEN',
             movement='MOVEMENT_TYPE_FACE_DOWN')
    city.add_script(
        '@ GIGGLESWICK HQ guard. PLACEHOLDER gate: opens once you have the Cobble Badge.\n'
        '%(g)s::\n'
        '\tlock\n\tfaceplayer\n'
        '\tgoto_if_set FLAG_BADGE04_GET, %(g)sPanic\n'
        '\tmsgbox %(g)sText_Locked, MSGBOX_DEFAULT\n'
        '\trelease\n\tend\n\n'
        '%(g)sPanic::\n'
        '\tplayse SE_PIN\n'
        '\tmsgbox %(g)sText_Panic, MSGBOX_DEFAULT\n'
        '\tapplymovement VAR_LAST_TALKED, Common_Movement_WalkInPlaceFasterUp\n'
        '\twaitmovement 0\n'
        '\tplayse SE_EXIT\n'
        '\tremoveobject VAR_LAST_TALKED\n'
        '\tsetflag FLAG_SG_GIGGLESWICK_HQ_OPEN\n'
        '\trelease\n\tend\n\n'
        '%(g)sText_Locked:\n'
        '\t.string "Hey! This warehouse is off limits.\\p"\n'
        '\t.string "What\'s inside? Uh... boxes.\\n"\n'
        '\t.string "Normal boxes. Go away!$"\n\n'
        '%(g)sText_Panic:\n'
        '\t.string "W-wait, you beat the Gym Leader?\\p"\n'
        '\t.string "Nope! Not my job! I\'m telling\\n"\n'
        '\t.string "the boss! Ha... ha ha!$"\n\n' % {'g': g})

    # --- 1F: the warehouse floor ---------------------------------------------------------
    t1 = grunt('TRAINER_SG_GIGGLESWICK_HQ_1', 'GRUNT', 'Male', [('Stunky', 28), ('Glameow', 28)])
    t2 = grunt('TRAINER_SG_GIGGLESWICK_HQ_2', 'GRUNT', 'Female', [('Mime Jr', 27), ('Drifloon', 28), ('Croagunk', 28)])
    t3 = grunt('TRAINER_SG_GIGGLESWICK_HQ_3', 'GRUNT', 'Male', [('Golbat', 29), ('Skuntank', 29)])
    f1.trainer(GRUNT_M, 6, 10, 'Grunt1', t1,
               "Welcome to Giggleswick! Please enjoy our free sample: a beating!",
               'Ha... ha... ow.',
               "Everything we sell has a microphone in it. That's a joke! Ha ha! ...It's not a joke.",
               movement='MOVEMENT_TYPE_FACE_LEFT', sight=3)
    f1.trainer(GRUNT_F, 10, 5, 'Grunt2', t2,
               "Knock knock! Who's there? A Trainer who's about to lose!",
               "That punchline didn't land...",
               "The boss says laughter is the best medicine. The worst medicine is us.",
               movement='MOVEMENT_TYPE_FACE_DOWN', sight=2)
    f1.trainer(GRUNT_M, 15, 3, 'Grunt3', t3,
               "Nobody gets to the Fun Lab without a ticket!",
               "Fine, fine. Your ticket is punched.",
               "Up the stairs is the Fun Lab. Don't touch the big red nose.",
               movement='MOVEMENT_TYPE_FACE_LEFT', sight=2)
    f1.npc('OBJ_EVENT_GFX_MAN_4', 2, 11, 'Worker',
           "I just pack boxes here. Thousands of tiny clown bikes...\n\n"
           "Every one has a Giggleswick tracker in the bell.",
           movement='MOVEMENT_TYPE_FACE_RIGHT', rx=0, ry=0, comment='GIGGLESWICK STORY HINT (placeholder).')
    f1.npc('OBJ_EVENT_GFX_SCIENTIST_1', 5, 4, 'Scientist',
           "They hired me to make phones. Then they told me to make the phones listen.\n\n"
           "I didn't sign up for this!",
           movement='MOVEMENT_TYPE_FACE_DOWN', rx=0, ry=0)
    R.alloc_flag('FLAG_SG_ITEM_GIGGLESWICK_HQ_1F_FULL_HEAL')
    f1.item_ball(0, 4, 'ITEM_FULL_HEAL', 'FLAG_SG_ITEM_GIGGLESWICK_HQ_1F_FULL_HEAL')

    # --- 2F: the Fun Lab ---------------------------------------------------------------
    t4 = grunt('TRAINER_SG_GIGGLESWICK_HQ_4', 'GRUNT', 'Female', [('Purugly', 30)])
    admin = R.add_trainer('TRAINER_SG_GIGGLESWICK_ADMIN_1', 'CHUCKLE', 'Magma Admin', 'Magma Admin', 'Male',
                          [('Golbat', 31), ('Skuntank', 31), ('Mr Mime', 32)], music='Magma')
    boss = R.add_trainer('TRAINER_SG_GIGGLESWICK_BOSS', 'GIGGLES', 'Magma Leader', 'Magma Leader Maxie', 'Male',
                         [('Drifblim', 32), ('Purugly', 32), ('Skuntank', 33), ('Mr Mime', 34)], music='Magma')
    f2.trainer(GRUNT_F, 11, 7, 'Grunt4', t4,
               "Shh! The boss is testing the new PokePhone jingle!",
               'Ugh, now it\'s stuck in my head.',
               "Ha... ha... ha... ha... that's the jingle. It's catchy, right?",
               movement='MOVEMENT_TYPE_FACE_UP', sight=1)
    f2.trainer(GRUNT_M, 3, 5, 'Admin', admin,
               "I'm the Admin of the Fun Lab. Nobody laughs at me. NOBODY!",
               'You... you made me look like a clown.',
               "Go on, see the boss. He'll find you hilarious. Then he'll crush you.",
               movement='MOVEMENT_TYPE_FACE_DOWN', sight=1)
    f2.npc('OBJ_EVENT_GFX_SCIENTIST_1', 18, 6, 'Scientist',
           "This is where we test the gadgets. Laughing gas, joy buzzers, phones that record you...\n\n"
           "Please don't tell my mom I work here.",
           movement='MOVEMENT_TYPE_FACE_LEFT', rx=0, ry=0)
    R.alloc_flag('FLAG_SG_ITEM_GIGGLESWICK_HQ_2F_TM')
    f2.item_ball(0, 10, 'ITEM_TM12', 'FLAG_SG_ITEM_GIGGLESWICK_HQ_2F_TM')

    b = 'VeilstoneCity_GiggleswickHQ_2F_EventScript_Boss'
    f2.obj('OBJ_EVENT_GFX_MAXIE', 2, 2, script=b, flag='FLAG_SG_HIDE_GIGGLESWICK_BOSS',
           movement='MOVEMENT_TYPE_FACE_DOWN')
    f2.add_script(
        '@ PLACEHOLDER BOSS: Team Giggleswick\'s boss. Name, sprite, dialogue and team are all temporary.\n'
        '%(b)s::\n'
        '\ttrainerbattle_single %(boss)s, %(b)sText_Intro, %(b)sText_Defeat, %(b)sDefeated, NO_MUSIC\n'
        '\trelease\n\tend\n\n'
        '%(b)sDefeated::\n'
        '\tmsgbox %(b)sText_After, MSGBOX_DEFAULT\n'
        '\tfadescreen FADE_TO_BLACK\n'
        '\tremoveobject VAR_LAST_TALKED\n'
        '\tsetflag FLAG_SG_HIDE_GIGGLESWICK_BOSS\n'
        '\tsetflag FLAG_SG_DEFEATED_GIGGLESWICK_HQ\n'
        '\tfadescreen FADE_FROM_BLACK\n'
        '\trelease\n\tend\n\n'
        '%(b)sText_Intro:\n'
        '\t.string "Ha! Ha ha ha! A customer!\\p"\n'
        '\t.string "I am the boss of Giggleswick.\\n"\n'
        '\t.string "Computers, phones, bikes, balloons.\\p"\n'
        '\t.string "Everyone in Sinnoh carries\\n"\n'
        '\t.string "something of mine. And every one\\l"\n'
        '\t.string "of them is listening.\\p"\n'
        '\t.string "Soon I\'ll know every joke, every\\n"\n'
        '\t.string "secret, every Pokemon in Sinnoh.\\p"\n'
        '\t.string "Is that funny? I think it\'s\\n"\n'
        '\t.string "HILARIOUS!$"\n\n'
        '%(b)sText_Defeat:\n'
        '\t.string "Ha... ha...\\n"\n'
        '\t.string "Tough crowd.$"\n\n'
        '%(b)sText_After:\n'
        '\t.string "Fine! Keep this silly warehouse.\\p"\n'
        '\t.string "Giggleswick is everywhere. You can\'t\\n"\n'
        '\t.string "close every store in Sinnoh!\\p"\n'
        '\t.string "The last laugh will be mine!\\n"\n'
        '\t.string "HA HA HA HA!$"\n\n' % {'b': b, 'boss': boss})
    f2.npc('OBJ_EVENT_GFX_MAN_4', 0, 6, 'Prisoner',
           "Thank goodness! They locked me in here for saying their jokes weren't funny.",
           movement='MOVEMENT_TYPE_FACE_RIGHT', rx=0, ry=0)

    for m in (f1, f2):
        m.save(group, header % m.name.replace('_', ' '))
    return f1, f2
