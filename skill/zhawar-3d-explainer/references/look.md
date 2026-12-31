# Look

## Camera
- One continuous flight through the whole film if the subject allows: scenes are joined by moving, not by hard cuts. Every added place must feel part of the same world.
- Show the subject from several sides: left, right, front, above, and inside. Never the whole film from one side.
- Slow while something is explained, fast between places. Slow the thing itself too when its movement is explained, but keep the true ratio of speeds.
- A world so beautiful that the viewer wants to be there, fitting the topic: landscape with real relief and sky, an old city at evening, the deep sea, space, a clean workshop. Real light, real shadows, detail near the camera.

## Letters
- Font: `profile/font.ttf` (the user's). Never make it thinner or change its shape. Where it should look lighter: smaller size and longer kashida.
- Small. The first version was far too big and was rejected.
- Kashida (تطویل) on key words, growing as the word is spoken. Two per caption is about right; only between letters that join.
- Key words in another colour and a little bigger. Captions appear word by word with the voice, inside the safe area (clear of TikTok's buttons on the right and text at the bottom).
- The font has no Pashto 4, 5, 6: these fall back to IBM Plex Sans Arabic.
- Labels point at the part, stay off the captions and off each other.

## Sharpness
- Soft edges come mostly from the scene, not from compression: strong depth blur, motion blur and coarse textures. Keep blur small, render with several samples per pixel, use detailed textures.
- Encode once: x264 crf 16, up to 24 Mbit/s. TikTok compresses again anyway.

## End card
Blurred scene behind; logo round, name, username, follow button, comment prompt. All read from `profile/profile.json`, so it changes without a new 3D render.
