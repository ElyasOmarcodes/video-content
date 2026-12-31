# Production

`example/code` holds the first film (wind turbine, 101 s, 1080x1920, 30 fps, three.js 0.170). Reuse the tools for any topic; write the subject, the world and the film file anew. Do not bend a new topic to fit the turbine.

| Reusable for every topic | Only when the topic needs it | Turbine only: replace |
|---|---|---|
| `core.js`, `shot.html`, `over.html`, `ovl.js`, `looks.js`, `look.sh`, `farm.py`, `worker.py`, `vo2/`, `mix2.py`, `build2.sh`, `scripts/scenecheck.js` | `world.js` (mountain land), `mech.js` (gears, bearings, cut faces), `props.js` | `turbine.js`, `film2.js`, `labels2.js`, word lists `KS` and `KEY` in `over.html`, frame counts and lengths in `build2.sh`, `mix2.py`, `vo2/build.py` |

Set up: `example/code/setup.sh` copies it into a work folder and fetches three.js and free (CC0) sky and textures. Needs node with playwright, python with opencv and numpy, ffmpeg.

| Job | File |
|---|---|
| light, camera rig, sampling | `w/core.js`, `w/stage.js`, `w/shot.html` |
| landscape, houses, trees (`gd` = ground as drawn, `site` = is this place free?) | `w/world.js`; from real relief: `dem.py`, `relief.py`, `bake.py` |
| gears, bearings, cut faces | `w/mech.js` |
| the subject (here a turbine) | `w/turbine.js` |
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

## Where to render (decided by the user)
1. Kaggle GPU, if connected and with hours left. 30 free hours a week, back on Saturday 00:00 UTC. The first film's final render took 27 minutes of GPU, so waste none on tests.
2. Otherwise: the processor of the session, however long it takes. Do not rent a GPU and do not ask about it again.

On the processor (4 cores, measured on two frames of the turbine film): about 9 to 32 s per 1080x1920 frame at 1 sample, and time grows with the samples. So, before starting:
- design for it: fewer trees and grass, less glass, still or slow backgrounds, render each frame at 2-3 samples; compare one still with the GPU look
- time a few frames from different scenes and tell the user the resulting total
- render in small numbered parts that can resume; keep finished parts safe, because a temporary session can end
- report percent; stills, checks and letters always run on the processor anyway
