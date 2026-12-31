# Production

Working example: `example/code` (wind turbine film, 101 s, 1080x1920, 30 fps, three.js 0.170). It is made for one machine: take over the tools, write the new machine and film anew.

Set up: `example/code/setup.sh` copies it into a work folder and fetches three.js and free (CC0) sky and textures. Needs node with playwright, python with opencv and numpy, ffmpeg.

| Job | File |
|---|---|
| light, camera rig, sampling | `w/core.js`, `w/stage.js`, `w/shot.html` |
| landscape, houses, trees (`gd` = ground as drawn, `site` = is this place free?) | `w/world.js`; from real relief: `dem.py`, `relief.py`, `bake.py` |
| gears, bearings, cut faces | `w/mech.js` |
| the machine | `w/turbine.js` |
| camera path, speeds, cuts, events | `w/film2.js`; extra objects `w/props.js` |
| labels, captions, end card | `w/labels2.js`, `w/over.html`, drawn by `ovl.js` as transparent PNGs |
| stills | `look.sh NAME "t,t" "t,t"` |
| scene check | `check.js` |
| voice timing | `vo2/al.py` (when is each word spoken), `vo2/asr.py` (does the voice say the text), `vo2/build.py` |
| sound | `snd/fx.py`, `mix2.py` |
| render on a Kaggle GPU | `farm.py`, `worker.py`, `wait.sh` (put your own account name in place of `elyasomar`) |
| join all | `build2.sh` |

Order: facts -> hook -> text -> voice (3 takes, choose by check) -> word times -> camera path on those times -> stills -> scene check -> render in halves side by side -> letters -> sound -> join -> check -> send.

- Letters stay separate from the 3D picture, so text, name or logo can change without rendering again.
- Everything on screen is a function of time, so parts can be rendered in any order.
- Voice: see `profile/profile.json`; ask for 3 takes in one go. Music: calm instrumental bed under the voice.
- Kaggle: at most 2 GPU jobs at once, private; do not upload voice, script, photos or font.
- Not included: the user's voice recordings, music and sound effects (add your own to `vo2/` and `snd/raw/`).
