# Part I — Foundations (§1–10)

## 1. How to use this manual

This section defines the contract between the human owner and the coding agent. Read it before touching a pack, a dungeon, or a plugin. The rest of the manual assumes these rules.

### 1.1 What this manual optimises for

It optimises for **shippable playable systems**, not isolated YAML snippets. A feature is a vertical slice: trigger, validation, state, presentation, failure path, cleanup, and a test. Every section gives you the vocabulary and the implementation shape; you still have to run it on the target server.

### 1.2 The four evidence labels

Use **Documented** when the official wiki states the behaviour. Use **Verified pattern** when the behaviour follows from documented primitives but is not spelled out. Use **Architecture recommendation** when you are choosing a design, not describing the plugin. Use **Verify on server** for anything version-sensitive. Put the label in your implementation notes when a choice could surprise the next agent.

### 1.3 The required pre-flight report

Before implementing, report: Minecraft version, server implementation and build, Java runtime and compiler target, exact MythicMobs/Crucible/Dungeons/Citizens/PlaceholderAPI/ModelEngine versions, dungeon deployment mode (classic, continuous, persistent, procedural, one-world), which features are documented for those versions, and whether a custom plugin owns state. Do not write code before this report exists.

### 1.4 Task intake questions

Ask: What starts the feature? Who participates? What is the scope (player, party, room, instance, world, server)? What must be remembered and for how long? What is the presentation? What are success, failure, timeout, and cancel conditions? What must be cleaned up? Which parts must remain editable by YAML authors? Write the answers down; they become the acceptance test.

### 1.5 Assign ownership to one layer

MythicMobs owns entity/skill execution. Crucible owns items, equipment, augments, custom blocks, furniture, and worldgen assets. Dungeons owns instances, rooms, doors, functions, and run lifecycle. Citizens owns persistent NPC identity and navigation. PlaceholderAPI owns display strings. Paper or a custom plugin owns authoritative puzzle state, durable progression, multi-player coordination, and security. One concept should have one owner.

### 1.6 Build the smallest vertical slice

For a terminal: one registered block, one interaction, one inventory, one accepted action, one completion state, one sound, one door update. For a boss phase: one phase state, one transition, one attack, one cleanup. For an item: one right-click, one cost check, one effect, one cooldown. Only add variants and polish after the slice works with one player and then two.

### 1.7 Read the exact page, not a tutorial

Start at the official wiki index for the plugin, then follow the link for the exact mechanic, condition, targeter, trigger, item field, function, or API method. A random tutorial may be for an older major version. If the page and the jar disagree, the jar wins; record the discrepancy in `docs/COMPATIBILITY.md`.

### 1.8 Pin versions in writing

Keep a checked-in compatibility table and a `gradle.properties` or Maven property for every API artifact. Do not use `latest.release`. Do not shade MythicMobs, Crucible, Dungeons, Citizens, or Paper into your jar. Use `provided` or `compileOnly` for plugin APIs and declare `depend` or `softdepend` correctly.

### 1.9 Know the file map

MythicMobs reads `Mobs/`, `Skills/`, `Items/`, `Spawners/`, `DropTables/`, `RandomSpawns/`, `Stats/`, and pack folders. Crucible reads its item, augment, block, furniture, and `worldgen.yml` configuration. Dungeons reads its map folder, `config.yml`, `functions.yml`, rooms, `generation.yml`, and tiles. The exact loader differs by version; check the installed pack loader rather than assuming a folder name.

### 1.10 Use stable identifiers

Identifiers are machine names: no spaces, stable across releases, never derived from a player's display name. Prefix by feature when packs may merge (`F7_Terminal_Color`). Keep display names separate and localisable. Renaming an ID is a migration, not a cosmetic edit; search every reference first.

### 1.11 Make state scoped

Use `SKILL` for one execution, `CASTER`/`TARGET` for an entity context, `WORLD` for world state, and `GLOBAL` only for genuinely server-wide values. Never use a global flag for a party's dungeon progress. For durable player data, use a custom profile repository keyed by UUID; for a run, key by instance ID; for a room, key by instance ID plus room ID.

### 1.12 Design cleanup before the effect

Every temporary speed change, potion effect, camera mode, particle task, title, boss bar, door lock, NPC, block edit, and listener must have a cleanup path. Store the exact modifier, task handle, or region ownership. `endFeature(id, reason)` must be idempotent and must run on success, failure, timeout, quit, dungeon end, reload, and plugin disable.

### 1.13 Fail closed

If an instance, player session, room, terminal, or phase cannot be resolved, do nothing and log a stable diagnostic. Do not guess a nearby instance, do not fall back to a global player, and do not execute a reward because a placeholder looked plausible. A missing target is a bug, not a reason to broadcast.

### 1.14 Validate twice

First parse the YAML and check references; then reload the actual plugin and read the first parser error. A generic YAML parser cannot validate `~onRoomEnter`, a Crucible augment field, a Dungeons function, or an API overload. Runtime validation is a separate layer from text validation.

### 1.15 Prefer event-driven logic

Use a block interaction, movement event, inventory click, dungeon trigger, or Mythic trigger when one exists. Do not poll every player every tick. If a dense movement check is unavoidable, run a bounded task only while that session is active and stop it on every exit path.

### 1.16 Delegate independent work

When a repository is involved, split research, YAML authoring, Java engine work, and test authoring. Assign file ownership, agree on interfaces first, and have one integration owner reconcile IDs, dependencies, and shared state. Parallel agents must not edit the same file without a merge plan.

### 1.17 Definition of done

The feature is done when the exact target server loads it without parser errors, the intended event fires once, state stays isolated to the correct player/room/instance, failure and cleanup paths work, two players do not corrupt it, a restart does not duplicate rewards, and another developer can reproduce it from the checked-in instructions.

### 1.18 Prompt recipes for an agent

For a new skill: “Read sections 5–8, produce the skill line, the metaskill, the variables, the cleanup, and three test cases.” For a dungeon: “Read sections 29–40, choose the dungeon model, draw the phase graph, list functions/triggers, and define instance state.” For a terminal: “Read sections 67–72, define the puzzle families, the inventory contract, and the anti-cheat tests.” For an anime ability: “Read sections 73–77, define cost, counterplay, sure-hit rules, and burnout.”

### 1.19 Anti-patterns to reject

Reject a 100-line monolithic skill, a global variable for party state, a GUI title as proof of completion, a placeholder as authorisation, a permanent attribute modifier with no removal, a `~onTimer:1` scan of all players, a world-name check in one-world mode, and a reward granted from a client-clicked item name. These are predictable sources of duplication, leaks, and exploits.

### 1.20 Quick-start checklist

Record versions; choose the owning layer; write the state model; write the smallest YAML; lint it; reload; trigger it once; test with two players; test disconnect, dungeon end, reload, and restart; verify cleanup; document the reset procedure. Only then add art, extra phases, and reward tables.

---

## 2. Compatibility and version discipline

MythicCraft plugins are powerful because they expose deep hooks. That depth is also why a version mismatch produces silent fallbacks rather than clean errors. This section is the contract for a reproducible build.

### 2.1 Maintain a compatibility matrix

Create `docs/COMPATIBILITY.md` with exact values:

```text
Minecraft:          1.21.x
Server:             Paper <build> / Purpur <build> / Folia <build>
Java runtime:       21
Java compiler:      21
MythicMobs:         <exact version>
MythicCrucible:     <exact version>
MythicDungeons:     <exact version>
Citizens:           <exact version or absent>
PlaceholderAPI:     <exact version or absent>
ModelEngine:        <exact version or absent>
ProtocolLib:        <exact version or absent>
WorldEdit/FAWE:     <exact version or absent>
Party plugin:       <name + version or internal>
Test date:          YYYY-MM-DD
```

### 2.2 Match Minecraft, Java, and build

The server version determines the available entity types, item components, attributes, damage types, and particle names. Java 21 is the safe target for current Paper 1.21.x builds; verify the exact requirement for your build. Do not compile against a newer JDK than the runtime can load, and do not use preview features on a production server.

### 2.3 Paper, forks, and Folia

