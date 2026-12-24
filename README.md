# Underhold

A single-player extraction game for Sindri. Something is knocking under a mining town that shut eleven years ago. Dig down to it, bring the town back to life with what you find, and work out who is knocking.

## The story

Station 01 has one man left on shift, and he has a spare suit. The survey crew that wore the others was led by Sabine Aker, who sent her people up on the last lift and stayed below to listen. Her three recorders are still down there.

- The line at the top of the screen is always the next step. The order is a suggestion: nothing is locked, and every part of the story waits until you reach it.
- Talking never stops the game. Conversations sit over the ground on the surface and move to the radio while you dig. Press **T** to finish a line or move to the next, or let them run. Anything interrupted plays again.
- Restoring a building brings back the person who ran it. Stand beside someone and press **T** to talk. An amber **!** means they have something new to say.
- The survey is complete when the story is, which takes one more climb after the signal and the logs.

## The other claims

*Mild spoilers.* Survey 731 is the first of four. When it is closed, press **J** and then **N** twice to go on to the next. Each has its own ground, its own three recorders and somebody else who never came up, with Sabine on the radio instead of Odell.

| Survey | Ground | What changes |
|---|---|---|
| 731 | Underhold | The first station. Scattered caves, with the signal straight under the lift. |
| 732 | The Galleries | Long level drives one above another, joined by a few drops. Cable goes a long way. |
| 733 | The Vents | Solid rock with twice the ore, and most rich pockets are wrapped in gas. Buy the scrubber early. |
| 734 | The Hollow | More air than rock. Long falls, few walls, and the deepest signal. |

You leave the old tunnels, stores and equipment behind and start with a reserve tank. Each survey keeps its own best time. After 734 the log leads back to 731.

## First shift

Hold **S** until you cut the quartz at four metres. Release it and fall into the cave below. Hold **W** to fly home and automatically refine the deposits for six alloy. Any point on the surface connects to the station.

- Run with **A/D**. Tap **Space** for a short hop or hold it for a higher jump. Press toward a wall while falling to slide, then press **Space** to kick away.
- **S** drops through the station apron and drills down. Hold **F** to drill in the facing direction or **W + F** to cut overhead. Holding the left mouse button moves and drills toward the pointer.
- Hold **W** to jet up a shaft. The ascent jets work even when the drill battery is empty. The apron catches you on the way back down.
- Orange copper, cyan quartz and violet crystals refine into 2, 4 and 6 alloy. Your hold fits six deposits. Red vents cost 12 seconds of air.
- **B** at a surface ruin restores it. Elsewhere on the surface it buys a reserve tank for four alloy. **B** in an excavated tunnel spends six banked alloy on a permanent air and power relay. Connect it to the surface with **C**, then cross it to refill. Deeper basalt costs two units of power per cut.
- The amber tick on the oxygen gauge is the air a straight climb home would use. **TURN BACK** appears, with one alarm, while you still have a few seconds in hand. Side tunnels are charged as a run back to the shaft you entered by.
- **R** calls rescue. Running out of oxygen also triggers rescue. You lose loose cargo and the signal reading. The diner crew can salvage some alloy. Your tunnels, relays, purchases and bank survive.
- **T** talks to whoever is beside you, and moves a conversation along.
- **M** mutes and unmutes the game. The choice is remembered.
- **L** at the station reloads the survey. Closing the game abandons the current sortie. You resume at the surface.

## The echo

*The echo arrives before I knock.* Lifting the signal wakes something that walks your own trail. Three knocks give you a head start of a little over two seconds. After that it follows exactly where you went, slightly faster than you can climb with the signal on your back. If it reaches you it takes ten seconds of air and starts again.

