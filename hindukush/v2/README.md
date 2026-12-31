# هندوکش، دوهمه نسخه

۱۰۸۰×۱۹۲۰، ۳۰ fps، ۲۰۰ ثانیې: انټرو (۴٫۵ ث)، ۴۹ صحنې، اوټرو (۵٫۵ ث). د سکیل د `window.frame(t)` په طریقه، د Three.js په څو ځلي رینډر (۱۶ ځله هر فرېم: نرم سیوری، د لینز ژوروالی، د حرکت تتوالی).

## یوازې یوه صحنه بدلول

1. `film/shots/sNN.js` سم کړئ (هره صحنه خپل فایل لري؛ وختونه په `film/shots/list.js` کې دي).
2. چټکه کتنه: `./st.sh "s19@.2,.7" 270 480 4`
3. رینډر: `python farm.py go c s19`، بیا `python farm.py get c` او ویډیو `clips/` ته کاپي کړئ.
4. غږ که بدل شوی وي: `python snd/sound.py && python mix.py` (د هرې صحنې غږ جلا ساتل کېږي).
5. `python build.py`: یوازې بدله شوې صحنه بیا کوډېږي، نورې له زېرمې راځي (نږدې نیمه دقیقه).

## فایلونه

| فایل | دنده |
|---|---|
| `film/core.js`, `set.js`, `people.js` | رینډر، رڼا، د کرکټر حرکت، جامې |
| `film/sets/` | دفتر، شطرنج، نقشه، انګړ، کوڅه، غرونه |
| `film/shots/` | ۴۹ صحنې، انټرو، اوټرو |
| `chr/` | کرکټرونه د MakeHuman له بدن څخه: مخ، وېښتان، جامې |
| `dem.py`, `terrain.py` | رښتیني غرونه او نقشه د لوړوالي له معلوماتو |
| `snd/sound.py`, `mix.py` | د هرې صحنې اغېزې د حرکت پر شېبه؛ وروستی ګډون |
| `farm.py`, `worker.py` | پر Kaggle GPU رینډر (`KAGGLE_USER` وټاکئ) |
| `build.py`, `pops.py`, `sheet.py` | یوځای کول او کتنه |

په ګیټ کې نه دي (ریپو عامه ده): غږ، متن، زیرلیک، اصلي عکسونه او د مخ نښې، فونټونه، ماډلونه، وروستۍ ویډیو.

## سرچینې او جوازونه

- بدنونه: MakeHuman / MPFB, CC0
- شیان، سطحې، آسمان: Poly Haven, CC0
- لوړوالی: Terrain Tiles on AWS (Mapzen/Tilezen؛ SRTM, GMTED2010, ETOPO1)
- سرحدي کرښې: Natural Earth, Public Domain
- Three.js: MIT
- موسیقي: د Higgsfield له لارې جوړه شوې (ElevenLabs Music)
- غږیزې اغېزې: Mixkit, Mixkit Sound Effects Free License