Paper is the baseline for the APIs in this manual. Purpur adds APIs but should be treated as Paper plus extensions. Folia changes scheduling: world, entity, and region work must use the region/entity schedulers, and a global repeating task may not be legal. If Folia is in scope, design the state machine to be region-affine and test every scheduler call.

### 2.4 MythicMobs version discipline

The wiki’s API page has shown `Mythic-Dist` examples that lag the release. Match the API artifact to the installed jar and read the matching changelog. Trigger names, targeter attributes, stat types, and item component support have changed across 5.x. If a mechanic is missing, check the addon that owns it before assuming a syntax error.

### 2.5 MythicCrucible version discipline

Crucible adds item types, equipment activation, augments, stats, custom blocks, furniture, worldgen, and API helpers. Some API overloads have explicit minimum versions. A method on the current docs page may not exist in an older jar. Pin the Crucible artifact and test the exact item/block path you use.

### 2.6 MythicDungeons version discipline

The generated/procedural dungeon feature is labelled 2.0+, and hierarchical tiles are 2.2+. Do not assume a stable 1.x jar supports rooms, generation config, `placetile`, or the 2.0 triggers. The one-world mode is experimental and changes how instance identity works. Record the deployment mode in the matrix.

### 2.7 Citizens version discipline

Citizens provides NPC identity, traits, navigation, and events. The Dungeons NPC Spawner function requires Citizens and is documented as experimental. A Citizens NPC is not automatically a MythicMob, and a MythicMob is not a Citizens NPC. Test targeting filters (`npc`) and interaction events separately.

### 2.8 PlaceholderAPI version discipline

PAPI expansions register by identifier. MythicDungeons registers `md` automatically. MythicMobs exposes its own placeholders and can parse PAPI values in supported contexts. A placeholder that returns a space or raw `%md_...%` is a resolution failure, not a valid value. Never use a placeholder as authorisation.

### 2.9 ModelEngine version discipline

ModelEngine is the visual model/animation layer. Its Mythic integration uses namespaced components (the docs mention `meg:`). Model state is presentation; it must not be the source of truth for a phase, a puzzle, or a reward. Test model visibility, animation state, and cleanup on entity removal.

### 2.10 ProtocolLib and MythicKeys

Some Crucible triggers (`onPressQ`, `onPressCtrlQ`, key press/release) require ProtocolLib or the MythicKeys plugin/mod. These are client-input-adjacent features: treat the input as a request, validate it server-side, and rate-limit it. Do not make a competitive ability depend on an unverified client key event.

### 2.11 Economy and permission plugins

Vault is the common currency bridge; a currency plugin must exist for `CurrencyGive`/`CurrencyTake`. LuckPerms (or the server’s permission plugin) owns permission checks. Do not store balances in a scoreboard and call it an economy. Do not grant a paid reward from a client-side GUI click without a server-side transaction.

### 2.12 Party plugins

MythicDungeons supports its internal party system and several named party plugins. Choose one authoritative party source. If the custom plugin tracks participants, synchronise at dungeon start and then treat the instance as canonical. Test leader changes, mid-run joins, disconnects, and party size changes.

### 2.13 WorldEdit and FAWE

`FawePaste` and schematic workflows depend on FAWE. Pasting a schematic is a world mutation: run it on the correct thread, define the region, and provide an undo/cleanup path. For deterministic dungeon rooms, prefer Dungeons rooms or tiles over ad-hoc schematic pastes at runtime.

### 2.14 Resource pack and client assets

A server-side item or block definition is not enough if the client lacks the model, texture, or font. Test first join, cached reconnect, fallback item, custom model data, furniture placement, and chunk reload. Keep a `docs/ASSET_INDEX.md` mapping IDs to models, textures, and source files.

### 2.15 Dependency scopes and repositories

Use the official Lumine Maven repository for Mythic artifacts and the documented repository for Dungeons. Declare APIs as `provided`/`compileOnly`. Do not bundle plugin jars. If an API is optional, isolate it behind a bridge and load the bridge only when the plugin is present.

### 2.16 `plugin.yml` / `paper-plugin.yml`

Declare hard dependencies in `depend`, optional ones in `softdepend`. For Paper plugins, use the Paper plugin loader metadata and bootstrap if you need early classloading. Do not call a provider in `onLoad` before the providing plugin has enabled. Log a clear “integration disabled: X absent” message instead of throwing.

### 2.17 Service lookup and readiness

Resolve Bukkit services after `ServerLoadEvent`/`PluginEnableEvent` or in your own `onEnable` after dependency enable. Cache the service, but tolerate a reload that replaces it. Check `isPlayerInDungeon` before `getDungeonInstance`; the latter can return a stale instance the player no longer belongs to.

### 2.18 Reflection is a last resort

Do not use reflection to reach a method that is missing because the dependency is the wrong version. Align the dependency, rebuild, and restart. If reflection is unavoidable for an optional integration, isolate it in one adapter, catch `LinkageError` and `ReflectiveOperationException`, and disable only that adapter.

### 2.19 Upgrade procedure

Read the changelog; back up packs and dungeon maps; upgrade one plugin at a time; run a disposable test server; reload or restart as the plugin requires; re-test one skill, one item, one room, and one API call; then promote. Keep the previous jars and pack snapshot until the new matrix passes.

### 2.20 Compatibility report template

```text
[ ] Exact server/build recorded
[ ] Java runtime and compiler recorded
[ ] Every plugin version recorded
[ ] Dungeon mode recorded (classic/continuous/persistent/procedural/one-world)
[ ] API artifacts pinned to installed jars
[ ] Optional integrations have an absent-plugin path
[ ] Resource pack tested on a clean client
[ ] Upgrade/rollback procedure written
```

---

## 3. YAML fundamentals and the Mythic configuration thought process

YAML is the source language for most of this ecosystem. Most “plugin bugs” are shape bugs: a list where a map was expected, an unquoted colon, a duplicate key, or an ID that does not exist. Think in data structures first, then map them to the plugin schema.

### 3.1 Design the data shape before writing

Sketch the feature as a tree: identifier, display, conditions, triggers, actions, state, cleanup. Then decide which fields belong to MythicMobs, Crucible, Dungeons, or your plugin. If a field has no documented home, do not invent it; move that responsibility to a custom mechanic or plugin.

### 3.2 Spaces, never tabs

Indentation defines structure. Pick two spaces and use them consistently. A tab is a parse error in many loaders and an invisible source of “why is this a child of the wrong key?” bugs. Configure the editor to insert spaces and show whitespace.

### 3.3 Quote risky scalars

Quote strings containing `: `, `#`, braces, brackets, leading `-`, leading `*`, `&`, `!`, `%`, `@`, or text that looks like a boolean/number. `Display: "<aqua>Wayfinder"` is safer than an unquoted string with colons. YAML 1.1 parsers may treat `yes`, `no`, `on`, and `off` as booleans.

### 3.4 Lists are not maps

```yaml
# list of skill lines
Skills:
  - message{m="one"} @self
  - message{m="two"} @self

# map of named values
Variables:
  SomeVariable: something
  AnIntVariable: int/2
```

A `-` introduces a sequence item. A `key: value` introduces a mapping entry. Mixing them produces a valid-looking file with the wrong runtime shape.

### 3.5 Avoid clever YAML features

Standard YAML anchors, merge keys, and custom tags may not survive the plugin’s loader or may be unsupported in a pack file. Prefer explicit repetition or a plugin-level template. If you use anchors, test the exact loader; do not assume they work because a generic parser accepts them.

### 3.6 Comments are for humans, not disable switches

Use `#` for explanation. Do not comment out one mechanic inside an inline metaskill with `#`; the docs note that this can break the whole inline skill. Use the documented placeholder/comment escape (`<#>` or similar) inside inline lists, and test it.

### 3.7 Duplicate keys are dangerous

Some YAML libraries keep the last duplicate silently. A file can parse and still behave differently from what you intended. Use a duplicate-key-aware linter in CI. Pay special attention to copy-pasted `Skills:` blocks and repeated item options.

### 3.8 Case sensitivity is real

