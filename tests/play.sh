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

run "station" mine.scene \
  "wait:0.3 hold:A wait:3 release:A wait:0.3 expect:camera.x=8 expect:station.x=20.5 shot:west hold:D wait:6 release:D wait:0.3 expect:camera.x=33 expect:station.x=20.5 shot:east"
# Keep Jet held after returning from a shaft. Cross the cut and reverse
# at both walls, checking the miner rather than the clamped camera.
run "surface with jet" mine.scene \
  "wait:0.3 hold:S wait:0.85 release:S wait:0.4 expect:Mine.depth=6 hold:W wait:1.6 expect:Mine.depth=0 hold:A wait:4.5 release:A wait:0.3 expect:rig.x<1 hold:D wait:8 release:D wait:0.3 expect:rig.x>40 release:W hold:A wait:1 release:A wait:0.3 expect:rig.x<36 expect:Mine.depth=0"
run "extract" mine.scene \
  "wait:0.2 shot:pad hold:S wait:0.85 release:S wait:0.4 expect:Mine.depth=6 expect:Mine.cargo=6 shot:shaft hold:W wait:1 release:W expect:Mine.bank=6 expect:Mine.cargo=0 key:B wait:0.2 expect:Mine.tank=1 key:L wait:0.5 expect:Mine.bank=2 expect:Mine.tank=1 expect:Mine.cuts=4 hold:S wait:0.41 release:S wait:0.5 expect:Mine.depth=6 expect:Mine.cargo=0"
run "rescue" mine.scene \
  "wait:0.2 hold:S wait:0.35 release:S expect:Mine.cargo=2 key:R wait:0.3 expect:Mine.recovered=1 expect:Mine.bank=0 expect:Mine.cargo=0 expect:Mine.cuts=2"
run "relay" mine.scene \
  "wait:0.2 hold:S wait:0.85 release:S wait:0.3 hold:W wait:1 release:W wait:0.65 hold:S wait:0.3 release:S wait:0.6 key:B wait:0.3 expect:Mine.relays=1 expect:Mine.bank=0 expect:Mine.refills=0 key:C wait:0.15 expect:Supply.live=0 expect:Supply.online=0 shot:relay hold:W wait:1 release:W wait:0.5 expect:Supply.live=6 expect:Supply.online=1 shot:beacon key:L wait:0.5 expect:Mine.relays=1 expect:Mine.bank=0 hold:S wait:0.3 release:S wait:0.6 key:B wait:0.2 expect:Mine.relays=1 expect:Supply.live=6 expect:Supply.online=1 expect:Mine.refills=1 shot:restored"
run "signal" mine.scene \
  "wait:0.2 hold:S wait:9 release:S hold:W wait:5 release:W key:B wait:0.65 hold:S wait:11 release:S hold:W wait:6 release:W wait:0.65 hold:S wait:11 release:S expect:Mine.drain=3 shot:deep hold:W wait:8 release:W expect:Mine.decoded=1 expect:Mine.depth=0"
run "jump" mine.scene \
  "wait:0.3 hold:Space wait:0.3 expect:rig.y>2 shot:apex release:Space wait:0.8 expect:rig.y<0.53 expect:rig.y>0.47 hold:D wait:0.4 release:D expect:rig.x>22 wait:0.3 expect:rig.x<23"
run "short hop" mine.scene \
  "wait:0.3 key:Space wait:0.13 expect:rig.y>0.7 expect:rig.y<1.3 wait:0.6 expect:rig.y<0.53"
run "wall kick" mine.scene \
  "wait:0.2 hold:S wait:0.85 release:S wait:0.8 hold:D wait:0.4 expect:rig.x<20.75 hold:Space wait:0.22 release:Space wait:0.15 key:Space wait:0.1 expect:Mine.kicks=1 expect:rig.x<20.5 shot:kick"
run "lateral cut" mine.scene \
  "wait:0.2 hold:S wait:1 release:S wait:0.6 hold:D hold:F wait:1 release:D release:F expect:rig.x>23 expect:Mine.cuts>4"
run "empty battery" mine.scene \
  "wait:0.2 hold:S wait:0.36 release:S wait:0.5 hold:D hold:F wait:7 release:D release:F wait:0.5 expect:Mine.battery=0 hold:A wait:4 release:A wait:0.3 hold:W wait:1.5 release:W wait:1 expect:Mine.depth=0 expect:Mine.bank=10 expect:Mine.battery=18"
run "workshop" mine.scene \
  "wait:0.2 hold:S wait:0.85 release:S wait:0.4 hold:W wait:2 release:W wait:0.6 expect:Stock.quartz=1 key:E wait:0.2 key:Digit5 expect:Mine.bank=6 key:Digit2 wait:0.2 expect:Mine.bank=0 expect:Stock.quartz=0 shot:installed key:E wait:0.3 key:L wait:0.6 expect:Stock.cutter=1"
run "lost ore" mine.scene \
  "wait:0.2 hold:S wait:0.85 release:S wait:0.4 key:R wait:0.5 expect:Stock.quartz=0 expect:Mine.bank=0"
