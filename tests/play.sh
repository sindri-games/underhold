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
logs="$(mktemp -d)"
trap 'rm -rf "$logs"' EXIT
jobs_max="${JOBS:-$(nproc)}"
names=()

# Runs share nothing, so play several at once. Each keeps its own log, and
# the summary prints them in the order they are written below.
run() {
    local name="$1" scene="$2" steps="$3"
    local log="$logs/${#names[@]}"
    names+=("$name")
    local slug="${name%%:*}"
    slug="${slug// /-}"
    # Pictures from `shot` steps are named after the run.
    steps="${steps//shot:/shot:$slug-}"
    steps="$(sed -E "s/(^| )shot( |$)/\1shot:$slug\2/g" <<<"$steps")"
    while (($(jobs -rp | wc -l) >= jobs_max)); do wait -n || true; done
    (
        if "$sindri" play run "$here" --scene "$scene" --track rig --shots "$shots" \
            --size 960x540 --steps "$steps" >"$log" 2>&1; then
            touch "$log.ok"
        fi
    ) &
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
# Two dives open a shaft to 32 m. The third reaches the signal at 40 m.
shaft="wait:0.2 hold:S wait:9 release:S hold:W wait:5 release:W key:B wait:0.65 hold:S wait:11 release:S hold:W wait:6 release:W wait:0.65"
run "signal" mine.scene \
  "$shaft hold:S wait:4.9 release:S expect:Mine.laden=1 expect:Mine.drain=3 expect:Mine.homeward>9 expect:Mine.homeward<10 shot:deep hold:W wait:7 expect:Pursuit.phase=2 shot:chase wait:2 release:W expect:Mine.decoded=1 expect:Mine.laden=0 expect:Mine.depth=0 expect:Pursuit.phase=0 expect:Pursuit.strikes=0"
# One moment of hesitation costs a strike and still gets home.
run "echo" mine.scene \
  "$shaft hold:S wait:6 release:S expect:Mine.laden=1 expect:Pursuit.phase=1 wait:2 shot:close wait:0.2 expect:Pursuit.strikes=1 hold:W wait:9.5 release:W expect:Mine.decoded=1 expect:Pursuit.strikes=1"
# Staying below with the signal does not. It returns to its pedestal.
run "overstayed" mine.scene \
  "$shaft hold:S wait:12 release:S expect:Pursuit.strikes>1 hold:W wait:9 release:W expect:Mine.decoded=0 expect:Shift.rescues=1 expect:Mine.laden=0 wait:0.5 hold:S wait:4.5 release:S expect:Mine.laden=1"
# After the ending, waiting in the rift without a live line wakes it again.
run "haunted" mine.scene \
  "wait:0.3 set:Mine.tank=2 set:Mine.decoded=1 wait:0.1 place:rig=25.5,-33.4 wait:12 expect:Pursuit.phase=0 expect:Pursuit.unrest>10 wait:3 expect:Pursuit.phase=1 shot:knocks wait:2 expect:Pursuit.strikes=1 expect:Pursuit.phase=0 wait:5 expect:Pursuit.strikes=1 expect:Pursuit.phase=0"
run "stages" mine.scene \
  "wait:0.3 set:Mine.bank=100 set:Stock.quartz=9 set:Stock.crystal=9 key:E wait:0.2 key:Digit1 wait:0.1 key:Digit1 wait:0.1 shot:offers key:Digit1 wait:0.1 key:Digit1 wait:0.1 expect:Mine.tank=3 expect:Mine.bank=44 expect:Stock.quartz=6 expect:Stock.crystal=8 key:Digit3 wait:0.1 key:Digit3 wait:0.1 expect:Stock.filter=2 expect:Mine.bank=19 key:Digit2 wait:0.1 key:Digit2 wait:0.1 expect:Stock.cutter=1 expect:Mine.bank=13 key:E wait:0.2 expect:Mine.air_left=120 key:L wait:0.6 expect:Mine.tank=3 expect:Stock.filter=2 expect:Mine.bank=13"
run "not lost" mine.scene \
  "wait:0.3 key:R wait:0.3 expect:Shift.rescues=0 expect:Shift.dives=0"
# The second press is the one that leaves. Closing the journal takes it back.
# The next survey is other ground, with Sabine's spare tank already aboard.
run "new survey" mine.scene \
  "wait:0.2 key:J wait:0.1 key:N wait:0.1 key:N wait:0.1 key:J hold:S wait:0.85 release:S wait:0.4 hold:W wait:1.5 release:W wait:0.5 expect:Mine.cuts=4 expect:Shift.dives=1 set:Mine.decoded=1 set:Archive.found=3 wait:0.1 expect:Shift.sealed=0 set:Tale.home=1 wait:0.1 expect:Shift.sealed>1 key:J wait:0.2 shot:complete key:N wait:0.1 key:J wait:0.2 key:J wait:0.1 key:N wait:0.3 expect:Mine.cuts=4 key:N wait:0.6 expect:Mine.cuts=0 expect:Mine.bank=0 expect:Shift.sealed=0 expect:Shift.dives=0 expect:Shift.best=0 expect:Tale.home=0 expect:Claim.number=732 expect:Mine.tank=1 wait:0.6 shot:fresh"
# Round every claim and back to the first, where the time to beat has waited.
sealed="set:Mine.decoded=1 set:Archive.found=3 set:Tale.home=1 wait:0.2 key:J wait:0.2 key:N wait:0.1 key:N wait:0.6"
run "every claim" mine.scene \
  "wait:0.2 set:Shift.seconds=754 $sealed expect:Claim.number=732 set:Shift.seconds=300 $sealed expect:Claim.number=733 $sealed expect:Claim.number=734 $sealed expect:Claim.number=731 expect:Shift.best>753 expect:Shift.best<756 expect:Mine.tank=0 set:Shift.seconds=900 $sealed expect:Claim.number=732 expect:Shift.best>299 expect:Shift.best<302"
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
run "touch log" mine.scene \
  "wait:0.1 set:Controls.mobile=1 set:Shift.seconds=754 set:Mine.decoded=1 set:Archive.found=3 set:Tale.home=1 wait:0.2 key:J wait:0.2 click:purchase-4 wait:0.2 expect:Shift.sealed>700 shot click:purchase-4 wait:0.5 expect:Shift.sealed=0 expect:Claim.number=732"
tap() { local i; for ((i = 0; i < $1; i++)); do printf 'click:%s wait:0.12 ' "$2"; done; }
run "touch talk" mine.scene \
  "wait:0.1 set:Controls.mobile=1 wait:0.4 expect:Tale.speaking=1 $(tap 6 talk-hit) wait:0.8 expect:Tale.speaking=0 hold:A wait:0.4 release:A wait:0.6 expect:Tale.near=0 shot:offer click:talk-offer wait:0.3 expect:Tale.speaking=1 wait:0.6 shot:talking"
# A live line cools the suit, carries the signal and keeps the echo away.
run "cooled" mine.scene \
  "wait:0.2 hold:S wait:9 release:S hold:W wait:5 release:W key:C wait:0.65 hold:S wait:11 release:S hold:W wait:6 release:W wait:0.65 hold:S wait:11 release:S expect:Mine.drain=1 expect:Supply.live=48 expect:Mine.laden=1 expect:Pursuit.phase=0 shot:grid hold:W wait:8 release:W expect:Mine.decoded=1 expect:Mine.depth=0 expect:Pursuit.strikes=0"
run "field log" mine.scene \
  "wait:0.3 key:J wait:0.2 key:Digit1 expect:Stock.open=1 key:J hold:S wait:0.85 release:S wait:0.4 hold:W wait:2 release:W wait:0.6 key:C hold:S wait:1.25 release:S wait:0.5 shot:recorder hold:A wait:0.44 release:A wait:0.5 expect:Archive.found=1 expect:Supply.spare=12 key:R wait:0.5 key:L wait:0.6 expect:Archive.found=1 expect:Supply.spare=12 key:J wait:0.2 shot:journal"
# Complete the survey with ordinary inputs. Cross the excavated shaft after
# recovery, work two eastern shafts, upgrade, then return to the original cut.
west="wait:0.3 hold:S wait:0.85 release:S wait:0.4 hold:W wait:2 release:W wait:0.6 key:C hold:S wait:1.25 release:S wait:0.5 hold:A wait:0.44 release:A wait:0.5 key:R wait:0.7"
east="hold:D wait:1.27 release:D wait:0.4 expect:Mine.column=27 hold:S wait:5 release:S wait:0.5 expect:Archive.found=2"
rift="hold:W wait:4 release:W wait:0.5 hold:A wait:0.37 release:A wait:0.4 hold:S wait:10 release:S wait:0.4"
carbide="hold:W wait:3.6 release:W wait:0.5 key:E wait:0.2 key:Digit2 key:E wait:0.3 expect:Stock.cutter=1 hold:S wait:8 release:S wait:0.3 expect:Archive.found=3 shot:east"
centre="hold:W wait:6 release:W wait:0.5 hold:A wait:0.91 release:A wait:0.4 hold:S wait:10 release:S wait:0.3 hold:W wait:7 release:W wait:0.4"
last="key:E wait:0.2 key:Digit5 key:E wait:0.3 expect:Stock.capacitor=1 hold:S wait:9 release:S hold:W wait:7 release:W wait:0.4 expect:Mine.decoded=1 key:J wait:0.25 shot:log expect:Shift.sealed=0 key:J wait:0.2"
# The last chapter. Hear everyone out, have the grid cut, wait in the rift,
# then climb without losing the echo or being touched by it.
talk() { local i; for ((i = 0; i < $1; i++)); do printf 'key:T wait:0.12 '; done; }
blackout="expect:Supply.live>20 $(talk 60) wait:1 expect:Tale.ready=1 expect:Tale.speaking=0 hold:A wait:0.4 release:A wait:0.6 expect:Tale.near=0 key:T wait:0.8 expect:Supply.dark=1 expect:Supply.live=0 shot:blackout $(talk 6)"
vigil="hold:D wait:0.42 release:D wait:0.4 hold:S wait:3.2 release:S wait:3.4 expect:Pursuit.phase=1 expect:Mine.drain>1 hold:W wait:3 shot:led wait:3.6 release:W expect:Mine.depth=0 expect:Tale.home=0 wait:3.5"
reunion="expect:Tale.home=1 expect:Pursuit.strikes=0 expect:Shift.sealed>60 shot:reunion $(talk 12) wait:3 expect:Supply.dark=0 expect:Supply.live>20 expect:Stock.open=1 shot:ending key:J wait:0.3 key:L wait:0.8 expect:Tale.home=1 expect:Supply.live>20 expect:Tale.speaking=0"
run "campaign" mine.scene "$west $east $rift $carbide $centre $last $blackout $vigil $reunion"
# Talking never holds the miner. T finishes a line, then moves to the next.
run "opening" mine.scene \
  "wait:1 expect:Tale.speaking=1 shot:odell key:T wait:0.2 expect:Tale.speaking=1 hold:S wait:0.85 release:S wait:0.4 expect:Mine.depth=6 expect:Tale.speaking=1 shot:radio $(talk 12) expect:Tale.speaking=0 hold:W wait:1.5 release:W wait:1 expect:Tale.speaking=1 $(talk 6) expect:Tale.hauled=1 key:L wait:1 expect:Tale.speaking=0 expect:Tale.hauled=1"
# The same ending on other ground, dug by hand, with someone else following.
deep="set:Stock.cutter=2 set:Stock.capacitor=3 set:Stock.filter=2 set:Mine.tank=3 hold:S wait:13 release:S hold:W wait:7 release:W wait:0.65 hold:S wait:13 release:S hold:W wait:10 release:W wait:1"
run "next claim" mine.scene \
  "wait:0.2 $sealed expect:Claim.number=732 $deep expect:Mine.depth=0 set:Mine.decoded=1 set:Archive.found=3 $(talk 44) wait:7 expect:Tale.ready=1 expect:Tale.speaking=0 hold:A wait:0.4 release:A wait:0.6 expect:Tale.near=0 key:T wait:1.5 expect:Supply.dark=1 $(talk 8) hold:D wait:0.42 release:D wait:0.4 hold:S wait:3.6 release:S wait:3.2 expect:Pursuit.phase=1 hold:W wait:3 shot:led wait:5.5 release:W expect:Mine.depth=0 wait:5.5 expect:Tale.home=1 expect:Pursuit.strikes=0 expect:Shift.rescues=0 shot:reunion $(talk 12) wait:3 expect:Supply.dark=0 expect:Stock.open=1 shot:closed"
# The grid can be put back, and a rescue breaks the trail she was following.
run "called off" mine.scene \
  "$shaft $(talk 30) set:Mine.decoded=1 set:Archive.found=3 wait:0.6 $(talk 30) wait:1 expect:Tale.ready=1 hold:A wait:0.4 release:A wait:0.6 key:T wait:0.3 expect:Supply.dark=1 $(talk 9) expect:Supply.dark=1 wait:0.8 key:T wait:0.3 expect:Supply.dark=0 $(talk 5) wait:0.8 key:T wait:0.3 expect:Supply.dark=1 $(talk 5) hold:D wait:0.42 release:D wait:0.4 hold:S wait:3.2 release:S wait:3.4 expect:Pursuit.phase=1 hold:W wait:3 release:W expect:Pursuit.phase=2 key:R wait:0.5 expect:Pursuit.phase=0 wait:6 expect:Tale.home=0 expect:Mine.depth=0 key:L wait:0.8 expect:Supply.dark=1 expect:Tale.ready=1"
# A neighbour with something to say, then the same words again.
run "neighbours" mine.scene \
  "wait:0.2 set:Mine.bank=9 $(talk 20) wait:1 hold:D wait:0.74 release:D wait:0.4 key:B wait:0.6 expect:Town.diner=1 expect:Tale.speaking=1 $(talk 8) wait:1 hold:D wait:0.55 release:D wait:0.5 expect:Tale.near=1 shot:prompt key:T wait:1 expect:Tale.speaking=1 expect:Tale.near=1 shot:dot key:T wait:0.2 key:T wait:0.8 expect:Tale.speaking=0 key:T wait:0.2 expect:Tale.speaking=1"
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
wait
failed=0
for i in "${!names[@]}"; do
    echo "== ${names[$i]}"
    cat "$logs/$i"
    if [[ ! -e "$logs/$i.ok" ]]; then
        echo "FAILED: ${names[$i]}"
        failed=1
    fi
done
exit "$failed"
