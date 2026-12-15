# Contributing

Thanks for wanting to make this better!

## Development setup

```bash
git clone https://github.com/8-321/dxs-interview-pipeline
cd dxs-interview-pipeline/remotion
npm install
npm run story
```

Python 3.10+ and Node 18+ are the only requirements to compile storyboards.
Rendering additionally needs ffmpeg and a Chrome download by Remotion on first run.

## Common tasks

| Task | Command |
|---|---|
| Recompile the demo storyboard | `cd remotion && npm run story` |
| Render check frames | `npm run stills` |
| Render the full demo | `npm run video` |
| Run tests | `python -m unittest discover -s tests -v` |

## Pull requests

- Keep the demo self-contained and free of personal data.
- Add a frame or a short clip when you change a visual scene.
- Run the test suite before opening a PR.
