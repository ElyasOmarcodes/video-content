# Library: ready-made things for the next films
Three.js, real size in metres.

- `hero/hero.glb`: the man of the khapakay film (green cap, cream kameez, beard, face). 1.74 m, 120k triangles, 52 bones with Mixamo names, fingers included. Works in Blender, Three.js and other programs.
- `hero/hero.js`: loads him and gives him living eyes, eyelids, brows, an opening mouth and soft cloth. Needs the files in `../khapakay/w` beside it (`kit.js`, `people.js`). `P.face('browUp'|'browSad'|'wide'|'open', 0..1)`, `P.eyes(x, y)`, `P.blink(0..1)`.
- Poses (lie, sit, walk, kneel, reach, grip): `../khapakay/w/cast.js`, `folk.js`, `people.js`.
- The room with window, bed, lamps and the study: `../khapakay/w/room.js`. The see-through body: `anat.js`.

Sources: anatomy from BodyParts3D, © The Database Center for Life Science, licensed under CC Attribution 4.0 International; lungs from the HuBMAP 3D reference organs. Surfaces from Poly Haven (CC0). Other people made with MakeHuman (CC0).
