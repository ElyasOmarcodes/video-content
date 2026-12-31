# Lessons for the explainer skill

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
- Run `check.js` before every render; it must report `problems: []`. A clean report is not enough: also look at each new place at full size, asking "does it stand, what is in front, what holds it?"
- A picture that looks pretty at thumbnail size is not checked.
