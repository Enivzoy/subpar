# Part VIII — Dragons and terminals (§65–72)

## 65. Master Mode phase 5: the Wither King and the five dragons

The fifth phase is a “defend the statues” encounter. The boss is invulnerable; the dragons are the objective. It is a strong template for any multi-target phase with a fail condition.

### 65.1 The reference

Master Mode Floor VII’s bottom is a throne room. Five relics are placed next to dragon statues; five cauldrons have colored clay beneath them. Players must place each relic with the matching cauldron color, or the run fails. This summons the Wither King. He is invulnerable and spawns one of five dragons every 30s. Each dragon must be killed near its corresponding colored statue to destroy it. Dragons respawn until all five statues are destroyed. If all five dragons are alive at once, the Wither King performs a ritual that fails the run.

### 65.2 The throne room

A large circular/rectangular hall with a throne, five statue alcoves, five cauldrons, and a central ritual space. The geometry must let players kite dragons to the correct statue without dragging them across the whole room. Add clear color coding and line-of-sight.

### 65.3 The relics

Five relics, each with a color. The player picks one up and places it at the matching cauldron. A relic must be validated by ID/color, not by display name. A wrong placement fails the run (or resets the relic). A relic carried by a player who disconnects must return to its pedestal.

### 65.4 The cauldrons

Five cauldrons with colored clay. The color is the puzzle key. A cauldron must accept only its matching relic; a wrong relic triggers a fail/reset with clear feedback. Do not make the color indistinguishable for color-blind players; add a symbol/label.

### 65.5 The summon

When all five relics are placed correctly, the Wither King is summoned on his throne. Play a cinematic/sound/title. The boss is invulnerable; the fight is the dragons. Do not let a player damage the Wither King and think the fight is bugged; show “IMMUNE” and a hint.

### 65.6 The five dragons

`Apex Dragon` (flies at players), `Flame Dragon` (fireballs/dives, leaves fire), `Ice Dragon` (flies low, turns ground to ice, traps players), `Power Dragon` (flies center, charges TNT), `Soul Dragon` (teleports randomly). Each is a distinct movement/positioning puzzle.

### 65.7 Dragon behaviours

Apex: direct chase, melee/breath. Flame: ranged fireballs + dive + fire trail. Ice: low flight + ice field + freeze. Power: stationary center charge + TNT rain (interrupt with damage). Soul: teleport + burst. Give each a telegraph and a counterplay.

### 65.8 The statues

Five colored dragon statues. A dragon must die near its matching statue to destroy it. “Near” is a radius/region check, not a visual guess. A dragon killed in the wrong place respawns; the players must lure it. The statue’s color/symbol must match the dragon.

### 65.9 The 30s spawn

One dragon spawns every 30s. The cap is five alive; if all five are alive, the fail ritual begins. The players must kill/lure fast enough. In Minecraft, use a plugin timer + a dungeon function; do not rely on a repeating YAML delay that can drift.

### 65.10 The fail condition

If all five dragons are alive at once, the Wither King pulls the players into a ritual and a giant hand fails the run. In Minecraft, use a clear warning (“The ritual begins”), a countdown, and a fail/teleport. Do not instantly kill without a telegraph.

### 65.11 The Wither King’s attacks

He pulls a nearby player and instantly kills them; he creates a moving beam; he strikes players with lightning. He is a spectator/hazard, not a DPS target. The beam/lightning pressure the players while they manage dragons. Test the pull range and the beam path.

### 65.12 The state machine

```text
RELICS -> SUMMON -> DRAGONS -> (all statues destroyed) -> COMPLETE
                         \-> (5 alive) -> RITUAL_FAIL
```

`RELICS` validates colors; `SUMMON` is a cinematic; `DRAGONS` is the main loop; `RITUAL_FAIL` is a fail state. A dragon death in the wrong place does not change the state; it respawns.

### 65.13 The functions

Use a `Dungeon Variable` for each statue/relic/dragon; a `Mob Spawner`/plugin for the dragons; a `Conditional Function` for the fail; a `Boss Bar` for the dragon count/timer; a `Title` for the summon. The plugin owns the dragon/statue mapping.

### 65.14 The Mythic skills

`WK_DragonSpawn`, `WK_Apex_Charge`, `WK_Flame_Fireball`, `WK_Ice_Field`, `WK_Power_TNT`, `WK_Soul_Teleport`, `WK_Beam`, `WK_Ritual`. Each dragon is a Mythic mob with a phase/behavior; the plugin tracks which statue it belongs to.

### 65.15 The plugin

The plugin owns: relic colors, cauldron matching, dragon-to-statue mapping, alive set, spawn timer, fail check, statue destruction. It calls Mythic skills for the dragon AI/visuals and Dungeons functions for the arena. This is more reliable than a chain of YAML variables for five entities.

### 65.16 Timings

30s spawn, 5 alive cap, a 10–20s ritual warning, a 2–3s statue kill radius. A dragon fight should take 20–40s; if it takes 60s, the spawn timer overwhelms the party. Tune the dragon health to the party’s DPS.

### 65.17 Testing