run "uplink" mine.scene \
  "wait:0.2 key:C hold:S wait:0.85 release:S wait:0.4 hold:W wait:2 release:W wait:0.6 key:C hold:S wait:0.3 release:S wait:0.6 key:B wait:0.3 hold:S wait:0.1 release:S wait:0.6 expect:Mine.cargo=2 hold:E hold:W wait:0.3 release:W release:E wait:0.2 expect:Mine.bank=2 key:R wait:0.5 expect:Mine.bank=2"
run "cooled" mine.scene \
  "wait:0.2 hold:S wait:9 release:S hold:W wait:5 release:W key:C wait:0.65 hold:S wait:11 release:S hold:W wait:6 release:W wait:0.65 hold:S wait:11 release:S expect:Mine.drain=1 expect:Supply.live=48 shot:grid hold:W wait:8 release:W expect:Mine.decoded=1 expect:Mine.depth=0"
run "field log" mine.scene \
  "wait:0.3 key:J wait:0.2 key:Digit1 expect:Stock.open=1 key:J hold:S wait:0.85 release:S wait:0.4 hold:W wait:2 release:W wait:0.6 key:C hold:S wait:1.25 release:S wait:0.5 shot:recorder hold:A wait:0.44 release:A wait:0.5 expect:Archive.found=1 expect:Supply.spare=12 key:R wait:0.5 key:L wait:0.6 expect:Archive.found=1 expect:Supply.spare=12 key:J wait:0.2 shot:journal"
# Complete the survey with ordinary inputs. Cross the excavated shaft after
# recovery, work two eastern shafts, upgrade, then return to the original cut.
west="wait:0.3 hold:S wait:0.85 release:S wait:0.4 hold:W wait:2 release:W wait:0.6 key:C hold:S wait:1.25 release:S wait:0.5 hold:A wait:0.44 release:A wait:0.5 key:R wait:0.7"
east="hold:D wait:1.27 release:D wait:0.4 expect:Mine.column=27 hold:S wait:5 release:S wait:0.5 expect:Archive.found=2"
rift="hold:W wait:4 release:W wait:0.5 hold:A wait:0.37 release:A wait:0.4 hold:S wait:10 release:S wait:0.4"
carbide="hold:W wait:3.6 release:W wait:0.5 key:E wait:0.2 key:Digit2 key:E wait:0.3 expect:Stock.cutter=1 hold:S wait:8 release:S wait:0.3 expect:Archive.found=3 shot:east"
centre="hold:W wait:6 release:W wait:0.5 hold:A wait:0.91 release:A wait:0.4 hold:S wait:10 release:S wait:0.3 hold:W wait:7 release:W wait:0.4"
last="key:E wait:0.2 key:Digit5 key:E wait:0.3 expect:Stock.capacitor=1 hold:S wait:9 release:S hold:W wait:7 release:W wait:0.4 expect:Mine.decoded=1 key:J wait:0.25 shot:ending"
run "campaign" mine.scene "$west $east $rift $carbide $centre $last"
# Pay from two real hauls, reopen all three lots, reload, then rescue a
# single quartz deposit. The foundry adds one and the crew salvages two.
funds="wait:0.3 hold:S wait:9 release:S hold:W wait:5 release:W wait:0.5 hold:S wait:11 release:S hold:W wait:6 release:W wait:0.5 expect:Mine.bank=30 expect:Stock.crystal=3 expect:Stock.quartz=2"
garden="hold:D wait:2.7 release:D wait:0.6 shot:garden-ruin key:B wait:3 expect:Town.oxygen=1 expect:Mine.air_left=65 expect:Stock.crystal=2 expect:Mine.bank=18 shot:garden-open"
diner="hold:A wait:2 release:A wait:0.6 shot:diner-ruin key:B wait:3 expect:Town.diner=1 expect:Mine.bank=12 shot:diner-open"
foundry="hold:A wait:3.4 release:A wait:0.6 shot:foundry-ruin key:B wait:3 expect:Town.foundry=1 expect:Stock.quartz=1 expect:Mine.bank=2 shot:foundry-open key:B wait:0.3 expect:Mine.bank=2"
town="key:L wait:1 expect:Town.diner=1 expect:Town.oxygen=1 expect:Town.foundry=1 expect:Mine.bank=2 expect:Mine.air_left=65 shot:town"
salvage="hold:A wait:0.18 release:A wait:0.3 hold:S wait:0.4 release:S wait:0.5 expect:Mine.cargo=5 key:R wait:0.5 expect:Mine.bank=4 expect:Stock.quartz=1 key:L wait:0.7 expect:Mine.bank=4"
run "rebuild" mine.scene "$funds $garden $diner $foundry $town $salvage"
run "unfunded" mine.scene \
  "wait:0.2 hold:D wait:0.74 release:D wait:0.3 key:B wait:0.3 expect:Mine.bank=0 expect:Town.diner=0 expect:Mine.tank=0"
exit "$failed"
