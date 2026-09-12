#!/usr/bin/env bash
# Local Polish speech recognition + local AI planner. Terminal 4.
set -euo pipefail
cd "$(dirname "$0")/.."

pixi_bin="${PIXI_BIN:-$HOME/.pixi/bin/pixi}"
ollama_bin="${OLLAMA_BIN:-/opt/homebrew/bin/ollama}"
whisper_bin="${WHISPER_COMMAND:-/opt/homebrew/bin/whisper-command}"
whisper_model="${ROBOT_CAT_WHISPER_MODEL:-$HOME/Library/Caches/robot-cat/ggml-base.bin}"
brain_model="${ROBOT_CAT_BRAIN_MODEL:-qwen3:1.7b}"
ollama_log="${TMPDIR:-/private/tmp}/robot-cat-ollama.log"
ros_log_dir="${ROS_LOG_DIR:-${TMPDIR:-/private/tmp}/robot-cat-ros-log}"
started_ollama=0
ollama_pid=""

mkdir -p "$ros_log_dir"
export ROS_LOG_DIR="$ros_log_dir"

for required in "$pixi_bin" "$ollama_bin" "$whisper_bin"; do
  if [[ ! -x "$required" ]]; then
    echo "Missing required executable: $required" >&2
    exit 1
  fi
done
if [[ ! -f "$whisper_model" ]]; then
  echo "Missing Whisper model: $whisper_model" >&2
  exit 1
fi

cleanup() {
  if [[ "$started_ollama" == 1 && -n "$ollama_pid" ]]; then
    kill -TERM "$ollama_pid" 2>/dev/null || true
    wait "$ollama_pid" 2>/dev/null || true
  fi
}
trap cleanup EXIT INT TERM

if ! /usr/bin/curl -fsS http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
  OLLAMA_FLASH_ATTENTION=1 OLLAMA_KV_CACHE_TYPE=q8_0 \
    "$ollama_bin" serve >"$ollama_log" 2>&1 &
  ollama_pid=$!
  started_ollama=1
  for _ in {1..80}; do
    if /usr/bin/curl -fsS http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
      break
    fi
    sleep 0.25
  done
fi

if ! /usr/bin/curl -fsS http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
  echo "Ollama did not start; see $ollama_log" >&2
  exit 1
fi
if ! "$ollama_bin" show "$brain_model" >/dev/null 2>&1; then
  echo "Missing AI model: $brain_model (run: ollama pull $brain_model)" >&2
  exit 1
fi

export ROBOT_CAT_WHISPER_MODEL="$whisper_model"
export ROBOT_CAT_BRAIN_MODEL="$brain_model"
export WHISPER_COMMAND="$whisper_bin"
export PYTHONUNBUFFERED=1

"$pixi_bin" run bash -c \
  'source install/setup.bash && python -m robot_cat_teleop.voice_brain "$@"' \
  -- "$@"
