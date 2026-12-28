# nano-bot — Requirements & Roadmap

**Revision:** 2 (supersedes the original port-era requirements)
**Status legend:** ✅ implemented · 🟡 partial · ⬜ planned · ❓ needs a design decision

## 1. Overview

nano-bot is a turn-based AI programming competition set inside a
simulated human body. Participants write a Python strategy file that
commands a fleet of nanobots across a grid of living tissue: collecting
AZN (the energy molecule), claiming **Habitas Points**, and outscoring
an opponent over up to 1500 turns. The platform includes a headless
simulation engine, a visual match/replay window, a round-robin
tournament runner, and a visual map editor.

The product vision is a competition that is **fun to play and fun to
watch**: strategies should win through map reading, economy, timing,
and risk-taking — not by exploiting a dominant mechanic — and a
spectator should be able to follow the story of a match from the replay
alone.

## 2. Goals

| # | Goal | Status |
|---|---|---|
| G1 | Participants submit a single Python strategy file — no engine knowledge required. | ✅ |
| G2 | Two or more strategies battle simultaneously on the same map. | ✅ (2 via UI, up to 4 via CLI) |
| G3 | The simulation runs headlessly for fast batch evaluation. | ✅ |
| G4 | A visual match window lets anyone watch a replay step by step — and re-run with different maps/strategies without leaving it. | ✅ |
| G5 | Tournament mode ranks all submitted strategies on a leaderboard. | ✅ |
| G6 | Every bot type and mechanic is genuinely useful somewhere — no dead stats, no strictly-dominant strategy. | ✅ (fog makes Scan real; LOS makes walls real; hazards make defense/escorts real) |

## 3. Scope

**In scope:** grid map engine (density, bloodstreams, bone), 8 nanobot
types, turn-based simulation ≤1500 turns, Python strategy API, 2D
visual playback with match setup, scoring, round-robin tournaments,
JSON match/map formats, visual map editor.

**Out of scope:** 3D visualization, networked multiplayer, a strategy
IDE, full script sandboxing (strategy authors are trusted — a strategy
is imported as ordinary Python), mobile/web export.

## 4. Functional Requirements

### 4.1 Map System