Test correct/incorrect relic, a disconnect with a relic, a dragon killed near/far from the statue, all five alive, a dragon respawn, a statue destroyed, a player pulled by the Wither King, a beam hit, a disconnect, a reload, and a restart.

### 65.18 Tuning

Tune dragon health, spawn interval, kill radius, statue count (5 is a reference), ritual warning, and the Wither King’s hazard damage. A party should be able to destroy 2–3 statues before the fail pressure peaks, not 5 in 30s.

### 65.19 Pitfalls

Color-only puzzle; a dragon killed by a DoT after the player leaves the radius; a statue destroyed by the wrong dragon; a respawn that ignores the alive cap; a ritual with no warning; a Wither King that can be damaged; a relic lost on disconnect.

### 65.20 A YAML sketch

```yaml
WK_PowerDragon:
  Type: ENDER_DRAGON
  Display: "<red>Power Dragon"
  Health: 400
  Skills:
    - skill{s=WK_Power_Charge} @self ~onSpawn
    - skill{s=WK_Power_TNT} @self ~onTimer:100
    - skill{s=WK_Power_Death} @self ~onDeath
```

The `~onDeath` skill must report the death location/statue to the plugin; the plugin decides whether the statue is destroyed. Do not let the mob’s YAML own the statue state.

---

## 66. The Herobrine altar: a 2011 creepypasta ritual

The “Herobrine altar” is a community myth, not an official Minecraft feature. Recreate the *feeling*: a lonely structure, cryptic rules, flickering lights, a watcher, and an ambiguous reward.

### 66.1 The source material

2011-era Herobrine lore is built on absence: fog, random torches, a figure at the edge of render distance, “Herobrine joined the game” messages, and no explanation. Do not over-explain the ritual in a quest log. Let the environment teach it.

### 66.2 The aesthetic

Netherrack, redstone torches, gold blocks, obsidian, skulls, cobwebs, and a single central altar. Use a dark forest/taiga, fog, and ambient cave sounds. The altar should feel older than the server. Keep the palette consistent; a random diamond block breaks the tone.

### 66.3 The altar build

A 5×5 netherrack platform, four gold-block pillars, redstone torches, a central obsidian altar with a skull, and a ring of rune blocks. Add a hidden chest/offering slot. The schematic can be placed by worldgen (rare) or authored in a dungeon room.

### 66.4 The offerings

Four offerings: gold ingot, redstone dust, bone, and a wither skull (or a custom “Herobrine relic”). Each offering goes on a specific pillar/slot. The player must discover the combination from environmental clues (a mural, a book, a sign in a nearby ruin).

### 66.5 The ritual steps

1. Place the four offerings at the correct slots.
2. Right-click the central altar (or sneak-right-click).
3. The torches extinguish/flicker; a whisper sound plays.
4. A countdown (10–30s) with fog/particles.
5. The apparition appears; the trial begins.

### 66.6 The state machine

```text
DORMANT -> OFFERINGS -> CHANT -> MANIFEST -> TRIAL -> REWARD | BANISH
```

Each state has a timeout and a reset. A wrong offering returns to `DORMANT` with a cryptic message, not a punitive explosion. A player who leaves mid-ritual resets it.

### 66.7 Validation

Validate the offering IDs, the slots, the player, the altar, and the instance. A renamed item must not count. An offering must be consumed once. A copied altar block must not start a ritual. A player must be within a radius.

### 66.8 The messages

Use rare, terse messages: “...”, “He is watching.”, “Do not turn around.”, “You were not the first.” Do not explain the mechanic. Use sounds (cave ambience, whisper, heartbeat) more than text. A fake join message can be effective once; do not spam it.

### 66.9 The apparition

A Herobrine-like entity (a player NPC with white eyes, or a Mythic mob with a custom head) appears at the edge of render distance. It watches, then vanishes when approached. It should not be killable in the first appearance; it is a narrative beat.

### 66.10 The trial

A short challenge: survive a wave, follow the watcher through a forest, light four torches before the fog closes, or solve a rune sequence. The trial should test the ritual’s theme (observation, silence, not turning around). Do not use a generic mob wave if the theme is “being watched”.

### 66.11 The reward

An ambiguous reward: a “Herobrine’s Eye” item, a cosmetic, a lore book, a key to a hidden room, or a curse/blessing. Do not give a generic legendary sword; the myth is about mystery. The reward should create a new question.

### 66.12 The banish

The ritual can end by banishing the apparition (a reverse offering, a light source, a name). A banish path gives closure and prevents a softlock. A failed trial should banish/reset, not trap the player in fog.

### 66.13 Worldgen

Place the altar as a rare structure in a dark forest/taiga, with a `Chance` around 0.005–0.01 and a surface/depth rule. Use a schematic with the altar, a ruined path, and a clue. Test the distribution; a main quest should not depend on it.

### 66.14 Custom blocks

Use Crucible custom blocks for the rune ring/altar top, and furniture for the offerings/braziers. The block’s PDC/registry ID is the ritual identity; the appearance is not. Disable block updates for the base type if needed.

### 66.15 The plugin

The plugin owns: altar registry, offering slots, ritual state, participants, timers, apparition lifecycle, reward grant. MythicMobs owns: apparition model/skills, particles, sounds, trial mobs. Dungeons owns: the room/instance if authored.

