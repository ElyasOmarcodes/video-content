# The same shot without Blender: HTML + WebGL

A test: the "This is the Alhambra" shot (night to morning, 3.4 s) rebuilt in code only and rendered with HyperFrames.

| File | What it holds |
| --- | --- |
| `src/world.js` | builds the hill, walls, towers, palaces and houses as triangles |
| `src/glsl.js` | light, materials, sky, leaves, mist, glow (shaders) |
| `src/main.js` | plants 13,600 trees, moves the camera and the sun, draws one frame for a given time |
| `src/data.js` | real terrain heights and real building outlines (same data as the Blender version) |
| `assets/scene.js` | the bundle `index.html` loads (`build.sh` makes it) |
| `index.html` | the HyperFrames video: 3D canvas, captions, title, voice |
| `render.sh` | renders the video |

Every frame is a pure function of time, so frames can be rendered in any order.
