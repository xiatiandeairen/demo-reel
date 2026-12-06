#!/bin/bash
# Resets the install scene: a throwaway HOME with an empty ~/.claude/skills under $REEL_WORK.
set -euo pipefail
rm -rf "$REEL_WORK" && mkdir -p "$REEL_WORK/u/.claude/skills"
