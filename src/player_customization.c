#include "global.h"
#include "event_data.h"
#include "graphics.h"
#include "palette.h"
#include "player_customization.h"
#include "constants/rgb.h"
#include "constants/trainers.h"
#include "constants/vars.h"

// Soul Gallery character customization (colors). See player_customization.h.
//
// Palette layout of the two Soul Gallery trainers (boy = Brendan slots,
// girl = May slots), shared by the battle front/back pictures:
//   1-4 skin (light to dark)   5-7 outfit (boy: teal jacket, girl: black hoodie)
//   8 outline                  9-10 hair (girl: 9-11)
// The Gen 4 style map sprites keep 5-7 for the outfit and 9-10(-11) for the
// hair, but slot 3 holds another shade there (boy: darkest hair, girl: socks).
// Each color in a group is retinted to the chosen color while keeping its
// brightness relative to the group's first color, so shading survives.

EWRAM_DATA u16 gPlayerLookPal_Brendan[16] = {0};
EWRAM_DATA u16 gPlayerLookPal_BrendanReflection[16] = {0};
EWRAM_DATA u16 gPlayerLookPal_May[16] = {0};
EWRAM_DATA u16 gPlayerLookPal_MayReflection[16] = {0};
static EWRAM_DATA u16 sTrainerPicPal[2][16] = {0};

extern const u16 gObjectEventPal_BrendanReflection[];
extern const u16 gObjectEventPal_MayReflection[];

#define C(r, g, b) RGB((r) >> 3, (g) >> 3, (b) >> 3)

static const u16 sSkinColors[] = {0, C(255, 226, 200), C(244, 196, 156), C(214, 158, 116), C(170, 112, 78), C(118, 74, 52)};
static const u16 sHairColors[] = {0, C(64, 64, 76), C(150, 98, 60), C(250, 218, 120), C(222, 82, 52), C(82, 132, 232), C(250, 142, 194), C(236, 236, 244), C(92, 190, 112)};
static const u16 sOutfitColors[] = {0, C(230, 70, 60), C(72, 112, 224), C(70, 170, 92), C(152, 92, 204), C(74, 74, 86), C(236, 236, 242), C(242, 142, 52), C(242, 122, 172)};

static const u8 sName_Default[] = _("DEFAULT");
static const u8 *const sSkinNames[] = {sName_Default, COMPOUND_STRING("FAIR"), COMPOUND_STRING("LIGHT"), COMPOUND_STRING("TAN"), COMPOUND_STRING("BROWN"), COMPOUND_STRING("DARK")};
static const u8 *const sHairNames[] = {sName_Default, COMPOUND_STRING("BLACK"), COMPOUND_STRING("BROWN"), COMPOUND_STRING("BLONDE"), COMPOUND_STRING("RED"), COMPOUND_STRING("BLUE"), COMPOUND_STRING("PINK"), COMPOUND_STRING("WHITE"), COMPOUND_STRING("GREEN")};
static const u8 *const sOutfitNames[] = {sName_Default, COMPOUND_STRING("RED"), COMPOUND_STRING("BLUE"), COMPOUND_STRING("GREEN"), COMPOUND_STRING("PURPLE"), COMPOUND_STRING("BLACK"), COMPOUND_STRING("WHITE"), COMPOUND_STRING("ORANGE"), COMPOUND_STRING("PINK")};

struct LookPart
{
    const u16 *colors;
    const u8 *const *names;
    u8 count;
};

static const struct LookPart sParts[LOOK_PART_COUNT] =
{
    [LOOK_SKIN]   = {sSkinColors, sSkinNames, ARRAY_COUNT(sSkinColors)},
    [LOOK_HAIR]   = {sHairColors, sHairNames, ARRAY_COUNT(sHairColors)},
    [LOOK_OUTFIT] = {sOutfitColors, sOutfitNames, ARRAY_COUNT(sOutfitColors)},
};

// Palette indices per part; the first index is the reference color
static const u8 sSkinIdx[] = {1, 2, 3, 4};
static const u8 sBoyHairIdx[] = {9, 10};
static const u8 sGirlHairIdx[] = {9, 10, 11};
static const u8 sOutfitIdx[] = {5, 6, 7};
// Map sprites
static const u8 sMapSkinIdx[] = {1, 2, 4};
static const u8 sBoyMapHairIdx[] = {9, 10, 3};

u32 PlayerLook_Get(enum PlayerLookPart part)
{
    u32 value = (VarGet(VAR_PLAYER_LOOK) >> (part * 4)) & 0xF;
    return value < sParts[part].count ? value : 0;
}

void PlayerLook_Set(enum PlayerLookPart part, u32 value)
{
    u16 look = VarGet(VAR_PLAYER_LOOK);
    look &= ~(0xF << (part * 4));
    look |= (value & 0xF) << (part * 4);
    VarSet(VAR_PLAYER_LOOK, look);
    PlayerLook_RefreshObjectEventPalettes();
}

