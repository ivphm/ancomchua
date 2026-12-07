# Ăn Cơm Chưa?

**A playable speculative-design piece about being a third-culture Vietnamese kid.**
One night at home — *giao thừa*, the last night of the lunar year. Seven people to greet
before midnight, each of whom needs you to be a different person. Nobody says *I love you*.

Made for **SUTD 02.180DH — Worldbuilding: Critical and Creative Practices**.

&nbsp;

## Play it

It is a plain static site: no build step, no dependencies, no server-side anything.

```bash
git clone https://github.com/ivphm/ancomchua.git
cd ancomchua
python3 -m http.server 8000     # or: npm start
```

Then open <http://localhost:8000>. Opening `index.html` straight from the file system
works too — everything is local except the webfonts.

In GitHub Codespaces it starts itself: the container forwards port 8000 and opens a preview.

&nbsp;

## Put it online

Pushing to `main` deploys it. The workflow in `.github/workflows/pages.yml` publishes the
playable files to GitHub Pages; turn it on once under **Settings → Pages → Source: GitHub Actions**,
and the game lands at `https://ivphm.github.io/ancomchua/`.

Any other static host works the same way — drag the repo folder onto Netlify, or point
Vercel/Cloudflare Pages at it with no build command and the repo root as the output directory.

&nbsp;

## What is in here

```
index.html        the whole interface: layout, styling, every card and panel
assets.js         the house as data — walkable areas, walls, where each person stands
script.js         the game: walking, conversation, comprehension, the ending sequence
dialects.js       all dialogue, in three regional variants (bắc / trung / nam), with translations
endings.js        the five endings and the rule that picks one
cards.js          the illustrations on the ending cards        ← generated
vig.js            the close-up vignette behind each conversation ← generated
flowers.js        the blossom on the start screen               ← generated
audio.js          room tone and the midnight bell, synthesised in the browser
img/*.png         the house itself, one image per region        ← generated
tools/            the Python that draws all of the above
```

The art is SVG written by code, and the house is flattened to a PNG only because three thousand
paths is a lot to ask of a browser every frame. Everything is local: the only external request is
the webfonts. The room — tone, kitchen, courtyard, firecrackers, the midnight bell — is still
synthesised from nothing in `audio.js`; the music in `audio/music.mp3` is the one recorded asset,
and it is mixed by room, quietest while someone is speaking to you.

&nbsp;

## Redrawing the art

Only needed if you want to change how something *looks*. The pipeline writes its output
straight back into the files listed above.

```bash
pip install -r tools/requirements.txt
python3 -m playwright install chromium

python3 tools/house.py      # the house → tools/build/game_assets.json + assets.js
python3 tools/raster.py     # that SVG → img/*.png
python3 tools/cards.py      # the ending-card illustrations → cards.js
python3 tools/gen_vig.py    # the conversation close-ups → vig.js
python3 tools/gen_flowers.py # the start-screen blossom → flowers.js
```

`tools/brush.py` is the hand-drawn shape toolkit (no ruler lines, everything slightly irregular)
and `tools/figure.py` draws the people. `tools/build/` is scratch and is not committed.

&nbsp;

## How it works

**The pronoun is the mechanic.** Vietnamese has no neutral *I*. Every sentence you speak
makes you choose what you are to the person in front of you — *con*, *cháu*, *em*, *chị* —
and the game keeps count of how many selves one evening asks of you.

**Ăn cơm chưa?** — *Have you eaten yet?* Every relative asks it. The game counts that too.
It is the sentence that carries what nobody in the house will say directly.

**The night cannot be rushed.** Staying with someone past the end of the conversation costs
fourteen minutes of a night that ends at midnight, so you cannot do it with everybody.
What you have left when the clock turns decides which of the five endings you get.

&nbsp;

## Credits

Written, drawn and built by Ivy. Course readings behind it: John Durham Peters on the
clock and the calendar, Walter Benjamin on mechanical reproduction, Dunne & Raby on
speculative design, Bonnie Nardi on play as a social world.

Music: `audio/music.mp3`, a traditional Vietnamese recording. **Record the source and licence
here before submitting** — the file name it arrived under is not a licence.

MIT licensed — the dialogue and art are mine; take the code if it is useful to you. The MIT licence
covers the code, not the music.