- Turn for home at once and a clean vertical shaft just about outruns it. Hesitating costs a strike. Staying costs the signal, which returns to its pedestal when you are rescued.
- It cannot stand on a live conductor. Crossing any powered cable shakes it off, and a line laid to 40 m keeps it away entirely. A live cable also takes the weight of the signal, so you climb at full speed.
- Once the signal is home, fourteen seconds in the Thermal Rift without a live cable will wake it again. That is where the richest ore is.
- *Spoiler:* with the signal and all three logs, Odell explains what the echo wants and offers to cut the grid. **T** beside him toggles it. Relays, cooling and shelter all go with it. Wait four seconds below 31 m, then climb with the echo behind you. A touch still costs ten seconds and a rescue loses the trail, but nothing is spent for good, and you can try again.

## Rebuilding the town

Walk in front of a boarded building to see the service and price. Press **B** or tap **Build** to spend banked materials. You can restore the lots in any order. The services are permanent and apply automatically. Station 01 starts operational.

| Building | Surface X | Cost | Service |
|---|---:|---|---|
| Night Shift Diner | +4 | 6 alloy | The crew recovers half the loose alloy on rescue, rounded down. Components and the signal are still lost. |
| West Foundry | −15 | 10 alloy + 1 quartz | Each new ore deposit yields one additional alloy, including when sent through a relay. |
| Oxygen Garden | +15 | 12 alloy + 1 crystal | Full tanks hold 20 extra seconds of air. Stacks with the reserve tank. |

Your first six alloy can buy a diner restoration or an underground relay. Rebuilding never uses loose cargo. Ownership is saved under the existing survey prefix with one flag per lot. Old saves start with all three ruins.

## Mobile browser

Open the WebGPU build on a phone or tablet in landscape. Turning upright suspends movement and oxygen use until you turn back. Desktop browsers, including narrow windows and touchscreen laptops, keep the keyboard and mouse layout.

- Steer with the left thumb. Hold **Dig** to descend and **Jet** to fly back. Slide between the arrows to reverse.
- Tap **Jump** while running or sliding against a wall. Hold **Drill** while steering for a horizontal cut, or combine **Jet** and **Drill** to mine overhead.
- Tap **Cable** to toggle laying. **Build** places a relay underground and restores a ruin when you stand in front of it. Away from ruins, it buys the reserve tank on the surface.
- Use **Shop / Send** at the station to open equipment. Tap a row to buy, then the footer to close. Hold **Shop / Send** on a powered relay to secure cargo. **Log** opens the survey journal at the station.
- Tap the speech panel to move a conversation along, and **Talk** when it appears beside someone.
- For rescue, hold **SOS** until the bar fills and release on the button. Slide off to cancel. Rescue costs your loose cargo.

## Run locally

Use sibling checkouts and the Rust toolchain declared by Sindri. Linux builds need pkg-config, ALSA and libudev development packages. Captures need a Vulkan driver such as Mesa lavapipe.

```sh
git clone https://github.com/vardirhq/sindri-engine ../sindri-engine
git -C ../sindri-engine checkout "$(cat .sindri-engine)"
(cd ../sindri-engine && cargo build -p sindri-player -p sindri-cli -p decay-lsp -p sindri-export --bin sindri-player --bin sindri --bin decay-lsp --bin sindri-export)
../sindri-engine/target/debug/sindri-player .
```

The Linux CI archive contains the player and game together. Extract it and run `./sindri-player underhold`. For the WebGPU archive, extract its contents into a directory named `underhold` and serve the parent on localhost. Visit `/underhold/` in a WebGPU browser.

When exporting locally for phones, run `python tools/mobile.py <export-directory>` after `sindri-export`. CI does this automatically. The browser adapter in `web/controls.js` checks mobile browser signals and touch capability before adding the pad. It routes each finger to the existing Sindri keyboard mapping. Since the pinned player exposes touch contacts but no mobile-device query, the adapter signals touch prompts at startup with simultaneous U and M presses. Workshop hit testing stays in Sindri. Gameplay and saves are shared with desktop.

## Develop and verify

```sh
python -m pip install Pillow==13.0.0
python tools/scene.py
python -m unittest discover -s tests
../sindri-engine/target/debug/decay-lsp --check .
../sindri-engine/target/debug/sindri project check .
tests/play.sh
python tests/network.py ../sindri-engine/target/debug/sindri tests/shots
python tests/claims.py ../sindri-engine/target/debug/sindri tests/shots
```

