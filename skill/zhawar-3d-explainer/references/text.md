# Text

## How it is written
- Spoken, simple words; short sentences; one idea each. If a child would ask "what is that?", explain or replace the word.
- Compare the hard thing with something from daily life, then show both (gears = bicycle, voltage = water pressure, heart = two pumps).
- Show the problem first, then the solution, then its name.
- Three "secrets" or steps work well. Longer than 60 seconds; about 100 seconds was right for the first film.
- Numbers: few, rounded, and true. "About" where it is an estimate.
- Near the end a question the viewer can answer in a comment, then the call to follow. **If the user states a limit or a wish of their own (length, number of words, how it ends, no question, no call to follow), that wish goes before these defaults**, for that film.

## Vowel marks (اعراب)
- Mark the whole text, not only hard words: the voice reads what is written.
- The user's marks are for the voice and may differ from the dictionary. Keep them exactly.
- `learned/words.json` holds words the user corrected, `learned/history.md` holds each round. Read them before writing. They are hints: the same letters can need other marks in another sentence.
- Captions on the screen are written without marks and in correct spelling: see "Two texts" below.

## What the first correction taught
- The user writes ټوربین with ټ, not ت.
- The user makes it more spoken: "ډېر ورو" became "ډېر په کرار"; "باد نرم دی" became "منو چې باد نرم دی" (first grant the viewer's doubt, then answer it).
- The user pairs a word with an everyday synonym: "نري او باریکه وزرونه".
- Many corrections close a consonant with sukun (وَزْرُونَه، نَرَمْ، تَاوْ): do not add a vowel that is not spoken.

## The user's vowel marks as rules (seen in two films; use for words never seen before)
- Verb nouns and past forms carry an open vowel, not sukun, before the last و or ل: مَعْلُومَوَل، کَوَلَه، پَیَل، وَتَلِي، شَوِي (not مَعْلُومَول، کَوْلَه، پَیْل، وَتْلِي، شْوِي). But شْوَه، شْوې، شْنَه stay with sukun on the first letter.
- Loan words are opened up: مِتَر، کِیلُومِتَر، مُوبَایَل (not مِتْر).
- Two consonants at the start: sukun on the first, also before ی and و: بْیَا، تْیَارَه، لْوَړ، سْتَاسُو، بْرېښْنَا، کْړَل.
- Long u is written with damma: اُوبَه، تُورَه، لُوی، سْتَاسُو. Commands with و take damma: وُلِیکَئ، وُګَرْځِي.
- A short word may end in sukun where nothing is spoken: یَوْ، تَاوْ، څَرْخْ.
- Where two approved forms exist, the newest one is used (`last` in `learned/words.json`).

## The user's grammar and wording
- Habit in the past always with به: "یو کس به لاندې کیندنه کوله", "څراغونه به یې بل کړل", "که به څاڅکی ... ودرېد". Without به it sounds like one single event.
- یو before masculine nouns, یوه before feminine: یو تار، یو کیلومتر.
- Result of a condition: "اوبه به ودریږي", not the bare present.
- "دې وروستیو کې" rather than "نن" for a recent development.

After each new round add what is general here, not only single words.

## Two texts: one for the voice, one for the screen (the user's rule)
The speech models do not say some Pashto letters well, so the voice text is spelled by sound; the text in the picture is correct Pashto.
- **Voice text**: with vowel marks; every "you" ending -ئ is written -ی (شَی، وینَی، کړَی); a letter may be left out if the word then sounds right (یوولس -> یَوُلَس); مغز is مَغْز. Keep the user's spelling exactly.
- **Caption text, thumbnail, TikTok caption**: no marks, ئ back (شئ، وینئ، کړئ), left-out letters back (یوولس). Never show the voice text on the screen.
- Make it with `scripts/caption_text.py voice.txt caption.txt`, read the list of changed words, and look at words with two meanings (نه شئ but دروند شی; تعقیب کړئ but جوړ کړی وو). The number and order of words stays the same, so word times fit.