Internal IDs, trigger names, condition names, and placeholder paths are generally case-sensitive even when a specific lookup is documented as case-insensitive. Use one casing convention and search references. `~OnAttack` is not `~onAttack`; the trigger parser expects the documented form.

### 3.9 IDs and display names are different things

`F7_Terminal_Color` is an ID. `<aqua>Color Terminal` is a display name. Never use a display name as a key. Never localise an ID. Never rename an ID without a migration that updates mobs, skills, items, functions, and placeholders.

### 3.10 Use MiniMessage where supported

Modern Mythic accepts MiniMessage tags such as `<aqua>`, `<gradient:#...>`, and `<click:...>`. Legacy `&` codes still work in many fields. Pick one style per pack and document it. Special characters that break YAML (apostrophe, colon, braces) have placeholders such as `<&sq>`, `<&co>`, `<&lc>`, `<&rc>`.

### 3.11 Special characters and escaping

Use `<&sq>` for an apostrophe, `<&co>` for a colon, `<&sc>` for a semicolon, `<&eq>` for equals, `<&lc>`/`<&rc>` for braces, `<&lb>`/`<&rb>` for brackets, `<&nm>` for `#`, and `<&nl>` for a newline. This matters inside mechanic arguments, where a literal `;` separates attributes.

### 3.12 Inline versus block syntax

A skill line can be inline:

```yaml
- damage{amount=10;element=FIRE} @target ~onAttack
```

Or expanded for readability:

```yaml
- damage{amount=10;
          element=FIRE;
          ignoreArmor=true} @target ~onAttack
```

The expanded form is still one YAML scalar; the line breaks are inside the braces. Keep the indentation consistent or YAML will split the scalar.

### 3.13 Numbers, ranges, and expressions

Numbers can be fixed (`10`), random ranges (`10to20`, `0.1-0.5` where supported), or expressions/placeholders in premium-aware fields. Do not assume every numeric field accepts a range or a math expression; check the field’s page. Use `to` for ranges that may include negatives.

### 3.14 Booleans and truthiness

Use `true`/`false` in YAML. In Mythic conditions, a condition line often ends with an action (`true`, `false`, `power 2`, `cast Skill`, `castinstead Skill`, `orElseCast Skill`), not a YAML boolean. Do not confuse the two layers.

### 3.15 Encoding and line endings

Use UTF-8 without a BOM. Avoid smart quotes and non-breaking spaces. Keep consistent line endings; mixed CRLF/LF is usually harmless but can confuse diff-based review and some custom loaders. Do not paste formatted text from a word processor into YAML.

### 3.16 One concept per file

Small files isolate reload errors. A suggested pack layout:

```text
plugins/MythicMobs/Packs/F7/
  packinfo.yml
  Mobs/
    WitherLords.yml
  Skills/
    Maxor.yml
    Storm.yml
    Goldor.yml
    Necron.yml
  Items/
    WitherBlades.yml
  DropTables/
    F7.yml
  Stats/
    stats.yml
  worldgen.yml
```

Crucible and Dungeons assets may live in separate plugin folders; confirm the loader.

### 3.17 Pack metadata and load order

A pack can group files and declare dependencies. Use a stable pack name, a version, and a description. If two packs define the same ID, the last loader wins or the plugin errors; treat duplicate IDs as a build failure. Keep a generated ID index.

### 3.18 Templates reduce repetition, but hide ownership

Mob and item templates are useful for shared options. They also make it harder to see which file owns a value. Use templates for genuinely shared defaults, not for every field. Document the template chain and test an override.

### 3.19 A safe mob + skill skeleton

```yaml
# Mobs/GuideWisp.yml
GuideWisp:
  Type: ALLAY
  Display: "<aqua>Wayfinder"
  Health: 20
  Options:
    NoAI: true
    Silent: true
  Skills:
    - skill{s=GuideWisp_Welcome} @trigger ~onInteract

# Skills/GuideWisp.yml
GuideWisp_Welcome:
  Cooldown: 3
  Skills:
    - message{m="<aqua>The archive is through the eastern door."} @trigger
    - sound{s=block.amethyst_block.chime;v=1;p=1.2} @trigger
```

This is deliberately small: one entity, one trigger, one metaskill, one target. Add visuals only after it works.

### 3.20 A generic YAML lint script

```python
from pathlib import Path
import yaml

class UniqueKeyLoader(yaml.SafeLoader):
    pass

def no_duplicates(loader, node, deep=False):
    mapping = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in mapping:
            raise ValueError(f"duplicate key: {key}")
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping

UniqueKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, no_duplicates
)

errors = []
for path in Path("plugins/MythicMobs/Packs").rglob("*.yml"):
    try:
        yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)
    except Exception as exc:
        errors.append((path, exc))

for path, exc in errors:
    print(f"YAML ERROR {path}: {exc}")
raise SystemExit(1 if errors else 0)
```

A generic parse is step one only. It does not prove that `~onRoomEnter`, a Crucible field, or a Dungeons function exists.

---

## 4. Validation, reloading, and debugging

The goal is not “the file parses”. The goal is “the intended event fires once, on the intended target, with the intended state, and cleans up”. Validate in layers and keep the evidence.

### 4.1 The six validation layers

1. Text: indentation, tabs, duplicate keys, quoting, encoding.
2. Generic parse: valid YAML.
3. Reference: every mob/skill/item/function/room ID exists and matches case.
4. Plugin parse: reload the plugin and read the first error.
5. Runtime: trigger it in a controlled world and observe targets, timing, state.
6. Regression: reload, reconnect, restart, and test with two players.

### 4.2 Start with a text lint

Use an editor with YAML support, a pre-commit hook, and a duplicate-key-aware parser. Search for tabs, smart quotes, `#` inside unquoted values, and `: ` inside unquoted display names. Fix text errors before involving the plugin.

### 4.3 Parse with a real YAML library

PyYAML or SnakeYAML will catch structural errors. Use `safe_load` for generic files and a custom loader for duplicate keys. Do not use a regex “parser”; it will accept invalid YAML and reject valid multi-line scalars.

### 4.4 Check references, not just syntax

Build an index of internal IDs from the pack, then scan skill lines, item fields, spawner `MobName`, dungeon `Mob Spawner`, and function references. Report unknown IDs with file and line. A typo in a skill name often fails silently at runtime.

### 4.5 Validate the plugin schema

After a reload, read the console from the first error, not the final “loaded N skills” summary. A pack can load 99% and still have one broken skill. If the plugin supports a test command (`/mm test cast`, `/md testdoor`), use it on a disposable server.

### 4.6 Use a disposable test world

Create a flat test world with a known spawn, a target dummy, a second player account, and a dungeon test instance. Keep test-only mobs and items out of production packs. A test world lets you reproduce targeter and timing bugs without polluting the live map.

### 4.7 Reload one family at a time

Reload skills, then items, then mobs, then dungeons, as the plugin supports. Do not reload all plugins as a substitute for reading an error. Some spawner files must not be edited externally while loaded; stop the server or use in-game commands as documented.

### 4.8 Read the first parser error

Plugin logs often cascade: one unknown mechanic causes a skill to fail, which causes a mob to fail, which causes a dungeon function to fail. Fix the first error and reload. Do not “fix” downstream symptoms before the root cause is clear.

### 4.9 Trigger the smallest case

Use `/mm test cast <skill> <caster>` or an item right-click on a test dummy. Observe: Did the trigger fire? Did the targeter select anything? Did a condition reject it? Did the mechanic run but produce no visible effect? Separate those four questions.

### 4.10 Test failure paths

Test the wrong item, the wrong player, the wrong room, a full inventory, a dead player, a disconnected player, a stale GUI, a missing instance, a reload mid-session, and a restart mid-session. A feature that only works on the happy path is not done.

### 4.11 Put the checks in CI

Run Java compilation against pinned APIs, unit tests for puzzle/state logic, YAML parse and duplicate-key checks, reference checks, and a packaging check that no provided plugin API is shaded. Emit the compatibility report as an artifact.

### 4.12 Add a pre-commit hook

Run the YAML linter and the reference checker on changed files. Fast feedback prevents a broken pack from reaching a test server. Keep the hook optional for docs-only changes.

### 4.13 Log stable IDs, not objects

