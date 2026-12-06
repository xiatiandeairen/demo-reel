#!/bin/bash
# Resets the make scene: an empty working directory $REEL_WORK holding a project my-tool with a tiny
# reel in my-tool/demo (one terminal scene, no narration), this checkout's reel on PATH, empty logs.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../../../.." && pwd)
rm -rf "$REEL_WORK" && mkdir -p "$REEL_WORK/bin" "$REEL_WORK/my-tool/demo/scenes"
ln -s "$repo/bin/reel" "$REEL_WORK/bin/reel"
cp "$here/env.sh" "$REEL_WORK/env.sh"
: > "$REEL_WORK/times.log"
cd "$REEL_WORK/my-tool/demo"
cat > reel.toml <<'TOML'
lang = "en"
[share]
scenes = ["hello"]
[readme]
scenes = ["hello"]
[gif]
scene = "hello"
TOML
cat > scenes/hello.toml <<'TOML'
kind = "terminal"
reset = "rm -rf /tmp/reel-self-hello; mkdir /tmp/reel-self-hello"

[terminal]
workdir = "/tmp/reel-self-hello"

[[step]]
type = "seq 3"
wait = "3"
say = "Count to three."
hold = 1.5
TOML
