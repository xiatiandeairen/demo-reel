<div align="center">

# demo-reel

**A skill for coding agents that turns a short script into product demos recorded from real runs.**

The film for X and YouTube, the GIF and video for your README: commands really run, the camera follows the action,<br>
waits are cut and every step has a caption. After a change, re-recording is one sentence to your agent.

[![License](https://img.shields.io/badge/license-MIT%20%2F%20Apache--2.0-blue)](#license)
[![Platform](https://img.shields.io/badge/platform-macOS-lightgrey?logo=apple)](#requirements)
[![Python](https://img.shields.io/badge/python-3.11%2B-3776ab?logo=python&logoColor=white)](#requirements)
[![Claude Code skill](https://img.shields.io/badge/Claude%20Code-skill-d97757)](#quick-start)

English · [简体中文](README.zh-CN.md)

[Quick start](#quick-start) · [Usage](#usage) · [What it runs](#what-it-runs) · [Design notes](docs/design.md)

</div>

<br>

![demo-reel recording itself: a short script, reel make records and checks it, then a one-caption edit is re-cut without recording](assets/reel.gif)

<sub>demo-reel making this GIF of itself, from [.agents/demo-reel/reel](.agents/demo-reel/reel). Every reel call is real; the middle of each run is cut. A multi-pane example: [aq's demo](docs/demo/aq.gif) from [examples/aq/cli](examples/aq/cli).</sub>

<sub>The full walkthrough, with narration (sound on, 44 s):</sub>

https://github.com/user-attachments/assets/814a871e-3dc4-4a6b-873f-25e262f78935

## Contents

- [Why demo-reel](#why-demo-reel)
- [Features](#features)
- [Quick start](#quick-start)
- [Usage](#usage)
- [Where files go](#where-files-go)
- [What it runs](#what-it-runs)
- [Privacy](#privacy)
- [Requirements](#requirements)
- [Contributing](#contributing)
- [License](#license)

## Why demo-reel

A demo goes stale with every release. Redoing it by hand means recording again, cutting out the waits, adding captions, exporting for each platform and checking nothing private is on screen, so most READMEs keep showing an old version. demo-reel keeps the demo as a script in your project, and your agent remakes it:

| Problem | What demo-reel does |
| --- | --- |
| Screen recordings are full of waiting and typos | Each scene is rehearsed off camera, then recorded; idle stretches over 1.2 s and the middle of long runs are cut |
| A demo can show a run that actually failed | Every step that waits for output fails the take if the output never shows |
| Viewers watch without sound and can't read small terminal text | A caption on every step, optional local narration, and a camera that pushes in on the lines that change |
| A token or your home folder slips into the frame | Frames are OCR'd every half second for tokens, keys, home paths and your own patterns before you get the files |
| Every platform has its own size and length limits | One make gives `share.mp4` for X and YouTube, `readme.mp4` and a README GIF, each checked against its limits |
| After a small change the whole film is redone | Only what changed is redone: a caption edit is re-cut without recording |

It does not upload or publish anything, and it does not edit the project it demos.

## Features

- **Recorded for real.** The demoed tool really runs; slow dependencies can be replaced by a stand-in script that the reel names.
- **Rehearsed first.** Each scene runs once off camera, and its measured times set the take's timeouts.
- **A camera that follows the action.** Terminals are framed on the lines that change; phones, pages and windows are shown whole.
- **Readable without sound.** Captions on every step. Optional local narration in English or Chinese (Kokoro), or talk over the film yourself on camera (`reel narrate`).
- **Numbers from the recording.** Result cards and timer bars are computed from what the scenes logged, never typed in.
- **Checked before you see it.** Size, format and length limits, sensitive text, narration loudness, and deliverables that match the latest edit.
- **Many subjects.** Terminal CLIs (VHS + tmux), iOS and Android apps on simulators, emulators or phones (agent-device), web pages (agent-browser), Mac app windows (agent-desktop).

What one make produces:

| File | For | Content |
|---|---|---|
| `share.mp4` (1920×1080 H.264 High) | X and YouTube | The full story, up to 90 s: a hook, the problem, why the usual way fails, your tool, the result, how to install |
| `readme.mp4` (1280×720, under 10 MB) | The README video | The same without the hook and the name reveal |
| `assets/<name>.gif` (under 10 MB) | The top of your README | One scene, up to 30 s, looping |

## Quick start

```bash
git clone https://github.com/xiatiandeairen/demo-reel ~/demo-reel
ln -s ~/demo-reel/skill ~/.claude/skills/demo-reel   # for Claude Code
~/demo-reel/bin/reel make ~/demo-reel/examples/hello/cli/reel.toml
```

The last line records the smallest example and ends with `PASS`. Then, in Claude Code, type `/demo-reel` with what you want, e.g. `/demo-reel record a demo of this project for the README` (the skill only runs when you call it; agents do not start it on their own). Before writing anything it agrees with you on the language, the look, the one thing the GIF shows, the scenes, every caption and where each number comes from. It then writes the script into your project under `.agents/demo-reel/<name>/`, prepares the demo environment, runs `reel make`, reviews the contact sheets and reports the files.

## Usage

```bash
reel make <reel.toml>               # record what changed, edit, export, check
reel make <reel.toml> --rerecord    # record every scene again, e.g. after the demoed tool was upgraded
reel narrate <reel.toml> --cut share   # in your own terminal: talk over the film on camera
```

Output of the hello example (home folder shortened to `~`):

```
preflight  ok   tools ready
scene 1/2  hello        reused (unchanged)
scene 2/2  result       card ok  Lines written: 3
join       share 9.2 s (2 segments) · readme 6.9 s (1 segment) · gif 6.9 s (1 segment)
export     share.mp4 · readme.mp4 · GIF (1120 px, 15 fps)

DELIVERABLES
  share.mp4        9.2 s    0.8 MB   ~/.local/share/demo-reel/hello-cli-4a54e1/share.mp4
  readme.mp4       6.9 s    0.1 MB   ~/.local/share/demo-reel/hello-cli-4a54e1/readme.mp4
  cli.gif          6.9 s    0.8 MB   ~/demo-reel/examples/hello/assets/cli.gif

CHECKS
  ok    size      readme.mp4 0.1 / 10 MB · GIF 0.8 / 10 MB
  ok    format    share.mp4 h264 High 1920x1080 · share.mp4 9.2 / 90 s · readme.mp4 6.9 / 90 s · GIF 6.9 / 30 s
  ok    sensitive none found
  ok    fresh     each deliverable is from its latest cut

REVIEW  (look at these against the standards before delivering)
  ~/.local/share/demo-reel/hello-cli-4a54e1/sheet-share.png   24 frames, one every 0.4 s
  ...

PASS
```

When it stops, the last lines say `FAIL <stage>`, why, and what to do:

| Stage | Means | Next |
|---|---|---|
| `script` | A field is wrong or retired | Fix the named file and field |
| `preflight` | A tool, working folder, device or page server is missing | Prepare what is listed |
| `reset` | The scene's own reset command failed | Run it alone and read its output |
| `rehearse` / `record` | The demo itself failed: a command exited non-zero or a wait never matched | Fix the demo or its environment; reel never changes the project |
| `card` | A result card's value command failed or printed nothing, or a bar's scene or timer is missing | Check the command against the scene's kept files |
| `export` | `assets/<name>.gif` exists and was not written by demo-reel | Move that file or rename the reel |
| a check `FAIL` | Size, format, sensitive text, loudness or freshness | `sensitive`: see the `leaks/` screenshots, change the demo, `reel make --rerecord` |

A reel is a folder in your project:

```
.agents/demo-reel/cli/
  reel.toml          language, look, which scenes each file uses, result cards
  scenes/with.toml   one scene: what to type or tap, what to wait for, what the caption says
  scripts/           the agent's preparation and reset scripts
```

```toml
# scenes/with.toml
kind = "terminal"
reset = "bash scripts/setup.sh $REEL_WORK"   # run before the rehearsal and before the take

[terminal]
workdir = "/tmp/aq-demo-with"                 # paths on screen never show your home folder

[[pane]]
name = "agent A"
[[pane]]
name = "aq status --top"
run = "aq status --top"                       # a live dashboard

[[step]]
pane = "agent A"
type = "aq run -- ./build.sh"
wait = "ok"                                   # fails the take if this never appears
say = "With aq, the same build runs once."
```

Every field is documented at the top of [reel/spec.py](reel/spec.py) and of each recorder (`reel/record_*.py`); [examples/](examples) has a reel per subject.

## Where files go

The script lives in your project (`.agents/demo-reel/<name>/`) and the GIF goes to `<project>/assets/<name>.gif`, never over a file demo-reel did not write. Everything else follows the XDG folders: recordings and edits in `$XDG_STATE_HOME/demo-reel/` (default `~/.local/state`), the mp4s, report and contact sheets in `$XDG_DATA_HOME/demo-reel/` (`~/.local/share`), voice models in `$XDG_CACHE_HOME/demo-reel/` (`~/.cache`). Private sensitive-text patterns (company domains, internal hosts) go in `~/.config/demo-reel/private.txt`, one regular expression per line, so they never enter a repository.

## What it runs

- The scene's own commands: `reset`, setup and teardown scripts, and every typed step, in the scene's working folder.
- Recording: VHS and tmux for terminals, `xcrun simctl`, `adb` and agent-device for phones, agent-browser for pages and animations, agent-desktop and `screencapture` for Mac windows.
- Editing and checks: ffmpeg and ffprobe, headless Google Chrome for captions and cards, and a small Swift OCR tool (macOS Vision, compiled once into the cache).
- `reel narrate` only: ffplay to play the film full screen, ffmpeg for your camera, small Swift tools (compiled once into the cache) for the microphone and for keeping your face centred, mlx-whisper to transcribe what you said, and `curl` for the RNNoise model.

## Privacy

Recording, editing, OCR, narration and transcription all run on your Mac; nothing is uploaded. The network is used only to install what narration needs, once: uv installs `mlx-audio` and `misaki` (and for `reel narrate` `mlx-whisper`) from PyPI, the Kokoro voice (and for `reel narrate` the Whisper model) comes from Hugging Face, and `reel narrate` fetches a 290 KB RNNoise model from GitHub. A reel without `narrate` makes no network requests of its own; the demoed commands do whatever they do.

## Requirements

macOS, Python 3.11+, ffmpeg, Google Chrome. Terminal: vhs, tmux, Homebrew bash. iOS: agent-device and Xcode; Android: agent-device and the Android SDK (adb, emulator); a real phone needs to be unlocked with UI automation or USB debugging on. Web and animations: agent-browser. Mac windows: agent-desktop, an awake display and Screen Recording permission. Narration: uv (installs Kokoro on first use).

## Contributing

Run the unit tests before sending a change:

```bash
python3 -m unittest discover -s tests
```

Integration cases record for real: `REEL_INTEGRATION=1 python3 -m unittest discover -s tests` (the aq cases need `bin/reel make examples/aq/cli/reel.toml` first). Read [docs/design.md](docs/design.md) for how it works and [docs/cases.md](docs/cases.md) for the cases each change must keep.

## License

[MIT](LICENSE-MIT) or [Apache-2.0](LICENSE-APACHE), at your option.
