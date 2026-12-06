# Copied to $REEL_WORK/env.sh by setup-make.sh and sourced by the make scene (its init). $REEL_WORK is the demo's working directory.
export PATH=$REEL_WORK/bin:/opt/homebrew/bin:$PATH BASH_SILENCE_DEPRECATION_WARNING=1
export XDG_STATE_HOME=$REEL_WORK/state XDG_DATA_HOME=$REEL_WORK/data XDG_CONFIG_HOME=$REEL_WORK/config
# reel, timed: seconds per run to times.log, output to run<N>.log (read by the result card).
reel() {
  local start=$SECONDS n=$(( $(wc -l < "$REEL_WORK/times.log") + 1 ))
  command reel "$@" 2>&1 | tee "$REEL_WORK/run$n.log"
  local rc=${PIPESTATUS[0]}
  echo $(( SECONDS - start )) >> "$REEL_WORK/times.log"
  return "$rc"
}
cd "$REEL_WORK/my-tool"
