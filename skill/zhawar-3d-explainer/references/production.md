# Production

`example/code` holds the first film (wind turbine, 101 s, 1080x1920, 30 fps, three.js 0.170). Reuse the tools for any topic; write the subject, the world and the film file anew. Do not bend a new topic to fit the turbine.

| Reusable for every topic | Only when the topic needs it | Turbine only: replace |
|---|---|---|
| `core.js`, `shot.html`, `over.html`, `ovl.js`, `looks.js`, `look.sh`, `farm.py`, `worker.py`, `vo2/`, `mix2.py`, `build2.sh`, `scripts/scenecheck.js` | `world.js` (mountain land), `mech.js` (gears, bearings, cut faces), `props.js` | `turbine.js`, `film2.js`, `labels2.js`, word list `KEY` in `over.html` (long-drawn places come from `scripts/kashida.js`), frame counts and lengths in `build2.sh`, `mix2.py`, `vo2/build.py` |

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
| scene check | `check.js`; bodies in each other `scripts/overlap.js`; cuts `scripts/cuts.py`; cover `scripts/thumbcheck.py` |
| voice timing | `vo2/al.py` (when is each word spoken), `vo2/asr.py` (does the voice say the text), `vo2/build.py` |
| sound | `snd/fx.py`, `mix2.py` |
| render on a Kaggle GPU | `farm.py`, `worker.py`, `wait.sh` (put your own account name in place of `elyasomar`) |
| join all | `build2.sh` |

Order: facts -> hook -> text -> voice (3 takes, choose by check) -> word times -> camera path on those times -> stills -> scene, overlap and cut check on a small quick render -> render in parts side by side -> letters -> sound -> join -> check -> thumbnail -> send.

- Letters stay separate from the 3D picture, so text, name or logo can change without rendering again.
- Everything on screen is a function of time, so parts can be rendered in any order.
- **The voice is never in a hurry**: it tells a story calmly, like a person who wants to be understood (about 130 to 140 words a minute, pauses included). Before each paragraph a direction in brackets for the feeling, [pause] after each idea, [long pause] before a question or a reveal. Try it on two paragraphs, count words per minute, then make one take. A hurried voice also makes hurried pictures.
- **No voice tool connected** (ElevenLabs / Higgsfield missing, or no credit): do not take another voice by yourself. Ask the user for a sound file of the voice: send the approved voice text with the directions for feeling, ask for one clear recording without music (mp3, wav or m4a), then use exactly that file: check it against the text, find the word times, build the film on them.
- Voice: see `profile/profile.json`; ask for 3 takes in one go. Music: calm instrumental bed under the voice.
- Kaggle: at most 2 GPU jobs at once, private; do not upload voice, script, photos or font.
- Not included: the user's voice recordings, music and sound effects (add your own to `vo2/` and `snd/raw/`).

## Where to render (decided by the user)
1. Kaggle GPU, if connected and with hours left. 30 free hours a week, back on Saturday 00:00 UTC. Waste none on tests. **Before the render, offer it with numbers and wait for the yes**: "this render will use about X of your weekly 30 hours; Y are used already, about Z remain". X comes from a few measured frames of the slowest scene times the number of frames (films so far: 27 and about 20 minutes). If the used hours cannot be read, say so. Kaggle's hours are free; if anything would cost money, say that first.
2. Otherwise: the processor of the session, however long it takes. No paid GPU from other companies, and do not ask about it again.

On the processor (4 cores, measured on two frames of the turbine film): about 9 to 32 s per 1080x1920 frame at 1 sample, and time grows with the samples. So, before starting:
- design for it: fewer trees and grass, less glass, still or slow backgrounds, render each frame at 2-3 samples; compare one still with the GPU look
- time a few frames from different scenes and tell the user the resulting total
- render in small numbered parts that can resume; keep finished parts safe, because a temporary session can end
- report percent; stills, checks and letters always run on the processor anyway

## Learned from film 2 (100 s, heavier scenes)
- **GitHub Actions as a third place** (user agreed): public repository, 20 machines at once, each its own part. Real speed about 55 s per frame and machine (1080x1920, heavy scene), so about 2 hours for 3000 frames, not 20 minutes. The step that saves the finished frames runs with `if: always()`; stay under the time limit of the job. Frames leave encrypted; voice, text, font and photos are never uploaded. Own processor works from the end backwards at the same time.
- Compare some frames of both places: they must be equal before they are mixed.
- HyperFrames is good for the last step (film strip + letters + sound); it does not make the 3D render faster.
- Estimate time only from measured frames of the slowest scene, and say it is an estimate.
- Motion blur must not mix two places: with a cut that is allowed, both frames take their own side only.
- Never black for more than about 1 s; if the light goes out, leave a faint edge light.
- Shortened distances or sizes: say so in the picture or the caption.
- Small file: HandBrake / x264 two passes at about 4.8 Mbit/s, sound copied, was 80% smaller and hardly to be told apart (SSIM about 0.97). Keep the original too.
- Sounds bought or licensed for one film are not used in the next one.