### 66.16 Testing

Test correct/incorrect offerings, a renamed item, a copied block, two players, a disconnect, a death, a timeout, a banish, a reward, a reload, and a restart. Test the altar in a normal world and a dungeon instance.

### 66.17 Anti-grief

Protect the altar region from block break/place/explosions. A player should not be able to steal the altar’s gold blocks or break the ritual. Use a region/instance protection and a block registry. Do not rely on the altar being in an unloaded chunk.

### 66.18 Tuning

Tune the offering count (4), the chant time (10–30s), the trial length (2–5 min), the apparition distance (20–40 blocks), and the reward rarity. A ritual that takes 30 min is a raid, not a creepypasta moment.

### 66.19 Pitfalls

Over-explaining; a generic mob wave; a killable apparition; a reward that trivializes the server; a ritual that can be started by a renamed item; a fog effect that traps a player; a worldgen-only quest.

### 66.20 A YAML sketch

```yaml
Herobrine_Apparition:
  Type: ZOMBIE
  Display: "<white>Herobrine"
  Health: 100
  Options:
    NoAI: true
    Silent: true
    Invincible: true
  Skills:
    - skill{s=HB_Watch} @trigger ~onInteract
    - skill{s=HB_Vanish} @self ~onTimer:100
```

The appearance is a Mythic mob (use a player-head equipment or a Citizens player NPC for the face); the ritual plugin owns the state. The apparition should not be a damageable boss in its first appearance.

---

## 67. F7 terminal suite: product requirements

This is the specification for a plugin that recreates the *terminal phase pattern*: a party splits across sections, solves GUI/device tasks, and opens gates under time pressure.

### 67.1 The product goal

A server-side minigame suite: terminals, levers, devices, gates, a boss pressure clock, and a party score. It must be secure, restart-safe, and authorable. It is not a copy of Hypixel’s code or assets.

### 67.2 Modes

`CLASSIC` (one terminal per player), `PARTY` (shared progress), `COOP` (multiple players contribute steps), `SOLO` (practice), `ADMIN` (test). The mode is per encounter/section, not global. A terminal can be personal or shared; define it in the definition.

### 67.3 Terminal families

`COLOR`, `ORDER`, `NAME`, `MELODY`, `PANES`, `MATCH`. Each is a GUI puzzle with a deterministic generator, a validator, and a feedback path. A terminal can have a difficulty variant (grid size, timer, decoys).

### 67.4 Device families

`SIMON_SAYS`, `LIGHTS`, `ARROW_PATH`, `SHARPSHOOTER`. Each is a physical/world minigame, not a GUI. A device has a location, a state, a renderer, and a completion event. Devices are harder to secure; validate every interaction.

### 67.5 The gate controller

A gate has a section ID, a required terminal count, a lever count, a device count, and a state (`LOCKED`, `OPEN`, `OPENING`). It listens to completion events and opens when all requirements are met. It must be idempotent and survive a duplicate event.

### 67.6 Party model

A terminal session belongs to an instance, a section, and a terminal. The participants are the party. A shared terminal completes for the party; a personal terminal completes for the player. A late joiner sees the current state, not the intro.

### 67.7 Difficulty

Difficulty can change the terminal count, the decoys, the timer, the device speed, and the gate delay. Use a difficulty object with a config per section. Do not hard-code easy/hard in the engine.

### 67.8 State ownership

The plugin owns: terminal definitions, sessions, progress, gate state, timers, scores. The dungeon owns: sections, doors, Goldor, lava, TNT. Mythic owns: visuals/sounds/adds. No layer should duplicate another’s state.

### 67.9 Security

Server-side validation of: player, instance, section, terminal, distance, line of sight, click rate, sequence, nonce, and completion. A client cannot complete a terminal by sending a title or a slot. A copied item cannot open a gate.

### 67.10 UX

A terminal should be readable at a glance: a title, a short instruction, a progress indicator, a feedback sound. A wrong click should explain the failure without closing the menu instantly (or close with a clear reason). A player should not need a wiki.

### 67.11 Accessibility

Color puzzles need a symbol/number alternative. Melody needs a visual timing bar and a sound cue. Simon Says needs a text replay option or a longer display. A player with photosensitivity should be able to reduce flashes.

### 67.12 Performance

A terminal is an inventory per player; a device is a set of blocks/entities. Do not tick every terminal every tick. Use events for clicks/interactions and a scheduled task only for the active timer/device animation. Cap concurrent sessions per instance.

### 67.13 Persistence

Persist the instance/terminal progress and the active session (player, terminal, puzzle state, attempts, openedAt). A restart should resume or fail cleanly. A completed terminal must not re-open on resume. A reward must not duplicate.

### 67.14 Admin tools

Commands: create/edit a terminal definition, place a terminal block, bind it to a section, reset a terminal, complete a section, inspect a session, simulate a puzzle. An admin should be able to test without running the full dungeon.

### 67.15 Logging

Log: session open/close, terminal complete/fail, gate open, section complete, timer expire, validation reject (reason), and duplicate event. Include instance/terminal/player IDs. Do not log every click.

### 67.16 Testing

