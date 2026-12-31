# Part IV — Dungeons (§29–40, incl. PAPI and Citizens)

## 29. Dungeon models and types

MythicDungeons supports several deployment models. The model determines instance identity, world lifecycle, and how you must write every location/state check. Choose it before building rooms.

### 29.1 Classic (per-run world)

Each run gets a fresh private copy of the map. This is the easiest model for isolation: world-level state is usually run-level state. The cost is world load/unload time and memory. Use it for a linear story dungeon.

### 29.2 Continuous (shared running instance)

Arriving players are sent into the first available running instance of a matching difficulty. Several parties can share one dungeon. You must not assume one party per world; use the instance/party API and test cross-party visibility.

### 29.3 Persistent (saved world)

One world is kept and saved; everyone plays in it, and blocks/variables persist after restart. This is good for a hub, a guild hall, or a persistent dungeon. It is bad for a per-run puzzle unless you reset state explicitly.

### 29.4 Procedural (generated rooms)

The dungeon is generated at play time from admin-built rooms and connectors. The layout is not authored per run; the room graph is. Functions live inside rooms, and some triggers/conditions are procedural-only. Use it for replayable layouts.

### 29.5 One-world (experimental)

Every instance is packed into one shared world. World name no longer identifies an instance; `isLocationInInstance` and the instance API are mandatory. Some mechanics (e.g., `roomdoor`) are documented as unreliable in this mode. Treat one-world as advanced.

### 29.6 Hybrid models

You can combine a persistent lobby with instanced play worlds, or a procedural layout with authored boss rooms. Each boundary needs a clear state owner. Do not let a persistent lobby variable leak into an instance.

### 29.7 Lobby

A lobby is a pre-run area where players gather/ready up. A dungeon with a lobby needs a Start Dungeon function; procedural dungeons force the lobby off. The lobby is not part of the timed run unless you design it to be.

### 29.8 Instance identity

Use the API’s instance object/UUID, not the world name. In one-world mode, many instances share a world; in continuous mode, a world can host multiple parties. A location is resolved to an instance with `isLocationInInstance`.

### 29.9 World naming

A classic instance may have a generated world name (dungeon + number). A procedural instance may use a shared world. Never hard-code a world name in a function or a plugin check unless the deployment model guarantees it.

### 29.10 Cooldowns

Dungeons can have access and loot cooldowns (timer/hourly/daily/weekly/monthly). A cooldown is per player (and possibly per difficulty). Test the reset boundary and the display placeholder. Do not implement a second cooldown in the plugin unless you need a different rule.

### 29.11 Access keys

A dungeon can require a key item. The key can be consumed on entry or checked. A key is an item identity, not a display name. Test a copied key, a key from another dungeon, and a key in a full inventory.

### 29.12 Requirements

Requirements can include party size, player level, permission, key, cost, and class. Enforce them at queue/entry, not only in the GUI. A player who bypasses the GUI with a command must still be checked.

### 29.13 Difficulties

A dungeon can have difficulty levels with their own generation config, time limit, lives, max players, and loot. Use a difficulty object, not a global variable. Test each difficulty’s overrides and the placeholder that displays them.

### 29.14 Lives

Lives can be per player, with a reviver function. A dead player may become a spectator. Test death, revive, disconnect, and out-of-lives. A life count is run state, not a permanent player stat.

### 29.15 Time limit

A time limit ends the run automatically. A boss bar can display it via a placeholder. Test the warning thresholds, the timeout cleanup, and a paused/edited instance. Do not rely on the client’s clock.

### 29.16 Party model

Choose the internal party system or a supported party plugin. The party is the group context for entry, rewards, and some targeters. Test leader changes, invites, kicks, and a solo player.

### 29.17 Rewards

Rewards can be given at finish, from a chest, or via a function. Decide whether they are per-player or per-party, and whether they are cooldown-gated. A reward granted twice is worse than a reward granted late.

### 29.18 Choosing a model

Linear story → classic. Replayable horde → continuous. Hub/guild → persistent. Replayable layout → procedural. Shared-world experiment → one-world only with a strong reason. Document the choice and its consequences.

### 29.19 Migration

Changing a dungeon’s type is a data migration, not a config toggle. Rooms, functions, world names, and saved variables may not transfer. Build a new dungeon and migrate players’ unlocks/rewards, rather than converting in place.

### 29.20 Model checklist

Type; lobby; instance identity; world naming; cooldowns; keys; requirements; difficulties; lives; time limit; party; rewards; one-world caveats; migration; docs.

---

## 30. Instance lifecycle and run state

A dungeon instance is a state machine with a world attached. The plugin owns the lifecycle; your content hooks into it. Know every transition and every cleanup path.

### 30.1 Creation

An instance is created when a player/party is queued and a slot is available (or force-initiated). Creation may be asynchronous; a successful request is not the same as “the player is inside”. Wait for the start event.

### 30.2 Load

The world/map is loaded or copied, functions are initialised, and the instance is marked loaded. A load failure should dispose the instance and notify the party. Do not assume the world is ready on the same tick.

### 30.3 Start

`Start Dungeon` (lobby) or the automatic start (no lobby/procedural) begins the run. The start event fires after players are teleported, lives seeded, and the timer computed. This is the correct place to initialise run state.

### 30.4 Player join

A player can join at the start, reconnect to a save point, or be added by an admin. Each path must seed the player’s run state (lives, class, inventory, checkpoint) exactly once. A reconnect must not reset the run.

### 30.5 Phases

A phase is a named state (`INTRO`, `MAXOR`, `STORM`, `GOLDOR`, `NECRON`, `COMPLETE`). Store it in the instance/plugin, not only in a mob’s variable. A phase transition must be idempotent and must clean up the previous phase’s tasks/entities.

### 30.6 Checkpoints

A checkpoint sets a respawn/save point. It can be used as a save point for a later run. Test the checkpoint before/after a phase transition, on a player who joins late, and after a restart.

### 30.7 Death and respawn

A death decrements lives, may set spectator, and may allow a revive. The respawn location is the checkpoint or the start. Do not let a dead player’s inventory/effects leak into the next life. Test the out-of-lives path.

### 30.8 Disconnect

A disconnect may start a grace-period tracker, keep the player’s slot, and allow a reconnect. The run must not end instantly for a transient disconnect unless that is the design. Persist the player’s run state before the grace period expires.

### 30.9 Finish

A finish grants rewards, marks completion, fires the finish event, and optionally ejects the player. The finish must be idempotent: a second finish call must not grant a second reward. Persist the completion before the eject.

### 30.10 Leave

A leave removes the player without completion. It can be voluntary or forced. Clean up the player’s session, menus, auras, and camera. A leave during a boss phase must not leave the boss in a broken state.

### 30.11 Timeout

A timeout ends the run like a failure. Cancel tasks, close menus, remove entities, and dispose the instance. Do not let a timed-out instance linger with players inside; the next run may reuse the world.

### 30.12 Dispose

Disposal unloads the world, deletes temporary files, and releases resources. `DungeonDisposeEvent` can be cancelled to delay disposal (e.g., while serializing). During shutdown, it may fire off the main thread. Clean up your listeners/tasks before disposal completes.

### 30.13 Lifecycle events

`DungeonStartEvent`, `DungeonEndEvent`, `PlayerStartDungeonEvent`, `PlayerFinishDungeonEvent`, `PlayerLeaveDungeonEvent`, `DungeonDisposeEvent`, `TriggerFireEvent`, `RoomTransitionEvent`, `RoomDoorChangeEvent`. Null-check `getInstance()`/`getDungeon()`; some constructors can produce nulls.