| ID | Requirement | Status |
|---|---|---|
| MAP-01 | The map is a 2D grid. Each map JSON declares its own width/height (shipped maps: 50×50 and 60×60; recommended max 200×200). Non-positive dimensions are rejected at load. | ✅ |
| MAP-02 | Each cell has a tissue **density**: Low (move cost 2), Medium (3), High (4), or Bone (impassable). | ✅ |
| MAP-03 | Cells may carry a directional **bloodstream** (N/S/E/W). Moving with the stream: −2 cost; against: +2; minimum cost always 1. | ✅ |
| MAP-04 | Maps are external JSON files; new maps require no engine changes. | ✅ |
| MAP-05 | Maps declare **Habitas Points** (scoring objectives), **AZN nodes** (position + finite quantity), a per-map **starting AZN budget**, and optional **white-cell hazards** (patrol path, HP, damage, contact range, speed). | ✅ |
| MAP-06 | Maps declare one rectangular **injection zone per player**. A player spawns inside their zone; if the requested or default cell is impassable, the engine picks a random passable cell in the zone (seeded RNG — reproducible). | ✅ |
| MAP-07 | The platform ships with **pre-built maps of distinct character**: Bone Maze (50×50 labyrinth, arteries, patrols), Heart Chambers (60×60 chambered heart with a one-way bloodstream circuit, valve chokepoints, a contested central chamber, and patrols riding the flow) and Marrow Junction; v0.0.39 adds five test maps with 180° rotational symmetry, each aimed at one skill — Spinal Canal (lanes and chokepoints), Lymph Node (expansion), Immune Storm (hazards), Circulation (streams) and Starved Marrow (scarcity, early contact). Each was played by every shipped strategy against every other from both sides before shipping: no errors, and side balance within a few games. v0.0.42 made Marrow Junction and Lymph Node exactly 180° symmetric (a mirrored node and centre point, twin patrols). *Revision 3 (v0.0.16): Simple Tissue and Vascular Network were cut as the weakest maps — quality over count; the earlier "at least 3" target is dropped.* | ✅ |
| MAP-09 | **Map scripts** (v0.0.52): every shipped map carries a `script` (title, story, beats) naming the challenge it is built around, shown on the New match screen. Each beat has a machine check (`beats`, `wins_some`, `wins_few`, `not_only_combat`, `holds`, `finds`, `misses`, `coverage`). `tools/check_maps.py` plays reference probes (economy, scout, hauler, turtle: the starter with different knobs; raider: `example_combat`) against each other on every map, all pairings, both sides, six seeds, and fails if any beat doesn't hold. All eight maps were redesigned until every beat passes. Fairness (every map an exact 180° mirror; a lone middle item equidistant from both bases) is a test. | ✅ |
| MAP-08 | The map editor can author everything a map JSON can express: terrain, streams, habitas, AZN (with quantities), per-player injection zones, **white-cell patrols** (waypoint-by-waypoint tool with speed keys and live preview), the **starting AZN budget**, and **new maps at any size** (10–200 per side). Save validates passability of every objective/waypoint and derives the display name from the filename. Full undo/**redo** (Ctrl+Z / Ctrl+Y). | ✅ (v0.0.19; redo v0.0.20) |

### 4.2 Nanobot Types

Stats live in `data/bot_types.json` (NFR-02). All 8 types are
implemented and verified by example strategies that exercise them.

| ID | Type | Requirement | Status |
|---|---|---|---|
| BOT-01 | **NanoAI** | One per player, spawns free, cannot be rebuilt. HP 20, Scan 5. The only bot that can `build()`. If it dies, that player can issue no further actions (in-flight movement completes). | ✅ |
| BOT-02 | **NanoExplorer** | 15 AZN. HP 20, Scan 30. Ignores density cost (pays minimum move cost; Bone still impassable; streams still apply). | ✅ |
| BOT-03 | **NanoCollector** | 20 AZN. HP 50, capacity 20, transfer 5/turn. The only attacker: damage 1–5, range 12 (Euclidean). | ✅ |
| BOT-04 | **NanoContainer** | 25 AZN. HP 60, capacity 60, transfer 5/turn. Cannot attack. Can receive and relay AZN (collector → container → needle). | ✅ |
| BOT-05 | **NanoNeedle** | 40 AZN. HP 150, capacity 100. Stationary once built. Placed on a Habitas Point it scores per §4.5. | ✅ |
| BOT-06 | **NanoIPCreator** | 30 AZN. HP 20, Scan 30. `open_ip()` registers its current cell as a **permanent new injection point** for its owner (bank AZN there). Auto-destructs after 500 turns; the point survives it. | ✅ |
| BOT-07 | **NanoBlocker** | 20 AZN. HP 90. Enemy bots crossing its cell pay +6 turns (density-immune bots exempt). | ✅ |
| BOT-08 | **NanoWall** | 25 AZN. HP 100. Impassable to enemies. Auto-destructs after 50 turns. | ✅ |
| BOT-09 | Players start with only their NanoAI; everything else is built at Manhattan-distance 1 from it, on a passable cell, paying the type's cost from the bank. | ✅ |
| BOT-10 | Transfers can target **any friendly bot with storage capacity** (needle or container), or the player's bank when standing in one of their injection zones. Rate-limited per the giver's transfer stat; capped by the receiver's free capacity. | ✅ |

### 4.3 Strategy API

| ID | Requirement | Status |
|---|---|---|
| STR-01 | A strategy is one `.py` file defining exactly one `NanoStrategy` subclass. Multiple candidate classes in one file fail loudly at load (no silent guessing). | ✅ |
| STR-02 | Exactly two overrides: `choose_injection_point(map_info)` (once, pre-match) and `what_to_do_next(map_info, my_bots)` (once per turn). | ✅ |
| STR-03 | `map_info` exposes read-only: cell grid (`get_cell`), habitas points, AZN nodes, turn number, own bank — plus `visible_enemies` and `hazards`, both limited to what lies within some friendly bot's scan radius (Euclidean, floor 2). Static map knowledge is never fogged, except hidden items (GAME-06). | ✅ |
| STR-04 | `my_bots` is a list of `BotProxy` objects: type, position `(x, y)` tuple, hp/max_hp, azn, is_alive/is_moving/has_path, plus action methods (`move_to`, `collect_from`, `transfer_to`, `defend`, `build`, `open_ip`, `stop`, `self_destruct`). Last queued action per bot per turn wins. | ✅ |
| STR-05 | `what_to_do_next` has a **50 ms** wall-clock budget; exceeding it (or raising) forfeits that turn — it never crashes the match. The forfeit is recorded in the replay (`strategy_error` / `strategy_timeout` events) and narrated in the match window's play-by-play panel, not just printed to the console. | ✅ |
| STR-06 | Strategies load from `strategies/`; any `.py` file there is a candidate. Load errors mark the entry DQ in tournaments rather than crashing. | ✅ |
| STR-07 | The shipped example strategies form a learning path: a minimal scorer, a full economic loop, one focused demo per remaining mechanic (explorer, container relay, defense, combat, injection points), and one all-mechanics strategy. **Every shipped strategy scores points in normal play** (only losing its needle to combat can zero it). | ✅ |
| STR-09 | **Starter strategy** (v0.0.52): `strategies/starter.py` is the recommended starting point. It uses all 8 bot types, explains every input it reads and every bot it runs in plain words, and pulls its choices out as knobs at the top (shopping list, `NODE_MINIMUM`, `SCOUTING`, `BRAVERY`…). It beats every shipped example in most matches (93% over the 8 maps). `nanobot.tournament.probes.starter_with(**knobs)` loads a copy with knobs changed, which is how the map checker's probes are made. | ✅ |
| STR-08 | **VS Code kit** (v0.0.46): the strategy API is typed and documented in code (`nanobot.api.types`: `Position`, `BotType`, `BuildableType`, `EnemyInfo`, `HazardInfo`, `NoteColor`, `BUILD_COST` from the bot registry), so Pylance completes `bot.` / `map_info.`, shows docs on hover and flags misspelt bot types, keys and colours. `.vscode/` ships interpreter settings, recommended extensions, F5 configs (game with Live on, or headless) with the turn time limit off while debugging (`NANOBOT_NO_TIMEOUT=1`), tasks and `nb*` snippets. `main.py --play FILE [--vs FILE] [--map FILE] [--seed N]` opens a match on a strategy with Live on. The bundled examples and `nanobot/api` type-check clean under Pyright basic. | ✅ |

### 4.4 Simulation Engine

| ID | Requirement | Status |
|---|---|---|
| SIM-01 | A match runs at most **1500 turns**. | ✅ |
| SIM-02 | Per-turn phase order: (1) timers tick, (2) movement advances, (3) hazards move & attack, (4) strategies are called, (5) queued actions execute, (6) attacks resolve, (7) auto-destructs fire, (8) NanoAI deaths are registered, (9) needles burn AZN and nodes regrow (SCO-06), (10) this turn's points are computed from live state and added to each match total. | ✅ |
| SIM-03 | Pathfinding is cost-aware A* over directed edges (density + stream modifiers, and the mover's density immunity), not hop-count. | ✅ |
| SIM-04 | Attack range uses Euclidean distance; damage is `randint(1, max_damage)` from the match RNG. Attacks additionally require line of sight (GAME-03): Bone and alive NanoWalls on the segment block the shot (`attack_blocked` event). Collectors can also shoot white cells. | ✅ |
| SIM-05 | Headless mode completes a 1500-turn match on shipped maps in well under 5 s. | ✅ (~0.1 s typical) |
| SIM-06/07 | Every turn's full state is recorded and exported as a JSON replay (`replays/*.json`). | ✅ |
| SIM-08 | 2–4 players per match. UI runs 1v1; the headless CLI accepts up to 4 (`--strategy_a..d`). | 🟡 |
| SIM-09 | The match ends at turn 1500 or as soon as at most one player has living bots. | ✅ |

### 4.5 Scoring

| ID | Requirement | Status |
|---|---|---|
| SCO-01 | Needle on a Habitas Point with 0 AZN: **5 pts/turn-recomputed**. | ✅ |
| SCO-02 | Needle with AZN: **20 + 2 × AZN stored**. The per-turn rate is recomputed from live state every turn — a destroyed needle's contribution vanishes immediately. | ✅ |
| SCO-03 | Optional per-map bonus objective: `bonus_hold_all` — extra points per turn while **one player holds every Habitas Point** (0/absent = off). Stateless like all scoring (lose a point, lose the bonus the same turn); exposed to strategies as `map_info.bonus_hold_all`; authorable in the editor's Map Settings; the HUD names the prize and who's collecting it. Shipped live on Heart Chambers (+50). *Revision 5 (v0.0.21): implemented per the user's "per map" decision — the hold-all form is the requirement's own example; further objective types wait until a map design needs one.* | ✅ |
| SCO-04 | If only one player has bots left, that player wins (v0.0.43). Otherwise the highest **match total** (per-turn points summed over every turn, v0.0.42) wins. Ties break by: (1) bots alive, (2) AZN banked, (3) lowest player number. ("Turns elapsed" was dropped — it is not a per-player value and can never discriminate.) | ✅ |
| SCO-05 | Final and per-turn scores are in the replay JSON (frame `scores` = running totals, `rates` = this turn's points). | ✅ |
| SCO-06 | **Living body** (v0.0.42): a fed needle burns 1 AZN every `dose_every` turns and each AZN node regrows 1 every `regrow_every` turns up to its start (per map, default 10/10, 0 = off; Starved Marrow regrows every 25). | ✅ |
| SCO-07 | **Fair sides** (v0.0.42): the fallback start cell is the zone cell nearest the map centre, and which player resolves first in a turn is drawn from the match seed. | ✅ |

### 4.6 Visual Match Window & Playback

| ID | Requirement | Status |
|---|---|---|
| VIS-01 | The match window renders a replay as an animated top-down scene drawn procedurally in a "bioluminescent tissue" style (`nanobot/ui/playback/arena.py`): dark living tissue, ivory bone, flowing bloodstream; the map editor uses the same terrain. | ✅ |
| VIS-02 | Terrain densities blend softly into each other with per-density texture (loose cells / packed cells / fibres); bone is rounded with a drop shadow; bloodstream cells show drifting red blood cells moving in the stream direction plus faint chevrons that read even when paused. | ✅ |
| VIS-03 | Bots are team-coloured glowing glyphs with one distinct shape per type (hexagon commander, arrow explorer, clawed collector, capsule container, spike needle, ring+cross IP creator, octagon blocker, crossed wall). Carriers show a cargo arc, hurt bots a health bar, mobile bots a short trail. Bots glide between cells instead of jumping. | ✅ |
| VIS-04 | Controls: play/pause (Space), step ±1 (←/→), Home/End, speed chips ¼×–16× (also ↑/↓, +/−), a timeline you can click or drag that marks lead changes, kills, builds and strategy crashes, wheel zoom anchored at the cursor, drag to pan, F fits, C follows the selected bot, Tab hides the side panel. | ✅ |
| VIS-05 | HUD: a scoreboard (both strategies, scores, a tug-of-war bar, turn) and a side panel with each swarm's live bot counts by type, a score-race graph, a clickable play-by-play feed and a bot inspector (type, owner, description, HP and AZN bars). | ✅ |
| VIS-06 | Habitas Points are rotating beacons: gold when neutral, the owner's colour with broadcast pulses when claimed; points earned float up over the beacon as "+N". | ✅ |
| VIS-07 | **Match setup lives in the match window** as a "New match" card: map (with a thumbnail), Cyan strategy and Amber strategy cards that open real file browsers, Swap, a seed lock and Start match (Enter), simulating on a background thread. Last choices are restored from `.nanobot_prefs.json`; on a first run a shipped matchup is pre-filled. A result card at the end offers Rematch (R), Watch again and New match (N). | ✅ |
| VIS-08 | Event effects play when a turn is reached: shot tracers, impact sparks, build rings, energy motes flying from node to bot and bot to bot, explosions with a small screen shake, white-cell bursts. Minor effects are skipped at 8× and above. | ✅ |

### 4.7 Tournament Mode

| ID | Requirement | Status |
|---|---|---|
| TRN-01 | Round-robin over a **user-chosen field of competitors** (added via a file browser, one at a time or several per visit with multi-select; removable per row; long fields scroll) on a **user-chosen set of maps** ("Maps..." multi-select; default: every shipped map). *Revision 4 (v0.0.17): replaces "everything in strategies/"; maps became selectable in v0.0.20.* | ✅ |
| TRN-02/03 | Results accumulate into a leaderboard (W/L/D, points), shown in-app and exported to `tournament_results.json`; every match's replay is saved. | ✅ |
| TRN-04 | DQ'd strategies (load error, timeout) appear on the leaderboard as DQ, never silently skipped. One failed match cannot kill the run. | ✅ |
| TRN-05 | A dedicated summary view highlights the top finishers. | ✅ (v0.0.39: a podium for the top three; standings render live while the tournament runs, and it can be re-run without restarting the app) |
| TRN-06 | **Both sides** (v0.0.39): optionally play every pairing twice with sides swapped, same map and seed, so neither strategy is favoured by its starting zone. Also `run_tournament.py --both-sides`. | ✅ |
| TRN-07 | **Following a run** (v0.0.39): the match being played, standings with recent form, a head-to-head table and a results feed; any result opens its replay, and the match screen's Menu button returns to the tournament. Leaving doesn't stop a run; Stop does. The field, arenas and both-sides choice are remembered. | ✅ |

### 4.8 The Lab (v0.0.40)

| ID | Requirement | Status |
|---|---|---|
| LAB-01 | **Strategy notes**: `bot.say(text)` (32 chars), `NanoStrategy.mark(cell, label, color)` and `line(a, b, color)` (64 of each per turn, labels 24 chars, a fixed colour set) are recorded per frame in the replay and drawn over the arena for one side at a time (D). Notes never change the outcome of a match. | ✅ |
| LAB-02 | **Crash reports**: load errors and exceptions record the first error per side (turn, message, line, traceback trimmed to the strategy's own file, count of lost turns); timeouts are counted. Both are saved in the replay and shown as a crash card with Go to that turn and a traceback view with Open in editor. | ✅ |
| LAB-03 | **Live rerun** (L): saving either strategy or the map replays the match on the same seed and returns to the turn being watched. | ✅ |
| LAB-04 | **Test bench** (B, `run_bench.py`): one strategy against every other strategy on every map from both sides, in parallel worker processes, results shown in a grid as they arrive with the win rate; any result can be watched. | ✅ |

### 4.9 The Academy (v0.0.41)

| ID | Requirement | Status |
|---|---|---|
| ACA-01 | **Missions**: eleven in-game missions, each teaching one programming idea (method calls, lists and state, if/else, loops and functions, state machines, many objects, filtering and min, reading hazards, exploring, reacting to enemies, a full match). Each has a story, the idea in plain words, a code example, a starter file, a small map drawn as text (`maps/academy/`), required goals and bonus goals, and progressive hints. | ✅ |
| ACA-02 | **Checked goals**: goals are checked on every frame (reach, visit, own points, store/deliver AZN, mark/line/say, destroy, survive; never-break goals like no losses or no failed builds; end-of-match goals like win). A mission run stops a few turns after every goal is settled. The same check runs on the saved replay, so goals tick off as you watch. Required goals pass (1 star); each bonus adds a star. | ✅ |
| ACA-03 | **Progress**: best stars, attempts and hints seen per mission are kept in the user's prefs. Missions unlock in order, and a locked one can still be started on purpose. The player's code lives in `academy/` (git-ignored), created from the starter the first time; "Start over" restores it after a confirmation. | ✅ |
| ACA-07 | **Code in the game** (v0.0.44): opening a mission runs nothing (v0.0.45: map and goals at turn 0, not graded, not counted) until Run; a mission shows the player's file in an editor next to the arena (syntax colours, line numbers, auto-indent, undo/redo, clipboard, Ctrl+/ comments). **Run** (Ctrl+Enter) checks it compiles, saves and plays it; a syntax error marks the line instead. A **Toolbox** lists the API and the file's helpers in plain words with live values for the selected bot; clicking an entry types it. **What your code did** shows, for the turn on screen, every bot's order, why an order failed, the `print()` output, and on a crash the line, a hint and the variables' values; the replay pauses at the crash. A file saved by another editor is reloaded when nothing typed would be lost. | ✅ |
| ACA-04 | **Plain-language error hints**: common Python mistakes (misspelt API names, positions passed as two numbers, None, empty lists, `=` vs `==`, missing colons, unclosed brackets, indentation, missing strategy class…) get a one-sentence hint saved with the error and shown on the crash card and traceback view. | ✅ |
| ACA-05 | **New strategy**: the New match card creates `strategies/my_strategy.py` (or `_2`, `_3`…) from a commented starter, makes it Cyan, opens it in the editor and turns Live on. | ✅ |
| ACA-06 | Every mission's starter loads without errors and doesn't pass; a reference solution in `tests/academy_solutions/` earns every star (checked by the tests). | ✅ |

## 5. Non-Functional Requirements

| ID | Requirement | Status |
|---|---|---|
| NFR-01 | Headless 1500-turn match ≤5 s on typical hardware. | ✅ |
| NFR-02 | Bot stats, maps, and (future) hazards are data files — no engine edits to tune them. | ✅ |
| NFR-03 | Runs anywhere Python 3.10+ and pygame-ce run (Linux/Windows/macOS); `run.sh` (Linux, macOS) and `run.bat` (Windows, v0.0.54) bootstrap a venv and pass options through, so the book and docs give one command per system. | ✅ |
| NFR-04 | A strategy error can never crash a match or tournament; it costs that player the turn (or a DQ) and is logged. | ✅ |
| NFR-05 | Same map + strategies + seed ⇒ identical match, including random spawn fallback and damage rolls. | ✅ |
| NFR-06 | A participant with basic Python can go from `cp example_strategy.py` to watching their own match in under 30 minutes using only the guide. | ✅ |

## 6. Gameplay & UX Review Findings (this revision)

Reviewed as a game, not just a port. What already works: the economy
loop (collect → deliver → score) is legible and rewarding; the match
window makes iteration fast (pick, restart, scrub); the art reads as a
place, not a grid; the 8 example strategies teach every mechanic.

What holds the fun back, in priority order:

1. **Nothing in the body fights back.** The theme promises a hostile
   immune system; today the only danger is the other player. Most
   matches are two parallel economies that barely interact. (→ GAME-02)
2. **Scan is a dead stat, scouting a dead role.** All enemies are
   always visible, so NanoExplorer's Scan 30 and the recon phase of a
   match don't exist. Hidden information is the cheapest source of
   drama and differing strategies. (→ GAME-01)
3. **Combat is a coin with one side.** A single attacking collector
   shuts out any economic strategy 14–0; walls/blockers stop movement
   but not ranged attacks, so there is no counterplay. Attackers should
   win fights, not delete the genre of non-fighting strategies. (→ GAME-03)
4. **Contested Habitas Points resolve silently and unfairly** — the
   later-built needle takes 100% of the score. (→ GAME-04)
5. **Watchability**: state changes (attacks, builds, deaths) happen with
   no visual event, and GUI matches always run seed 0, so a rematch
   with the same setup is move-for-move identical. (→ VIS-08, UX-04)

## 7. Roadmap Requirements (M6 "Make it a game", M7 "Polish")

| ID | Requirement | Status |
|---|---|---|
| GAME-01 | **Fog of war.** `visible_enemies` contains only enemies within any friendly bot's Scan radius (Euclidean, floor 2 so nothing is blind to an adjacent enemy). Habitas/AZN positions stay global; enemy bots must be scouted. Replays store ground truth; the viewer shows all. | ✅ |
| GAME-06 | **Hidden points and nodes** (v0.0.52). A map can mark Habitas Points and AZN nodes `"hidden": true`. A team only gets a hidden item in `map_info` once one of its bots has come within 5 cells (Euclidean) of it; it keeps knowing it for the rest of the match, and each team finds it separately. A `discovered` event is logged; the viewer draws unfound items as a dotted ring with a question mark. This gives scouting a job: before, every point and node was known from turn 1 and the Explorer could only spot enemies. | ✅ |
| GAME-02 | **Immune-system hazards.** Maps declare patrolling white-cell hazards (looping path, HP, contact damage, speed). They attack the nearest bot of either player in range; collectors can shoot them; walls block their movement; blockers slow them. Data-driven per NFR-02; shipped on both maps (Bone Maze, Heart Chambers). | ✅ |
| GAME-03 | **Combat counterplay.** Attacks require line of sight — Bone and alive NanoWalls (either player's) on the segment block the shot. Acceptance verified by test: a needle ringed by walls takes zero damage from a lone attacker. `example_defense` demonstrates the affordable form: a watchtower explorer spots raiders and the NanoAI drops a reactive wall on the firing line (builds resolve before attacks). | ✅ |
| GAME-04 | **Habitas exclusivity.** Building a NanoNeedle on a cell already holding an alive needle fails with a logged `habitas_occupied` event. First claim holds; the point reopens when the needle dies. | ✅ |
| GAME-05 | **Maps with real character**: Bone Maze — a 50×50 marrow labyrinth with stream arteries, pocketed objectives, and two white-cell patrols; joined in v0.0.16 by Heart Chambers (see MAP-07). Every objective on every shipped map verified reachable from both spawns with the real pathfinder before shipping. | ✅ |
| UX-01 | **Replay browser**: the match window's "Replays..." button lists **every** saved replay (tournament and headless runs included), newest first with age labels, scrollable, with a per-row [x] to delete old replays. A replay whose map file has since been deleted shows an explicit banner instead of silently rendering on blank terrain. | ✅ |
| UX-02 | **Map editor workspace** (v0.0.38): tool rail with one-key shortcuts, an inspector with each tool's options (tissue swatches, stream directions, Cyan/Amber zone owner, patrol speed, the selected element), map settings, a live "Ready to play?" checklist, themed Open/New/Save dialogs, and **▶ Test play** into the New match card. Markers are drawn with the match screen's own art. | ✅ |
| UX-03 | **Event VFX + an animated menu**: effects per VIS-08; the main menu has drifting blood cells, two swarms circling the title, one primary Play button (Enter) and Watch last match / Map editor / Tournament / Guide / Quit. | ✅ |
| UX-04 | **Seed control**: Rematch rolls a fresh random seed by default; the seed in use is displayed, and a lock toggle reruns the exact same match. The main menu's first match is random-seeded too. Replays store their seed, so any opened replay (tournament/headless included) can be rerun exactly. | ✅ |

## 8. Milestones

| Milestone | Status |
|---|---|
| M1 Core engine · M2 Strategy API · M3 Playback · M4 Tournament · M5 Map editor | ✅ Done (see `docs/versioning/`) |
| M6 **Make it a game** — GAME-01..05 (fog of war, hazards, combat counterplay, habitas exclusivity, third map) | ✅ Done (v0.0.14) |
| M7 **Polish & spectate** — UX-01..04 (v0.0.14); TRN-05 (v0.0.15); MAP-08 (v0.0.19); SCO-03 (v0.0.21) | ✅ Done — every planned milestone is complete |
