#!/usr/bin/env bash
# Install the optional, fully local Polish speech + AI stack on Apple Silicon.
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ "$(uname -s)" != "Darwin" ]]; then
  echo "This helper is for macOS. See run/docker/ for Linux." >&2
  exit 1
fi

brew_bin="${BREW_BIN:-/opt/homebrew/bin/brew}"
if [[ ! -x "$brew_bin" ]]; then
  echo "Homebrew is required: https://brew.sh" >&2
  exit 1
fi

"$brew_bin" install ollama whisper-cpp

ollama_bin="${OLLAMA_BIN:-/opt/homebrew/bin/ollama}"
whisper_model="${ROBOT_CAT_WHISPER_MODEL:-$HOME/Library/Caches/robot-cat/ggml-base.bin}"
model_dir="$(dirname "$whisper_model")"
mkdir -p "$model_dir"
if [[ ! -s "$whisper_model" ]]; then
  /usr/bin/curl -fL --retry 3 \
    -o "$whisper_model.part" \
    https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.bin
  mv "$whisper_model.part" "$whisper_model"
fi

started_ollama=0
ollama_pid=""
cleanup() {
  if [[ "$started_ollama" == 1 && -n "$ollama_pid" ]]; then
    kill -TERM "$ollama_pid" 2>/dev/null || true
    wait "$ollama_pid" 2>/dev/null || true
  fi
}
trap cleanup EXIT INT TERM

if ! /usr/bin/curl -fsS http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
  OLLAMA_FLASH_ATTENTION=1 OLLAMA_KV_CACHE_TYPE=q8_0 "$ollama_bin" serve \
    >"${TMPDIR:-/private/tmp}/robot-cat-ollama-install.log" 2>&1 &
  ollama_pid=$!
  started_ollama=1
  for _ in {1..80}; do
    /usr/bin/curl -fsS http://127.0.0.1:11434/api/tags >/dev/null 2>&1 && break
    sleep 0.25
  done
fi

"$ollama_bin" pull qwen3:1.7b
echo
echo "Local cat brain installed. Start it with: ./run/brain.sh"