### 30.14 State hierarchy

```text
Dungeon definition
  Instance (uuid, world, difficulty, phase, timer)
    Participants (uuid -> lives, class, checkpoint, session)
    Rooms (room id -> cleared, doors, spawn handles)
    Encounters (boss id -> phase, health, tasks)
    Terminals (terminal id -> state, attempts, owner)
```

Never key a run only by world name. Use the instance UUID and, for rooms, the instance UUID + room ID.

### 30.15 Idempotency

Every transition must be safe to call twice: start, checkpoint, terminal complete, boss phase, finish, reward, dispose. Use a state check and a single transition point. A duplicate event is normal under lag/reconnect; it must not duplicate the effect.

### 30.16 Restart resume

Decide what happens on a server restart: resume the run, fail it, or mark it for cleanup. Persist the minimum state (instance ID, dungeon, phase, participants, completed terminals) and restore it on boot. A run that resumes with a missing world should fail closed.

### 30.17 Cleanup

Cancel tasks, remove entities, close menus, remove boss bars/holograms, restore doors/blocks, clear temporary listeners, and persist durable results. Cleanup must run for success, failure, timeout, leave, dispose, reload, and shutdown. Test each.

### 30.18 Diagnostics

Log instance ID, dungeon, phase, participants, and transition reason. A log line per terminal/phase is useful; a log line per tick is not. Include the event ID for duplicate detection.

### 30.19 Failure modes

World load failure, missing function, missing mob, missing room, player disconnect at start, double start, finish during dispose, reward during a rollback, one-world location ambiguity. Each needs a defined response, usually “fail the run cleanly and log”.

### 30.20 Lifecycle checklist

Create/load/start; join/reconnect; phase; checkpoint; death/respawn; disconnect; finish; leave; timeout; dispose; events; state hierarchy; idempotency; restart; cleanup; diagnostics; failure modes.

---

## 31. Dungeon functions

Functions are the dungeon’s action layer. They are similar to Mythic mechanics but scoped to an instance/room. Use typed functions over raw commands whenever one exists.

### 31.1 The function model

A function is placed at a location, attached to a trigger, and configured with options. It can target a player, a party, a room, or nobody. A function without a trigger gets `Dungeon Start` by default (with some exceptions). Read the target-type rules.

### 31.2 Start, finish, leave

`Start Dungeon` begins a lobby run; `Finish Dungeon` completes it (and optionally ejects); `Leave Dungeon` removes players without completion. These are lifecycle operations; call them once and let the instance state settle.

### 31.3 Checkpoint

`Respawn Checkpoint` sets the respawn/save point. It can be a save point for a later run. Test it before/after a phase and for a late joiner.

### 31.4 Signals

`Signal Sender` broadcasts a named signal to `Signal Receiver` triggers within a range. Signals are case-sensitive. Use them to decouple a terminal from a door: terminal -> signal -> door function. Do not create a signal loop.

### 31.5 Lives

`Lives Editor` adds/sets/multiplies lives; `Player Reviver` brings a player back. Lives require `PlayerLives` in the dungeon config; a change to 0 or below is ignored. Test the revive cap and the out-of-lives path.

### 31.6 Teleporters

`Teleporter` moves the target to a stored location. It always requires a target. Test a teleport into a wall, into lava, and across worlds. A teleport during a cinematic should be blocked or sequenced.

### 31.7 Messages, titles, boss bars

`Message Sender` (chat/action bar), `Title Sender`, and `Boss Bar` support color codes, PAPI, and `[dungeon_variable]` substitution. A boss bar can follow a variable/placeholder. Update on change; a per-tick bar refresh is wasteful.

### 31.8 Items and keys

`Item Dispenser` gives/drops an item; `Key Dispenser` gives a dungeon key to one player (or the party leader). A key can be tagged as a dungeon item and stripped on leave. Test a full inventory and a copied key.

### 31.9 Rewards

`Rewards`, `Random Rewards`, and `Loot Table Rewards` open/roll a reward inventory. They can grant EXP, apply cooldowns, and use a Mythic drop table. Decide per-player vs party and grant once per run.

### 31.10 Mob spawner

`Mob Spawner` spawns a vanilla/Mythic mob at the function location, with amount, delay, interval, direction, and level. Difficulty can scale amount/health/damage/level. Spawned mobs are forced persistent so kill counters work.

### 31.11 NPC spawner

`NPC Spawner` clones a Citizens NPC. It requires Citizens and is documented as experimental. Test the NPC identity, interaction, navigation, and cleanup. Do not make a core objective depend on an experimental path without a fallback.

### 31.12 Blocks and doors

`Block Editor` places/removes a block (including a Crucible `mythic:<id>`); `Door Controller` locks/unlocks a door and can auto open/close. A door lock is instance state; do not use a global block check.

### 31.13 Holograms and moving blocks

`Hologram` displays text; `Moving Block`/`Moving Block Cluster` animate blocks; `Pushable Block` lets players push a block. These are presentation/physics; test chunk reload, collision, and cleanup. A moving block that carries a player can trap them.

### 31.14 Room doors and tiles

`Room Door Controller` (procedural) opens/closes named room doors; `Place Tile` places a tile and its children. A room door is instance/room scoped. A tile placement is random; there is no undo outside a dungeon. Test both in the target mode.

### 31.15 Mythic bridges

`Mythic Skill` runs a Mythic skill from the function location; `Mythic Signal` sends a signal to nearby Mythic mobs (`~onSignal`). Use the skill bridge for presentation/effects, and the signal bridge for mob reactions. Do not put authoritative puzzle state only in a Mythic variable.

### 31.16 Meta functions

`Multi-Function`, `Function Repeater`, `Delayed Function`, `Function Randomizer`, `Function Sequencer`, and `Conditional Function` compose other functions. A sequencer is ordered; a randomizer picks one; a conditional branches. Avoid a 50-deep chain; it is hard to debug.

### 31.17 Variables

`Dungeon Variable` is instance-scoped; `Player Variable` is per player and can persist. Read them in messages with `[var]` and in Mythic with `<dungeon.var.X>`. Use a variable for a gate count or a phase flag; use the plugin for complex state.

### 31.18 Composition patterns

A good sequence: `Intro Title -> Sound -> Close Door -> Spawn Wave -> Signal`. A good gate: `Terminal Complete -> Signal -> Conditional Function -> Open Door`. A bad sequence: 30 command senders with no state. Use typed functions and a single owner for each transition.

### 31.19 Testing functions

Trigger each function manually, with a player/party/no target, with a missing location, with a full inventory, and after a reload. Test the target type (PLAYER/PARTY/ROOM/NONE). A function that works for one player but not a party is usually a target-type bug.

### 31.20 Function checklist

Type; trigger; target type; location; options; state; idempotency; cleanup; permissions; test with 1/2/5 players; reload; docs.

---

## 32. Dungeon triggers and conditions

Triggers listen; conditions gate. A trigger without a condition is a permission to fire on every matching event. A condition without a trigger is dead config. Build the pair together.

### 32.1 The trigger model

A trigger is placed at a location and attached to a function. It has common options (conditions, retrigger, delay, room limit) and type-specific options. A function saved without a trigger gets `Dungeon Start` by default in many cases.

### 32.2 Dungeon start

`Dungeon Start` fires when the run begins. Use it for the intro, the first wave, the timer bar, and the initial state. It has no delay button. It fires once per instance.

### 32.3 Signal receiver

`Signal Receiver` fires when a matching named signal arrives. Names are case-sensitive. `Wait For Conditions` rechecks conditions once per second until they pass. Use signals for decoupled terminal -> door logic.

