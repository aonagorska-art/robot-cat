#!/usr/bin/env bash
# Gazebo GUI. Terminal 2.
#
# Separate from the server because macOS/Cocoa requires window creation on the
# main thread - `gz sim` cannot run both in one process here.
set -euo pipefail
cd "$(dirname "$0")/.."

# Qt 5 on macOS fails to enumerate its cocoa platform plug-in when the Pixi
# environment lives below a path containing spaces (this repository lives in
# "ROBOT KOT").  A metadata-free copy in a short temporary path is enough;
# `env` comes after `pixi run` so it intentionally overrides pixi.toml for
# this one process.  Refresh it on every launch in case Pixi updates Qt.
qt_platform_cache="${TMPDIR:-/private/tmp}/robot-cat-qt-platforms"
ogre_plugin_cache="${TMPDIR:-/private/tmp}/robot-cat-ogre-next"
mkdir -p "$qt_platform_cache"
mkdir -p "$ogre_plugin_cache"
cp -X .pixi/envs/default/plugins/platforms/libqcocoa.dylib "$qt_platform_cache/"
cp -RX .pixi/envs/default/lib/OGRE-Next/. "$ogre_plugin_cache/"

# The stock controller draws a yellow-green target marker on every click.
# Disable it and slightly soften trackpad sensitivity as soon as the GUI's
# local services appear.  This helper exits after configuration, so it never
# leaves another long-running process behind.
configure_camera() {
  local service_bin="$PWD/.pixi/envs/default/libexec/gz/transport13/gz-transport-service"
  local service="/gui/camera/view_control/reference_visual"
  local info=""
  for _ in {1..40}; do
    info="$(pixi run "$service_bin" -i -s "$service" 2>/dev/null || true)"
    if [[ "$info" == *"Request Message Type"* ]]; then
      pixi run "$service_bin" -s "$service" \
        --reqtype gz.msgs.Boolean --reptype gz.msgs.Boolean --timeout 2000 \
        -r 'data: false' >/dev/null 2>&1 || true
      pixi run "$service_bin" -s /gui/camera/view_control/sensitivity \
        --reqtype gz.msgs.Double --reptype gz.msgs.Boolean --timeout 2000 \
        -r 'data: 0.8' >/dev/null 2>&1 || true
      return
    fi
    sleep 0.25
  done
}
configure_camera &

exec pixi run env \
  QT_QPA_PLATFORM_PLUGIN_PATH="$qt_platform_cache" \
  OGRE2_RESOURCE_PATH="$ogre_plugin_cache" \
  gz sim -g \
    --gui-config "$PWD/src/robot_cat_bringup/config/apartment_gui.config"
