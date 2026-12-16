#!/usr/bin/env bash
# Plays Underhold headless through the pinned engine's `sindri play run` and
# fails if any run misses what it expects. Each run starts its scene fresh.
#
#   tests/play.sh [path/to/sindri] [shots-dir]
#
# Run from anywhere; the engine is expected as a sibling checkout.
set -euo pipefail

here="$(cd "$(dirname "$0")/.." && pwd)"
sindri="${1:-$here/../sindri-engine/target/debug/sindri}"
shots="${2:-$here/tests/shots}"
mkdir -p "$shots"
failed=0

run() {
    local name="$1" scene="$2" steps="$3"
    local slug="${name%%:*}"
    slug="${slug// /-}"
    echo "== $name"
    # Pictures from `shot` steps are named after the run.
    steps="${steps//shot:/shot:$slug-}"
    steps="$(sed -E "s/(^| )shot( |$)/\1shot:$slug\2/g" <<<"$steps")"
    if ! "$sindri" play run "$here" --scene "$scene" --track rig --shots "$shots" \
        --size 960x540 --steps "$steps"; then
        echo "FAILED: $name"
        failed=1
    fi
}

run "extract" mine.scene \
  "wait:0.2 shot:pad hold:S wait:0.85 release:S wait:0.3 expect:Mine.depth=4 expect:Mine.cargo=6 shot:shaft hold:W wait:1 release:W expect:Mine.bank=6 expect:Mine.cargo=0 key:B wait:0.2 expect:Mine.tank=1 key:L wait:0.5 expect:Mine.bank=2 expect:Mine.tank=1 expect:Mine.cuts=4 hold:S wait:0.41 release:S expect:Mine.depth=4 expect:Mine.cargo=0"
run "rescue" mine.scene \
  "wait:0.2 hold:S wait:0.35 release:S expect:Mine.cargo=2 key:R wait:0.3 expect:Mine.recovered=1 expect:Mine.bank=0 expect:Mine.cargo=0 expect:Mine.cuts=2"
run "relay" mine.scene \
  "wait:0.2 hold:S wait:0.85 release:S wait:0.3 hold:W wait:1 release:W hold:S wait:0.3 release:S key:B wait:0.3 expect:Mine.relays=1 expect:Mine.bank=0 shot:relay hold:W wait:1 release:W key:L wait:0.5 expect:Mine.relays=1 expect:Mine.bank=0 hold:S wait:0.3 release:S key:B wait:0.2 expect:Mine.relays=1 shot:restored"
run "signal" mine.scene \
  "wait:0.2 hold:S wait:9 release:S hold:W wait:5 release:W hold:S wait:11 release:S hold:W wait:6 release:W hold:S wait:11 release:S shot:deep hold:W wait:8 release:W expect:Mine.decoded=1 expect:Mine.depth=0"
exit "$failed"