### 32.4 Player detector

`Player Detector` fires when a player/number of players is within a box (distance defaults to 3, measured as a box). It checks every 10 ticks and counts survival/adventure players. `For Each Player` fires once per player. Use it for an entry ambush, not a precise checkpoint.

### 32.5 Block and click triggers

`Right-Click Block` fires on a click at the trigger block. `Block Detector` fires on place/break of a configured block. Both can cancel the interaction. Use them for levers, runes, and terminal casings. Validate the block identity, not the material alone.

### 32.6 Key item detector

`Key Item Detector` fires when a player uses a configured key, optionally only at the trigger block, with consume on/off. It supports Mythic items. Use it for a door/key puzzle. Test a copied key and a key used from the offhand.

### 32.7 Chat

`Chat Message` fires on a matching message, with exact/contains and case sensitivity. A matching message is blanked/cancelled. Use it for a password/command puzzle. Never log the password; rate-limit attempts.

### 32.8 Death counters

`Player Death Counter` and `Mob Death Counter` fire after N deaths. The mob counter can filter by mob ID and radius; the killer becomes the target. Use them for a “survive N waves” or “kill the boss adds” objective. Reset semantics depend on `Allow Retrigger`.

### 32.9 Redstone

`Redstone Receiver` fires on an unpowered -> powered edge. It has no player target. Use it for a physical lever/plate puzzle. Test the edge, not the level; a constant powered block does not refire.

### 32.10 Gates

`AND Gate` fires when all child triggers have fired since the last activation; `OR Gate` fires when any fires. They hold up to 54 triggers and inherit the retrigger setting. Use an AND gate for “all terminals complete”, an OR gate for “any player reached the exit”.

### 32.11 Room triggers

In procedural dungeons, `Room Enter/Leave`, `Room Door Open/Close` fire within the room. `Room Enter/Leave` can filter by cause (MOVE/TELEPORT/WORLD_CHANGE/QUIT/DEATH) and first-entry/emptied. Use them for room ambushes and clear checks.

### 32.12 Common conditions

Dungeon conditions include player counts, alive/dead, mob count, elapsed/time left, progress, started/finished, in-dungeon/named dungeon, spectating, party leader/size/proximity, difficulty/environment, finished-before/cooldown/lives/completed count, and room conditions (in room, same room, room type, mob in room, room cleared, room mob count, room players, door open, depth, total rooms).

### 32.13 Comparison operators

Threshold conditions use `>=`, `>`, `<=`, `<`, `==`, `!=` (aliases `gt`, `lt`, `eq`, `ne`, `=`, `<>`). Unrecognized operators fall back to `>=`. `dungeontimeleft` defaults to `<=`; most others default to `>=`. Test the exact default.

### 32.14 Placeholder conditions

`Placeholder Check` compares a PAPI placeholder on both sides. It is useful for a scoreboard/currency/level gate, but a placeholder is not a secure transaction. Recheck the underlying value in the plugin before granting a reward.

### 32.15 Mythic conditions

With both plugins installed, dungeon conditions can be used in Mythic skill conditions and targeter filters. Use `dungeonisstarted`, `inroom`, `roomcleared`, `partysize`, `playerlives`, and friends. They resolve the instance containing the checked entity; fail closed if none.

### 32.16 Retrigger and delay

`Allow Retrigger` decides whether a trigger can fire again. `Delay` waits N ticks after the trigger before the function runs. A retriggerable door trigger can flicker; a non-retriggerable terminal can never reset. Choose deliberately and test.

### 32.17 Room limit

`Limit to Room` (procedural) makes a trigger react only to events in its room. Without it, a signal/player detector may react to another room in the same instance. Use it for room-local objectives.

### 32.18 Debugging triggers

Add a `Message Sender` to the function to confirm it fired. Check the trigger’s block/location, conditions, target type, and retrigger. Use `/md` test commands where available. A trigger that never fires is usually a location/identity mismatch.

### 32.19 Pitfalls

Signal name case; a trigger with no function; a condition on the wrong entity; a player detector counting spectators; a mob death counter matching any mob; a room door name that matches no door; a key detector that consumes the wrong item.

### 32.20 Trigger checklist

Type; location; target; conditions; retrigger; delay; room limit; signal name; test with 1/2/5 players; reload; cleanup.

---
## 33. Dungeon rooms and connectors

A room is a authored piece of a procedural dungeon. A connector is the socket that lets two rooms join. The generator is only as good as the graph you give it.

### 33.1 The room concept

A room is a saved structure plus a YAML definition: bounds, connectors, weight, depth, occurrence, and functions. Rooms belong to one dungeon. There is no cross-dungeon room reference in the documented workflow.

### 33.2 Room files

Rooms live in the dungeon’s `rooms/` folder as a YAML file plus a structure file. The exact structure format is version-sensitive. The room’s origin and bounds must match the saved build; a mismatch produces floating or clipped geometry.

### 33.3 Connectors

A connector is placed at the edge of a room, faces outward, and defines how another room can attach. A room can have many connectors, including multiple on one side. Connectors are how you build branches, loops, and multi-floor layouts.

### 33.4 Sockets and sizes

Two connectors join when they face each other, have the same size, and have compatible sockets (unless one has no socket). A socket is a word you choose (`wall`, `door`, `stairs`). A size is the door width; for a wide door, place the connector on the left cell and set the size to the width.

### 33.5 Connector doors

A connector can have a door (a group of blocks) that is removed when a room attaches. This closes unused doorways and makes a generated wall look intentional. The entrance into a room is always left open; close other doors to block progression.

### 33.6 Allowed rooms

A connector can whitelist/blacklist which rooms may attach. Use it to keep a boss room from attaching to the starting corridor, or to force a themed room into a wing. A room with no valid connector path is unreachable.

### 33.7 Weight

A room’s weight raises/lowers its selection chance. A weight of 0 usually means “never as a random neighbour”; use it for a start/gatehouse. A very high weight makes the layout monotonous; test a large sample.

### 33.8 Depth

Depth is measured from the start room. Min/max depth rules decide where a room may appear. A boss room at depth 1 will appear too early; a rare room with a depth 10 minimum may never appear in a short dungeon.

### 33.9 Occurrence

Occurrence/min/max count limits how many times a room can generate. A unique boss room should have a max of 1. A corridor can have a high max. A room with a max of 0 is effectively disabled.

### 33.10 Rotation

Rooms generate in 0/90/180/270-degree rotations; there is no mirroring. A room with a directional mural or a one-way door will look wrong in some rotations. Either design for four-way symmetry or restrict the rotation.

### 33.11 Bounds

The room bounds define what is captured and replayed. Blocks, biomes, and builder-placed entities inside the bounds are saved; mobs are not. A bounds that is too small clips the build; too large captures neighbouring terrain.

### 33.12 The entrance rule

The entrance into a room is always left open. If you need a locked entrance, use a door controller/function rather than a connector door. This rule exists for consistency with room doors; design around it.

### 33.13 Functions inside rooms

In procedural dungeons, functions are stored inside rooms rather than a top-level `functions.yml`. A function must be placed in the room it belongs to. A function in the wrong room will fire in the wrong place or not at all.

### 33.14 Room types

Rooms can be start, end, or normal. The generator needs a start; an end is optional but useful for a boss/exit. A normal room with no connectors is a dead end; mark it as an end or give it a connector.

### 33.15 Start and end

The start room is the first placement. The end room should be reachable from the start through valid connectors. Test the shortest path and the longest path; a layout that can generate an unreachable end is a softlock.

### 33.16 Testing a room

