---
name: zhawar-3d-explainer
description: Make short vertical 3D explainer videos (how does it work, why, what is inside) for the TikTok account ژور لید (@zhawarleed), in Pashto or another language, from topic to finished MP4 and caption. Works for any topic - machines, buildings, history, nature, the body, space, everyday things. Use when the user wants a new explainer video, a hook or script for one, vowel marks (اعراب) on a script, or fixes to such a video.
---

# ژور لید: 3D explainers

**Four faults the user found in a published film. They must never come back (each has a check, section 5):** impossible kashida; bodies sunk in the ground; a scene that only hints at the sentence; hard cuts instead of a camera flight.

Goal: a person who never studied the subject, even a child, watches to the end and understands. What is shown, inside and out, is true to reality.

Talk to the user in their language (Pashto by default), short and plain. Work in the order below. **Three points stop and wait for the user: hook, text, and (for the first film of a new look) sample stills.** Between them, work on without asking.

## 1. Research
- **Read `references/topics.md`**: which kind of topic is this, and what does that kind need? Never carry scenes, objects or wording over from an earlier film just because they exist.
- Collect facts from reliable sources: real parts, sizes, numbers, order of assembly. Keep the links. State what is estimated.
- Collect the questions ordinary people already ask about the subject. The film answers these.

## 2. Hook: the user picks
The start decides whether the film is watched. **Read `references/hook.md`.** Find the 5 or so most surprising points of this topic yourself, show them to the user as numbered hooks with your favourite marked, and wait for the choice. Never open with a greeting, a logo, or "today we will".

## 3. Text: the user approves, every time
**Read `references/text.md` and `learned/history.md`.**
1. Write the text around the chosen hook, with full vowel marks (اعراب).
2. Run `scripts/learn.py check draft.txt`, correct what the user corrected before.
3. Send the whole text in a copyable block. Ask: approve it, or edit it and send it back?
   If it is approved unchanged, run `learn.py` with the same file twice, so the approved words are remembered.
4. If it comes back edited: use the user's version word for word, run `scripts/learn.py draft.txt returned.txt "topic"`, tell the user in two or three lines what you learned, and turn marks that repeat into a rule in `references/text.md`. A changed number or fact that is now wrong: say so before the voice is made.
5. No voice, no render before approval.
6. The approved text is for the voice. Make the text for the screen from it with `scripts/caption_text.py` (`references/text.md`, "Two texts").

## 4. Scenes
**Read `references/scenes.md`** (nothing floats, camera above ground, how to show one part: lift out, ghost, take apart) and `references/look.md` (camera, letters, sharpness, end card).
- **Read `references/guide-the-eye.md`**: when the voice says "here", the eye must already be there; every new part starts from the last known one; repeated steps are counted out.
- **Show the sentence itself** (`references/scenes.md`, first part): what the voice says happens in the picture, whole and in order, not as a hint.
- **One flight, no cuts** (`references/camera.md`): write the camera's way through the whole film BEFORE building the scenes, and build them in one world.
- One storyboard line per sentence, with the table from that file, plus the side and the mode that shows the part.
- Build in three.js (`references/production.md`; working example in `example/code`). No Blender.

## 5. Checks before the long render
**Gate: no long render while one of these four reports anything.** Render a small quick version of the whole film for the second.
1. `scripts/scenecheck.js` (stands on the ground, eye is led) and `scripts/overlap.js` (real bodies against ground, walls and each other, every half second while they are seen). Correct and run again until empty.
2. `scripts/cuts.py film.mp4 allowed.txt`: 0 cuts without permission.
3. `scripts/kashida.js --test`, and every long-drawn word comes from it.
4. Sentence test: show the stills in order without text or sound. Can one say the sentence from the picture? If not, the scene is wrong.

Then look yourself:
5. Look at stills of every scene at full size, not only thumbnails.
6. Freeze test at every pointing word and across every change of place (`references/guide-the-eye.md`): in one second, with the text covered, is it clear which part is meant and where it sits?
7. First two seconds without sound: does it still make one stop?

## 6. Render, sound, deliver
- Report progress in percent. Tell the user at once when a queued render starts. Send the finished film immediately, before any extra polishing.
- Check the file: decodes, length, loudness about -14 LUFS, no black or frozen frames. You cannot hear the voice: say so and ask the user to listen.
- **With every film comes its thumbnail, without being asked: read `references/thumbnail.md`.**
- With the film give a short caption: one question line, one call to comment, 3 well known English hashtags of which one names the topic. Remind the user to turn on the AI-generated label if the voice is synthetic. Never promise that it will go viral.

## 7. Learn
- A mistake the user finds: find the real cause, fix it, write it as a general rule that fits any topic in the right file under `references/`; the story of what happened goes to `references/cases/`.
- Changes to this folder last only where it is stored. If the skill is installed read-only or the session is temporary, send the user the updated skill as a zip at the end, and say why.

Never put the user's voice, photos, scripts or font in a public place.

## Ready character, night render, calm face (lessons of the third film)

- The man of the third film is ready for use: `library/hero` in the repository (body, bones, living eyes, cloth). A new one of the same kind: one approved picture, then `meshy_v7_1_multi_image_to_3d` with `enable_rigging`, `include_fingers`, `skeleton_template:"mixamo"`; eyes and lids are drawn in the skin by `hero.js`.
- A tool in a hand (pen, rope, spade) must really be held: place the hand so that the tip of the tool meets its target, then put the tool between thumb and forefinger. Look at it from close by.
- Where to render: Kaggle first (T4, two kernels side by side: 3957 frames with 14 passes took about 20 minutes of GPU quota in all; the queue may take half an hour). The quota is renewed every Saturday 00:00 UTC. GitHub's free machines have no graphics card: nineteen of them finished only a quarter of the film in five hours. Use GitHub for joining and squeezing, not for drawing. Never let a script fill missing frames with copies without saying so.
- Squeeze: `.github/workflows/squeeze.yml`, HandBrake, H.265, slow, two passes, aimed at 18 % of the size (230 MB became 42 MB, SSIM 0.975). Private things go to GitHub only sealed.
- TikTok caption: one short line that is a hook and a question, one call to comment, three hashtags, about 120 signs in all. Sources (anatomy and so on) go into the first comment.
- Free voice for drafts: debpalash/VoiceStudio (OmniVoice, language `ps`, ten seconds of clean sample with its exact words, `speed=.82`). Plain text is read as well as text with vowel marks. The model is CC-BY-NC: drafts only, not for films that earn money.
