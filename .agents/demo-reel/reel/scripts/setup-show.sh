#!/bin/bash
# The agent runs this before reel make: serves a README-like page on 127.0.0.1:8778 that shows demo.gif.
# The show scene's reset copies in the GIF the make scene just produced.
# Stop afterwards with: kill "$(cat /tmp/reel-self-show/server.pid)"
set -euo pipefail
work=/tmp/reel-self-show
lsof -nP -iTCP:8778 -sTCP:LISTEN >/dev/null && { echo "port 8778 is taken: stop what serves it first" >&2; exit 1; }
rm -rf "$work" && mkdir -p "$work"
cat > "$work/index.html" <<'HTML'
<!doctype html><meta charset="utf-8"><title>my-tool</title>
<style>body{margin:0;background:#0d1117;color:#e6edf3;font:20px -apple-system,sans-serif;display:flex;justify-content:center}
main{width:1100px;padding:48px 0}h1{font-size:40px;margin:0 0 8px}p{color:#9198a1;margin:0 0 28px}
img{width:100%;border-radius:12px;box-shadow:0 12px 40px #0008}</style>
<main><h1>my-tool</h1><p>README.md</p><img src="demo.gif" alt="demo"></main>
HTML
/usr/bin/python3 -m http.server 8778 --bind 127.0.0.1 --directory "$work" >/dev/null 2>&1 & echo $! > "$work/server.pid"
until curl -s -o /dev/null http://127.0.0.1:8778/; do sleep 0.2; done
echo "serving http://127.0.0.1:8778/"