Place the room manually, walk every connector, check the door alignment, rotate it, and run the generator 50 times. Count how often it appears and where. A room that looks good in isolation can break the graph.

### 33.17 Graph design

Start with one start, one corridor, one objective, one exit. Add branches only after the minimum graph generates reliably. Draw the graph on paper: rooms as nodes, connectors as edges, depth as a layer. A graph with no cycles is easier to reason about.

### 33.18 Pitfalls

Mismatched socket/size; a connector inside the room; a room with one connector in the middle of a path; a boss room at depth 1; a unique room with max 3; a rotated one-way door; functions in the wrong room.

### 33.19 Checklist

Bounds; structure; connectors; sockets; sizes; doors; allowed rooms; weight; depth; occurrence; rotation; start/end; functions; 50-run test; graph review.

### 33.20 A minimal graph

```text
Start (2 connectors)
  -> Corridor A (2 connectors)
     -> Objective Room (1 connector, depth 2)
     -> Corridor B (2 connectors)
        -> Boss Room (1 connector, depth 3, max 1)
```

Every room has a valid path; the boss is unique and reachable; the objective is not the start. This is the smallest graph worth testing.

---

## 34. Procedural generation

Procedural dungeons generate a layout from rooms at play time. The feature is version-sensitive (2.0+) and has restrictions that do not apply to classic dungeons.

### 34.1 The procedural model

The dungeon is a graph of rooms, not a single authored map. The generator selects rooms, attaches connectors, rotates them, and places them in a world. Functions live inside rooms. The result is different each run, within the rules you set.

### 34.2 Creating a procedural dungeon

The documented command is `/md create <name> procedural` (2.0+). Build/configure rooms in the editor. A procedural dungeon cannot use a lobby; it is force-disabled. Confirm the command and feature in your build.

### 34.3 `generation.yml`

The dungeon’s `generation.yml` controls layout mode, room counts, surrounding block, and layout options. A difficulty can point at its own generation config via `Difficulty.Levels.<NAME>.GenerationConfig`. Keep a default and a per-difficulty variant if needed.

### 34.4 Layout modes

Documented modes include branching and “Minecrafty” (Stronghold-like). Branching builds a trunk and sprouts branches; Minecrafty tries a room at every connector with a chance. Choose the mode that matches the pacing: linear story vs chaotic exploration.

### 34.5 Branching

A branch is a linear series of rooms. The trunk is the primary branch; extra branches sprout from unused connectors. You can configure how many branches, how many rooms per branch, and which rooms a branch may use. A branch that is too long makes the dungeon feel padded.

### 34.6 Minecrafty

Minecrafty generation tries a room at every connector with a configurable chance (default 50%). It is chaotic and easy to get lost in. Use it for an ancient ruin, not for a tightly paced boss gauntlet.

### 34.7 Straightness

Straightness (0–1) biases a branch toward a straight line. At 1.0, the generator tries to go straight until it hits a room with no straight connector. Use a high value for a corridor-heavy facility, a low value for a cave.

### 34.8 Room count

Set a minimum and maximum number of rooms. A minimum that is too high can fail to generate; a maximum that is too low truncates the graph. Test the minimum with the smallest allowed room pool.

### 34.9 Surrounding block

The surrounding block fills the space around rooms and closes unused connectors. It must be a valid material; an invalid value warns and falls back to stone. Use a block that matches the dungeon’s aesthetic (deepslate, blackstone, water for an underwater facility).

### 34.10 Chunk generator fill

`General.ChunkGenerator` can fill the world around rooms with a material (`mythicdungeons:block.WATER`). Keep the surrounding block solid when the fill is a liquid, so the shell seals unused connectors. This setting also applies in edit mode.

### 34.11 Timeout

Generation runs off the main thread and is bounded by `Generator.Timeout` (seconds, default 5) in the plugin config. A complex graph can time out and fail. Keep rooms compact and test large layouts under load.

### 34.12 Build height

A finished layout is shifted vertically to fit the world’s build height. A layout taller than the build range is discarded and retried. A multi-floor dungeon with a huge vertical span can fail repeatedly.

### 34.13 Function restrictions

Functions are stored inside rooms. A procedural dungeon does not use a top-level `functions.yml` the same way. A function that must run at the start belongs in the start room. Test the function after generation, not only in the editor.

### 34.14 Lobby restriction

Procedural dungeons force the lobby off. The run starts when the instance loads (one tick after). Do not design a ready-check/lobby flow for a procedural dungeon; use a separate hub/lobby dungeon if needed.

### 34.15 One-world

Procedural dungeons can run under one-world mode, but some mechanics (notably `roomdoor`) are documented as unreliable there. Use the instance/room API and the room door function; test the exact mode.

### 34.16 Performance

Generation is off-thread but not free. Large room pools, many connectors, and heavy block entities increase time. Pre-generate/test with the maximum room count. A timeout is a failed run, not a warning.

### 34.17 Testing

Generate 50–100 layouts at the minimum and maximum room counts. Check connectivity, start/end reachability, door alignment, function placement, and timeouts. Log the seed/layout if the generator exposes one.

### 34.18 Failure modes

No valid connector; room pool exhausted; timeout; layout taller than the world; unreachable end; a room with no connectors chosen as start; a function in a room that never generates. Each should fail the run cleanly, not trap players.

### 34.19 Pitfalls

Too few rooms; one-connector rooms in the middle; a boss room in the pool at every depth; a liquid fill without a solid shell; a function outside a room; expecting a lobby; relying on `roomdoor` in one-world.

### 34.20 Checklist

Version 2.0+; rooms; connectors; generation mode; room counts; surrounding block; fill; timeout; build height; functions in rooms; no lobby; one-world caveat; 50-run test; failure handling.

---

## 35. Hierarchical tiles (2.2+)

Tiles are saved pieces of a build that can place other tiles next to and inside themselves. They are a different system from room connectors. Use tiles for modular walls, castles, decor, and nested shrines.

### 35.1 The tile concept

A tile is a saved box of blocks/entities plus connectors, anchors, tier, weight, tags, limits, and rotation. Placing one tile can grow a wall, a castle, or a whole map. Every placement is random within the rules.

### 35.2 Tile files

Tiles live in `plugins/MythicDungeons/tiles/`. A tile is `<name>.tile` plus `<name>.tilevol`. A folder is a pack; a tile in a pack is `pack:name` (e.g., `castle:tower`). A plain name checks the pack first, then the main folder.

### 35.3 Packs

Use packs to group a themed set (`f7:`, `hb:`, `jj:`). A pack can reference its own tiles by plain name. A tile saved in-game is usable immediately; copied files need `/md reload`.

### 35.4 Tiers

From big to small: `MAP`, `COMPOUND`, `STRUCTURE`, `ROOM`, `DECOR`, `ITEM`. Connectors join same-tier tiles; anchors place lower-tier tiles; same-tier tiles cannot overlap; different tiers can overlap; bigger tiers place first; `ITEM` has no connectors.

### 35.5 Connectors

A connector joins a neighbour of the same tier, edge to edge. It sits on a block at the edge and faces out. The neighbour is rotated/moved until its connector touches. Two connectors join when they face each other and have the same size/socket.

### 35.6 Sockets and sizes

A socket is a word (`wall`, `door`). A size is the door width. Matching connectors with different sockets do not join. A connector with no socket can join anything of the same tier/size. Use sockets to prevent a wall from joining a gate.

### 35.7 Anchors

An anchor places a child tile of a lower tier at a fixed spot. It has a pool, a count, and a rotation. The child’s north-west bottom corner lands on the anchor. An anchor can sit outside the tile’s box.