```text
[F7] instance=<id> phase=GOLDOR section=2 terminals=3/4 levers=1/2 device=0/1
[F7] terminal transition: instance=<id> terminal=<id> READY -> ACTIVE actor=<uuid>
[F7] gate open: instance=<id> section=2 event=<event-id>
```

Do not log entire inventories, player data, or secrets. Stable IDs make a bug report actionable.

### 4.14 Distinguish “no target” from “no trigger”

A skill that does nothing may have fired with no target, failed a condition, used a trigger the entity does not support, or used a mechanic that needs a different target type. Add a temporary `message` at the top of the metaskill, then at the targeter, then at the effect. Remove the probes after diagnosis.

### 4.15 Know the common silent failures

Unknown skill IDs, case-mismatched IDs, a metaskill with `CancelIfNoTargets: true` and no targets, a trigger placed in a metaskill instead of a mob, a targeter that excludes the intended entity type, a condition that evaluates the caster instead of the target, and a GUI click that is cancelled before the handler runs.

### 4.16 Performance validation

Measure with timings or a profiler, not intuition. Look for per-tick particle tasks, repeated `@EntitiesInRadius` scans, inventory refreshes every tick, and database calls on the main thread. A skill that looks cheap can be expensive when 40 mobs cast it every second.

### 4.17 Rollback plan

Keep the previous pack and jar. If a reload breaks a live dungeon, stop the instance, restore the pack, restart, and re-test. Do not attempt to “hotfix” a live instance with a half-loaded pack; finish or dispose the instance first.

### 4.18 Sign-off record

Record the test date, exact versions, the commands used, the observed result, and any known limitation. A future agent should be able to reproduce the test without reading the chat log.

### 4.19 A minimal test matrix

| Case | Expected |
|---|---|
| One player, correct use | effect once, cost once, cooldown starts |
| One player, wrong target | no effect, no cost, clear feedback |
| Two players, shared terminal | one completion event, second sees “already solved” |
| Disconnect mid-session | session cleaned or resumable, no duplicate reward |
| Dungeon end mid-session | menus closed, tasks cancelled, state disposed |
| Reload mid-session | no orphaned tasks, no duplicate listeners |
| Restart mid-session | persisted state resumes or run is marked failed |

### 4.20 Debug command checklist

`/mm test cast`, `/mm items get`, `/mm mobs spawn`, `/mm reload`, `/md reload`, `/md testdoor`, `/papi parse me <placeholder>`, and your plugin’s `/feature debug` command. Put the exact commands in the README so the next agent does not guess.

---

## 5. MythicMobs execution model

A Mythic skill is not a script that runs top to bottom in a vacuum. It is a tree of mechanics with a caster, targets, a trigger, an origin, conditions, and a queue. Understanding that tree is the difference between “it works once” and “it works under load”.

### 5.1 The four building blocks

- **Mechanic:** what happens (`damage`, `particle`, `projectile`, `message`).
- **Targeter:** who or where it happens (`@self`, `@target`, `@PIR`).
- **Trigger:** what starts it (`~onAttack`, `~onInteract`, `~onTimer:20`).
- **Condition:** whether it is allowed (health, distance, faction, variable, dungeon state).

When debugging, inspect these separately. A skill can fire, select no target, fail a condition, and still look “broken”.

### 5.2 The skill line grammar

```text
mechanic{arg=value;arg2=value} @targeter{arg=value} ~onTrigger <health modifier> <chance>
```

Only the mechanic is mandatory. `@targeter` defaults to the trigger or caster depending on context, which is why omitting a targeter is a common mistake. Health modifiers and chance are optional and come after the trigger.

### 5.3 Caster, target, trigger, origin

- **Caster:** the entity executing the skill (usually the mob).
- **Target:** the inherited target of the current metaskill.
- **Trigger:** the entity that caused the skill tree (the attacker, the interacting player, the room entrant).
- **Origin:** the location a metaskill casts from; defaults to the caster and is overridden by projectiles and `origin` attributes.

These are not interchangeable. `@trigger` is not `@target`; `@origin` is not `@self`.

### 5.4 The SkillTree is an execution context

A SkillTree is created when a mechanic fires. It holds skill-scoped variables, event data, and the metaskills in that run. It is **not** a player-facing progression tree. If you need unlocks, prerequisites, points, and respecs, build a progression service in a plugin and call Mythic skills as effects.

### 5.5 Metaskill calls create child contexts

A `skill{s=Child} @target` call creates a child metaskill context. It inherits caster, target, trigger, origin, and skill variables unless overridden. A targeter inside the child overrides the inherited target. A delay inside the child lets the parent continue while the child waits.

### 5.6 The queue is ordered, with delays

Mechanics run in list order. A `delay 20` pauses the remaining mechanics in that metaskill for 20 ticks. If a child has a delay, the parent resumes and the child continues later. This is not a thread; it is a queued skill execution. Do not assume two branches are synchronised unless you design them to be.

### 5.7 Power scales mechanics

Some mechanics scale with the caster’s power level or a condition action (`power 2`). Damage, projectile range, and velocity may be affected by power. Do not double-apply power by also multiplying the damage manually. Check the mechanic’s `poweraffects...` attributes.

### 5.8 Cooldowns are per caster and per metaskill

A metaskill `Cooldown: 10` is ten seconds for the same caster. Use `OnCooldownSkill` for feedback, `SkillOnCooldown` to test, and `<caster.skill.name.cooldown>` to display. A global cooldown is a different mechanic. Do not implement a cooldown with a global variable unless you need cross-caster sharing.

### 5.9 Auras are timed, event-driven status effects

`aura{auraName=...;duration=...;interval=...;onTick=...;components=[...]}` applies a named status to a target. Components can react to attack, damage, block break, chat, and more. Auras support stacks, charges, refresh rules, and cancel conditions. Use them for buffs, debuffs, channels, and “while active” effects.

### 5.10 Totems are stationary anchors

`totem{...}` places an invisible anchor that pulses its `onHit` skill to entities in radius. It inherits the projectile attribute family, so the useful knobs are `charges` (`ch`), `maxDuration` (`md`), `interval` (`i`), `onTick`/`onHit`, `hRadius`/`vRadius` (`r`), `yOffset`, `hugSurface`, and `stopAtEntity`. Use it for ground fields, ritual circles, checkpoints, and non-damaging area prompts.

```yaml
RitualCircle:
  Skills:
    - totem{ch=0;md=200;i=10;
        onTick=RitualCircle_Tick;
        onHit=RitualCircle_Hit} @selflocation

RitualCircle_Tick:
  Skills:
    - particle{p=END_ROD;a=4;hs=1.2;vs=0.2} @origin
    - sound{s=block.amethyst_block.chime;v=0.4;p=1.2} @origin

RitualCircle_Hit:
  Skills:
    - damage{a=2;element=CURSED}
```

A totem is not a region database. Store authoritative field state (who is inside, which rune is active, whether the ritual is complete) in the plugin or dungeon session; the totem is a timer and a visual. Give it an owner, a duration, and a cleanup path. If the caster dies or the instance ends, remove the totem; a totem that outlives its encounter is a lag source.

### 5.11 Projectiles are meta-entities with callbacks

`projectile{...}` fires a meta-projectile with `onStart`, `onTick`, `onHit`, `onEnd`, `onHitBlock`, and bullet types (arrow, block, item, mob, display, ModelEngine). It can be a meteor, a tracking orb, or a visual beam. The `@origin` targeter is how you draw at the projectile’s current location.

### 5.12 Conditions can change control flow

A condition action can be `true`, `false`, `power <multiplier>`, `cast <skill>`, `castinstead <skill>`, or `orElseCast <skill>`. This is a lightweight branching system. Use it for “if the target is a player, cast the player variant; otherwise cast the mob variant”.

### 5.13 Sync, async, and event cancellation

`CancelEvent` works when the skill tree is running in a synchronised manner. If you delay or fork, the event may already be resolved. Design event-cancelling skills (e.g., a parry that cancels damage) to run synchronously at the trigger, and put presentation in a child skill.

### 5.14 Inheritance is a feature and a hazard

