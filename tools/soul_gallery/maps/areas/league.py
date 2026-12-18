"""Pokemon League: the Elite Four and Champion.

The League plateau itself is built in sunyshore.py. Its building leads into Emerald's
League 1F, then Emerald's four Elite Four rooms, the Champion's room and the Hall of Fame.
Those rooms are kept, and this module rewrites what happens in them:

- the door guards on League 1F want all eight badges (Emerald only checks the sixth)
- the four Elite Four and the Champion get Sinnoh-style teams and new words
- the Champion's room skips Emerald's rival and Prof. Birch scene and walks straight
  to the Hall of Fame
- after the credits the game continues in the player's room in Twinleaf

PLACEHOLDER: the Elite Four and Champion names, teams and dialogue are temporary,
like the gym leaders. They keep the Hoenn Elite Four sprites for now.
"""
import os
import re

import regiondata as R
from mapdef import text_block

ROOT = R.ROOT
MAPS = os.path.join(ROOT, 'data/maps')

E4_EXTRA = 'Items: Full Restore / Full Restore\n'
CHAMP_EXTRA = 'Items: Full Restore / Full Restore / Full Restore / Full Restore\n'

# (const, name, class, pic, gender, music, team, room, intro, defeat, after)
ELITE = [
    ('TRAINER_SIDNEY', 'MANTIS', 'Elite Four', 'Elite Four Sidney', 'Male', 'Elite Four',
     [('Yanmega', 53), ('Vespiquen', 53), ('Heracross', 54), ('Scizor', 54), ('Drapion', 55)],
     'Sidneys',
     "Welcome to the Pokemon League, challenger!\n\n"
     "I'm MANTIS of the Elite Four. My Bug Pokemon are small, but they never stop.\n\n"
     "Eight Badges got you here. Let's see if they get you past me!",
     "Swatted... You hit like a storm!",
     "Go on through. The next room is the Ground-type specialist. Bring something that floats!"),
    ('TRAINER_PHOEBE', 'DUNE', 'Elite Four', 'Elite Four Phoebe', 'Female', 'Elite Four',
     [('Golem', 55), ('Whiscash', 55), ('Gliscor', 56), ('Rhyperior', 56), ('Hippowdon', 57)],
     'Phoebes',
     "I'm DUNE of the Elite Four.\n\n"
     "The ground under Sinnoh is old and stubborn. So are my Pokemon.\n\n"
     "Try to move us!",
     "The ground... shifted.",
     "You've got real grit. The next room is hot, so watch your step."),
    ('TRAINER_GLACIA', 'EMBER', 'Elite Four', 'Elite Four Glacia', 'Female', 'Elite Four',
     [('Rapidash', 57), ('Flareon', 57), ('Houndoom', 57), ('Magmortar', 58), ('Infernape', 59)],
     'Glacias',
     "I'm EMBER of the Elite Four.\n\n"
     "Fire is the first light people ever made. My Pokemon burn just as bright.\n\n"
     "Let's turn up the heat!",
     "Burned out... What a battle!",
     "One room left before the Champion. Keep your mind clear."),
    ('TRAINER_DRAKE', 'SAGE', 'Elite Four', 'Elite Four Drake', 'Male', 'Elite Four',
     [('Mr Mime', 59), ('Girafarig', 59), ('Medicham', 60), ('Alakazam', 60), ('Bronzong', 61)],
     'Drakes',
     "I am SAGE, the last of the Elite Four.\n\n"
     "My Psychic Pokemon already know your next move.\n\n"
     "Do you?",
     "I did not see that coming. Truly.",
     "The Champion waits beyond this door.\n\n"
     "Go and show them what you showed me."),
]
CHAMPION = ('TRAINER_WALLACE', 'CHAMPION', 'Champion', 'Champion Wallace', 'Male', 'Male',
            [('Spiritomb', 61), ('Togekiss', 61), ('Gallade', 62), ('Milotic', 62), ('Lucario', 62),
             ('Garchomp', 64)])

CHAMP_INTRO = ("Welcome, {PLAYER}.\n\n"
               "I've heard about you. Eight Badges, the Elite Four, and Team Giggleswick "
               "laughing their way out of Veilstone.\n\n"
               "I'm the Champion of Sinnoh.\n\n"
               "Show me everything!")
CHAMP_DEFEAT = ("That's it, then.\n\n"
                "You and your Pokemon are the strongest in Sinnoh.")
CHAMP_AFTER = ("That was a wonderful battle.\n\n"
               "Your Pokemon trust you completely. You could see it in every move.\n\n"
               "From today, you are the Champion of Sinnoh!")
CHAMP_COME = "CHAMPION: {PLAYER}, come with me.\n\nThere's a room where we keep the names of every Champion."
HOF_1 = ("CHAMPION: This is the Hall of Fame.\n\n"
         "Every Trainer who beat the Pokemon League is remembered here, "
         "with the Pokemon that fought beside them.")
HOF_2 = ("CHAMPION: Let's record your name, and the names of your partners, "
         "for everyone who comes after.")
GUARD_NOT_ALL = "You haven't got all eight Sinnoh Gym Badges.\n\nCome back when you have them!"
GUARD_GO = "Go forth, and good luck!"


def _set_text(path, label, text):
    s = open(path).read()
    pat = re.compile(r'^%s:\n(?:\t\.string [^\n]*\n)+' % re.escape(label), re.M)
    assert pat.search(s), '%s not found in %s' % (label, path)
    s = pat.sub(lambda m: text_block(label, text), s, count=1)
    open(path, 'w').write(s)


def _replace(path, old, new):
    s = open(path).read()
    if new in s:
        return
    assert old in s, 'pattern not found in %s' % path
    open(path, 'w').write(s.replace(old, new, 1))