### 35.8 Pools

A pool can be a list of tile names, `#tag` for every tile with a tag, or `pack:#tag`. An empty pool picks any tile of that tier from the pack. Use tags for “any wall” and explicit names for a unique keep.

### 35.9 Counts

An anchor’s count can be `1`, `0-1`, or `1-3`. A count of 0 disables the anchor. A high count with a small pool repeats the same child; use weight/tags to vary it.

### 35.10 Rotation

An anchor’s rotation adds to the tile’s rotation. A connector is turned as needed. A 90-degree rotation is counter-clockwise from above. Test a directional child in all four rotations.

### 35.11 Max count and depth

A tile can have a max count per placement and a depth range. Depth 0 is the placed tile; each neighbour/child is one deeper. A tile outside its depth range is not used. Use depth to keep an end tower away from the gate.

### 35.12 The 1024 cap

One placement has at most 1024 tiles. A MAP tile with many castles/anchors can hit the cap. A cap hit is a silent truncation or a failure depending on the build; test the largest layout.

### 35.13 Structure void

Air in a tile clears the world; structure void leaves it alone. Fill the parts of the box that should not change with structure void. A tile with accidental air will carve holes in the world.

### 35.14 Placing tiles

`Place Tile` places a tile at its block when triggered; `placetile{tile=...;rotation=...}` places at a skill target in any world. Rotation is 0/90/180/270. There is no undo outside a dungeon; a tile placement is permanent.

### 35.15 The `placetile` mechanic

```yaml
RaiseWall:
  Skills:
  - placetile{tile=walls:gatehouse;rotation=90} @selflocation
```

This is useful for a dynamic arena wall, a Herobrine altar, or a domain shrine. In a dungeon, entities placed by a tile are removed with the dungeon; outside, they stay.

### 35.16 Examples

A random castle wall: a gatehouse with east/west connectors (weight 0), wall pieces (weight 6), a ruin (weight 2, east chance 0.7), a turn (west/north), and an end tower (west, weight 3). A closed castle: a COMPOUND layout with anchors for towers, walls, a gate, and a keep.

### 35.17 Testing tiles

Place the tile 100 times and inspect the distribution. Check connector alignment, door widths, overlaps, depth, max count, and the 1024 cap. Test in a dungeon and in a normal world. Test reload after copying files.

### 35.18 Performance

Tiles place many blocks/entities at once. A large MAP placement can cause a lag spike. Place tiles during a loading screen or a transition, not mid-combat. Test with the largest tile and 20 players.

### 35.19 Pitfalls

Air vs structure void; mismatched tier/socket/size; a child outside the box; a max count that blocks the intended layout; a MAP tile over the cap; a tile placed outside a dungeon with no undo; entities leaking across instances.

### 35.20 Checklist

Pack; tier; connectors; sockets/sizes; anchors; pools; counts; rotation; max/depth; structure void; 1024 cap; placement; test distribution; performance; cleanup.

---

## 36. Parties, lives, checkpoints, and respawns

A dungeon is a group experience. The party/life/checkpoint model decides how a group fails, recovers, and finishes. Define it before building the first room.

### 36.1 Choose the party source

Use the internal party system or a supported party plugin. Choose one authority. If the plugin tracks participants, sync at start and treat the instance as canonical. Do not read party state from two systems with different caching.

### 36.2 Creation and invites

A party has a leader and members. Creation/invite/accept/decline are API operations (when using the internal system). The GUI/command is a view; the server must validate the invite and the party size.

### 36.3 Leader changes

A leader can leave, disconnect, or promote another member. The instance should survive a leader change. Key handouts/reward decisions that depend on the leader need a fallback (first eligible member still in the instance).

### 36.4 Join and leave

A player can join before the start, reconnect to a save point, or be added by an admin. A leave removes the player from the instance roster but not necessarily from the party. Test both.

### 36.5 Disconnect

A disconnect can start a grace period. The player’s body may remain, or the player may be removed after a timeout. The run should not fail instantly for a transient disconnect. Persist the player’s state before the grace period ends.

### 36.6 Solo players

A solo player is a party of one. Do not assume `getParty()` is non-null or that a party plugin is installed. The internal API documents that some party methods only work with the internal system; use the agnostic `getDungeonParty()` view when possible.

### 36.7 Lives

Lives are per player (or a shared pool, depending on config). A death decrements; a revive restores. A life count of 0 can disable the system. Test the death of the last living player and the revive of a player with 0 lives.

### 36.8 Revive

A reviver function can bring a player back with a configured life count and a max number of revives. The reviver must be in the instance and alive. A revive during a phase transition can corrupt state; gate it.

### 36.9 Checkpoints

A checkpoint sets the respawn/save point. It can persist across runs if “use as save point” is enabled (not in procedural). Test a checkpoint after a phase, a late joiner, and a restart.

### 36.10 Respawn

A respawn returns the player to the checkpoint/start with the configured inventory/effects. A death during a boss fight should not respawn the player inside the boss’s hitbox. Test the spawn location and invulnerability window.

### 36.11 Spectator

A player with no lives may become a spectator. Spectators can watch, but must not trigger pressure plates, count as living for a gate, or receive rewards. Test the spectator target filters.

### 36.12 Late join

A late joiner should receive the current phase state, not the intro. A late joiner must not reset a completed terminal or a boss health bar. Decide whether late join is allowed at all; many competitive dungeons disable it.

### 36.13 Difficulty

Difficulty can change lives, time, max players, loot, and generation. Apply the difficulty at instance creation; do not change it mid-run unless the design supports it. A difficulty change event should update the HUD and the rules.

### 36.14 Rewards

Rewards can be per player or per party, with a completion/cooldown gate. A player who leaves before the finish may forfeit; a player who reconnects may still be eligible. Define the rule and persist it.

### 36.15 Synchronization

If the plugin tracks participants, sync at start: UUIDs, roles, lives, checkpoints. On join/leave/death, update both the instance and the party view. Do not let the party plugin and the instance disagree about who is present.

### 36.16 Edge cases

Leader disconnects; all players die; a player leaves during a revive; a player joins after the boss; a player changes dimension; a party member is in another dungeon; the server restarts mid-run. Each needs a defined outcome.

### 36.17 Testing

Test solo, duo, full party, leader change, kick, disconnect/reconnect, death/revive, out-of-lives, late join, leave before finish, and a restart. Test with the internal party system and any supported external plugin.

### 36.18 Diagnostics

Log instance ID, party ID/leader, participant UUIDs, lives, and checkpoint. A “player stuck as spectator” report needs the life/revive history, not just the current state.

### 36.19 Pitfalls

Assuming a party exists; two party sources; a leader-only key with no fallback; a revive that ignores the instance; a checkpoint that persists across difficulties; a spectator counted as living; a late joiner replaying the intro.

### 36.20 Checklist

Party source; create/invite/leader; join/leave; disconnect; solo; lives; revive; checkpoint; respawn; spectator; late join; difficulty; rewards; sync; edge cases; tests.

---

## 37. MythicDungeons ↔ MythicMobs integration

When both plugins are installed, Dungeons adds dungeon-aware mechanics, conditions, targeters, triggers, placeholders, and variables to MythicMobs. These are not available on a server without Dungeons.

### 37.1 Integration overview

The integration lets a Mythic skill query the instance/room/party context and lets a dungeon event start a Mythic skill on a mob. It is the bridge between “content” and “encounter logic”. It only loads when both plugins are present.

### 37.2 Mechanics

