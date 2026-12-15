# Bundled assets

This folder ships everything the demo needs:

| Path | Source | License |
|---|---|---|
| `fonts/` | SIL OFL 1.1 fonts (see `fonts/LICENSES.txt`) | OFL 1.1 |
| `plates/fin_*.jpg`, `styles7/fin7_*.jpg`, `styles7/paper_dark.jpg`, `tex/fiber.jpg`, `fx/noise.png`, `icons/coins.png` | `xiaolin-explainer-packaging` theme textures | MIT |
| `clips/demo.mp4` | synthetic ffmpeg gradient | generated, no real person |

Only the **finance** theme textures are bundled to keep the repository small.
The engine supports 7 themes (finance, press, terminal, banknote, casefile, chalk,
pixelgame). To fetch the textures for the other themes from the upstream MIT project:

~~~bash
node scripts/fetch-upstream-assets.mjs
~~~

You do **not** need to do this for the demo or for the finance theme.

## Using your own footage

Put each spoken clip (or one long clip) under `public/clips/` and point `src` in your
`select.json` at it, e.g. `clips/source.mp4`. Keep `work/`, `public/clips/` (except the
demo clip) and `out/` out of git — `.gitignore` already does this.
