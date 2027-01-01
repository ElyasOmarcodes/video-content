# Kashida (تطویل, کشیده, کشیده‌خط): where a word may be drawn long

**Never place a kashida by hand or by feeling.** `scripts/kashida.js` computes the place, or says "nowhere". `node scripts/kashida.js --test` must report that all are right; `node scripts/kashida.js word word` shows words. In film 2 the places were typed by hand: 30 of 117 were impossible (و|چ, ا|وبه, و|رځ ...) and the user saw it at once.

## 1. Law: there must be a stroke to draw long
A kashida is the joining stroke itself, drawn longer. Where two letters do not join there is none.
- These letters never join to the NEXT letter, so never a kashida after them: **ا آ أ إ ٱ · د ډ ذ ڈ · ر ړ ز ږ ژ ڑ · و ؤ ۇ ۋ · ء · and at the end of a word ة ۀ ه ی ي ې ۍ ئ ے**.
- All others join on both sides: ب پ ت ټ ث ج چ ح خ ځ څ س ش ښ ص ض ط ظ ع غ ف ق ک ګ ل م ن ڼ ه ی ي ې ئ.
- Not at a space or ZWNJ, and not inside **لا**. Marks (اعراب) sit on a letter and change nothing.
- A word made only of letters that do not join, or whose joins are all forbidden below, stays short: وچ، ورځ، ډېر، لوړ، لوی، دواړه. That is right. Make it stand out by colour or size instead.

## 2. Forbidden or ugly, even though the letters join
- After **ل** and after **ک ګ** (the stretched kaf is another letter shape, not a longer line).
- Before **ج چ ح خ ځ څ** (they join from above), **ص ض**, **ع غ**, **و**.
- Before a last **ی ي ې ۍ** and a last **ف ق**: کلي، ولې، کړي، شوې stay short.
- Between teeth in a row at the start of a joined group (بـیـر, نـېـز ...): the line looks like one more letter, or like س.
- Words of two letters: never. Three letters: only at a strong place (after س ش ښ ص ض, before a last ه, ا, ل, ک, د).
- Where the word could be read as another word.

## 3. If several places are allowed: take the strongest, only one
1. before a last **ه ة**: اوبـه، شپـه، شنـه، دښتـه
2. after **س ش ښ ص ض**: سمدسـتي، کرښـه (here the last ه wins)
3. before **د ډ ذ** : کینـدل
4. before **ا**, and before a last **ط ل ک ګ**: قاتـل، لپـاره. After ح خ ع م before ا: allowed, weak.
5. before a tooth (ب ت ن ی ...) that is followed by ر
6. before any other last letter: کارېـز
Equal places: the one nearer the end of the word. Words of four letters take it best; in long words keep it short.

## 4. How many, how long
- **One per word. Two or three words in every caption row** (wish of the account's owner): the key word with the longest stroke (1.05 of the letter size), the others shorter (0.72). Only words for which `kashida.js` gives a place; a row without such a word stays plain. Measure the words with the canvas direction set to rtl, or a hole opens behind the drawn word.
- On the word that carries the meaning; if that word has no place, no kashida in that caption. Never move it to a small word (به, له, دی, او) only to have one.
- Length about 0.6 to 1.3 of the letter height. Too long tears the word apart. Dots and marks stay over their own letter.
- It lies exactly on the joining line of the font, same thickness, no gap, no step; the letters on both sides keep their joined shape (draw the two parts with ZWJ). Look at it at 4x size once per font.
- A flat line suits plain, kufi-like and headline fonts (the user's font). Naskh needs a slightly curved one; nastaliq has its own rules (none at ه in the middle, a long seen first); ruqʿa has none at all. New font style: read the sources first.

## Sources
The masters do not agree in every detail; where they differ the script takes the stricter one.
- Benatia, Elyaakoubi, Lazrek: Arabic text justification, TUGboat 27 (2006), from the classical treatises (Ibn al-ʿAfif, al-Qalqashandi): https://www.tug.org/TUGboat/tb27-2/tb87benatia.pdf
- raqim-kashida (Khaled Hosny): pattern sets naskh, nastaliq, simple, with rules of Fawzi Salim Afifi: https://github.com/aliftype/raqim-kashida
- LibreOffice / Microsoft priority list: https://raw.githubusercontent.com/LibreOffice/core/master/i18nutil/source/utility/kashida.cxx
- W3C Arabic & Persian layout requirements: https://www.w3.org/TR/alreq/
The Pashto letters ټ ډ ړ ږ ژ ښ ڼ ځ څ ې ۍ ئ ګ are not in these sources; they follow their base letter (same body, other dots).