Test every terminal/device, every mode, solo/party, wrong solve, timeout, disconnect, death, leave, reload, restart, two instances, stale GUI, copied item, and a macro. Test the gate count and the boss pressure.

### 67.17 Scope

Start with `COLOR`, `ORDER`, and `SIMON_SAYS`; add the rest after the core is stable. A vertical slice with 3 puzzles and a gate is more valuable than 10 half-working puzzles. Ship the admin tools early.

### 67.18 Architecture

```text
TerminalPlugin
  command/  listener/  ui/
  terminal/ TerminalDefinition, TerminalSession, TerminalService
  puzzle/   Puzzle, ColorPuzzle, OrderPuzzle, ...
  device/   Device, SimonSaysDevice, ...
  gate/     GateDefinition, GateService
  persistence/ Repository
  bridge/   DungeonBridge, MythicBridge, PlaceholderBridge
```

### 67.19 Milestones

1. Definition + registry + admin command.
2. GUI engine + COLOR puzzle + completion event.
3. Gate controller + section state.
4. ORDER/NAME/PANES.
5. Devices (Simon/Lights/Arrow/Sharpshooter).
6. Persistence + restart resume.
7. Party sync + anti-cheat.
8. Metrics + docs + load test.

### 67.20 Acceptance criteria

A party of 2–5 can run a 4-section terminal phase; every terminal/device is solvable and validated; a wrong solve is recoverable; a disconnect/reload/restart does not duplicate or softlock; an admin can reset/test; the logs explain a failure; the performance is acceptable with 20 players.

---

## 68. Terminal domain model

The domain model is the contract between the GUI, the puzzles, the gate, and persistence. Get it right before writing a menu.

### 68.1 `TerminalDefinition`

```java
record TerminalDefinition(
    String id,
    String type,          // COLOR, ORDER, NAME, MELODY, PANES, MATCH
    String title,
    int rows,
    List<Integer> slots,
    Map<String, String> settings
) {}
```

The definition is immutable content loaded from YAML/JSON. `settings` holds type-specific values (colors, letters, sequence length). Validate at load.

### 68.2 `TerminalInstance`

A terminal placed in a section/room. It has an instance ID, a definition ID, a section ID, a location, and a state. The instance is per dungeon run; the definition is shared.

### 68.3 `TerminalSession`

```java
final class TerminalSession {
    UUID sessionId;
    UUID instanceId;
    String sectionId;
    String terminalId;
    UUID owner;
    Set<UUID> participants;
    String puzzleSeed;
    int step;
    int attempts;
    TerminalState state;
    long openedAt;
    long lastActionAt;
}
```

A session is per open terminal/player. A shared terminal can have one session with multiple participants, or one session per player with a shared completion flag. Choose one; do not mix.

### 68.4 `Puzzle`

```java
interface Puzzle {
    void begin(PuzzleContext context);
    PuzzleResult submit(PuzzleContext context, PuzzleAction action);
    void reset(PuzzleContext context);
}
```

The puzzle is independent of the inventory. It can be unit-tested with a fake context. The GUI calls `submit` and renders the result.

### 68.5 `PuzzleAction`

An action is a click/interaction: slot, type, payload, timestamp. Normalize it before validation. Do not pass a Bukkit `InventoryClickEvent` into the puzzle; the puzzle should not depend on Bukkit.

### 68.6 `PuzzleResult`

`ACCEPTED`, `REJECTED`, `STEP_COMPLETE`, `COMPLETED`, `RESET`, `IGNORED`. Include a reason/feedback key. The GUI uses the result to render; the service uses it to update state. Do not return a boolean; you will need the reason.

### 68.7 `TerminalState`

`LOCKED`, `READY`, `ACTIVE`, `COMPLETED`, `FAILED`, `EXPIRED`. A terminal can be `READY` but not open; `ACTIVE` while a session is open; `COMPLETED` once solved. A failed attempt returns to `ACTIVE` or `READY`, not `FAILED`, unless the design says so.

### 68.8 `GateDefinition`

```java
record GateDefinition(
    String id,
    String sectionId,
    int requiredTerminals,
    int requiredLevers,
    int requiredDevices,
    long openDelayTicks
) {}
```

A gate is content. The gate service counts completion events; it does not read the GUI. A gate can be opened manually by an admin for testing.

### 68.9 `SectionState`

A section has a set of terminal IDs, lever IDs, device IDs, and a gate. It tracks `completedTerminals`, `levers`, `devices`, and `gateOpen`. It is per instance. A terminal completion event updates the section once.

### 68.10 `Repository`

The repository persists definitions (content) and run state (sessions/progress). Definitions can be YAML/JSON; run state should be SQLite/JSON with a version. Do not persist live Bukkit objects.

### 68.11 IDs

Use stable namespaced IDs: `f7.goldor.s1.terminal_color_1`, `f7.goldor.s1.gate`. A terminal’s ID is not its slot or its display name. A section’s ID is not its index (indices change; IDs do not).

### 68.12 Invariants

- A terminal belongs to exactly one section.
- A section belongs to exactly one instance.
- A session belongs to one terminal/instance.
- A completed terminal cannot be completed again.
- A gate opens once per section/instance.
- A session cannot outlive its instance.

Write these down; test them.

### 68.13 Transitions

