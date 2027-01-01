# Scenes: logic, and how to show a part

## Show the sentence itself, not a hint of it
The viewer must SEE what the voice says while it says it. A light from above while the voice says "they dug wells here and there, because air was short" is a hint; only one who already knows understands it.
For each sentence write down: who or what does it, what happens to what, where, how many, in which order, why. Every one of these must be visible. Then:
- **A doing word needs the doing**: dug, built, flows, breaks, is pulled. Show start, course and result, not only the finished thing.
- **Many, one after the other, here and there**: see the whole area from above; places are marked one by one; then the thing happens at the first place large and complete, at the next ones quicker.
- **A reason (because, so that)**: cause and effect in the same picture: first the trouble (flame sinks, man gasps), then the remedy, then the trouble is gone.
- **Hidden places**: cut the ground open, side view, and keep the surface in the picture so that one sees what lies above what.
- **Size, number, distance**: a person or known thing next to it; count along.
- Has the sentence no room for it? Ask for a longer text, or a shorter sentence; do not shrink the picture to a symbol.

Example, wells of the karez: camera rises from the tunnel through the ground and stands high over the desert. Dots appear in a line towards the mountain, one after the other. At the first dot the earth lifts out in 3D, the shaft grows down, the heap grows beside it, until it meets the tunnel; the next ones follow, faster. The ground turns to glass: air flows down the shafts, the lamp below burns bright again.

## Nothing may break the logic of the scene
For every object, whatever the topic (houses, trees, people, animals, vehicles, tools, organs, planets, machine parts):
- It stands, hangs, floats or flies for a reason the viewer can see. On land: height from the ground mesh as drawn, base going into the ground on every side of a slope.
- Free space between objects; nothing runs through anything else, people and clothes included. Check with `scripts/overlap.js`: it takes the real surfaces as posed, not boxes. Allowed are pressed-in soles up to 3 cm, roots, foundations, a tool in the material it works on: list them with their depth, do not switch the check off.
- The camera never goes under the ground or through a wall by accident, fast flights included. Going inside something is shown: it opens, turns to glass, or the camera enters by a real opening.
- A sitting, kneeling or reaching person: put each foot, knee and hand on the ground height at ITS OWN place, then set the hips, then see whether the arm reaches. Is the ground too steep or too far: cut a step, move the person, or change the pose. Never pull the body down until the hand arrives. Hands close round what they hold.
- What is nearer covers what is further away. An odd order means the camera or the ground is wrong: find that cause, do not just move the object.
- Sizes are true to each other, or a change of scale is visible (zoom, comparison object). Shadows touch the object they belong to.
- One mistake found means: look for the same kind everywhere else in the film.

Check automatically with `scripts/scenecheck.js`, then look yourself at each new place at full size: does it stand, what is in front, what holds it? A thumbnail that looks pretty is not checked.

## Explaining one part of something complicated
Goal: the viewer looks at the part being explained and at nothing else, and still knows where it sits in the whole.

First ask: can a child point at it in a plain picture? If yes, show it plainly. If not, pick the mode, or mix, that makes it clearest:

| Mode | Use it when | How |
|---|---|---|
| A. Lift out | it is hidden, or its shape matters | it leaves along a natural path, hangs in the air, turns slowly, is explained, goes back |
| B. Ghost the rest | its place and its work inside matter | all else turns transparent; it keeps its normal material and keeps working |
| C. Take apart | how several parts fit together matters | parts separate in their real order with clear gaps, then close again |
| Plain | simple and visible | a camera move and a label are enough |

Usual mix for a hard part: B (where is it?) -> A (what is it?) -> back in, B (watch it work) -> everything solid (the whole works).

- One part at a time; only its label is on.
- Show the whole before, and return to it after.
- Lifting out is the only allowed floating: the move is seen, so it never looks like a mistake.
- Parts move along free paths; none passes through another.
- Ghosted parts stay visible as faint outline. If layers pile up into fog, hide the inner ones completely.
- Real motion (direction, speed ratio, what it touches) is shown in place and is true.
- A lifted part that is itself complicated: use the same modes one level deeper.
- Hold still long enough to read and understand. Do not use an effect because it is pretty.

Examples: building - lift the roof, ghost the walls. Body - ghost the skin and ribs, the heart keeps beating. Phone - take apart in layers. Volcano - cut open, follow the magma.