A child metaskill without a targeter inherits the parent’s targets. That is convenient for “apply this to everyone we already selected”, and dangerous when a child is reused with a different intent. Make inheritance explicit in comments and tests; give the child its own targeter when it must be independent.

### 5.15 Target filters are not conditions

`target=players`, `ignore=animals`, `targetsamefaction=true`, and `limit=2` are targeter filters. A condition rejects the caster or target after selection. A filter changes who is selected. Using a condition where a filter belongs can cause a skill to select 50 entities and then reject 49, wasting work.

### 5.16 The origin can be moved

`@Origin`, `fromorigin=true`, and the `origin` universal attribute let a metaskill cast from a projectile, a totem, or a stored location. This is how you make a beam originate from a floating orb rather than the caster’s feet. Test the origin’s world and line of sight.

### 5.17 What “no target” means

`CancelIfNoTargets` defaults to true for metaskills. If a targeter returns nothing, the metaskill cancels. That is usually correct, but it can hide a bug: the skill fired, selected nothing, and produced no message. Add a fallback targeter (`fallback=@self`) only when a self-cast is meaningful.

### 5.18 Debug the tree, not the symptom

Add a temporary message at the top of the parent, at the child call, and at the effect. Use `/mm test cast` with a known caster. Check the console for parser errors before runtime. If the effect is invisible, verify the particle name, the audience, and the target location.

### 5.19 A mental model diagram

```text
Trigger event
  -> SkillTree (skill variables, event data)
     -> Metaskill A (caster, targets, trigger, origin)
        -> Mechanic 1 -> targeter -> condition -> effect
        -> delay
        -> skill{s=B} -> Metaskill B (inherits or overrides)
           -> Mechanic 2 ...
```

Every bug belongs to one of those boxes. Name the box before changing the YAML.

### 5.20 A worked example

```yaml
F7_Storm_PillarSlam:
  Cooldown: 8
  Conditions:
    - stance{stance=CHARGING} true
  Skills:
    - sound{s=entity.lightning_bolt.thunder;v=2;p=0.8} @self
    - delay 10
    - damage{a=18;element=LIGHTNING;ignoreArmor=true} @EntitiesInRadius{r=6;target=players}
    - particle{p=EXPLOSION_EMITTER;a=1} @self
    - setstance{stance=IDLE} @self
```

The trigger belongs on the mob (`~onTimer:20` or a dungeon signal). The metaskill owns the sequence and the stance transition. The damage targets only players in radius. The sound and particle are presentation. This is a complete vertical slice.

---

## 6. Skill-line grammar in practice

This section turns the grammar into habits. The goal is a skill line that another author can read without opening five wiki pages.

### 6.1 Start with the verb

Choose the mechanic first: `damage`, `potion`, `teleport`, `projectile`, `summon`, `message`. The verb determines whether the skill needs an entity target, a location target, or no target. Writing the targeter before the verb often produces a targeter that the mechanic cannot use.

### 6.2 Add only the arguments you need

Every mechanic has defaults. `damage{a=10}` is enough for a simple hit. Add `ignoreArmor`, `element`, `preventKnockback`, or `damagecause` only when the design requires them. A long argument list is harder to review and more likely to contain a typo.

### 6.3 Put the targeter after the mechanic

```yaml
- damage{a=8} @target
- particle{p=FLAME;a=20} @self
- message{m="<red>No."} @trigger
```

The targeter selects the context for that mechanic. If the mechanic is location-based, an entity target is converted to its location (documented). If the mechanic is entity-based, a location target may not work.

### 6.4 Put the trigger only on the mob or item

Triggers belong in the mob’s `Skills:` list or the item’s `Skills:` list. They do not belong inside a metaskill. A trigger in a metaskill is ignored or causes a parse warning; the skill will not fire the way you expect. Use a `skill{s=...}` call from the mob to start the metaskill.

### 6.5 Health modifiers are a quick gate

`=90%`, `<50%`, `=30%-50%`, `<2000`, `>500` are health gates. `=90%` fires once when the mob crosses below 90%; `<50%` can fire repeatedly while below 50% if the trigger repeats. Use a stance or a variable if you need a one-shot phase transition.

### 6.6 Chance is the last token

`0.5` at the end of the line is a 50% chance. `1.0` is always. Chance is evaluated per execution. Do not use chance for deterministic phase logic; use a condition or a state variable.

### 6.7 Inline conditions are compact gates

```yaml
- damage{a=6} @target ~onAttack ?target.hp{>10}
```

Inline conditions use `?` and are evaluated in the mechanic context. They are useful for small filters, but complex logic belongs in `Conditions`/`TargetConditions` where it is readable and testable.

### 6.8 Multiple targeters are evaluated in order

A line can have more than one targeter; each returns a set, and the mechanic receives the combined/overridden result according to the mechanic’s rules. Do not assume a union if the documentation says the last targeter overrides. Test with two distinct targets.

### 6.9 Fallbacks prevent silent no-ops

```yaml
- damage{a=4} @Target{fallback=@Trigger}
```

If the mob has no target, the fallback selects the trigger. Use fallbacks for utility skills, not for combat skills where a missing target should be a deliberate no-op.

### 6.10 Limits and sorting control mass effects

```yaml
- damage{a=6} @PlayersInRadius{r=12;limit=3;sort=NEAREST}
```

`limit` caps the number of targets; `sort` orders them; `skipTargetsUpToIndex` (stuti) skips the first N. This is how you make “hit the 3 nearest”, “hit the lowest-health”, or “hit everyone except the tank”.

### 6.11 Filters belong in the targeter

Use `target=players`, `target=mythic`, `ignore=animals,monsters`, `targetsamefaction=false`, `targetowner=false`. The exact filter vocabulary is documented in the targeter page. A filter that excludes the intended entity is a common cause of “the skill does nothing”.

### 6.12 Target conditions filter inherited targets

`TargetConditions` in a metaskill evaluates the inherited targets and keeps only those that pass. This is different from a targeter filter because it can use conditions (health, distance, variables, dungeon state) rather than static entity categories.

### 6.13 Use aliases sparingly

`@PIR` is shorter than `@PlayersInRadius`, but a reader may not know it. Use full names in shared packs and aliases in dense ability files where the team has agreed on them. Be consistent; mixing styles slows review.

### 6.14 Whitespace is syntax

`mechanic {a=1}` with a space may parse differently from `mechanic{a=1}`. Put the targeter on the same line as the mechanic. Keep the trigger on the same line. If you expand arguments, keep the closing `}` on the mechanic’s line and do not insert a blank line inside the scalar.

### 6.15 Comments cannot go inside an argument list

A `#` inside `{...}` may become part of the value or terminate the scalar. Put comments above the skill line. For inline metaskills, use the documented escape rather than `#`.

### 6.16 A readable combat line

```yaml
- damage{amount=12;
         element=CURSED;
         ignoreArmor=true;
         preventKnockback=true} @Target
```

This is one scalar spread over lines. It is readable and valid as long as the indentation stays inside the list item.

### 6.17 Common mistakes

Missing `@targeter`; a trigger inside a metaskill; an unknown skill ID; a condition on the wrong context; `@Trigger` on a trigger that has no entity; a particle name that does not exist on the client version; a sound key with the wrong namespace; a `delay` that is shorter than the effect’s own duration.

### 6.18 Test one line at a time

Build a test mob with one skill line. Cast it. Add the targeter. Cast it. Add the condition. Cast it. Add the effect. Cast it. This is slower for the first line and much faster for the fifth, because you always know which change broke it.

### 6.19 A test harness mob

```yaml
TestDummy:
  Type: ZOMBIE
  Display: "<gray>Test Dummy"
  Health: 1000
  Options:
    NoAI: true
    Silent: true
    PreventSunburn: true
  Skills:
    - skill{s=Test_OnHit} @trigger ~onInteract
```

Use a command or an item to cast the skill under test at the dummy. Keep the dummy out of production spawns.

### 6.20 Cheat sheet

```text
mechanic{args} @targeter{args} ~onTrigger <health> <chance>
@self @target @trigger @origin @PIR @EIR @Line @Ring
~onAttack ~onDamaged ~onInteract ~onTimer:20 ~onDeath
Conditions: caster | TargetConditions: target | TriggerConditions: trigger
```