```text
READY -> ACTIVE -> COMPLETED
  |        |
  v        v
LOCKED   FAILED/EXPIRED -> READY
```

Every transition checks the current state, the actor, the instance, and the prerequisites. Apply the change atomically; emit one event; refresh the UI.

### 68.14 Idempotency

`complete(terminalId, eventId)` must be a no-op if the event was already applied. Store the last event ID(s) per terminal/session. A duplicate Bukkit click, a retry, or a replayed signal must not double-count.

### 68.15 Concurrency

Two players can click the same shared terminal in the same tick. Serialize the state change on the server thread or a lock. The first valid completion wins; the second gets “already solved”. Do not let both emit a gate increment.

### 68.16 Events

`TerminalOpened`, `TerminalCompleted`, `TerminalFailed`, `GateOpened`, `SectionCompleted`. Events carry IDs, not live objects. A listener can update the dungeon/score/UI. Keep the event bus small.

### 68.17 Persistence schema

```sql
CREATE TABLE terminal_progress (
  instance_id TEXT NOT NULL,
  section_id TEXT NOT NULL,
  terminal_id TEXT NOT NULL,
  state TEXT NOT NULL,
  completed_by TEXT,
  completed_at INTEGER,
  PRIMARY KEY (instance_id, terminal_id)
);
```

Add a schema version and a migration. Store the puzzle seed if a resume must reproduce the same puzzle.

### 68.18 An example flow

```text
Player right-clicks terminal block
  -> resolve block PDC -> terminalId
  -> resolve instance -> instanceId
  -> check section/terminal state (READY)
  -> create session (seed, state=ACTIVE)
  -> open GUI
  -> click -> puzzle.submit -> COMPLETED
  -> terminalService.complete(instance, terminal, player, eventId)
  -> section.increment -> gate.check -> gate.open
  -> emit TerminalCompleted -> dungeon signal -> door
```

### 68.19 Tests

Unit-test the puzzle transitions, the section counts, the gate check, the idempotency, and the concurrency. Integration-test the GUI, the block interaction, the dungeon signal, and persistence. Do not test only the happy path.

### 68.20 Checklist

Definition; instance; session; puzzle; action; result; state; gate; section; repository; IDs; invariants; transitions; idempotency; concurrency; events; schema; tests.

---

## 69. GUI engine and inventory safety

The GUI is the most exploited surface in a terminal plugin. Treat every click as hostile until validated.

### 69.1 `InventoryHolder`

Use a custom `InventoryHolder` (or a unique holder object) for every managed menu. Resolve the session from the holder, not the inventory title. A title can be spoofed/duplicated; the holder is server-owned.

### 69.2 Opening

Create the inventory, set the holder, render the items, and open it for the player. Record the session/nonce. Close any previous managed menu. Do not open a menu for a player who is dead/spectating/out of range.

### 69.3 Click handling

In `InventoryClickEvent`, check: the holder is ours, the player is the session owner, the clicked inventory is the top, the slot is interactive, the session is active, the player is in range, and the event is not a duplicate. Cancel the event unless the action is explicitly supported.

### 69.4 Cancelling

Cancel all clicks in a managed menu by default. Then, for an allowed slot, cancel and run the puzzle action. Never let the default inventory behaviour move an item. A “cancel then handle” order prevents item loss/duplication.

### 69.5 Allowed slots

Define the interactive slots in the definition (e.g., 0–26 for a 3-row terminal). A click outside the allowed set is ignored with a neutral sound. Do not treat the whole inventory as interactive.

### 69.6 Stale menus

A menu can remain open after a session ends/reload. On click, resolve the session; if it is not active or the nonce mismatches, close the menu and tell the player. A stale menu must not complete a new session.

### 69.7 Nonce/session ID

Put a random nonce/session ID in the holder and/or the item PDC. Validate it on every click. A copied menu/item with an old nonce is rejected. A new session gets a new nonce.

### 69.8 Refresh

Refresh only when the state changes (step/attempt/complete). Rebuilding every tick causes flicker and cost. For a timed puzzle (Melody), update only the moving element at its tick interval.

### 69.9 Close

On close, decide whether to keep the session (reopen) or fail it. A close during a timed puzzle may count as a fail; a close during a static puzzle may allow a reopen. Persist the choice.

### 69.10 Drag, shift, number keys, offhand, double-click, drop

Cancel `InventoryDragEvent`, shift-clicks, number-key swaps, offhand swaps, double-click collects, and drop actions in a managed menu. A single missed path can duplicate an item or bypass a puzzle. Test each.

### 69.11 Title

Use the title for instructions, not identity. Keep it short; a long title is truncated. Use the inventory items/lore for details. A title that changes every click can flicker.

### 69.12 Layout

A 3×9 or 6×9 grid; interactive slots in the center; a progress/close button in a corner. Keep the layout consistent across terminal types so players learn it. Use color + symbol, not color alone.

### 69.13 Item builder

Build buttons with a material, name, lore, model, and PDC. Do not use a player head with a skin URL from an untrusted source. Cache the item templates; do not rebuild the same ItemStack every tick.

### 69.14 Animations

A timed puzzle can animate the moving element by updating one slot per tick/interval. Do not use a full inventory refresh. A “flash” feedback can be a sound/title instead of a rebuild.

