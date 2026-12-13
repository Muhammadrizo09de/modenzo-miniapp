# Handoff: Instagram reels for @modenzo_ai (state on 2026-12-13)

Read this first if you continue this work in a new Claude Code session.

## Account and publishing
- Instagram @modenzo_ai, account id `17841480920012200`. Publishing goes through Windsor.ai (`execute_action`, connector `instagram`, actions `create_video_post` and `create_story`).
- Videos are hosted on GitHub Pages of this repo: `https://app.modenzo.app/reels/<file>.mp4`. Commit to `main` and push; Pages updates in 1–3 minutes.
- Every reel and its media ids are listed in `reels/README.md`.
- The owner writes in Russian and wants short, direct answers. The audience is mostly Uzbek-speaking dispatchers; Uzbek reels did best so far.

## What has been published / scheduled
- 2026-12-12: `2026-12-12-uz-5-bosqich.mp4` (5 stages trend), `2026-12-12-en-promo-launch.mp4` (EN promo, real app UI), `2026-12-12-en-promo-mac-16x10-music.mp4` (16:10 remake of the "Pulse" ad, music Funky Robot).
- Scheduled tasks (one-time): `2026-12-13-uz-2026-wrapped.mp4` on 2026-12-13 04:20 UTC, `2026-12-14-uz-ai-ishsiz.mp4` on 2026-12-14 04:20 UTC.
- Not published yet: `reels/2026-12-12-motion-design-16x10.mp4` (36 s motion design after the "Amazon motion design" reel). Proposed: publish 2026-12-13 at 19:00 Tashkent, waiting for the owner's OK.

## Findings from the account data (last 30 days)
- 27 followers; reach comes almost only from non-followers.
- Reels with skip rate under 50% in the first 3 s got 1,000–1,400 views; those with 60–86% got 14–155.
- Posting several reels within an hour hurt the later ones (16–18 views). Keep 1 reel per day, 4–6 h apart at least.
- Trial reels need 1,000+ followers, so they are not available yet.

## Owner's requests that are still open
- Music: the owner wants the song from the reference reels. It was not identified (no music-ID service reachable) and ripping another creator's audio was declined (copyright, and it contains their voice). Current videos use "Funky Robot" by Anttis instrumentals (free, shipped with the Python `arcade` package; credit in captions). If the owner sends an mp3, swap the music and re-snap cuts to its beats (see `beatmap.json` and `promo4.py`).
- Format: the owner likes the 16:10 "Mac screen" format (1920x1200) with no laptop and no captions on top. Offer a 9:16 version for Reels.
- Style: more visual, beat-synced transitions, large UI, not boring to watch to the end.

## Files here
- `core.py`, `audio.py`, `r1.py`–`r3.py`: 9:16 UZ trend reels (PIL + numpy frames, synthesized beat).
- `promo.py` + `promo_audio.py`: first EN promo (9:16).
- `promo2.py` (9:16) and `promo3.py` (16:10): scene-for-scene remake of the "Pulse" ad.
- `promo4_base.py` + `promo4.py`: 16:10 version with beat-snapped scene cuts, transitions (zoom/whip/flash/morph) and beat pulses. `beatmap.json` holds the beat grid.
- `motion.py`: the Amazon-style motion design (logo -> icon -> phone -> 3D map -> truck -> logo).
- `shot*.js`: Playwright scripts that screenshot the mini app (`index.html` served on localhost:8765, `?lang=en`, light theme via the "Dark" toggle) for UI assets.
- `vo_charon.wav`, `vo_aoede.wav`: voiceovers made with Speko (Gemini voices Charon and Aoede).

Paths inside the scripts point to the old session scratchpad (`SP = ...`). Change `SP` to a local folder and re-create the UI screenshots with the `shot*.js` scripts before rendering. Music: extract `arcade/resources/assets/music/funkyrobot.mp3` from the `arcade` wheel (`pip download arcade --no-deps`).