The workflow adapts VardirHQ's Planet Game at 4cb3b55 and Borough's board assertions. It caches tools by engine commit, checks generated data, runs native play scenarios and captures, packages Linux, exports WebGPU, and drives Chromium through desktop and mobile play, including two simultaneous contacts, touch cancellation, workshop taps and a powered descent. Main publishes to GitHub Pages once both builds pass. Pages needs to use GitHub Actions as the source. See [the workflow](.github/workflows/ci.yml) for the exact web build.

## Architecture

- [Scene generator](tools/scene.py) bakes a 41 × 48 seeded survey into a Sindri terrain tilemap with separate hardware and shadow layers. The scene is generated, so edit the generator. A tile index identifies a material. Empty cells are passable. Sindri merges solid tiles into collision shapes. The Character 2D controller sweeps the miner against the changing rock, one-way apron and fixed boundaries. Decay integrates gravity and acceleration at the engine simulation step, reads contacts and requests displacement. Grid coordinates drive mining and triggers. Jump requests buffer for 120 ms and remain available for 100 ms after leaving a ledge.
- [Rig](scripts/rig.decay) owns expeditions, resource processing and persistence. Shared Mine fields expose gameplay state to play runs. [Echo](scripts/echo.decay) records the pilot's trail and walks it. [Feedback](scripts/feedback.decay) owns everything cosmetic: floating tallies, the jet and cave beds, and mute. [Shift](scripts/shift.decay) keeps the survey's clock. [Story](scripts/story.decay) holds the dialogue of the first survey, the conditions that start each conversation, and the next step. [Elsewhere](scripts/elsewhere.decay) holds the words for the later ones. [Claim](scripts/claim.decay) lays their ground. [HUD](scripts/hud.decay) formats status and prompts for [Weave](ui.weave). See [art direction and credits](ART.md).
- Sindri Save keys under `underhold.731.v1.` record the bank, equipment stages, decoded signal, survey clock, counts and an ordered edit log. An equipment key holds the stage reached, so a purchase from an older save reads as stage one. A survey begun before the clock existed is marked untimed and shows no time. The best time and the mute setting sit outside the slot. Each story beat and conversation has a flag, set as its last line starts. A survey dug before the story existed marks the introductions it has outgrown and gets a short recap. A cut stores the row-major index. A relay adds one map area to that index. Replay applies up to 24 edits per tick before accepting input. The scene always holds Survey 731. `underhold.survey` names a later one, and [Claim](scripts/claim.decay) lays its ground over the scene before any cut is replayed. That number only changes when the slot is cleared, so an edit log never meets other ground. Preserve the geometry and tile IDs of every shipped claim: changing a shape or its seed in [the claim generator](tools/claims.py) breaks saves in progress there.
- There are four fixed claims, three geological regions, a staged workshop, a surface-fed power grid, three restorable buildings, eight people and one pursuer. To add a claim, give it a shape in `tools/claims.py`, a face in `tools/cast.py`, a voice in `tools/scene.py` and its lines in `scripts/elsewhere.decay`. Lifts and a way to choose a claim directly remain future work. The complete public demo is a later milestone.

## Visibility

The first row starts exposed to daylight. A second, dimmer row fades into darkness. The rig queues newly excavated cells and flood-fills connected air, processing up to six cells per tick. Directional masks combine contributions from the four faces of a cell. Sealed chambers cannot illuminate the ground around them. The mask is derived from the cut log on load. Its state never needs a separate save.

## Character animation

