<p align="center"><img src="icon-192.png" width="120" alt="Two faeries, hands raised together under a star, inside a ring of four colours"></p>

# Unwork Dance

A game with nothing to win. There's a round glass inside a wheel, plenty of levers and dials, a good deal of faerie nonsense, and one big button for letting go.

It needs no account and collects nothing. The first time, it opens with a short welcome. Once installed, it works offline.

## Open it, or install it

**👉 https://m0jpi.github.io/Unwork-Dance/**

It runs in the browser as it is. To keep it on your phone like any other app:

- **Android:** open the link in Chrome, tap **⋮**, then **Install app** (or **Add to Home screen**).
- **iPhone or iPad:** open the link in Safari, tap **Share**, then **Add to Home Screen**.
- **Computer:** open the link in Chrome and use the install icon in the address bar.

New versions arrive by themselves. To fetch one straight away, tap **☰**, then **Reload the app**, under Credits. That also clears the choices the app has kept on the device. The welcome comes back too.

GitHub Pages serves it from `main` and `/ (root)`, and rebuilds it after every push.

## Changing it

| File | What it holds |
|---|---|
| `words.js` | everything it says, and the lists of levers, dials, places and potions |
| `art.js` | the places, the creatures and the motes |
| `game.js` | the glass, the wheel and how things move |
| `sound.js` | the music, which is made up as it goes along |
| `app.js` | the panels, and letting go |
| `opus.js` | Magnum Opus: the feelings, the five orders, the four responses, the lines, and the doors they’re painted on |
| `alchemy.js` | the map: every movement's gate, colour, name and words |
| `troupe.js` | how the faeries choose, and how the two of them dance together |
| `icon.svg` | the icon the PNGs are made from |
| `figure.js`, `moves.js` | the dancing figure and its movements, from Dance Cycle and 5Rhythms Movements, and some made for this game |
| `turn.js` | the same figure in 3D, so that the faeries can turn. It's worked out in 3D and drawn flat |

To try a change, run `python3 -m http.server` in this folder and open `http://localhost:8000`. After any change, run `python3 build/build.py`, so installed copies fetch the new version, then `python3 tests/test_app.py`, which presses every button. It prints only what fails; add `-v` to see every check.

## Credits

The twelve gates are George Ripley's (*The Compound of Alchemy*, 1471). The four colours are older: they come from alchemists writing in Greek, many of them in Egypt, among them Maria, who was Jewish, and Zosimos. Much of the craft, and the word “alchemy” itself, reached England through Arabic scholars. They’re the colours of what’s in a flask, not people. Of the 179 movements, 58 are yoga poses, or grew from them. Yoga comes from India and the wider South Asia, where it’s a spiritual path and much more than poses. This game borrows only the shapes, with thanks. Matching dance movements to them is this game's own idea, not an old tradition. "Live adventurously" comes from the Quaker *Advices and Queries*. Fonts: Gelasio and Carlito, both under the SIL Open Font License. Drafted with AI assistance (Claude, Anthropic).
