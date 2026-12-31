---
name: zhawar-3d-explainer
description: Make short vertical 3D explainer videos (how does it work, why, what is inside) for the TikTok account ژور لید (@zhawarleed), in Pashto or another language, from topic to finished MP4 and caption. Works for any topic - machines, buildings, history, nature, the body, space, everyday things. Use when the user wants a new explainer video, a hook or script for one, vowel marks (اعراب) on a script, or fixes to such a video.
---

# ژور لید: 3D explainers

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

## 4. Scenes
**Read `references/scenes.md`** (nothing floats, camera above ground, how to show one part: lift out, ghost, take apart) and `references/look.md` (camera, letters, sharpness, end card).
- **Read `references/guide-the-eye.md`**: when the voice says "here", the eye must already be there; every new part starts from the last known one; repeated steps are counted out.
- One storyboard line per sentence, with the table from that file, plus the side and the mode that shows the part.
- Build in three.js (`references/production.md`; working example in `example/code`). No Blender.

## 5. Checks before the long render
1. Automatic scene check reports no problems (`scripts/scenecheck.js`; list the film's objects and pointing words).
2. Look at stills of every scene at full size, not only thumbnails.
3. Freeze test at every pointing word and across every change of place (`references/guide-the-eye.md`): in one second, with the text covered, is it clear which part is meant and where it sits?
4. First two seconds without sound: does it still make one stop?

## 6. Render, sound, deliver
- Report progress in percent. Tell the user at once when a queued render starts. Send the finished film immediately, before any extra polishing.
- Check the file: decodes, length, loudness about -14 LUFS, no black or frozen frames. You cannot hear the voice: say so and ask the user to listen.
- With the film give a short caption: one question line, one call to comment, 3 well known English hashtags of which one names the topic. Remind the user to turn on the AI-generated label if the voice is synthetic. Never promise that it will go viral.

## 7. Learn
- A mistake the user finds: find the real cause, fix it, write it as a general rule that fits any topic in the right file under `references/`; the story of what happened goes to `references/cases/`.
- Changes to this folder last only where it is stored. If the skill is installed read-only or the session is temporary, send the user the updated skill as a zip at the end, and say why.

Never put the user's voice, photos, scripts or font in a public place.