---

## 7. Metaskills, composition, and reuse

Metaskills are how you stop writing the same five mechanics in every mob. They are also how you create hidden coupling. Treat them as functions with a contract.

### 7.1 A metaskill is a named skill list

```yaml
F7_Common_Telegraph:
  CancelIfNoTargets: false
  Skills:
    - sound{s=block.note_block.bell;v=1;p=0.7} @self
    - particle{p=END_ROD;a=20;hs=0.4;vs=0.4} @self
```

The internal name is the contract. It must be unique, contain no spaces, and remain stable across releases.

### 7.2 The useful fields

`CancelIfNoTargets`, `Hidden`, `Conditions`, `TargetConditions`, `TriggerConditions`, `FailedConditionsSkill`/`OnFailSkill`, `Cooldown`, `OnCooldownSkill`/`OnCooldownSkills`, `Skill`, and `Skills`. Only `Skills` is required. `Hidden: true` removes a helper from command suggestions without disabling it.

### 7.3 Cooldowns are per caster

`Cooldown: 10` is ten seconds per caster. Use `OnCooldownSkill` to play a “not ready” sound. Use `SetSkillCooldown` to change it dynamically. Use `<caster.skill.name.cooldown>` to display it. Do not put a cooldown on a helper that is called from multiple abilities unless you intend them to share it.

### 7.4 Conditions evaluate the caster

`Conditions:` checks the caster (or its location). A condition such as `health{h=>10}` checks the mob, not the player it is attacking. If you need to check the player, use `TargetConditions` or `TriggerConditions`.

### 7.5 TargetConditions filter inherited targets

They keep only the inherited targets that pass. If none pass, the metaskill cancels by default. This is the correct place for “only players within 5 blocks”, “only targets without the shield aura”, or “only enemies in the same dungeon room”.

### 7.6 TriggerConditions evaluate the cause

They check the entity that triggered the skill tree. Use them for “the player must be sneaking”, “the attacker must have a weapon”, or “the interacting player must have the key”. Do not use a caster condition for a trigger property.

### 7.7 FailedConditionsSkill gives feedback

```yaml
F7_Door_Open:
  Conditions:
    - variableequals{var=global.f7_gate;value=OPEN} true
  OnFailSkill: F7_Door_Locked
  Skills:
    - ...
```

`OnFailSkill` can be a metaskill name or an inline list. Use it to play a locked sound and message instead of failing silently.

### 7.8 OnCooldownSkill gives a second chance

`OnCooldownSkill` runs when the metaskill is on cooldown. It can be a lower-tier ability (a chain of fallbacks) or a “not ready” cue. Do not put a long cooldown on the fallback or you create a dead ability.

### 7.9 `Skill:` versus `Skills:`

`Skill: <name>` executes another metaskill’s mechanics before the current `Skills:` list, in the same SkillTree, ignoring the other metaskill’s conditions and cooldown. `Skills:` is the normal ordered list. Use `Skill:` for “inline this helper now”; use `skill{s=...}` for a child context with its own conditions/cooldown.

### 7.10 Inheritance is the default

A child called with no targeter inherits the parent’s targets. This is why a helper can be reused for “all selected players” without repeating the targeter. It is also why a helper called from a single-target ability can unexpectedly hit everyone.

### 7.11 Override when independence matters

Give the child an explicit targeter when it must select its own targets. Example: parent selects all players in a room; child selects only the caster’s owner for a private message. The explicit `@Owner` overrides the inherited room target.

### 7.12 Chain filters deliberately

You can filter the same target set across multiple metaskills:

```yaml
Boss_Phase2:
  Skills:
    - skill{s=Boss_AllPlayers_Message}
    - delay 20
    - skill{s=Boss_ClosePlayers_Message}   # TargetConditions distance < 5
    - delay 20
    - skill{s=Boss_MeleePlayers_Knockback} # TargetConditions distance < 2
```

Each child sees the inherited set and applies its own `TargetConditions`. This is a clean way to build distance-based escalation.

### 7.13 Skill parameters reduce duplication

Premium skill parameters pass values from the call to the metaskill:

```yaml
ShadowDamage:
  Skills:
    - damage{amount=<skill.damage>;element=SHADOW} @target

Mob1:
  Skills:
    - skill{s=ShadowDamage;damage=20} @target ~onAttack
```

Reserved names (`skill`, `s`, `cooldown`, `delay`, `repeat`, `power`, `branch`, etc.) cannot be used as parameters. Document the parameter contract at the top of the skill file.

### 7.14 Inline metaskills are for short local sequences

```yaml
- skill{s=[
    - message{m="<gray>...}</gray>"}
    - delay 20
    - sound{s=block.glass.break;v=1;p=1.4}
  ]} @trigger
```

Inline skills lose the metaskill fields (conditions, cooldown, fail skill). Use the universal `cooldown` attribute or a named metaskill when you need those. Commenting out a line inside an inline list with `#` can break it; use the documented escape.

### 7.15 Nesting is allowed, recursion is not free

A metaskill can call another, which can call another. Deep nesting is hard to debug and can create loops. Keep a call-depth budget (for example, no more than four levels for a combat ability) and never let a skill call itself without a terminating condition.

### 7.16 Name for intent, not implementation

`F7_Goldor_Terminal_Complete` is better than `Skill_03`. Prefix by feature, then by phase, then by action. A reader should know where it belongs and what it does from the name. Keep display text out of the ID.

### 7.17 Decompose by responsibility

One metaskill should do one thing: telegraph, select, damage, reward, cleanup. A 60-line metaskill that does all five is hard to reuse and impossible to test in isolation. The extra file is cheaper than the debugging session.

### 7.18 A composition example

```yaml
Hyperion_WitherImpact:
  Cooldown: 0.15
  Conditions:
    - variableInRange{var=caster.mana;value=300to999999} true
  Skills:
    - skill{s=Hyperion_PayCost}
    - skill{s=Hyperion_Blink}
    - delay 1
    - skill{s=Hyperion_Implode}
    - skill{s=Hyperion_Shield}
```

Each child has one responsibility. `PayCost` checks and subtracts mana. `Blink` validates the destination. `Implode` damages the area. `Shield` applies resistance and absorption. You can test each child independently.

### 7.19 Review checklist

Does the metaskill have one job? Is the targeter explicit? Are conditions on the right context? Is the cooldown intentional? Is there a fail/cooldown path? Does it clean up auras/tasks? Is it called from a trigger that actually exists? Is the name stable and prefixed?

### 7.20 The hidden-cost rule

Every metaskill call has a cost: a tree allocation, target resolution, condition evaluation, and possibly a delay task. A chain of 30 tiny metaskills per tick is more expensive than one well-written skill. Measure before optimizing, but do not build a metaskill per particle.

---

## 8. Variables, scopes, and persistent state

Variables are the memory of the skill system. The hard part is not setting a value; it is deciding where the value lives, who can change it, and when it disappears.

### 8.1 The five scopes

`SKILL` lives for the current skill tree. `CASTER` lives on the casting mob. `TARGET` lives on the target. `WORLD` lives on the world. `GLOBAL` lives on the server. The scope determines lifetime and sharing, not durability; do not assume a caster variable survives a restart unless the mob is persistent and the plugin version supports it.

### 8.2 The type family

Numbers (`INTEGER`, `FLOAT`, `LONG`, `DOUBLE`), `STRING`, `BOOLEAN`, `SET`, `LIST`, `MAP`, `LOCATION`, `VECTOR`, `TIME`, `METASKILL`, and `ITEM`. Types are generally interchangeable where a conversion makes sense, but a nonsensical conversion errors. Choose the type that matches the operation you will perform.

### 8.3 Naming rules

Use `scope.name` shorthand, and never put a dot inside the variable name; the dot is the scope/path separator. Use lowercase snake case (`caster.ce_current`). Prefix by feature (`f7.gate_state` is a world variable, `caster.hyperion_mana` is a caster variable). Keep names short enough to read in a placeholder.

### 8.4 Setting a value

