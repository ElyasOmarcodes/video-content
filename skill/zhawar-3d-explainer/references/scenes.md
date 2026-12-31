# Scenes: logic, and how to show a part

## Nothing may break the logic of the scene (found by the user, film 2, village shot)
What was seen: some houses hung in the air, and houses further away covered nearer ones.
Causes:
1. The camera was 12 m UNDER the land. The land has one visible side, so it was seen through from below; the "lake" was sky.
2. Houses took the highest ground point below them, so the low side hung over the slope.
3. Heights came from the formula, not from the coarser mesh that is drawn.
4. No distance was kept between houses.

Rules, for every object (houses, trees, people, cars, tools, machine parts):
- Take the height from the mesh as drawn. On a slope the base goes down into the ground on every side.
- Keep free space between objects; no tree in a house, no part through a part.
- The camera stays above ground on the whole path, fast flights included.
- What is nearer covers what is further away. An odd order means the camera or the land is wrong: find that cause, do not just move the object.
- Shadows touch the object they belong to.
- Run a check like `example/code/check.js` before every render; it must report `problems: []`. A clean report is not enough: also look at each new place at full size, asking "does it stand, what is in front, what holds it?"
- A picture that looks pretty at thumbnail size is not checked.

## Explaining one part of a complicated machine (rule from the user)
Goal: the viewer looks at the part being explained and at nothing else, and still knows where it sits in the machine.

First ask: can a child point at the part in a plain picture of the machine? If yes, show it plainly. If not, pick the mode, or mix, that makes it clearest:

| Mode | Use it when | How |
|---|---|---|
| A. Lift out | the part is hidden, or its shape matters | it leaves the machine along its real axis, hangs in the air, turns slowly, is explained, goes back to its place |
| B. Ghost the rest | its place and its work inside matter | all other parts turn transparent; this one keeps its normal material and keeps working |
| C. Take apart | how several parts fit together matters | parts separate along their real axes, in assembly order, with clear gaps, then close again |
| Plain | the part is simple and visible | no effect; a camera move and a label are enough |

Usual mix for a hard part: B (where is it?) -> A (what is it?) -> back in, B again (watch it work) -> everything solid (the whole machine runs).

Rules:
- One part at a time. Label only that part; dim or hide the other labels.
- Show the whole machine before, and return to it after.
- Lifting out is the only allowed floating: the move must be seen, so it never looks like a mistake.
- Parts move along paths free of other parts; none passes through another.
- Ghosted parts stay faintly visible as outline. If many layers pile up into fog, hide the inner ones completely.
- A part in the air may turn to show itself, but its working motion (direction, speed ratio, what it touches) is shown in place, and is true to the real machine.
- Inside a lifted part that is itself complicated (gearbox), use the same modes again, one level deeper.
- Time each change to the word that names the part; hold still long enough to read and understand it.
- Do not use an effect because it is pretty. Test: freeze the frame; if someone new cannot say in one second which part is meant, change the mode.
