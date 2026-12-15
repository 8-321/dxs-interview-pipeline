# Interview Explainer Kit

**Turn a raw talking-head interview into a data-driven, motion-graphics explainer video — automatically.**

English · [中文](README.zh-CN.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-2ea44f.svg)](LICENSE)
[![Node](https://img.shields.io/badge/Node-%3E%3D18-339933.svg)](https://nodejs.org)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org)
[![Remotion](https://img.shields.io/badge/Remotion-4.0.242-0B84FF.svg)](https://www.remotion.dev)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-ff69b4.svg)](CONTRIBUTING.md)

![Demo — 30 second explainer rendered by this pipeline](docs/assets/demo.gif)

> The demo above is rendered from a **fictional** script by this repository itself:
> 7 scenes, 739 frames, 1920×1080 @ 24fps, 30.81 s.

## What this is

Subtitling tools give you text on top of a talking head. Explainer videos need more:
big numbers that pop on the exact word, bar charts that build while the speaker talks,
a profile wall that highlights each card on cue, transitions, sound effects — all timed
to the voice.

Interview Explainer Kit is a complete, reproducible pipeline for that:

~~~text
interview audio ──▶ faster-whisper ──▶ sentence / beat units ──▶ timeline.json
                                                                      │
                                                                scenes.py (Python DSL)
                                                                      │
                                                                      ▼
                                       Remotion  ◀── shots.json + sfx.json + keyframes.json
                                          │
                                          ▼
                                  1080p / 24fps explainer video
~~~

It was built for Chinese-language creator interviews, and every step is a small script
you can read in a minute and replace.

## Highlights

- **8-step CLI pipeline** — transcribe, refine long segments, split sentences, build
  speech units, select beats, build the timeline, compile, render. Plain Python, stdlib only
  except the whisper step.
- **Storyboard DSL** — write scenes in Python, not timeline XML. Attach a visual to the
  exact moment a keyword is spoken: <code>G('S03').k('两百')</code>.
- **Rich Remotion component library** — animated big numbers, horizontal/vertical bar
  charts, card walls, comparison panels, flowcharts, tree diagrams, pie charts, timelines,
  people-PiP with camera keyframes, 3D fly-ins and 8 transition types.
- **7 themes** — finance, newspaper, terminal, banknote, case file, chalk, pixel game.
- **Deterministic compile step** — <code>story_core.py</code> turns a timeline plus scene
  files into a single <code>shots.json</code>; rendering never guesses timing.
- **Self-contained demo** — bundle includes open-licensed fonts, theme textures and a
  synthetic placeholder clip, so the demo renders on a clean clone.
- **Privacy first** — the pipeline and the demo contain no personal data. The repo ships
  with a checklist for scrubbing a real project before publishing.

## Demo

| Title card | Profile wall |
|---|---|
| ![Title](docs/assets/01-title.jpg) | ![Profile wall](docs/assets/02-profile-wall.jpg) |
| **Animated chart** | **Takeaway cards** |
| ![Chart](docs/assets/03-income-chart.jpg) | ![Takeaways](docs/assets/04-takeaways.jpg) |

The full 30-second render is attached to the [v1.0.0 release](https://github.com/8-321/dxs-interview-pipeline/releases/tag/v1.0.0).

Only the finance theme textures are bundled to keep the repo small. Run
<code>node scripts/fetch-upstream-assets.mjs</code> to pull textures for the other six
themes from the upstream MIT project.

## Quick start

Requirements: Node 18+, Python 3.10+, npm. Rendering needs ffmpeg on PATH; the first
render downloads Remotion's headless Chrome automatically.

~~~bash
git clone https://github.com/8-321/dxs-interview-pipeline.git
cd dxs-interview-pipeline/remotion
npm install

npm run story     # compile the demo storyboard  -> src/data/shots.json
npm run stills    # render 7 check frames        -> out/stills/f_*.png
npm run video     # render the full demo         -> out/demo.mp4
~~~

On Windows, if <code>python</code> opens the Microsoft Store, run
<code>npm run story</code> with a real interpreter: <code>python story_core.py ../sample/timeline.demo.json ../sample/scenes_demo.py</code>.

Expected numbers from a clean demo run:

| Step | Output | Size |
|---|---|---|
| <code>npm run story</code> | 739 frames / 30.81 s / 7 scenes / 12 subtitle cues / 9 sfx | <code>shots.json</code> |
| <code>npm run stills</code> | 7 PNG frames at 1920×1080 | ≈ 3 MB each |
| <code>npm run video</code> | 1920×1080, 24 fps, H.264 | ≈ 28 MB |

## Storyboard in 30 seconds

A timeline is a list of clips, each with the time window, the spoken text and the subtitle:

~~~json
{"id": "S03", "kind": "clip", "src": "clips/source.mp4", "tin": 8.45, "tout": 11.68,
 "say": "启动成本其实不到两百块", "sub": "启动成本其实不到两百块"}
~~~

A scene file is plain Python. Every element is placed relative to the exact second a
keyword is spoken:

~~~python
def cost():
    A = G('S03')                         # handle on segment S03
    t0, t1 = A.t0, A.t1
    sc = Scene('cost', t0, {'type': 'dark', 'v': 3, 'particles': True})
    sc.cam(t0, x=930, y=500, s=1.12)     # camera keyframe
    sc.add('bignum', t0 + 0.02, v='200', unit='块', kicker='启动成本',
           count=[0, 200, 0], anim='zoom', sfx='kaching')
    sc.add('tag', t0 + 0.5, txt='≈ 一顿饭钱', x=1430, y=300, size=44)
    show(sc, t0, t1)
~~~

Compile and render:

~~~bash
python story_core.py timeline.json scenes.py   # -> src/data/shots.json, sfx.json, keyframes.json
node render.mjs stills out/stills 53 176        # spot-check frames
node render.mjs video out/video.mp4 * * 6       # full render, 6 workers
~~~

See [sample/scenes_demo.py](sample/scenes_demo.py) for 7 complete scenes and
[docs/01-流程.md](docs/01-流程.md) for every field and helper.

## Bring your own interview

~~~bash
# 1. Put the cleaned voice track at work/source.wav, then transcribe
python pipeline/transcribe.py --audio work/source.wav --out work/raw_segments.json
python pipeline/refine_long.py --audio work/source.wav --segments work/raw_segments.json --out work/refined_segments.json

# 2. Split into 14–26 character speech units you can skim as text
python pipeline/build_units.py --in work/refined_segments.json --out work/units.json --txt work/units.txt

# 3. Pick units in select.json -> timeline -> finalize with title and end cards
python pipeline/build_timeline.py --units work/units.json --select work/select.json --out work/timeline_clips.json
python pipeline/finalize_timeline.py --in work/timeline_clips.json --out work/timeline.json
~~~

Then write a scene file and compile it from <code>remotion/</code>:

~~~bash
python story_core.py ../work/timeline.json ./scenes.py
~~~

Drop your presenter clip at <code>remotion/public/clips/source.mp4</code> and set
<code>src</code> in <code>select.json</code> to <code>clips/source.mp4</code>. Everything is
local; no API key, no cloud service, no upload.

## Repository layout

| Path | What it is |
|---|---|
| <code>pipeline/</code> | Transcription, refinement, sentence/unit building, timeline assembly |
| <code>remotion/story_core.py</code> | Storyboard compiler (timeline + scenes → <code>shots.json</code>) |
| <code>remotion/src/</code> | Remotion composition, 7 theme styles and the element library |
| <code>remotion/render.mjs</code> | CLI for stills and video incl. frame-range clamping |
| <code>sample/</code> | Fictional end-to-end dataset used by the demo and the tests |
| <code>remotion/public/</code> | Open-licensed fonts, theme textures, synthetic demo clip |
| <code>tests/</code> | Pipeline + compiler integration tests |
| <code>docs/</code> | Workflow reference, privacy/licensing checklist, screenshots |

## Tests

~~~bash
python -m unittest discover -s tests -v
~~~

The suite compiles the demo storyboard from scratch in a temporary directory and asserts
total duration, frame count, contiguous scene coverage, subtitle and SFX outputs, plus a
guard that the sample files contain no local paths or personal identifiers.

## Privacy by design

This repository was extracted from a real client interview project, and everything that
could identify the speaker was left behind: raw audio, footage, transcripts, the real
storyboard, and export files are not in the repo or its history. The demo uses a fictional
script and a synthetic gradient clip. If you publish a fork of a real project, read
[docs/02-隐私与版权.md](docs/02-隐私与版权.md) first — it lists what to exclude, how to
scan for leaks, and how to rewrite history if something slips through.

## Roadmap

- [ ] <code>npx interview-explainer new</code> project scaffolder
- [ ] Automatic beat detection and hook suggestions from transcripts
- [ ] Browser timeline editor that previews the Remotion composition live
- [ ] One-command audio mixdown (voice normalization + music ducking + SFX)
- [ ] More language presets and vertical 9:16 layouts

Suggestions and PRs are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. The storyboard engine and component library are adapted from
[howoneai/xiaolin-explainer-packaging](https://github.com/howoneai/xiaolin-explainer-packaging)
(MIT); bundled fonts are SIL OFL 1.1. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
and [LICENSE](LICENSE).

If this project saves you an editing weekend, a ⭐ helps more creators find it.