```yaml
- setvariable{var=caster.ce_current;type=DOUBLE;val=100} @self
- setvariable{var=skill.step;type=INTEGER;val=0} @self
- setvariable{var=global.f7_event;type=STRING;val="GOLDOR"} @self
```

`setvariable` initializes and overwrites. Use `type=` explicitly; do not rely on inference for values that will be used in math.

### 8.5 Adding and subtracting

```yaml
- variableadd{var=caster.ce_current;amount=25} @self
- variablesubtract{var=caster.ce_current;amount=50} @self
```

For numbers, this is arithmetic. For strings, add appends and subtract removes substrings. For sets, add inserts a unique value and subtract removes it. For lists, subtract uses an index. For maps, add takes `key=value` pairs and subtract takes a key.

### 8.6 Variable math

`variablemath` performs a calculation and writes the result. Use it for clamping, percentages, and derived values. Keep formulas short and readable; a 200-character formula in YAML is a maintenance hazard. For complex math, compute in Java and pass the result as a parameter.

### 8.7 Placeholder output

`<caster.var.ce_current>`, `<skill.var.step>`, `<target.var.title>`, `<global.var.f7_event>`. Use the correct scope. A placeholder that reads a variable the current context does not have returns nothing or a default; it does not throw a helpful error.

### 8.8 Defaults prevent blank UI

`<target.var.title{default=wanderer}>` supplies a fallback. Use defaults for display and for optional state. Do not use a default as a substitute for initializing persistent state; the default hides the fact that the value was never set.

### 8.9 Nested variables are powerful and fragile

You can nest placeholders, but the parser can mis-handle a variable used both alone and inside another placeholder in the same string. Parse the inner value into a second variable first:

```yaml
- setvariable{var=skill.key;type=STRING;val=<caster.var.selected>}
- setvariable{var=skill.value;type=STRING;val=<caster.var.<skill.key>>}
- message{m="<skill.var.value>"} @self
```

### 8.10 Lists are ordered

`setvariable{type=LIST;val=a,b,c}` creates an ordered list. Access with `<caster.var.list.0>`. Add appends; subtract removes by index. Use a list for a sequence of phases or a queue of checkpoints. Do not use a list for membership tests; use a set.

### 8.11 Sets are unique and unordered

Use a set for “which runes have been activated” or “which players have the key”. Adding an existing value is a no-op. Do not depend on iteration order. If order matters, use a list and validate duplicates yourself.

### 8.12 Maps are key-value state

`setvariable{type=MAP;val="gate=closed;boss=storm"}`. Access with `<caster.var.map.gate>`. Add with `gate=open`. Subtract by key. Maps are useful for small records, but they are not a database; use a plugin repository for durable structured state.

### 8.13 Locations and vectors

`LOCATION` stores world/x/y/z; `VECTOR` stores x/y/z. Use `setvarloc` to capture a targeter location, and `@VariableLocation` to target it later. Locations are world-sensitive; a location from one dungeon instance must not be used in another.

### 8.14 Item variables

`ITEM` stores an ItemStack, with prefixes `mythic:`, `slot:`, `material:`, and `drop:`. On older versions, serialization can lose data; keep item variables temporary and use `slot:` rather than an itemstack placeholder. Use item variables for GUI buttons, rewards, and augment checks.

### 8.15 Persistence is a plugin responsibility

Mythic variables are not a durable player database. Use a custom profile repository (PDC for small local metadata, SQLite for structured state) keyed by UUID. Load on join, cache in memory, write asynchronously, and expose read-only placeholders to Mythic. Do not store a player’s entire progression in a `GLOBAL` map.

### 8.16 Player state versus run state

Player state: unlocks, currencies, selected class, permanent upgrades. Run state: current phase, lives, terminal progress, domain timer. Room state: puzzle sequence, door state, spawn wave. Keep these in separate objects with separate lifetimes. A run ending must not delete a player’s unlocks.

### 8.17 Cleanup variables

When a run ends, unset run-scoped variables (`variableunset`) and remove temporary auras. When a player quits, persist the durable values and discard the session values. A stale `caster.ce_current` on a reused mob is a common source of “the boss starts with no mana” bugs.

### 8.18 Anti-patterns

A global flag for party progress; a variable name with a dot; a nested placeholder used twice; a numeric value stored as a string and compared with `>`; a per-player value stored on a shared mob; a durable value stored only in a `SKILL` variable. These are predictable failures.

### 8.19 A cursed-energy pool example

```yaml
CE_Init:
  Skills:
    - setvariable{var=caster.ce_max;type=DOUBLE;val=100} @self
    - setvariable{var=caster.ce_current;type=DOUBLE;val=100} @self
    - setvariable{var=caster.ce_regen;type=DOUBLE;val=2} @self

CE_RegenTick:
  Skills:
    - variableadd{var=caster.ce_current;amount=<caster.var.ce_regen>} @self
    - variablemath{var=caster.ce_current;equation="min(<caster.var.ce_current>,<caster.var.ce_max>)"} @self
```

The clamp prevents overflow. The regen tick is a metaskill called by an aura or a timer, not a global scan.

### 8.20 Debugging variables

Print them: `message{m="CE=<caster.var.ce_current>/<caster.var.ce_max>"} @self`. Print the scope you think you are writing. If the value is blank, the variable was never set in that scope. If it is stale, the scope outlives your feature. If it is shared, you used `GLOBAL` or a shared caster.

---
## 9. Math, placeholders, and time

Mythic’s expression layer is powerful enough to build real combat formulas, and fragile enough that a misplaced parenthesis becomes a live balance bug. Keep formulas small, name intermediate values, and test the boundaries.

### 9.1 Where math is allowed

Math expressions are accepted in documented expression-aware fields, not everywhere. Damage amounts, variable math, some spawner values, and premium-aware attributes are common. A field that expects a literal may reject an expression or treat it as a string. Check the field page before assuming.

### 9.2 Arithmetic operators

The documented family includes `+`, `-`, `*`, `/`, `^`, `%`, and comparisons. Use parentheses to make precedence explicit. `a + b * c` is not `(a + b) * c`. If the formula is longer than one line, break it into named variables.

### 9.3 Utility functions

Common functions include `sqrt`, `min`, `max`, `abs`, `clamp`, `random`, `sin`, and `cos`; exact availability depends on the build. Use `clamp` for resource pools and percentages. Use `min`/`max` instead of a chain of conditions when the rule is a simple bound.

### 9.4 Clamping is not optional

A resource that can go negative will eventually go negative. Clamp current mana/energy to `[0, max]` after every add/subtract. Clamp a speed multiplier to a configured `[min, max]`. Clamp a progress fraction to `[0, 1]`. A negative cost can become a refund; a value above max can break a bar.

### 9.5 Percentages and fractions

Decide whether a stat is expressed as `0.15` (15%) or `15` (15 points). Mixing the two is the most common balance bug. Document the unit in the stat name or a comment. In a formula, `d * (1 - v)` expects `v` to be a fraction, not `15`.

### 9.6 Randomness

`random` in a formula is not a secure random source; it is fine for cosmetic variation and loot. For competitive outcomes, use a server-side random in the plugin or a documented Mythic chance. Do not use randomness to decide whether a puzzle is solved or a reward is granted without an audit trail.

### 9.7 Timespans

Use ticks for skill delays (20 ticks = 1 second), seconds for metaskill cooldowns and many spawner values, and milliseconds for epoch/time variables. The `Timespans` reference lists accepted suffixes. Do not pass seconds to a field that expects ticks; a 20× error is easy to miss in a fast test.

### 9.8 Cooldown math

`Cooldown: 0.15` is 0.15 seconds, not 0.15 ticks. A 3-tick ability cooldown is `0.15` seconds. A 10-second cooldown is `10`. If you need tick precision, use a plugin-side timestamp or a `SetSkillCooldown` value in the unit the mechanic expects.

### 9.9 Placeholder categories

Scoped entity placeholders (`<caster.hp>`, `<target.name>`), location placeholders (`<caster.l.x>`), variable placeholders (`<caster.var.x>`), skill placeholders (`<caster.skill.name.cooldown>`), item placeholders (`<caster.item.itemstack.HAND>`), utility placeholders (`<utils.epoch.timestamp>`), and plugin placeholders (`%md_...%`, `%papi_...%`). Use the right family; they do not all resolve in every context.

