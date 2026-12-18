#!/bin/bash
ROOT="${RAVEN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
# run blender headless, show only useful lines.  usage: b.sh script.py [-- args]
export PYTHONPATH="$ROOT/src;$ROOT/lib/bpy313"
"${BLENDER_BIN:-blender}" -b --factory-startup --python-use-system-env --python-exit-code 1 -P "$@" 2>&1 | grep -vE "Fra:|Saved:|Time:|^ *$|Blender 5|Blender quit|HIPEW|Sample [0-9]|^[0-9:.]+ +render " | tail -${TAIL:-25}
