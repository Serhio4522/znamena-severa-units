# Licences: UI, economy and map SFX (work/audio-final/ui)

All 66 files in `work/audio-final/ui/` are built by `work/sfx-ui/build.py`.
No audio was ripped or copied from any commercial game.

## 1. Original synthesis (our own work)

Most of every sound is synthesised in numpy/scipy by `build.py`: wood bars, pops, coins,
glockenspiel, celesta, church bells, Karplus-Strong kantele/lyre, additive horns,
frame drums, bowed nyckelharpa-like strings, the synthetic choir, whooshes, sparkles and reverb.
This is original work made for the project. No third-party rights apply.

## 2. CC0 sample layers (Kenney, public domain)

Some short organic layers are mixed in at reduced level, cut, filtered and processed.
Packs were downloaded by the audio auditor into `work/audio/packs/sfx/` (zips in `work/audio/packs/_zips/`).
Each pack's `License.txt` says "Creative Commons Zero, CC0" and allows commercial use.
Credit is optional. We credit anyway: "Sound layers by Kenney (www.kenney.nl), CC0".

| Pack | Source | Licence | Files used | Used in |
|---|---|---|---|---|
| RPG Audio (Kenney) | https://kenney.nl/assets/rpg-audio | CC0 1.0 | footstep00, footstep01, footstep03, footstep05, footstep07, footstep08 | footstep_road_1..4, hire_recruit |
| | | | bookFlip1, bookFlip3 | ui_panel_open, ui_tab, scout_return |
| | | | cloth4, clothBelt, clothBelt2, dropLeather, handleSmallLeather | ui_drag_pick, equip_item, hire_recruit, loot_common, coin_cascade_end, spend |
| | | | handleCoins, handleCoins2 | purchase_big, spend, hire_recruit, coin_cascade_end |
| | | | creak1, doorOpen_1, doorClose_4, metalLatch | chest_open, village_gate |
| | | | drawKnife3 | equip_item |
| Impact Sounds (Kenney) | https://kenney.nl/assets/impact-sounds | CC0 1.0 | impactMining_000..003 | mine_loop |
| Casino Audio (Kenney) | https://kenney.nl/assets/casino-audio | CC0 1.0 | card-slide-4 | ui_panel_close |

The exact list the last build used is in `manifest.json` under `samples_cc0`.
If the packs are missing, `build.py` prints a warning and builds the pure-synthesis version.

## 3. Tools

- ffmpeg 7.0.2 static (from `node_modules/ffmpeg-static`, GPL/LGPL). Used only to decode and encode. It adds nothing to the content.
- Python 3, numpy, scipy, matplotlib (BSD-style licences).
