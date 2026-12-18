#!/bin/bash
ROOT="${RAVEN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
# queue.sh "6 8 9": waits for the running final.sh, then renders these shots
cd "$ROOT"; until tail -1 qa/final.log | grep -q "ALL DONE"; do sleep 15; done; bash src/final.sh "$1"
