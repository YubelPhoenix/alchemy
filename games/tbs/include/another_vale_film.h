#ifndef ANOTHER_VALE_FILM_H
#define ANOTHER_VALE_FILM_H
#include "types.h"

/// @file
/// The prologue's full-screen shots (field/another_vale_film.c). Each takes
/// the whole display, as the title intro does: it ends every task and resets
/// the VRAM cache, so the scene must be left or a battle begun afterwards.

enum {
  FILM_CLOUDS, ///< down through burning cloud; black to black
  FILM_FLIGHT, ///< low over burning Vale; black to black
  FILM_PEOPLE, ///< the people of ash; black to black
  FILM_POND,   ///< his reflection; black to black
  FILM_WATCH,  ///< he watches over the village; black to white
  FILM_FIRES,  ///< the fires go out and he is gone; white to black
  FILM_RISE,   ///< up from empty Vale in the rain; white to white
  FILM_TITLE,  ///< the title, rain clears; white to black
  FILM_DOOR    ///< archived doorway shot; not in the active opening
};

/// Takes the display. The screen must already be one plain colour.
void AnotherValeFilm_Open(void);
/// Plays one shot. Returns 1 only after the player confirms a skip.
s32 AnotherValeFilm_Play(s32 shot);
/// Gives the display back, all `colour`.
void AnotherValeFilm_Close(s32 colour);
#endif
