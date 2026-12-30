# WEBSHOT picture formats

Info and Hype are 1080x2340, one full Samsung S26 screen. Hype Instagram is 1080x1350. All stay under Discord's file limit.

| Name | Use it for | Script | Words | Example |
|---|---|---|---|---|
| **Info** | Routine update posts (the scheduled ones) | `make_graphic.py` | `example-content.json` | `info-example.png` |
| **Hype** | Big updates and the beta | `make_hype.py` | `example-hype.json` | `hype-example.png` |
| **Hype Instagram** | Instagram feed posts | `make_hype.py` with `instagram` at the end | the `instagram` part of `example-hype.json` | `hype-instagram-example.png` |

Info's outside border and corner webs take the game's own accent color for whichever background is picked. The title, boxes and category colors are also picked fresh for every picture to go with that background, so the `color` values in the content file are ignored.

Hype notes:
- The picture can't be tapped, so put the real link in the Discord message, or in the bio on Instagram.
- The player card in the example uses a made-up name and scores.
- List nerfs and smaller changes in the message, since the picture leaves them out.

Never save the game's page or code in this repo.
