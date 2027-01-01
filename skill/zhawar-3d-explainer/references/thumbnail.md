# Thumbnail (cover): made with every film, without being asked

A film is not finished without its cover. Send both together. What is proven and what is only common practice is marked, because much advice on the net is guesswork.

## What the evidence says
- The cover works together with the topic, the title and the first seconds; no single trick makes a film go viral. Never promise it.
- Successful covers are mostly made on purpose, not a random frame (YouTube: 90% of its best performing videos). [official]
- Few words: in 500 breakout covers most had three words or fewer, 28% none; where there was text, the median was five. [count, no proof of cause; YouTube, not TikTok]
- A person: a clear face was in 69% of them and in 80% of the top 50; but 300,000 other videos showed no general gain, it depends on the subject. A screaming, exaggerated face was rare (5%). So: a person in the story helps if the story has one; real feeling, no grimace. [evidence divided]
- Hard contrast alone did not separate the best from the rest. It serves legibility, not success. [count]
- The cover must be true. If the film does not deliver it, people leave and the film is shown less. The opening of the film should look like the cover: same place, same question. [official advice and practice]

## Ours: the 7 rules
1. **One story, one second.** One subject, one action, one danger or riddle. Cover the text: does the picture alone make one ask "what happens next?" Show the moment BEFORE the outcome (the pick just before it hits the water), not the result.
2. **Show what cannot be seen in real life**: inside, below, cut open, behind the wall. That is what our films have and others do not.
3. **The question, 2 to 5 words**, the most surprising point of the hook, in the user's font, one key word larger and in another colour. Not the film's title, not the answer. Kashida only by `kashida.md`. Perfect spelling.
4. **One subject fills about a third to a half of the frame**, its outline free from the background: light against dark, warm against cold. Three things at most: subject, danger, text. No logo, arrows only if the eye would miss the point.
5. **Made for the small size.** In the profile it is about 120 points wide. Everything that matters must be readable there.
6. **Safe places** (1080 x 1920): the profile shows the middle 3:4, so the top and bottom 240 px are cut off; on the film TikTok puts its buttons at the right and the caption at the bottom. Text, face and action between y 260 and 1440, x 60 to 930.
   Seen on the real profile: the upload of an own cover works on this account; a new film carries an age badge ("2h ago") at the top left, the number of views stands at the bottom left. So start the text at y 330 or lower and keep the top left corner (about 400 px wide, y 240 to 420) and the bottom left empty.
7. **True to the subject and decent**: no blood, no false drama, no real person's face without their consent, nothing the film does not show. Same font and text style in every cover, so the profile looks like one channel; picture and colours fit the topic.

## How to make it
1. From the storyboard write 3 different ideas (different moment or riddle, not different colours), one line each, and choose by rule 1. Show the user all three only if they want to choose.
2. Render one still from the film's own 3D scene at 1080 x 1920 or larger: own camera, own light, pose at its strongest moment, many samples (it is one picture). Rebuild a cut-away for it if the film has none. Do not take a blurred film frame.
3. Put the text on as a separate layer. Example code: `example/code/thumb/`.
4. Check: `python3 scripts/thumbcheck.py cover.jpg` makes a sheet with the cover as it will be seen: small in the profile, 3:4 cut, in grey, blurred, and under TikTok's buttons. Look at it: still readable? what is the brightest spot, is it the story? Hands, feet, tools and overlaps true?
5. Send JPG and PNG with one line: choose it when posting (Edit cover -> Upload). Sources disagree whether every account has the upload button; therefore the film's first second must itself be good enough as a cover. The cover can hardly be changed after posting, so it must be ready before.
6. After posting, ask for the numbers (views, average watch time, from where). Two covers can be compared fairly only over several films. Write what worked to `learned/history.md`.

## Sources
- YouTube Help, thumbnail and title tips: https://support.google.com/youtube/answer/12340300
- vidIQ, 500 breakout thumbnails, 2026: https://vidiq.com/research/youtube-thumbnail-study/
- Search Engine Journal, faces in 300,000 videos: https://www.searchenginejournal.com/do-faces-help-youtube-thumbnails-heres-what-the-data-says/563944/
- Cover size and 3:4 crop on TikTok (third party, no official page found): https://moda.app/resources/sizes/tiktok-thumbnail