Run `python tools/preview.py Miner.html` and open the generated file to review the 19 named character clips, including the future movement poses. See [Miner motion](ART.md#miner-motion) for playback and integration details.

## Surface grid

**C** toggles cable laying. Turn it on at the station and descend, or start at an isolated relay and wire back to the surface. The first eight metres are free. Continuing past the end of the reel buys another eight metres for two banked alloy. Crossing installed cable costs nothing. Copper branches connect across shared edges. A red minus marks an isolated segment and a cyan plus marks power.

**B** underground spends six alloy on a relay. Red brackets indicate an isolated relay. Mint brackets and a pool of light mean the relay can restore air and drill charge. Rescue leaves infrastructure intact. Existing saves keep all their purchases and relays, which now need a surface connection.

The Cable script owns a separate sparse installation log and the bus tilemap. The low four bits select a directional mask. The next bit marks power. A bounded queue propagates power from the apron as segments are added, including on reload. Connectivity is derived and never serialized. This relies on cables being permanent. Cutting the grid turns every conductor cold in one pass, and restoring it feeds the top row back through the same queue.

## Refining and equipment

Open the station workshop with **E**. Use **1–5** to install a tank, carbide bit, scrubber, rack or flux cell. Select **E** again to return.

Each row has further stages, and the panel always shows the next one. Tanks, racks and flux cells go to stage III. The bit goes on to a diamond edge that cuts a third faster, and the scrubber to a rift lining that halves the extra heat drain. Late stages are priced for deep ore: the whole workshop comes to 255 alloy, 15 quartz and 9 crystals.

The **B** shortcut still buys the first tank. Quartz and violet crystal give one component each in addition to their alloy yield. These components stay in the hold until extraction. Hold **E** while passing through a powered relay to send minerals to the station before risking a deeper run. The signal must still reach the surface in person.

The workshop owns the price list and persistent component balances. The rig keeps loose minerals separate, so rescue discards them without rolling back purchases, cable, or uplink deliveries.

## Choosing a route

West of the station, a winding fault marked with pale mint cracks can be drilled without battery charge. Gold glints mark double-yield deposits. A rich vein still fits one cargo slot. Rich ore becomes common below the Violet Fault, but at 31 m the thermal rift doubles air consumption. From 39 m it triples. The oxygen clock estimates time at the current rate. A live cable supplies cooling on its own tile, even without a relay. Only a connected relay actually refills the suit.

The geology layer is generated independently from the original survey. Cutting a tile clears both its collider and its deposit markings. Restoring a cut clears the markings again. This keeps existing saved tunnels aligned.

## The missing survey crew

Press **J** at the station for the locations of three silent recorders. Run a live cable through each instrument. You can even lay a branch offline and connect it later. Listen for three knocks when a recording reaches the station. The first site pays eight metres of cable, the second a quartz component, and the last a crystal component. Rescue cannot undo a transmission. Bring the signal home as well, then talk to whoever is keeping the station.

Once the survey is closed, the log also records your dives, rescues and time below ground, next to your best time. Press **N** there to go on to the next survey, and again to confirm. That erases everything built in the current one and keeps only the best times. On a phone, tap the last line of the log twice.

Recorder IDs stay fixed across saves. Only the three receipt flags and the rewards are stored. On a change in live cable count, each silent site checks its own grid cell for power. The field log shares the workshop panel and locks out purchases until closed.

## Regression routes

`tests/play.sh` plays several runs at once, one per processor. Set `JOBS=1` to run them in sequence. The signal, echo and overstayed runs pin the difficulty of the climb: they differ only in how long the miner waits at 40 m. Adjust them together if you change the pace in `scripts/echo.decay` or the climb speeds in `scripts/geology.decay`.

`tests/claims.py` loads every claim in the engine, twice, and compares each tile layer with what ships. The unit tests tie that data to the generator, and check that each claim can pay for the whole workshop and that its recorders and signal stand in open air on solid rock.

Browser tests hear Odell out before they start. In a play run, `key:T` twice per line does the same, and holding other keys works while he talks.

The campaign uses ordinary movement and shop inputs from a fresh world, and ends with the story's last page. It crosses the starting shaft after rescue, visits all three recorders, installs carbide and a flux cell, returns the signal, then has the grid cut and leads the echo up. The station apron sits 0.02 m above rock so that walking across a cut clears the character controller's collision margin. Keep the rig spawn and rescue heights aligned with it.