Documented mechanics include `dungeonbroadcast`, `dungeonsound`, `dungeoncomplete`, `dungeonkick`, `dungeonmodifytime`, `dungeonsignal`, `setdungeonvariable`, `dungeonteleport` (procedural), `dungeonsetrespawn`, `dungeongivekey`, `dungeonreward`, `dungeonforceenter`, `denyjoin`, `roomdoor` (procedural), and `placetile` (2.2+). Most resolve the instance containing the caster; some resolve the target.

### 37.3 Conditions

Examples: `dungeonplayercount`, `dungeonalivecount`, `dungeondeadcount`, `dungeonparticipants`, `dungeonmobcount`, `dungeonelapsedtime`, `dungeontimeleft`, `dungeonprogress`, `dungeonisstarted`, `dungeonisfinished`, `isindungeon`, `dungeonis`, `dungeonspectating`, `partyleader`, `sharesparty`, `partysize`, `partyproximity`, `dungeondifficulty`, `dungeondifficultynamed`, `dungeonenvironment`, `dungeonfinished`, `dungeononcooldown`, `playerlives`, `completeddungeons`, `inroom`, `insameroom`, `inroomtype`, `mobinroom`, `roomcleared`, `roommobcount`, `roomplayers`, `doorisopen`, `dungeondepth`, `dungeontotalrooms`.

### 37.4 Targeters

Documented targeters include `@dungeonplayers`, `@dungeonalive`, `@dungeonspectators`, `@dungeonparty`, `@dungeonmobs`, `@room`, `@roomspawn`, and `@playersinworld`. Most require the caster to be in an instance; `@playersinworld` is a world-scoped fallback. Important defaults: the caster is excluded from `@dungeonplayers` unless you add `targetself=true`; spectators/creative players are dropped by most mechanics unless the mechanic opts in or you add `targetcreative=true`; armor stands, markers, and Citizens NPCs are excluded unless you add the matching `target...` flag. These defaults come from Mythic’s `Targeters.DefaultEntityFilters`.

### 37.5 Triggers

Lifecycle: `~onDungeonStart`, `~onDungeonEnd`, `~onDungeonComplete`, `~onDungeonStatusChange`, `~onDungeonDifficultyChange`. Players: `~onDungeonPlayerEnter`, `~onDungeonLeave`, `~onDungeonPlayerDeath`, `~onDungeonPlayerRespawn`, `~onDungeonCheckpoint`, `~onSpectatorInteract`. Rooms: `~onRoomEnter`, `~onRoomLeave`, `~onRoomFirstEnter`, `~onRoomEmptied`.

### 37.6 Placeholders

The integration exposes dungeon/party/room values as Mythic placeholders (for example `<dungeon.var.X>` for variables). The exact namespace/path is documented on the integration pages. Use them for display and conditions, not as a secure transaction.

### 37.7 Variables

`setdungeonvariable` sets an instance-scoped variable readable as `<dungeon.var.X>`; Dungeons functions can read `[X]` in messages. Use it for a gate count, a phase flag, or a boss state. Do not use a global variable for instance state.

### 37.8 The full `~onX` rule

The integration docs say to write every trigger in its full `~onX` form. MythicMobs removes the first three characters (`~on`) when resolving. Omitting `on` can look up the wrong trigger and fall back to the default. Do not drop the `on` prefix: `~DungeonStart` or a renamed variant will not resolve to the dungeon trigger.

### 37.9 Room trigger delivery

A room trigger reaches only Mythic mobs standing inside the room’s bounds (grown by one block on +X/+Y/+Z). A mob elsewhere in the instance does not see it. `~onRoomFirstEnter` fires immediately before `~onRoomEnter`; `~onRoomLeave` before `~onRoomEmptied`.

### 37.10 One-world caveat

In one-world mode, dungeon-scope triggers reach every Mythic mob in the shared world, including mobs from other parties’ instances. Only room triggers are limited to one instance. Do not use a world-wide trigger for a party-specific action in one-world mode.

### 37.11 `roomdoor` caveat

The `roomdoor` mechanic resolves the instance from the first player found in the caster’s world, which can be the wrong instance in one-world mode. It is documented as unreliable in procedural dungeons under one-world. Prefer the Room Door Controller function or the instance-aware API.

### 37.12 Examples

```yaml
F7_RoomAnnouncer:
  Type: ALLAY
  Display: "<aqua>Announcer"
  Skills:
    - message{m="<aqua>A new chamber."} @trigger ~onRoomEnter
    - skill{s=F7_FirstVisit} @trigger ~onRoomFirstEnter
    - skill{s=F7_RoomClear} @trigger ~onRoomEmptied
```

The mob must be inside the room. The trigger passes the player as `@trigger`. The room must be procedural for these triggers.

### 37.13 Debugging

Check that both plugins are installed/enabled, the trigger is on a mob (not a metaskill), the mob is in the instance/room, and the name is full `~onX`. Add a message at the top of the skill. Use the Dungeons event log/placeholder to confirm the event.

### 37.14 Version

The integration is version-sensitive. The mechanics/conditions/targeters/triggers were added across 2.0.x/2.2.x. Confirm each element in the installed build’s changelog. A missing element may be an older jar, not a syntax error.

### 37.15 Pitfalls

Trigger inside a metaskill; abbreviated trigger; mob outside the room; one-world scope; `roomdoor` in one-world; a condition that resolves no instance; a variable read before it is set.

### 37.16 Test matrix

Test each trigger with a mob in/out of the room, one/two players, one/two instances, classic/procedural, and one-world on/off. Test each condition at its threshold. Test the mechanics with a valid/invalid instance.

### 37.17 Architecture

Use the integration for presentation and mob reactions; use the dungeon functions for lifecycle/doors/rewards; use the custom plugin for authoritative puzzle state. Do not put all three responsibilities in one skill.

### 37.18 Limitations

Not all Mythic features are dungeon-aware. A targeter may exclude NPCs/armor stands by default. A placeholder may return a space outside an instance. A mechanic may resolve the caster’s instance rather than the target’s. Read the page for each.

### 37.19 Checklist

Both plugins; versions; trigger form; mob placement; room; instance mode; variable set before read; one-world caveat; target filters; test matrix.

### 37.20 Reference table

```text
Lifecycle: onDungeonStart, onDungeonEnd, onDungeonComplete
Players:   onDungeonPlayerEnter, onDungeonLeave, onDungeonCheckpoint
Rooms:     onRoomEnter, onRoomLeave, onRoomFirstEnter, onRoomEmptied
Mechanics: dungeonbroadcast, dungeonsound, dungeonsignal, setdungeonvariable
Conditions: dungeons started, inroom, roomcleared, partysize, playerlives
Targeters: @dungeonplayers, @dungeonalive, @dungeonparty, @room
```

---

## 38. MythicDungeons API and events

The Dungeons API is exposed through `MythicDungeonsService` via Bukkit’s ServicesManager. It is how a plugin asks “is this player in a dungeon?”, “which instance?”, and “start this run?” without guessing world names.

### 38.1 Service lookup

Resolve `MythicDungeonsService` after Dungeons is enabled. Cache it. Check for null and log a clear “Dungeons API unavailable” message. Do not call the service in `onLoad` before the provider registers.

### 38.2 `isPlayerInDungeon`

Returns true if the player is in any instance (play or edit), false if offline/regular world. Call this before `getDungeonInstance` when you need certainty; the docs note the latter can return a stale instance the player no longer belongs to.

### 38.3 `getDungeonInstance`

By player: returns the instance or null. By world name: returns the first active instance in that world, which is ambiguous in one-world mode. To resolve a location, iterate active instances and use `isLocationInInstance`.

### 38.4 `initiateDungeonForPlayer`

