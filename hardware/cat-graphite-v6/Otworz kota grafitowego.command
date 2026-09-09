#!/bin/zsh
set -e
project_dir="$(cd "$(dirname "$0")/../.." && pwd)"
exec /Applications/FreeCAD.app/Contents/Resources/bin/freecad "$project_dir/tools/freecad/Cat_Preview_v6.FCMacro"