### 69.15 Accessibility

Add a text/number alternative for color, a sound cue plus a visual for melody, and a “repeat” for Simon. A player with a small GUI scale should still read the instructions. Test at scale 1/2/3.

### 69.16 Performance

One inventory per player is cheap. A per-tick `setItem` on 54 slots is not. Cache templates, update changed slots, and cancel tasks on close. Profile with 20 players in terminals.

### 69.17 Testing

Test open/close, every allowed/blocked slot, shift/number/offhand/double-click/drag/drop, stale menu, copied item, wrong player, out of range, death, disconnect, dungeon end, reload, and restart. Test with two players on a shared terminal.

### 69.18 Pitfalls

Title as identity; no holder; not cancelling; a stale session; a per-tick refresh; a client-supplied slot trusted; a menu that survives the instance; a copied button item.

### 69.19 Checklist

Holder; open; click; cancel; allowed slots; stale; nonce; refresh; close; drag/shift/number/offhand/double/drop; title; layout; item builder; animation; accessibility; performance; tests.

### 69.20 A code sketch

```java
public final class TerminalMenu implements InventoryHolder {
    private final TerminalSession session;
    private final Inventory inventory;

    public TerminalMenu(TerminalSession session, int rows) {
        this.session = session;
        this.inventory = Bukkit.createInventory(this, rows * 9, "Terminal");
    }

    @Override public Inventory getInventory() { return inventory; }
    public TerminalSession session() { return session; }
}
```

The listener resolves `event.getInventory().getHolder() instanceof TerminalMenu`, then validates the session. The title is not used for identity.

---

## 70. Puzzle implementations

Each puzzle has a generator, a validator, a render, and a feedback path. The list below matches the reference terminal/device families but is an original implementation.

### 70.1 `COLOR` (click all items of a color)

Generate a 27-slot grid of items with random colors; choose a target color; the player clicks every item of that color. A wrong click resets/fails the attempt. Validate the clicked slot’s generated color, not the item’s display name. Provide a symbol/label for accessibility.

### 70.2 `ORDER` (click panes in ascending order)

Generate 10 stacks of panes with amounts 1–10 in random slots. The player clicks them in ascending order. Validate the amount/sequence. A wrong click resets the sequence (or fails the attempt). Show the next expected number subtly.

### 70.3 `NAME` (click items starting with a letter)

Generate 27 items; choose a letter; the player clicks every item whose name starts with that letter. Validate the generated item’s name/key, not the client’s display string. Use a language/namespace-safe name list. A wrong click resets.

### 70.4 `MELODY` (align the moving pane)

A green pane moves back and forth; the player presses a button when it aligns with two purple panes. Repeat 3 times. Validate the timing window server-side; the client’s animation is not the authority. A miss adds a delay/penalty. This is the most timing-sensitive puzzle; test latency.

### 70.5 `PANES` (turn all red to green)

15 panes, red/green; clicking toggles. The goal is all green. A click can toggle neighbours (a lights-out variant) or only itself. Validate the state; a solved board completes. A random board must be solvable; generate from a solved state by applying legal moves.

### 70.6 `MATCH` (match all 9 colors)

9 panes with a color; left-click cycles forward, right-click backward. The goal is all the same color. Validate the cycle state. A random start must be solvable; use a modulo cycle or generate from a solved state.

### 70.7 `SIMON_SAYS` (repeat the light sequence)

A 4×4 grid of obsidian; a start button briefly shows a sequence of sea lanterns; the player repeats it on 16 buttons. 4 stages, each adding one light. The reference has a stage-skip trick with multiple start clicks; decide whether to reproduce it. Validate the sequence server-side; the display is a render.

### 70.8 `LIGHTS` (toggle a 5×4 grid)

A 5×4 grid of lamps; flipping a lever toggles its lamp and the 4 adjacent lamps. The goal is all 20 on. This is a lights-out variant. Generate a solvable board by applying legal moves from the solved state; validate the state, not the click count.

### 70.9 `ARROW_PATH` (rotate arrows into a path)

A grid of item frames with arrows; the player rotates each arrow to form a path from green wool to red wool. A correct arrow shows a sea lantern underneath. Validate the direction/connectivity; a branching path may allow “up” at a branch. The renderer updates the frame rotation/light.

### 70.10 `SHARPSHOOTER` (shoot the emerald)

A 3×3 grid of purple glass; a gold pressure plate starts it; one glass turns into an emerald; the player shoots it with an arrow. Repeat 9 times, with the emerald never targeting the same spot twice in a row. Validate the projectile hit and the target; a missed shot does not advance.

### 70.11 Generation

Use a per-session seed (`puzzleSeed`) so a resume can reproduce the board. Generate from a solved state for panes/lights/match; for color/order/name, generate a random board and a valid solution. Log the seed for debugging.

### 70.12 Difficulty

Difficulty can change the grid size, the number of colors, the sequence length, the timing window, the decoys, and the attempt limit. Store it in the definition/settings, not in the puzzle code. Test easy/hard.

### 70.13 Validation

Validate the action against the generated state, the current step, the allowed slots, and the session. A client can send any slot; the server must reject an impossible move. Do not trust the item’s display name/lore.