void PlayerLook_Reset(void)
{
    VarSet(VAR_PLAYER_LOOK, 0);
    PlayerLook_RefreshObjectEventPalettes();
}

u32 PlayerLook_NumOptions(enum PlayerLookPart part)
{
    return sParts[part].count;
}

const u8 *PlayerLook_OptionName(enum PlayerLookPart part, u32 value)
{
    return sParts[part].names[value < sParts[part].count ? value : 0];
}

static u32 Brightness(u16 color)
{
    return (color & 0x1F) * 2 + ((color >> 5) & 0x1F) * 4 + ((color >> 10) & 0x1F);
}

static void Retint(u16 *pal, const u8 *indices, u32 count, u16 target)
{
    u32 i, ref = Brightness(pal[indices[0]]);
    u32 tr = target & 0x1F, tg = (target >> 5) & 0x1F, tb = (target >> 10) & 0x1F;

    if (ref == 0)
        ref = 1;
    for (i = 0; i < count; i++)
    {
        u32 b = Brightness(pal[indices[i]]);
        u32 r = (tr * b) / ref, g = (tg * b) / ref, bl = (tb * b) / ref;
        pal[indices[i]] = RGB(min(r, 31), min(g, 31), min(bl, 31));
    }
}

static void ApplyLook(u16 *pal, u32 gender, bool32 isMapSprite)
{
    u32 skin = PlayerLook_Get(LOOK_SKIN), hair = PlayerLook_Get(LOOK_HAIR), outfit = PlayerLook_Get(LOOK_OUTFIT);

    if (skin)
    {
        if (isMapSprite)
            Retint(pal, sMapSkinIdx, ARRAY_COUNT(sMapSkinIdx), sSkinColors[skin]);
        else
            Retint(pal, sSkinIdx, ARRAY_COUNT(sSkinIdx), sSkinColors[skin]);
    }
    if (hair)
    {
        if (gender == FEMALE)
            Retint(pal, sGirlHairIdx, ARRAY_COUNT(sGirlHairIdx), sHairColors[hair]);
        else if (isMapSprite)
            Retint(pal, sBoyMapHairIdx, ARRAY_COUNT(sBoyMapHairIdx), sHairColors[hair]);
        else
            Retint(pal, sBoyHairIdx, ARRAY_COUNT(sBoyHairIdx), sHairColors[hair]);
    }
    if (outfit)
        Retint(pal, sOutfitIdx, ARRAY_COUNT(sOutfitIdx), sOutfitColors[outfit]);
}

void PlayerLook_ApplyToPalette(u16 *pal, u32 gender)
{
    ApplyLook(pal, gender, FALSE);
}

// The map sprites read the player's palettes from these RAM copies. Only the
// player's own gender is recolored, so the rival keeps the original colors.
void PlayerLook_RefreshObjectEventPalettes(void)
{
    u32 gender = gSaveBlock2Ptr->playerGender;

    CpuCopy16(gObjectEventPal_Brendan, gPlayerLookPal_Brendan, sizeof(gPlayerLookPal_Brendan));
    CpuCopy16(gObjectEventPal_BrendanReflection, gPlayerLookPal_BrendanReflection, sizeof(gPlayerLookPal_BrendanReflection));
    CpuCopy16(gObjectEventPal_May, gPlayerLookPal_May, sizeof(gPlayerLookPal_May));
    CpuCopy16(gObjectEventPal_MayReflection, gPlayerLookPal_MayReflection, sizeof(gPlayerLookPal_MayReflection));
    if (gender == MALE)
    {
        ApplyLook(gPlayerLookPal_Brendan, MALE, TRUE);
        ApplyLook(gPlayerLookPal_BrendanReflection, MALE, TRUE);
    }
    else
    {
        ApplyLook(gPlayerLookPal_May, FEMALE, TRUE);
        ApplyLook(gPlayerLookPal_MayReflection, FEMALE, TRUE);
    }
}

const u16 *PlayerLook_TrainerPicPalette(u32 trainerPic, const u16 *original, bool32 isBackPic)
{
    u32 gender = gSaveBlock2Ptr->playerGender;
    u16 *buffer = sTrainerPicPal[isBackPic ? 1 : 0];

    if (VarGet(VAR_PLAYER_LOOK) == 0)
        return original;
    if (!((gender == MALE && trainerPic == TRAINER_PIC_BRENDAN) || (gender == FEMALE && trainerPic == TRAINER_PIC_MAY)))
        return original;
    CpuCopy16(original, buffer, PLTT_SIZE_4BPP);
    PlayerLook_ApplyToPalette(buffer, gender);
    return buffer;
}