### 9.10 Special characters in text

Use `<&sq>`, `<&co>`, `<&sc>`, `<&eq>`, `<&lc>`, `<&rc>`, `<&lb>`, `<&rb>`, `<&nm>`, `<&nl>`, `<&sp>` inside mechanic arguments. A literal semicolon splits attributes; a literal colon can break YAML; a literal apostrophe can break a quoted string. These placeholders exist for a reason.

### 9.11 Nested placeholders

Nested placeholders are resolved inside-out, but using the same placeholder alone and inside another can produce uncertain results. Parse the inner value into a variable, then use the variable. This is especially important for names, titles, and map keys.

### 9.12 PAPI inside Mythic

Mythic can parse PlaceholderAPI values in supported contexts, often requiring the relevant entity to be a player. Use `%md_in_dungeon%` or `%player_health%` for display, not as a condition that grants a reward. Test with `/papi parse me ...` first.

### 9.13 Mythic values in PAPI

A custom expansion can expose Mythic variables and stats as `%myplugin_ce_current%`. Keep the expansion read-only and cached. Do not make PAPI call a database or a dungeon API on every scoreboard tick. Invalidate the cache on the event that changes the value.

### 9.14 Stat placeholders

Stats can be displayed through item lore and stat placeholders. The exact path depends on the stat definition and the item context. Use the stat’s `Formatting` block for tooltips and a plugin placeholder for HUDs. Do not compute a stat in two places with different rounding.

### 9.15 Item placeholders

`<caster.item.itemstack.HAND>` returns an item representation; `itemcount.{material}` counts a material or Mythic item; `item.type`, `item.amount`, and `item.model` describe an item entity. Item variables are safer for temporary GUI state. Never trust a display name as an item identity.

### 9.16 Location and vector math

You can add/subtract locations and vectors, but a location includes a world. Moving a vector from one world to another is meaningless. Use `@Forward`, `@TargetPredictedLocation`, or a plugin-side raycast for reliable positioning. Test the y-offset; eye location and feet location differ by ~1.62 blocks for a player.

### 9.17 Precision and rounding

Floating-point math produces values such as `0.30000000000000004`. Round for display, not for state transitions. Compare with a tolerance (`abs(a-b) < 0.01`) rather than equality. For currency, store integer minor units, not floats.

### 9.18 Common formula bugs

Using `%` as a percentage instead of modulo; forgetting parentheses; mixing radians and degrees; applying a multiplier twice (once in the stat, once in the damage mechanic); using a negative value in a range with `-` instead of `to`; dividing by a stat that can be zero. Add a guard for zero.

### 9.19 A damage formula with guards

```text
final = max(1, (base + attack_damage) * (1 + strength / 100)
              * (1 - defense / (defense + 100))
              * crit_multiplier)
```

This is a design example, not a Mythic expression. Implement it in a stat `DamageFormula` or a Java method, then pass the result to `damage{a=<result>}`. Keep the clamp so a high defense never creates negative damage.

### 9.20 Test the boundaries

Test zero, negative, max, over-max, and a missing variable. Test a stat with no item equipped. Test a player with 0 mana using a 300-mana ability. Test a cooldown at exactly 0. A formula is only correct at the boundaries you actually tested.

---

## 10. Debugging and observability

Debugging is a process of elimination, not a guess. The skill tree gives you five boxes; find the box that failed before editing anything.

### 10.1 Classify the symptom

“Nothing happened” is not a diagnosis. Classify: no trigger, wrong trigger, no target, condition failed, mechanic failed, effect invisible, effect on the wrong entity, effect happened twice, or effect never cleaned up. Each has a different probe.

### 10.2 Parser versus runtime

A parser error appears on reload and usually names the file/line. A runtime error appears when the skill fires and may be silent. Check the console after reload before testing. A skill that “does nothing” may not have loaded at all.

### 10.3 Probe the trigger

Add a `message{m="triggered"} @self` as the first line of the metaskill. If it does not appear, the trigger did not fire or the metaskill was not called. Check the trigger spelling, the entity type, and whether the trigger is on the mob rather than inside the metaskill.

### 10.4 Probe the targeter

Add `message{m="target=<target.name>"} @<targeter>`. If the message is blank, the targeter selected nothing. Check radius, filters, line of sight, and whether the caster is the intended entity. A targeter that excludes the caster is a common cause of self-cast failures.

### 10.5 Probe the condition

Temporarily remove conditions one at a time, or add a `castinstead` branch with a message. A condition that evaluates the wrong context (caster instead of target) is a logic bug, not a syntax bug. Read the condition page for what it checks.

### 10.6 Probe the mechanic

Replace the effect with a `particle` or `message` at the same target. If that works, the target and trigger are fine and the original mechanic’s arguments are wrong. Check the mechanic’s required target type, argument names, and version support.

### 10.7 Probe the timing

Add `delay 1`, `delay 20`, and `delay 100` variants. If the effect only works at a delay, the target may have moved, the projectile may have expired, or the event may have been cancelled. Timing bugs often look like target bugs.

### 10.8 Probe the state

Print the variable before and after the change. Print the skill cooldown. Print the stance. Print the dungeon phase. A state machine that never leaves `WINDUP` will look like a broken effect; the effect may be fine.

### 10.9 Probe the audience

A particle can be spawned at the right location but be invisible to the intended player because of audience settings, view distance, or a client-side particle limit. Use `audience=world` or the documented audience values. Test with a second player.

### 10.10 Probe the resource pack

A custom model may be invisible because the client lacks the pack, the model path is wrong, or the item’s `CustomModelData`/model component does not match. Test with a clean client and a cached client. A server-side item can be correct and still render as a vanilla item.

### 10.11 Probe permissions

A command or item may fail because the player lacks a permission node. Check `plugin.yml`, LuckPerms, and the command’s documentation. Do not grant `*` to diagnose; grant the exact node and remove it after the test.

### 10.12 Probe the instance

In a dungeon, the same coordinates can exist in two instances. If a door opens in the wrong run, you are using a world/coordinate check instead of the instance API. Log the instance ID with the action. This is not a Mythic bug.

### 10.13 Read the whole stack trace

The first line names the exception; the `Caused by` chain names the root. A `NullPointerException` in a dungeon function may be a missing instance, a missing player, or a missing config value. Read the deepest cause, then the line that called it.

### 10.14 Add metrics, not chat spam

For a terminal or domain, count sessions, completions, failures, average solve time, and abandoned sessions. A chat message per click is not observability; it is noise. Export counters to a log or a metrics endpoint.

### 10.15 Replay the sequence

Write the exact steps: player position, item, click, delay, second player. Reproduce on a test server. If it only happens after a reload/restart, the bug is in persistence or listener registration, not in the skill.

### 10.16 Profile the hot path

If the feature is slow, profile it. Look for `@EntitiesInRadius` every tick, inventory refreshes, particle counts, and synchronous I/O. A single skill can be cheap; 200 instances of it are not.

### 10.17 Common console messages

“Could not find skill”, “invalid mechanic”, “unknown trigger”, “no target”, “invalid material”, “world not found”, “class not found”, “NoClassDefFoundError”, “plugin is not enabled”. Each points to a different layer. Search the exact message before changing code.

### 10.18 Debug commands

`/mm test cast <skill> <caster>`, `/mm mobs spawn <mob> <world> <x> <y> <z>`, `/mm items get <item>`, `/mm reload`, `/md reload`, `/md testdoor <name>`, `/papi parse me <placeholder>`, and your plugin’s `/feature debug`. Keep them in the README.

### 10.19 Incident response

If a live dungeon breaks: stop new entries, identify the affected instances, disable the feature flag, let active runs finish or dispose them, roll back the pack/jar, restart, and re-test. Do not edit a live instance’s functions file while the server is running.

### 10.20 Postmortem

Record the symptom, root cause, fix, test that would have caught it, and the version/build. Add the test to the matrix. A bug that is fixed but not tested will return with the next refactor.

---