### 70.14 Feedback

A correct step: a glass chime, a green particle, a progress update. A wrong step: a neutral buzz, a red flash, a reset/penalty. A completion: a louder chime, a title, a gate signal. Do not use a punishing sound for a simple mistake.

### 70.15 Timing

Melody/Simon/Sharpshooter are timing-sensitive. Use server ticks and a grace window (e.g., ±2 ticks) for latency. A client-side animation cannot be the authority. Test with 50–150ms simulated latency.

### 70.16 Testing

Test every puzzle’s solve, wrong move, reset, timeout, resume, and difficulty variant. Test a solved board, a nearly solved board, and an impossible/duplicate click. Test with two players on a shared terminal.

### 70.17 Anti-cheat

Rate-limit clicks; reject impossible sequences; validate the session nonce; validate distance/LOS; reject a click after completion; log a suspicious pattern. A macro that clicks faster than a human should be throttled, not instantly banned (avoid false positives).

### 70.18 Pitfalls

Client-side state; a title as the puzzle; a random unsolvable board; a timing window that ignores latency; a wrong click that closes the menu with no reason; a copied item; a shared terminal that double-counts.

### 70.19 Checklist

Generator; validator; render; feedback; seed; difficulty; timing; accessibility; anti-cheat; tests; docs.

### 70.20 A puzzle sketch

```java
public final class ColorPuzzle implements Puzzle {
    private final Set<Integer> targetSlots = new HashSet<>();
    private final Set<Integer> clicked = new HashSet<>();

    @Override public void begin(PuzzleContext ctx) {
        // generate 27 slots, choose a color, fill targetSlots
    }

    @Override public PuzzleResult submit(PuzzleContext ctx, PuzzleAction action) {
        if (!ctx.definition().interactiveSlots().contains(action.slot())) {
            return PuzzleResult.rejected("not_interactive");
        }
        if (!targetSlots.contains(action.slot())) {
            return PuzzleResult.rejected("wrong_color");
        }
        clicked.add(action.slot());
        if (clicked.size() == targetSlots.size()) {
            return PuzzleResult.completed();
        }
        return PuzzleResult.stepComplete();
    }
}
```

The puzzle has no Bukkit imports. The GUI/listener adapts the click to a `PuzzleAction`.

---

## 71. Party synchronization and anti-cheat

A terminal phase is a race: the party splits, the clock runs, and the boss advances. The server must serialize completion and reject impossible input.

### 71.1 Shared versus personal

A shared terminal completes for the party; a personal terminal completes for the player. A section gate counts shared completions once. A personal terminal can still contribute to a party objective if the design says so; define it in the definition.

### 71.2 Completion event

Emit one `TerminalCompleted(instanceId, sectionId, terminalId, actor, eventId)` on the first valid completion. The gate service increments once. A second player sees “already solved” and does not emit a second event.

### 71.3 Simultaneous clicks

Two players can click the final step in the same tick. Use a per-terminal lock/atomic state transition. The first transition wins; the second is a no-op. Do not use a check-then-act sequence without a lock.

### 71.4 Race with the gate

The gate check can run while a terminal completion is in flight. Serialize the section count/gate check on the same thread/lock. A gate that opens twice can double the door animation or the reward.

### 71.5 Distance

Validate the player is within the terminal’s interaction radius (e.g., 4–6 blocks) at open and at each click. A player who walks away mid-puzzle should fail/close. A teleport hack should be rejected.

### 71.6 Line of sight

If the terminal is a block, validate line of sight at open. A player clicking through a wall is suspicious; reject/close. A GUI cannot be “seen through a wall” in the same way, but the interaction can.

### 71.7 Click rate

Rate-limit clicks per player/session (e.g., 5–10/s). A macro can click 20/s; throttle or reject. Do not ban on the first burst; log and degrade. A legitimate fast puzzle may need a higher limit.

### 71.8 Sequence validation

Validate the sequence/board state, not just the final click. A client that sends a “complete” packet without the intermediate steps must be rejected. The server owns the puzzle state.

### 71.9 Replay

A replayed click/event (same session, same slot, same tick) must be ignored. Use a monotonic action counter or a short dedupe window. A reconnect should start a new session, not replay the old one.

### 71.10 Nonce

Every menu/session has a nonce. A stale menu/item with an old nonce is rejected. A copied item cannot open a new session without the block/instance identity.

### 71.11 Admin override

An admin can complete/reset a terminal for testing. Log the admin, the instance, and the terminal. Do not let an admin override bypass the reward audit; test mode should not grant production loot.

### 71.12 Reconnect

On reconnect, restore the player’s session if it is still active and the instance is alive; otherwise fail the terminal and let them retry. A reconnect must not create a second session for the same terminal/player.

### 71.13 Timeout

A terminal session has a timeout (e.g., 2–5 min). On timeout, close the menu, fail the attempt, and reset the puzzle. A timeout must not leave the terminal `ACTIVE` forever.

### 71.14 Logging

Log open, close, complete, fail, timeout, reject reason, distance, and click rate. Do not log every click. A suspicious pattern (impossible sequence, 50 clicks/s) should be logged with the session/player.

