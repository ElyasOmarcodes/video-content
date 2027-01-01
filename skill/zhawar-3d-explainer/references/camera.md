# Camera: one flight from the first to the last second

The user's rule, broken in film 2 (20 hard cuts in 100 s) and never to be broken again: **scenes are joined by the camera's movement, not by cuts.** The viewer travels; they are never thrown somewhere else.

## Before building
- Draw the way first: one line through all places, with time and height. If two places are not in the same world, put them there (the mountain stands behind the village, the tunnel lies under it, in true position). Separate scene files are the usual reason for cuts: they make a flight impossible. So: one world, one camera curve, parts switched on and off only while out of sight.
- Every row of the storyboard says HOW the camera comes from the last place. "New scene" is not an answer.

## How to get from one place to the next
| from -> to | way |
|---|---|
| near -> far away | rise, turn towards it, fly, sink; the goal is seen early in the distance |
| surface -> underground | down a real shaft; or straight through the soil: the ground turns to glass or opens like a cut cake, layers pass the lens |
| inside -> outside | up through the opening, follow the light, water or bucket |
| large -> tiny | keep flying nearer, the scale changes before our eyes |
| now -> earlier, day -> night | the camera goes on, light and things change around it |
| real thing -> comparison or model | the comparison comes INTO the place (rises from the ground, unfolds beside it) and leaves again |
| last resort | pass close by something dark or a wall that fills the picture, both sides the same direction and speed. At most once or twice |

Example: "the answer lies under the ground". The camera rises from the dry field, turns to the mountain and flies there; while sinking the earth opens from the side: rain seeps down, the water layer shines blue, and the camera glides along it into the tunnel.

## Motion
- Position, direction, height and zoom are one smooth curve each; speed changes gently. Slow or still while something is explained, quick between places (about 1 to 2.5 s), no dizzying turn (not above about 60 degrees in a second).
- Arrive half a second before the word. Keep the same side of a thing unless the turn is seen.
- No going through walls or ground by accident: a passage is shown as opened.

## A cut is allowed only when
it is written in `allowed.txt` with its time and a reason the user would accept (for example: the end card). Not enough time, or scenes built apart, is no reason: shorten the picture or build them together.

## Check
`python3 scripts/cuts.py film.mp4 allowed.txt` on a small quick render before the long one, and on the finished film. A very quick flight can be reported too: then it is too quick for the eye as well, slow it down. Also take a still each quarter second across every passage: can one follow where one is?