def scripts(name):
    return os.path.join(MAPS, name, 'scripts.inc')


def build():
    # -- trainers
    for const, name, cls, pic, gender, music, team, room, intro, defeat, after in ELITE:
        R.add_trainer(const, name, cls, pic, gender, team, music=music, extra=E4_EXTRA, ivs=31)
        f = scripts('EverGrandeCity_%sRoom' % room)
        _set_text(f, 'EverGrandeCity_%sRoom_Text_IntroSpeech' % room, intro)
        _set_text(f, 'EverGrandeCity_%sRoom_Text_Defeat' % room, defeat)
        _set_text(f, 'EverGrandeCity_%sRoom_Text_PostBattleSpeech' % room, after)
    const, name, cls, pic, gender, music, team = CHAMPION
    R.add_trainer(const, name, cls, pic, gender, team, music=music, extra=CHAMP_EXTRA, ivs=31)

    # -- League 1F: the guards want all eight badges
    f = scripts('EverGrandeCity_PokemonLeague_1F')
    checks = ''.join('\tgoto_if_unset FLAG_BADGE0%d_GET, EverGrandeCity_PokemonLeague_1F_EventScript_NotAllBadges\n' % i
                     for i in range(1, 9))
    _replace(f, '\tgoto_if_unset FLAG_BADGE06_GET, EverGrandeCity_PokemonLeague_1F_EventScript_NotAllBadges\n',
             '@ Soul Gallery: all eight Sinnoh badges\n' + checks)
    _set_text(f, 'EverGrandeCity_PokemonLeague_1F_Text_HaventObtainedAllBadges', GUARD_NOT_ALL)
    _set_text(f, 'EverGrandeCity_PokemonLeague_1F_Text_GoForth', GUARD_GO)

    # -- Champion's room: no rival or Birch, straight to the Hall of Fame
    f = scripts('EverGrandeCity_ChampionsRoom')
    _replace(f, """\tmsgbox EverGrandeCity_ChampionsRoom_Text_PostBattleSpeech, MSGBOX_DEFAULT
\tclosemessage
\tplayse SE_DOOR
\tcheckplayergender
\tcall_if_eq VAR_RESULT, MALE, EverGrandeCity_ChampionsRoom_EventScript_PlayMayMusic""",
             """\tmsgbox EverGrandeCity_ChampionsRoom_Text_PostBattleSpeech, MSGBOX_DEFAULT
\tgoto EverGrandeCity_ChampionsRoom_EventScript_SoulGalleryToHallOfFame
\tcheckplayergender
\tcall_if_eq VAR_RESULT, MALE, EverGrandeCity_ChampionsRoom_EventScript_PlayMayMusic""")
    _replace(f, '\nEverGrandeCity_ChampionsRoom_EventScript_BirchArrivesExitForHoF::\n',
             """
@ Soul Gallery: the Champion takes the player to the Hall of Fame (no rival, no Prof. Birch)
EverGrandeCity_ChampionsRoom_EventScript_SoulGalleryToHallOfFame::
\tmsgbox EverGrandeCity_ChampionsRoom_Text_WallaceComeWithMe, MSGBOX_DEFAULT
\tclosemessage
\tdelay 30
\tapplymovement LOCALID_CHAMPIONS_ROOM_WALLACE, EverGrandeCity_ChampionsRoom_Movement_WallaceExitStart
\tapplymovement LOCALID_PLAYER, EverGrandeCity_ChampionsRoom_Movement_PlayerExitStart
\twaitmovement 0
\tapplymovement LOCALID_CHAMPIONS_ROOM_WALLACE, EverGrandeCity_ChampionsRoom_Movement_WallaceExit
\tapplymovement LOCALID_PLAYER, EverGrandeCity_ChampionsRoom_Movement_PlayerExit
\twaitmovement 0
\twarp MAP_EVER_GRANDE_CITY_HALL_OF_FAME, 7, 16
\twaitstate
\treleaseall
\tend

EverGrandeCity_ChampionsRoom_EventScript_BirchArrivesExitForHoF::
""")
    _set_text(f, 'EverGrandeCity_ChampionsRoom_Text_IntroSpeech', CHAMP_INTRO)
    _set_text(f, 'EverGrandeCity_ChampionsRoom_Text_Defeat', CHAMP_DEFEAT)
    _set_text(f, 'EverGrandeCity_ChampionsRoom_Text_PostBattleSpeech', CHAMP_AFTER)
    _set_text(f, 'EverGrandeCity_ChampionsRoom_Text_WallaceComeWithMe', CHAMP_COME)

    # -- Hall of Fame: new words, and the game continues at home in Twinleaf
    f = scripts('EverGrandeCity_HallOfFame')
    _set_text(f, 'EverGrandeCity_HallOfFame_Text_HereWeHonorLeagueChampions', HOF_1)
    _set_text(f, 'EverGrandeCity_HallOfFame_Text_LetsRecordYouAndYourPartnersNames', HOF_2)
    s = open(f).read()
    s = re.sub(r'setrespawn HEAL_LOCATION_LITTLEROOT_TOWN_(BRENDANS|MAYS)_HOUSE_2F',
               'setrespawn HEAL_LOCATION_TWINLEAF_TOWN_PLAYERS_HOUSE', s)
    open(f, 'w').write(s)
    f = os.path.join(ROOT, 'src/post_battle_event_funcs.c')
    s = open(f).read()
    s = re.sub(r'SetContinueGameWarpToHealLocation\(HEAL_LOCATION_LITTLEROOT_TOWN_(BRENDANS|MAYS)_HOUSE_2F\)',
               'SetContinueGameWarpToHealLocation(HEAL_LOCATION_TWINLEAF_TOWN_PLAYERS_HOUSE)', s)
    open(f, 'w').write(s)