### 71.15 Testing

Test two players on one terminal, two terminals at once, a race on the final click, a gate check race, a teleport hack, a macro, a stale menu, a reconnect, a timeout, and a second instance. Use a test client with latency.

### 71.16 Threat model

A malicious client can send clicks, open a stale menu, spoof a title, copy an item, teleport, or replay a packet. The server must not trust any of those. Assume the client is hostile; validate every action.

### 71.17 Mitigations

Server-side state, nonce, distance/LOS, rate limit, sequence validation, idempotency, logging, and a manual review path. Do not rely on client-side mods/anti-cheat alone.

### 71.18 Pitfalls

Check-then-act; double gate increment; no distance check; a title as identity; a stale session; a reconnect duplicate; a timeout that never fires; a macro with no limit; a log that hides the reason.

### 71.19 Checklist

Shared/personal; completion event; race; distance; LOS; click rate; sequence; replay; nonce; admin; reconnect; timeout; logging; tests; threat model; mitigations.

### 71.20 Incident response

If a dupe/exploit is reported: disable the terminal/gate feature flag, preserve logs, reproduce on a test instance, patch the validation, add a regression test, and audit affected runs. Do not silently delete evidence.

---

## 72. Persistence, restart safety, and testing

A terminal phase can last minutes; a restart can happen at any time. Persist the minimum state and make every transition idempotent.

### 72.1 What to persist

Definitions (content) and run state (instances, sections, terminals, sessions, gate state, scores). Do not persist live inventories, entities, or Bukkit objects. Persist IDs, states, timestamps, and seeds.

### 72.2 Schema version

Add a `schema_version` to the database/file. On load, migrate or refuse. A schema change without a migration will corrupt a live run.

### 72.3 SQLite

Use SQLite for a single server; use a proper database for a network. Tables: `instances`, `sections`, `terminal_progress`, `sessions`, `gates`. Index by instance/section. Write asynchronously; read a cached snapshot on the main thread.

### 72.4 JSON

JSON is fine for a small server or a single dungeon. Write atomically (temp file + rename) and keep a backup. Do not write on every click; write on state transitions.

### 72.5 Migration

When a definition ID/section changes, migrate the progress. A completed terminal under an old ID should map to the new ID or be marked legacy. Test an old save.

### 72.6 Restart during a run

On boot, find instances marked `ACTIVE`. If the world/instance still exists, resume; otherwise mark the run failed and notify/refund. Do not leave an `ACTIVE` instance with no world.

### 72.7 Resume

Restore the section/terminal/gate state and the active session (if the player is online). A resumed terminal should show the same puzzle seed/step, or restart the puzzle from the beginning. Document the rule.

### 72.8 Crash consistency

Write the state before emitting the event/reward. If the server crashes after the write but before the event, the event can be re-emitted on boot; idempotency prevents duplication. If it crashes before the write, the action is lost; the player retries.

### 72.9 Unit tests

Test each puzzle’s generator/validator, the section counts, the gate check, idempotency, concurrency, and the persistence mapper. Use a fake clock/random for determinism.

### 72.10 Integration tests

Test the block interaction, GUI open/click, dungeon signal, party completion, and a restart. Use a test server with the exact plugin matrix. A MockBukkit test is useful but not sufficient for inventory/dungeon behavior.

### 72.11 Load test

20 players in 4 sections, 10 terminals, 4 devices, a boss bar, and particles. Measure tick time, inventory open time, and memory. Fix the hot path before adding more puzzles.

### 72.12 Chaos tests

Kill the server mid-terminal, disconnect a player mid-click, duplicate a click event, reload the plugin mid-session, and dispose the instance while a menu is open. The system should fail closed, not duplicate/softlock.

### 72.13 CI

Compile, unit test, YAML/reference/asset validation, package without shading, and a smoke test on a headless server if possible. Emit the compatibility report.

### 72.14 Deployment

Deploy the plugin and the pack/dungeon together. Back up the database. Run a smoke test (open/complete/reset a terminal) before opening the dungeon. Keep the previous jar/pack.

### 72.15 Rollback

If the new version fails, stop the dungeon, restore the jar/pack/database, restart, and verify a terminal. A database rollback must match the plugin schema; do not run an old jar against a new schema without a migration.

### 72.16 Metrics

Track sessions, completions, failures, average solve time, timeouts, gate opens, and duplicate events. A terminal that is never completed may be bugged or too hard. A gate that opens twice is a bug.

### 72.17 Documentation

Document the schema, the state machine, the commands, the test plan, the reset procedure, and the known limitations. A future operator should be able to recover a stuck run.

### 72.18 Pitfalls

Persisting live objects; a schema change with no migration; a write after the event; an `ACTIVE` instance with no world; a resumed session with a new player; a duplicate reward; a rollback with a mismatched schema.

### 72.19 Checklist

Definitions; run state; schema version; SQLite/JSON; migration; restart; resume; crash; unit; integration; load; chaos; CI; deploy; rollback; metrics; docs.

### 72.20 Acceptance

A run survives a restart or fails cleanly; a completed terminal never re-opens; a reward never duplicates; a gate opens once; a stuck session can be reset by an admin; the logs explain the state; the load test passes.

---
