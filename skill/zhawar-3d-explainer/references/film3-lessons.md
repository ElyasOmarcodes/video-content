# Lessons of the third film (sleep paralysis, 132 s)

Each lesson: what happened -> what to do from now on.

## Character and hands
- A ready man waits in `library/hero` of the repository (body, bones, fingers, living eyes, cloth). Use him again before paying for a new one.
- A new one of the same kind: one picture approved by the user, views from several sides, then `meshy_v7_1_multi_image_to_3d` with `enable_rigging`, `include_fingers`, `skeleton_template:"mixamo"`. Eyes and lids are drawn in the skin by `hero.js`, so they can look and blink.
- The pen floated beside the hand. -> A tool is really held: first place the hand so that the tip of the tool meets its target, then put the tool between thumb and forefinger. Look from close by, at the start, middle and end of the movement. The same for rope, spade, cup.
- With or without a face: ask once for every film. Without a face means none in shadows, statues and drawings either.

## Things nobody can see (feeling, dream, signal, fear)
- Give the feeling a body the viewer understands at once, and let it do what the sentence says: the shadow sits on the chest and faces the man, because the voice says "someone sits on my chest". A shadow standing somewhere in the room would only hint.
- Order: first the feeling as the person lives it, then the same moment opened (body as glass, brain, nerves), then back to the person, calm again. The viewer always knows which of the two they see.
- Body: take exact organs from a free, scientifically made set, keep them in true place and size, and name the source (next part). Respectful, no blood, no medical advice.
- A dark story is not a dark picture. Night is cool light plus one warm lamp; faces and the main thing stay clearly readable on a phone in daylight. Mean brightness of the finished film was about 120 of 255; measure it.

## Words of the people
- Use the word the user's people really say, and ask for it before writing. A custom or saying found in one source only, which the user does not know, is left out.
- The user changes words for the voice and keeps others for the screen: two texts, always (`text.md`).

## Voice
- The first reading was in a hurry (165 words a minute). -> Direction for the feeling in brackets before every paragraph, [pause] after each idea, "..." where one thinks. 131 s instead of 109 for the same text. Test on two paragraphs, then one single take, to save credits.
- Model `elevenlabs_v4`, stability 0.5, similarity 0.8. The film is built on the word times of the finished voice, never the other way round.
- Free voice for drafts only: debpalash/VoiceStudio (OmniVoice, language `ps`, ten seconds of clean sample with its exact words, `speed=.82`; about ten seconds of computing per second of voice without a graphics card). Plain text is read as well as text with vowel marks. The model is CC-BY-NC: not for films that earn money.

## Captions
- Two or three long-drawn words in every row, places only from `kashida.js`. Behind such a word a hole opened, because the word was measured from left to right. -> Set the canvas direction to rtl before measuring, and look at the row at four times the size.

## Camera
- `cuts.py` reported three places that were quick turns or a soft change between two equal pictures. Look at each reported place frame by frame; only when the way can be followed is it written into `allowed.txt` with the reason.

## Render
- Kaggle first (T4, two kernels side by side). 3957 frames with 14 passes took about 20 minutes of the weekly hours in all; the queue may take half an hour more. The hours are renewed every Saturday 00:00 UTC. The source of a kernel must stay under 1 MB: put assets into a private dataset.
- GitHub's free machines have no graphics card: nineteen of them finished only about a quarter of this film in five hours. -> GitHub is for joining and squeezing, not for drawing.
- **Count the frames before joining.** Never let a script fill missing frames with copies without saying so: the film would stand still and nobody would know why.
- Parts are small, numbered and can resume. A watcher in the background can die: look at the files themselves, not at its silence.
- When the user says sleep, stop every watcher; on the return look at once and report.

## Squeeze and check
- `.github/workflows/squeeze.yml`: HandBrake, H.265, slow, two passes, aimed at 18 % of the size. 230 MB became 42 MB, SSIM 0.975. Keep the large one too. Private things go to GitHub only sealed (encrypted).
- Checks of the finished file: all frames there, decodes, length equals the voice plus end card, loudness, peak below -1 dB, brightness, no still or black pieces, sound in step with the words at start, middle and end.

## Giving it to the user
- TikTok caption: the first one was too long for the field. -> One short line that is a hook and a question, one call to comment, three hashtags, about 120 signs in all.
- Sources that a licence asks for go into the first comment, short: name, owner, licence. Say so if a licence could not be confirmed.
- Thumbnail together with the film, its main figure whole inside the 3:4 middle.
- Everything that can be used again (character, things, scene code) goes into the repository at once; voice, text, photos, font and film never do.