Queues the player (and party) for a dungeon. A true result means “queued”, not “inside”. False covers a missing dungeon, a busy player/party, a permission/requirement failure, or a leader-only rule. The plugin messages the player on false paths.

### 38.5 `forceInitiateDungeonForPlayer`

Schedules an instance load, skipping the queue/ready-check. `bypassReqs` skips party-size/permission/key/cost checks; `withParty` brings the party. True means “accepted/scheduled”, not “the player is standing in the dungeon”. It also skips the instance limit check.

### 38.6 `getAllDungeons`

Returns every registered dungeon definition. Use it for a menu/registry, not for a per-tick scan. A definition can have zero running instances.

### 38.7 Instance methods

`getDungeon()`, `getInstanceWorld()`, `getUuid()`, `getPlayers()`, `getFunctions()`, `getCurrentDifficulty()`, `isLoaded()`, `isDisposing()`, `isPlayInstance()`, `isEditInstance()`, `asPlayInstance()`, `as(Class)`. `InstancePlayable` adds difficulty, time elapsed/left, status, living players, lives, participants, lobby, started/finished, entities, offline trackers, variables, boss bars.

### 38.8 Location checks

`isLocationInInstance(Location)` is bounds-aware and correct in every mode, including one-world. `isPlayerInInstance(Player)` checks tracking/bounds. Use these for “is this block in my run?” instead of comparing world names.

### 38.9 Players and lives

`MythicPlayer` wraps a Bukkit player with instance, party, dead/spectating, hotbar, rewards, save point, and class/profile data. `getLivingPlayers()` excludes spectators; `getPlayerLives()` is per UUID. `isDead()` is not “out of lives”; test `!getLivingPlayers().contains(...)`.

### 38.10 Variables and boss bars

`getInstanceVariables()`, `getPlayerVariables()`, `getBossBarHandler()`. These are run-scoped. Use them for a gate count/phase, not for permanent progression. A variable write from an async thread should be checked against the API’s thread rules.

### 38.11 Events

Dungeon events include start/end, player start/finish/leave, dispose, trigger fire, remote trigger, status/difficulty change, loot generation, hotbar set; room events include door change and transition; party events include create/join/leave/kick/chat. Register against the exact subclass or the family base.

### 38.12 Nulls and async

`DungeonEvent.getInstance()`/`getDungeon()` can be null depending on the constructor. `PlayerStartDungeonEvent`/`PlayerFinishDungeonEvent` can be built with a dungeon-only constructor. `DungeonDisposeEvent` can fire off the main thread during shutdown. Null-check and schedule world work.

### 38.13 Party API

`createParty`, `removeFromParty`, `disbandParty`, `inviteToParty`, `acceptPartyInvite`, `declinePartyInvite`, `setPartyLeader`, `getParty`, `isPartyQueuedForDungeon`. Most only work with the internal party system; use `MythicPlayer.getDungeonParty()` for a plugin-agnostic view.

### 38.14 Loot API

`createLootTable(namespace, items, weight, minItems, maxItems)`, `registerLootTable(id, table)`. The table class may live outside the published API packages; check the Javadocs. Registering an ID twice is a no-op/false.

### 38.15 Listeners

Register a `Listener` with `@EventHandler`. Use `EventPriority` and `ignoreCancelled` deliberately. A listener that mutates the world should schedule to the main/region thread. A listener that only reads can be cheap.

### 38.16 Thread rules

World/entity/inventory mutations belong on the server thread (region thread on Folia). The API notes some setters (status/difficulty) are safe off-thread because dispatch is deferred; do not generalize that to all methods. When in doubt, schedule.

### 38.17 Errors

Missing dungeon, player busy, party member busy, requirements not met, instance saving, API unavailable. Log the exact return/false path. Do not retry a queue request in a tight loop; a queue is not a spinlock.

### 38.18 An example

```java
MythicDungeonsService service = ...;
if (!service.isPlayerInDungeon(player)) {
    boolean queued = service.initiateDungeonForPlayer(player, "f7");
    if (!queued) {
        player.sendMessage("Could not queue for F7.");
    }
}
```

The example checks state before queueing and treats `true` as “queued”, not “inside”.

### 38.19 Testing

Test present/absent, player in/out, party/solo, queue/full, force/bypass, one-world location checks, null events, shutdown disposal, and a second instance. Test the API from a command, not only from a dungeon function.

### 38.20 Checklist

Service ready; state check; queue/force semantics; instance/location; players/lives; variables; events; nulls; party source; loot; listeners; thread; errors; tests.

---

## 39. PlaceholderAPI integration

PlaceholderAPI is a read-only presentation bus. It is excellent for scoreboards, menus, chat, and HUDs. It is not a state store and not an authorization mechanism.

### 39.1 What PAPI is

A plugin registers an expansion with an identifier and resolves `%identifier_key%` strings. Other plugins/scoreboards can request values without a compile-time dependency. The expansion should be cheap and side-effect free.

### 39.2 Expansion registration

A custom expansion typically extends `PlaceholderExpansion`, implements `getIdentifier`, `getAuthor`, `getVersion`, and `onRequest`/`onPlaceholderRequest`. Register it in `onEnable` after PlaceholderAPI is enabled. Use `persist=true` if it should survive reloads.

### 39.3 The `md` expansion

MythicDungeons registers `md` automatically. Examples: `%md_in_dungeon%`, `%md_dungeon_name%`, `%md_dungeon_display_name%`, `%md_dungeon_id%`, `%md_dungeon_players%`, `%md_dungeon_players_living%`, `%md_dungeon_time_left%`, `%md_dungeon_time_left_seconds%`, `%md_dungeon_progress%`, `%md_dungeon_room_name%`, `%md_dungeon_room_depth%`, `%md_dungeon_rooms_total%`, `%md_dungeon_mobs%`, `%md_alive_member_1%`.

### 39.4 Placeholder caveats

Most `%md_dungeon_...%` placeholders return a space outside an instance. `%md_dungeon_time_limit_formatted%` has a documented formatting bug (seconds interpreted as the limit). Some values only work in a play instance, not edit mode. Test each value you display.

### 39.5 Mythic placeholders

Mythic exposes its own placeholders and can parse PAPI values in supported contexts. A Mythic placeholder may require the target/checked entity to be a player. Use `/papi parse me ...` to test the PAPI side and `/mm test cast` to test the Mythic side.

### 39.6 A custom expansion

```java
public final class CEExpansion extends PlaceholderExpansion {
    private final ProfileService profiles;

    @Override public String getIdentifier() { return "myplugin"; }
    @Override public String getAuthor() { return "Server"; }
    @Override public String getVersion() { return "1.0.0"; }
    @Override public boolean persist() { return true; }

    @Override
    public String onRequest(OfflinePlayer player, String params) {
        if (player == null) return "";
        if (params.equals("ce_current")) {
            return Integer.toString(profiles.cached(player.getUniqueId()).ce());
        }
        return null; // unknown placeholder
    }
}
```

Return `null` for an unknown key so PAPI can report it; return `""` for a known key with no value.

### 39.7 Caching

A placeholder can be requested by a scoreboard every tick. Cache the value and invalidate on change. Do not query SQLite, a dungeon API, or an inventory scan per request. A cheap placeholder is a feature; an expensive one is a lag source.

### 39.8 Read-only contract

A placeholder must not mutate state, grant a reward, open a menu, or send a command. If a display needs an action, use a clickable menu/command with server validation. Do not let a placeholder string be parsed as a command.

### 39.9 Display patterns

