#ifndef GUARD_PLAYER_CUSTOMIZATION_H
#define GUARD_PLAYER_CUSTOMIZATION_H

// Soul Gallery player look: skin, hair and outfit colors chosen during the
// intro and stored in VAR_PLAYER_LOOK (4 bits each, top 4 bits free for
// outfit styles later). Value 0 in every slot = the original art.

enum PlayerLookPart
{
    LOOK_SKIN,
    LOOK_HAIR,
    LOOK_OUTFIT,
    LOOK_PART_COUNT
};

extern u16 gPlayerLookPal_Brendan[16];
extern u16 gPlayerLookPal_BrendanReflection[16];
extern u16 gPlayerLookPal_May[16];
extern u16 gPlayerLookPal_MayReflection[16];

u32 PlayerLook_Get(enum PlayerLookPart part);
void PlayerLook_Set(enum PlayerLookPart part, u32 value);
void PlayerLook_Reset(void);
u32 PlayerLook_NumOptions(enum PlayerLookPart part);
const u8 *PlayerLook_OptionName(enum PlayerLookPart part, u32 value);
void PlayerLook_ApplyToPalette(u16 *pal, u32 gender);
void PlayerLook_RefreshObjectEventPalettes(void);
const u16 *PlayerLook_TrainerPicPalette(u32 trainerPic, const u16 *original, bool32 isBackPic);

#endif // GUARD_PLAYER_CUSTOMIZATION_H
