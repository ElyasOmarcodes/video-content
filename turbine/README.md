# Wind turbine cutaway (three.js)

A 66 second vertical film of a 750 kW wind turbine, drawn in code: one unbroken camera move from an alpine meadow into the opened nacelle.

- `w/mech.js` true involute gears, bearings with correct roller motion, box cuts with solid coloured faces
- `w/turbine.js` the machine. Tooth counts, helix angles, face widths, ratio (81.49) and layout follow NREL/TP-5000-51885 and NREL/TP-5000-54530. Not given there, so chosen: angle of the two upper shafts, shaft and generator sizes, hub height, number of yaw drives
- `w/world.js`, `w/stage.js` landscape from real relief (`dem.py`, `relief.py`, `bake.py`), meadow, sky, light
- `w/film.js` camera keys, cuts, rotor speed, air flow (panel method); `w/labels.js` part names
- `w/mesh.html` + `ev.js` numeric check that no gear tooth enters another
- `look.sh DIR "t,t" ...` stills; `farm.py` / `worker.py` render on a Kaggle GPU; `mix.py`, `cap.py`, `build.sh` sound, captions, final file

Not in the repository: voice, music, effects, textures (`ph.py` fetches the CC0 ones from Poly Haven), three.js (`w/lib`), fonts.
