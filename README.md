# SRT Shift

A small, offline subtitle timing tool for **SRT** and **WebVTT** files. It applies a precise offset to every cue while keeping cue text, identifiers, and WebVTT timing settings intact.

## Features
- Shift subtitles forward or backward by fractional seconds.
- Validate timing lines without changing the source file.
- Supports SRT comma timestamps and WebVTT dot timestamps.
- Rejects malformed timestamps, negative results, and cues whose end precedes their start.
- No third-party packages, network access, or API keys.

## Requirements
Python 3.9 or newer.

## Usage
```bash
python3 main.py movie.srt --offset 2.5
python3 main.py episode.vtt --offset -1.25 --output episode.fixed.vtt
python3 main.py movie.srt --check
python3 main.py --self-test
```

A positive offset delays subtitles; a negative offset advances them. The original file is never overwritten by default. Review the generated file before replacing your source.

## How it works
The tool changes only lines matching subtitle cue timing syntax. All other lines are copied unchanged. Timestamps are handled as integer milliseconds to avoid floating-point drift.

## Project layout
- `main.py` — CLI, parser, timestamp arithmetic and self-tests.
- `assets/timing.svg` — animated timing illustration.

## Tests
Run `python3 main.py --self-test`. The built-in tests cover SRT, WebVTT, fractional shifts and rejection of negative results.

## Contributing
Bug reports and focused pull requests are welcome. Please include a minimal subtitle sample (with private content removed) and a test case.

## License
MIT. See [LICENSE](LICENSE).