Use a consistent unit and color: `<gray>CE: <aqua>120/200</aqua></gray>`. Show `0`/`—` for an unavailable value, not `null` or a raw `%...%`. A HUD that shows raw placeholders is a configuration bug.

### 39.10 Conditions

A PAPI condition can gate a display or a skill, but it is not a secure transaction. Recheck the underlying value in the plugin before granting a reward. A player can sometimes influence a placeholder through a display name or a client setting.

### 39.11 Scoreboards

A scoreboard plugin can render the expansion. Keep the line count small and the update interval reasonable. A scoreboard that updates every tick with 10 placeholders is 10× the cost; update on change or every 5–10 ticks.

### 39.12 Menus

A GUI can use placeholders in item names/lore. The menu should refresh on open and on a state change, not every tick. A placeholder in a button’s identity is a bug; use a stable button ID.

### 39.13 Chat

A chat plugin can format a placeholder. Be careful with player-controlled values (names, titles); escape them. A chat format that resolves a raw placeholder can leak an internal ID.

### 39.14 Testing

`/papi parse me <placeholder>`, `/papi parse --null <placeholder>`, and a second player. Test outside a dungeon, inside, after a reload, and with the expansion absent. Check the raw output for spaces/`null`.

### 39.15 Common errors

Unknown identifier; expansion not registered; a typo in the key; a value that returns a space; a placeholder resolved before the player is loaded; a dependency not declared; a reload that unregisters the expansion.

### 39.16 Performance

Measure the cost of a placeholder request. Cache expensive lookups. Avoid large string concatenation per request. A placeholder that creates a new object per tick is a hidden allocation cost.

### 39.17 Security

Never use a placeholder as proof of permission, payment, or puzzle completion. A placeholder is a string. Validate the underlying state in the plugin, with the player’s UUID and the instance ID.

### 39.18 An F7 HUD

```text
%md_dungeon_display_name%  %md_dungeon_time_left%
Terminals: %myplugin_f7_terminals%  Gate: %myplugin_f7_gate%
```

The custom expansion caches terminal/gate state per instance. The `md` expansion supplies the dungeon/timer values. Do not compute terminal state from a scoreboard line.

### 39.19 Pitfalls

Raw placeholder visible; space outside instance; wrong identifier; per-tick database query; placeholder as authorization; unescaped player name; expansion lost on reload.

### 39.20 Checklist

Expansion registered; identifier; keys; cache; read-only; display fallback; conditions; scoreboard/menu; test outside/inside; performance; security.

---

## 40. Citizens NPCs

Citizens is the NPC identity/navigation layer. Use it when an NPC needs a persistent identity, a skin, traits, navigation, or its own interaction events. Use MythicMobs when the NPC needs a skill/effect.

### 40.1 What Citizens provides

NPC creation, player/mob skins, traits, navigation, commands, interaction events, and a Java API. NPCs are server-side entities; they can look like players or mobs but are not vanilla AI mobs in the usual sense.

### 40.2 Creating an NPC

```java
NPC npc = CitizensAPI.getNPCRegistry().createNPC(EntityType.PLAYER, "Wayfinder");
npc.spawn(location);
```

Set the skin, traits, and navigation after creation. Persist the NPC ID; a recreated NPC with a new ID breaks references. Use a stable name/ID mapping in your config.

### 40.3 Skins

A player NPC can use a name/uuid/skin signature. A skin can fail to load if the Mojang API is unavailable; provide a fallback. A mob NPC uses the entity type’s model. Test the skin on a clean client.

### 40.4 Traits

Traits add behaviour (look, inventory, command, sentinel, etc.). A trait can conflict with another trait or with a Mythic skill. Keep the trait list small and documented. Do not assume a trait is installed; check the plugin/addon.

### 40.5 Navigation

`npc.getNavigator()` can move to a location or follow a path. Navigation is not teleportation; it can fail on complex terrain. Use waypoints or a scripted teleport for a cinematic. Test in the actual dungeon geometry.

### 40.6 Events

`NPCRightClickEvent`, `NPCLeftClickEvent`, and other Citizens events can trigger a skill or a dialogue. Use the event to resolve the NPC ID and the player, then call a typed service. Do not put game state in the NPC’s display name.

### 40.7 API access

Use `CitizensAPI.getNPCRegistry()` after Citizens is enabled. Cache the registry? It can be reloaded; re-resolve if needed. Keep Citizens classes behind a `CitizensBridge` so the plugin loads without Citizens.

### 40.8 NPC identity

An NPC has an ID, a name, an entity, and traits. Store the ID, not the entity reference. An entity can be despawned/respawned; the ID persists. A copied NPC with the same name is not the same NPC.

### 40.9 Dungeons NPC spawner

The Dungeons `NPC Spawner` function clones a Citizens NPC at a location. It requires Citizens and is documented as experimental. Test the clone’s identity, interaction, navigation, and cleanup. Provide a Mythic mob fallback if the NPC is decorative.

### 40.10 Interaction bridge

```java
@EventHandler
public void onNpcClick(NPCRightClickEvent event) {
    int id = event.getNPC().getId();
    Player player = event.getClicker();
    dialogueService.interact(player, id);
}
```

The bridge resolves the NPC ID and delegates. The dialogue service owns the state; the NPC is a trigger.

### 40.11 Targeting filters

Mythic targeters may exclude Citizens NPCs by default. If a skill must hit/select an NPC, use the `npc` filter or `targetnpcs=true` where supported. Do not enable broad targeting globally; it will select armor stands and displays.

### 40.12 Persistence

Citizens persists NPCs in its own store. Your plugin should persist the NPC ID -> role mapping, not the entity. On startup, verify the NPC exists; if not, log and disable the dialogue rather than creating a duplicate.

### 40.13 Cleanup

Despawn temporary NPCs on dungeon end, remove holograms/nametags, and cancel navigation tasks. A cloned NPC left in a disposed world can leak. A permanent hub NPC should not be removed by a dungeon cleanup.

### 40.14 An example dialogue

```yaml
# Mythic skill called by the Citizens bridge
F7_Gatekeeper_Talk:
  Skills:
    - message{m="<gray>Only the worthy may pass."} @trigger
    - sound{s=entity.villager.ambient;v=1;p=0.8} @trigger
    - delay 20
    - message{m="<gray>Bring me the three seals."} @trigger
```

The bridge calls this skill with the player as the target. The NPC does not own the quest state; the dialogue service does.

### 40.15 Testing

Test spawn/despawn, skin, navigation, click, dialogue, dungeon clone, world unload, reload, restart, and a missing NPC ID. Test with Citizens absent if the plugin is optional.

### 40.16 Performance

NPCs are entities; 100 NPCs in a hub cost more than 10. Navigation is pathfinding; many navigating NPCs can be expensive. Use static NPCs for shops/labels, and limit navigating NPCs per area.

### 40.17 Pitfalls

Using a display name as identity; a missing skin; a trait conflict; navigation through walls; an NPC clone that leaks; a targeter that excludes NPCs; a permanent NPC removed by dungeon cleanup.

### 40.18 Version

Citizens API methods and traits vary by version. Pin the artifact and test the exact call. A method on the wiki may be newer than the installed jar. Keep the bridge small and version-checked.

### 40.19 Checklist

Citizens present; NPC ID; skin; traits; navigation; event bridge; identity; persistence; dungeon clone; target filter; cleanup; tests.

### 40.20 Citizens versus MythicMobs

Use Citizens for identity/dialogue/navigation; use MythicMobs for skills/effects/combat. A Citizens NPC can call a Mythic skill; a Mythic mob can look like an NPC but does not have Citizens traits. Choose based on the behaviour, not the appearance.

---
