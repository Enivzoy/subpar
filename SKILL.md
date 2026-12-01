# SubPar — MythicCraft Gameplay Engineering Manual

> **What this is:** an agent-facing implementation manual for building Minecraft gameplay systems with MythicMobs, MythicCrucible, MythicDungeons, Paper, Citizens, PlaceholderAPI, ModelEngine, and supporting libraries. It covers content authoring, combat and item design, instanced and procedural dungeons, terminal-style puzzle engines, SkyBlock-inspired encounters, anime-inspired ability systems, and the Java APIs that hold them together.
>
> **How it is organised:** 80 numbered sections, each with 20 numbered subsections. Parts I–V are foundations, content authoring, dungeons, and integrations. Parts VI–IX are combat, SkyBlock recreations, terminal engineering, and Jujutsu Kaisen-style systems. Part X is delivery, operations, and idea generation. **Supplement A** (after the source index) adds the SkyBlock affix/display contract and five modular item implementations.
>
> **Evidence labels:** **Documented** = stated by the linked official wiki or API page. **Verified pattern** = consistent with documented behaviour and standard Paper practice, but still test on your build. **Architecture recommendation** = an engineering pattern inferred from the APIs. **Verify on server** = version/build-sensitive; never ship untested.
>
> **Research snapshot:** 2026-12-01. The MythicMobs wiki was updated 2026-08-19; the Crucible and Dungeons wikis were updated through 2026-11. The Hypixel SkyBlock community wiki pages used for reference were edited 2026-11-20 to 2026-11-27. The official Hypixel wiki closed in July 2026, so SkyBlock facts in this manual come from the community wiki and are labelled as design references, not as a compatibility contract.
>
> **Core rule:** the installed plugin jars are the runtime contract. A page can be newer than the jar. Validate every mechanic, targeter, trigger, condition, item field, function, and API overload against the exact build.
>
> **Revision note (this edition):** expanded from the original 23-section foundation into 80 sections × 20 subsections, plus Supplement A. Added combat/stat/weapon design, Hyperion/Ragnarok/scroll recreations, all four F7 phases plus the Master Mode dragon phase, the Herobrine altar, the F7 terminal plugin architecture, Projection Sorcery, domain expansion, the five-item SkyBlock affix module, and the source trail. The original foundations (YAML, validation, variables, dungeons, integrations) were retained and tightened.

### Fast paths through this manual

| If you are building… | Read first | Then |
|---|---|---|
| A first mob, skill, or item | 3–6, 11, 16 | 7–10, 13–15 |
| A weapon or custom stat layer | 18, 49–51 | 55–56, 58–60 |
| An instanced dungeon | 29–32 | 33–40, 48 |
| A procedural dungeon or tiles | 33–35 | 36–37, 40 |
| An F7-style terminal phase | 63, 67–72 | 31–32, 71–72 |
| A Hyperion/Ragnarok-style item | 58–60 | 49–51, 56 |
| A domain or cursed-energy system | 73–77 | 49–54, 75 |
| A Citizens/PAPI/ModelEngine hook | 39–45 | 47–48 |
| A production rollout | 1–4, 48 | 72, 79–80 |

The sections are numbered so you can cite them in a task: “implement §68.3 and §69.3” is a precise instruction to another agent. Every section ends with a checklist; use it as the acceptance test, not as optional reading.

---

<details>
<summary><strong>Table of contents — 80 sections</strong></summary>

1. How to use this manual
2. Compatibility and version discipline
3. YAML fundamentals and the Mythic configuration thought process
4. Validation, reloading, and debugging
5. MythicMobs execution model
6. Skill-line grammar in practice
7. Metaskills, composition, and reuse
8. Variables, scopes, and persistent state
9. Math, placeholders, and time
10. Debugging and observability
11. Mob definitions and options
12. Types, levels, factions, and scaling
13. Equipment and presentation
14. Spawners and population control
15. Drops, loot tables, and rewards
16. Items, components, and item skills
17. MythicCrucible item system
18. Custom stats and the damage layer
19. Menus, dialogs, cinematics, and HUD
20. Packs, naming, and asset governance
21. Crucible item skills and triggers
22. Augments and socket systems
23. Equipment types, activation, and cosmetics
24. Custom blocks and furniture
25. World generation with Crucible
26. Loot generation and resource-pack pipeline
27. MythicCrucible API
28. Client validation and resource-pack behaviour
29. Dungeon models and types
30. Instance lifecycle and run state
31. Dungeon functions
32. Dungeon triggers and conditions
33. Dungeon rooms and connectors
34. Procedural generation
35. Hierarchical tiles (2.2+)
36. Parties, lives, checkpoints, and respawns
37. MythicDungeons ↔ MythicMobs integration
38. MythicDungeons API and events
39. PlaceholderAPI integration
40. Citizens NPCs
41. “Netizens” and unknown NPC plugins
42. ModelEngine and visual integrations
43. Other integrations and platform services
44. MythicMobs API and custom components
45. Cross-plugin API architecture
46. Skill trees, progression, and ownership
47. Bridge architecture and party synchronization
48. Testing, CI, and production operations
49. The damage pipeline
50. Weapon design
51. Ability economy: cost, cooldown, charges, and cast time
52. Targeting and friendly fire
53. Status effects, shields, stuns, and control
54. Cursed energy and elemental damage
55. Procs, affixes, augments, and build depth
56. Balance, DPS modeling, and encounter tuning
57. Analysing Hypixel SkyBlock as a design source
58. Hyperion and Wither Impact
59. Ragnarok and the channeled burst window
60. Necron’s Blade scrolls and item progression
61. F7 phase 1: Maxor, crystals, and the laser
62. F7 phase 2: Storm, pillars, and Giga Lightning
63. F7 phase 3: Goldor, terminals, and the gate
64. F7 phase 4: Necron and the core
65. Master Mode phase 5: the Wither King and the five dragons
66. The Herobrine altar: a 2011 creepypasta ritual
67. F7 terminal suite: product requirements
68. Terminal domain model
69. GUI engine and inventory safety
70. Puzzle implementations
71. Party synchronization and anti-cheat
72. Persistence, restart safety, and testing
73. Cursed energy: a complete resource system
74. Projection Sorcery: the 24-frame path engine
75. Domain Expansion framework
76. Sukuna’s Malevolent Shrine
77. Other domains and anti-domain techniques
78. Original ability design and idea catalogue
79. Open-source references, licences, and roadmap
80. Appendices, cheat sheets, and operating instructions
- Supplement A — SkyBlock affix formatting and modular item implementations

</details>

---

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

## 11. Mob definitions and options

A mob is an entity type plus a Mythic identity plus behaviour. Keep those layers separate. Most “the mob is broken” reports are an option that does not apply to that entity type.

### 11.1 The minimal definition

```yaml
GuideWisp:
  Type: ALLAY
  Display: "<aqua>Wayfinder"
  Health: 20
  Damage: 0
```

`Type` is a valid Bukkit entity type. The internal name is the key. Display, health, and damage are optional but usually present.

### 11.2 `Type` is not the Mythic identity

`Type: ZOMBIE` creates a zombie. The Mythic identity is `GuideWisp`, used by spawners, skills, drops, and conditions. Do not use the entity type as a unique key; two mobs can share `Type: ZOMBIE`.

### 11.3 Display, health, and damage

`Display` is the name shown to players. `Health` is max health. `Damage` is the base attack damage. These interact with equipment, stats, and level modifiers. A mob with `Health: 20` and a level modifier may not have 20 health at spawn.

### 11.4 Options are entity-specific

`NoAI`, `Silent`, `Invincible`, `PreventSunburn`, `PreventRandomEquipment`, `Despawn`, `PersistenceRequired`, `Collidable`, `Glowing`, `Invisible`, `MovementSpeed`, `FollowRange`, `KnockbackResistance`, and others. Not every option applies to every entity type. Read the options page for the exact type.

### 11.5 `NoAI` is not a freeze

`NoAI: true` stops the entity’s AI, but it does not stop gravity, knockback, or skill-driven movement. Combine it with `SetGravity`, `SetAI`, or a stun aura/plugin-side lock when you need a true stationary prop. A `NoAI` mob can still be pushed.

### 11.6 Persistence and despawn

A persistent mob survives chunk unload and restart depending on the plugin’s persistence rules. A dungeon-spawned mob may be force-persisted by the dungeon function. Do not rely on “it will despawn” for cleanup; explicitly remove or despawn the entity at the end of the run.

### 11.7 Equipment

```yaml
Equipment:
  - DIAMOND_SWORD HAND
  - IRON_HELMET HEAD
```

Slots are `HEAD`, `CHEST`, `LEGS`, `FEET`, `HAND`, `OFFHAND`. Equipment applies at spawn/reload and can be changed with the `Equip` mechanic. If `PreventOtherDrops` is not enabled, equipment drops on death.

### 11.8 Skills

Skills are a list of skill lines with triggers. A mob can have several triggers for the same metaskill, each with a different condition. Keep the list readable; move long sequences into named metaskills.

### 11.9 Variables

```yaml
Variables:
  SomeVariable: something
  AnIntVariable: int/2
  AFloatVariable: float/420.69
```

These initialize caster-scoped variables at spawn. Use them for per-mob state such as phase, charge, or owner. Do not use them for per-player state on a shared mob.

### 11.10 Boss bars

A mob can create a custom boss bar with `BarCreate`, update it with `BarSet`, and remove it with `BarRemove`. Use a bar for a phase name, a health percentage, or a timer. Clean it up on death/despawn; a leaked bar stays on the player’s screen.

### 11.11 Threat tables

Enable threat tables when you need target selection based on damage rather than proximity. `onEnterCombat`, `onDropCombat`, and `onChangeTarget` require them. Threat targeters (`@ThreatTable`, `@ThreatTablePlayers`, `@RandomThreatTarget`) only work when the table is enabled.

### 11.12 Damage modifiers

```yaml
DamageModifiers:
  - ENTITY_ATTACK 0.75
  - PROJECTILE 0.75
  - MAGIC 1.25
  - FIRE -1
```

A value above 1 increases damage; below 1 reduces it; 0 negates the damage animation but not the event; a negative value cancels the event and heals the mob by `damage * abs(value)`. Natural immunity (e.g., a blaze to fire) cannot be overridden this way.

### 11.13 Factions

Factions group mobs for targeting and friendly-fire rules. Use `SetFaction` and faction conditions to make allied mobs ignore each other or to make a boss immune to its adds. Factions are not parties; do not use them for player group state.

### 11.14 Custom AI

`AIGoalSelectors` and `AITargetSelectors` control the vanilla-style AI. Use `clear` then add the goals you want. A mob with no target selector will not acquire targets; a mob with a melee goal but no pathfinding may stand still. Test the AI in an open area and in the dungeon geometry.

### 11.15 Custom kill messages

Use the documented kill-message options for boss flavor. Keep the death message consistent with the entity’s display name. Do not put a player name in a global message unless the event provides one.

### 11.16 Templates

A template shares fields across mobs. Use it for common options, not for every value. Document the template chain and test an override. A template change affects every mob that uses it; that is the point and the risk.

### 11.17 Vanilla overrides

Mythic can override vanilla mob behaviour by entity type. This is powerful and global: it can change every zombie on the server. Use a narrow override and document it. Do not override a vanilla type for a single dungeon room unless the dungeon uses a dedicated world.

### 11.18 Disguises and ModelEngine

Disguises change appearance; ModelEngine changes the model/animation. Both are presentation layers. A disguise can break hitboxes, targeting, or line of sight; test it with the actual skills. A model can be invisible to players without the resource pack.

### 11.19 An example boss skeleton

```yaml
F7_Maxor:
  Type: WITHER
  Display: "<dark_purple>Maxor"
  Health: 5000
  Damage: 20
  Options:
    NoAI: false
    PreventSunburn: true
    Despawn: NEVER
  BossBar:
    Enabled: true
    Title: "<dark_purple>Maxor"
    Range: 60
    Color: PURPLE
    Style: SOLID
  Skills:
    - skill{s=Maxor_Intro} @self ~onSpawn
    - skill{s=Maxor_SkullVolley} @target ~onTimer:60
    - skill{s=Maxor_Enrage} @self ~onDamaged =25%
```

Verify every option and the boss bar schema in your build. The shape is the point, not the exact keys.

### 11.20 Mob checklist

Valid type; display; health/damage; options that apply to the type; equipment slots; skills with triggers; variables; boss bar cleanup; threat table if needed; faction; drop table; spawner/dungeon owner; test on the target version.

---

## 12. Types, levels, factions, and scaling

“Type” is overloaded in this ecosystem. It can mean the Bukkit entity type, the Mythic mob ID, a damage type, an item type, or a dungeon type. Be explicit in your notes.

### 12.1 Entity type versus mob ID

`Type: WITHER` is the Minecraft entity. `F7_Maxor` is the Mythic mob. A spawner’s `MobName` expects the Mythic ID. A dungeon function’s `Mob Name` accepts a vanilla type or a Mythic ID and resolves Mythic first. Use the right namespace.

### 12.2 Mob levels

A mob can have a level, and level modifiers can scale health, damage, and other stats. A spawner can set `MobLevel`. A dungeon function can set a Mythic level range. Display the level in the name or a bar if the player needs to know it.

### 12.3 Level modifiers

Level modifiers are per-level deltas or multipliers, depending on the schema. A mob with a high base health and a large per-level health modifier becomes unkillable at high levels. Test at the minimum and maximum level, not only at level 1.

### 12.4 Power scaling

Power scaling adjusts mob strength based on nearby players or world scaling. It is not the same as level. A power-scaled mob may have more health/damage without a visible level. Document the scaling source so a “bug” is not just scaling.

### 12.5 Factions

Factions are named groups. They can make mobs allies, affect targeting, and drive faction conditions. Use `F7_Withers` for the four Wither Lords and their adds, `F7_Players` for the party if needed. Do not put players in a faction unless the plugin supports it.

### 12.6 Faction targeting

`targetsamefaction`, `ignore=faction`, and faction conditions control friendly fire. A boss that damages its own adds looks broken; a boss that ignores the tank because of a faction filter looks immune. Test with one add and one player.

### 12.7 Damage modifiers versus stats

`DamageModifiers` are per-damage-cause multipliers on the mob. Custom stats (`DAMAGE_MODIFIER`, `DAMAGE_BONUS`) are computed values that can depend on equipment, triggers, and formulas. Use modifiers for simple resistances; use stats for gear-driven or conditional mitigation.

### 12.8 Immunity tables

An immunity table can make a mob immune to specific damage causes or conditions. Use it for a phase where the boss cannot be damaged, but also provide clear feedback (“IMMUNE”) and a phase transition. An invisible immunity is indistinguishable from a bug.

### 12.9 Threat and tanking

Threat tables let the boss choose a target based on damage. Combine with `@ThreatTablePlayers{sort=HIGHEST_THREAT;limit=1}` for a tank buster. Clear threat on phase transition if the design requires a reset. Test with two players of different damage.

### 12.10 Boss bars and phase display

A boss bar can show health, a phase name, or a timer. Update it on phase change, not every tick. Use a custom bar for a multi-boss encounter; use the vanilla boss bar only when the entity is a single boss.

### 12.11 Custom AI goals

Goals include melee, ranged, pathfinding, look, wander, and plugin-specific goals. A goal list is ordered; the first matching goal may win. Use `clear` to remove vanilla goals, then add exactly what you need. Test in the actual arena, not a flat world.

### 12.12 AI target selectors

Target selectors decide who the mob notices. A mob with `players` will ignore another mob; a mob with `monsters` will ignore players. For a boss that must attack the party, use `players`. For an add that must attack the tank’s pet, add the appropriate selector.

### 12.13 Pathfinding

Pathfinding is not teleportation. A boss behind a wall will not walk through it. Use `GoTo`, `Teleport`, or a dungeon teleporter for scripted movement. Set `FollowRange` high enough for the arena but not so high that the mob targets players through walls.

### 12.14 Phasing

A phase is a state, not a health percentage alone. Store `phase` in a caster variable, gate skills with a stance/condition, and transition once. A skill with `<50%` can fire repeatedly; a phase transition should be idempotent.

### 12.15 Elite and affix variants

An elite is a mob with extra health/damage and one or two affixes (shielded, vampiric, freezing). Implement affixes as auras or stats with a visible name. Do not create a new mob ID for every combination; use a template plus variables.

### 12.16 World scaling

World scaling can raise mob level based on the world or nearby players. It is useful for open-world content and dangerous for a fixed-difficulty dungeon. Disable or pin scaling in instanced content so the encounter’s numbers are predictable.

### 12.17 Level display

Show level in the display name (`<gray>Lv. 50</gray>`) or a bar. Do not put the level in the ID. If the level changes at runtime, update the name and any bar together.

### 12.18 Testing scaling

Test at minimum level, maximum level, with 1 player, with 5 players, with world scaling on/off, and with a level modifier. Record the observed health/damage. A balance table built on one test is not a balance table.

### 12.19 An example scaling block

```yaml
F7_Add:
  Type: WITHER_SKELETON
  Health: 100
  Damage: 8
  LevelModifiers:
    - health 20
    - damage 1.5
  Options:
    Despawn: NEVER
```

The exact `LevelModifiers` schema is version-sensitive; verify the key names and whether the values are additive or multiplicative.

### 12.20 Pitfalls

Using an entity type as an ID; putting a level in the display only; forgetting a faction filter; relying on vanilla AI in a custom arena; scaling a fixed dungeon; making a boss immune without feedback; creating a new mob for every affix.

---

## 13. Equipment and presentation

Equipment is both mechanics and signalling. A boss’s weapon tells the player what to expect; a guide’s badge tells them who to talk to. Keep appearance, stats, and drops separate.

### 13.1 Mob equipment syntax

```yaml
Equipment:
  - F7_WitherBlade HAND
  - NETHERITE_HELMET HEAD
  - DIAMOND_CHESTPLATE CHEST
```

The item can be a Mythic item ID or a vanilla material. Inline item data is supported for simple names, lore, enchantments, and potion effects. Equipment applies at spawn/reload.

### 13.2 Slots

`HEAD`, `CHEST`, `LEGS`, `FEET`, `HAND`, `OFFHAND`. A chest slot renders only chestplates; a head slot accepts helmets, player heads, and some blocks. An item in the wrong slot may carry stats but not render.

### 13.3 Inline items

```yaml
- DIAMOND_SWORD{name="<red>Wither Blade";lore="<gray>Forged in the Catacombs";enchants=DAMAGE_ALL:5} HAND
```

Inline attributes include `name`, `lore`, `amount`, `enchants`, `potioneffects`, `color`, `skullowner`, and `skulltexture`. Keep inline items short; complex items belong in an item file.

### 13.4 Mythic items as equipment

A Mythic item can carry skills, stats, and components. When equipped by a mob, those skills may not behave the same as on a player. Test the exact item path; some item triggers are player-only.

### 13.5 Drop behaviour

If `PreventOtherDrops` is not enabled, equipped items drop on death. For a boss, decide whether the weapon is loot, salvage, or cosmetic. A boss that drops its own quest weapon can create duplicates; use a drop table with a condition or a non-droppable item.

### 13.6 Equip mechanic

`Equip` changes a mob’s equipment at runtime. Use it for phase changes (a boss draws a sword), reinforcements (an add puts on a helmet), or disguises. The item must be valid for the slot. Re-equipping every tick is wasteful; do it on transition.

### 13.7 Equipment conditions

You can gate a skill on the caster’s held item, helmet, or enchantment. This is useful for “only while wearing the crown” mechanics. Do not use equipment as the only record of a player’s unlock; a player can remove it.

### 13.8 Player equipment with Crucible

Crucible equipment types define how an item is worn and which skills activate. Equipment can have `onEquip`, `onUnEquip`, `onHold`, and tick triggers. Use these for passives, set bonuses, and cosmetics. Test the activation and deactivation paths.

### 13.9 Equipment types

Documented types include `ITEM`, `HAT`, `BAG`, `GEM`, `FURNITURE`, `PAINT_BRUSH`, `BLOCK`, and `PAINTING`; equipment-specific types may add slots and rules. Use the exact type for the desired behaviour. A `HAT` is not a generic helmet with a different name.

### 13.10 Armor sets

A set bonus is a condition over the equipped pieces plus an aura/stat effect. Implement it as: check all pieces, apply a named aura, remove it when a piece changes. Do not apply the bonus on every inventory click; listen to equip/unequip or use a periodic validation with a cheap check.

### 13.11 Cosmetics

A cosmetic should not grant stats or permissions. Keep cosmetic items in a separate namespace and a separate equipment slot if possible. A cosmetic that looks like a legendary weapon can confuse players in PvP; use a clear name and lore.

### 13.12 Models and trims

Use `CustomModelData`/model components for custom models, and `Trim` for vanilla armor trims. A model must exist in the resource pack. Test the item in first-person, third-person, inventory, and dropped form.

### 13.13 Durability

`MaxDurability` and `Durability` control custom durability. Unbreakable items are an option. For a dungeon weapon, decide whether durability is a resource, a cosmetic, or irrelevant. A weapon that breaks mid-boss is a design choice, not an accident.

### 13.14 Enchantments

Enchantments can be listed on the item or applied via components. Some custom enchant plugins use their own keys; a vanilla enchantment name may not resolve. Test the enchantment’s effect, not just its lore.

### 13.15 Attributes

Attributes (`MAX_HEALTH`, `ATTACK_DAMAGE`, `ARMOR`, `MOVEMENT_SPEED`, `ATTACK_SPEED`, etc.) are vanilla attribute modifiers. They are not the same as Mythic custom stats. Use attributes for vanilla-visible values and stats for the custom combat layer. Avoid double-counting the same bonus in both.

### 13.16 Stats on equipment

```yaml
Stats:
  - ATTACK_DAMAGE 12 ADDITIVE
  - CRITICAL_STRIKE_CHANCE 0.1 ADDITIVE
```

Stats require Crucible for items. Aggregation follows the stat rules: base + additive, then additive multipliers, then compound multipliers. Test the final value in the player’s stat placeholder, not just the item lore.

### 13.17 Hiding tooltips

`Hide` flags can hide attributes, enchantments, or other tooltip sections. Hiding a stat does not remove it. Do not hide the only explanation of a mechanic; players will assume it is a bug.

### 13.18 An example set piece

```yaml
F7_Necron_Helmet:
  Id: NETHERITE_HELMET
  Display: "<dark_purple>Necron's Helmet"
  Lore:
    - "<gray>Forged from the Wither King's armor."
    - "<dark_gray>Set: Necron's Armor"
  Attributes:
    Head:
      ARMOR: 4
      ARMOR_TOUGHNESS: 1
  Stats:
    - HEALTH 40 ADDITIVE
```

Verify the `Attributes` slot names and stat syntax in your build; `HEALTH` must be enabled in `stats.yml` for the stat to apply.

### 13.19 Testing equipment

Test spawn with equipment, reload, equip/unequip, death/drop, inventory full, cosmetic visibility, stat aggregation, and a player without the resource pack. A boss that looks correct but has no stats is a common failure.

### 13.20 Pitfalls

Wrong slot; item ID typo; stats on a non-Crucible item; equipment dropping a quest item; a set bonus applied twice; a cosmetic granting stats; a model without a pack; a hide flag hiding the only tooltip.

---

## 14. Spawners and population control

Spawners are the deterministic alternative to natural spawning. They are excellent for arenas and dungeons, and dangerous when duplicated or edited while loaded.

### 14.1 Where spawners live

Spawner configuration lives under the MythicMobs `Spawners/` directory. A spawner has a name, a mob, a world, coordinates, a radius, and timing/activation options. The exact file format is version-sensitive; use the installed schema.

### 14.2 Core keys

`MobName`, `World`, `X`, `Y`, `Z`, `Radius`, `RadiusY`, `UseTimer`, `MaxMobs`, `MobLevel`, `MobsPerSpawn`, `Cooldown`, `Warmup`, `CheckForPlayers`, `ActivationRange`, `LeashRange`, `Conditions`, `Chance`, `RandomRotation`. A minimal spawner only needs a mob and a location.

### 14.3 Spawner groups

`SpawnerGroup` lets you address many spawners at once (for example, all adds in an arena). Use a group per encounter or room, not one global group. Group commands can change settings for every member; document the blast radius.

### 14.4 Timers

`UseTimer: true` makes the spawner spawn on its cooldown. `Cooldown` is in seconds; `Warmup` delays the first spawn. A spawner with a cooldown of 0 can spawn continuously; cap it with `MaxMobs` and `MobsPerSpawn`.

### 14.5 Warmup and cooldown interaction

Timing is roughly warmup → spawn → cooldown → spawn. The exact order and persistence across restarts are documented in the spawner page. Do not assume a warmup resets on every player entry; test it.

### 14.6 Max mobs

`MaxMobs` caps living mobs from that spawner. It must be at least `MobsPerSpawn`. A dungeon that spawns adds from a spawner and also from a function can exceed the intended count; choose one owner per spawn.

### 14.7 Activation range

`CheckForPlayers: true` and `ActivationRange: 40` keep a spawner idle when no player is near. This is a performance feature. A spawner with activation disabled will spawn in an empty arena forever; use it only when you need persistent world state.

### 14.8 Leashing

`LeashRange` teleports a mob back when it strays too far; `HealOnLeash` and `ResetThreatOnLeash` control the reset. A boss that leashes mid-fight can heal to full; set a generous range or disable leashing for bosses.

### 14.9 Conditions

Spawner conditions can gate spawning on time, weather, player count, variables, or dungeon state. Use them for “only spawn during the night phase” or “only if the gate is closed”. A condition that never passes is a silent empty arena.

### 14.10 Chance

`Chance` is a 0–1 roll per spawn attempt. A failed roll arms no cooldown/warmup and is retried on the next tick (documented). Do not use a low chance as a difficulty knob without testing the expected time-to-spawn.

### 14.11 Random rotation

`RandomRotation: true` gives each spawned mob a random yaw/pitch. Use it for ambient crowds; disable it for a boss that must face the party or a scripted formation.

### 14.12 World scaling

`UseWorldScaling` adds the world scaling level bonus to the spawned mob’s level when `MobLevel` is set. Disable it in fixed-difficulty dungeons. Record the setting in the encounter design.

### 14.13 Do not edit loaded spawner files

The docs warn that a spawner file loaded by a running server should be edited with in-game commands or after stopping the server. Editing the file externally can desync the in-memory spawner. Treat this as a hard rule for production.

### 14.14 Spawner versus dungeon spawner

A Mythic spawner is a persistent world object with a timer. A Dungeons `Mob Spawner` function is an instance-scoped action triggered by a function. They have different lifetimes and cleanup. Do not use a world spawner for a dungeon room that can have multiple instances; use the dungeon function or spawn only inside the instance world.

### 14.15 Performance

Many active spawners with `CheckForPlayers: false`, high `MaxMobs`, and short cooldowns will fill the server with entities. Cap the total, use activation ranges, and clean up on encounter end. Profile with 50+ mobs, not 5.

### 14.16 Debugging a spawner

Check the world name, coordinates, radius, mob ID, conditions, and whether the chunk is loaded. Use `/mm spawners` commands to inspect and trigger. A spawner in an unloaded chunk will not spawn; a dungeon instance may unload chunks when empty.

### 14.17 An arena spawner

```yaml
F7_AddSpawner:
  MobName: F7_WitherSkeleton
  World: f7_instance
  X: 0
  Y: 64
  Z: 0
  Radius: 8
  RadiusY: 3
  UseTimer: true
  MaxMobs: 12
  MobsPerSpawn: 2
  Cooldown: 20
  Warmup: 0
  CheckForPlayers: true
  ActivationRange: 32
  LeashRange: 24
  Conditions:
    - dungeonisstarted true
```

The `dungeonisstarted` condition is a MythicDungeons integration condition; it only exists when both plugins are installed.

### 14.18 Cleanup

On encounter end, deactivate the spawner or set `MaxMobs: 0`, then remove remaining mobs with a dungeon function or a plugin command. Do not leave a spawner running after the boss dies; it will repopulate the arena.

### 14.19 Random spawns

`RandomSpawns` place mobs in a world based on biome/region conditions, not a fixed point. Use them for open-world ambience, not for a deterministic dungeon. They are harder to debug because the spawn location is chosen at runtime.

### 14.20 Spawner checklist

Valid mob ID; correct world; coordinates; radius; timer/cooldown; max mobs; activation range; leash; conditions; group; one owner per spawn; cleanup; test with 0/1/5 players.

---

## 15. Drops, loot tables, and rewards

Loot is where duplications, missing items, and economy breaks happen. Treat every reward path as a transaction with a single grant point.

### 15.1 Inline drops

```yaml
Drops:
  - DIAMOND 1 0.5
  - F7_WitherBlade 1 0.02
```

The common shape is `item amount chance`. Some versions add min/max amounts or per-player options. Check the drop page for the exact syntax. Inline drops are fine for simple loot.

### 15.2 Drop tables

A drop table is a named list with weights, amounts, conditions, and optional per-player rolls. Use a table for a boss or a chest, not a 40-line inline list. Reference it from the mob or a dungeon reward function.

### 15.3 Weights and chance

A weighted table selects entries by weight; a chance entry rolls independently. Do not mix the two mental models. A weight of 0 usually means “never”, not “guaranteed”. Test the expected distribution with a large sample.

### 15.4 Conditions

Drop conditions can check the killer, the mob, the world, a variable, or a permission. Use them for “only drop the sword if the player has the key” or “only drop the token on the first clear”. A condition that checks the wrong entity silently removes the drop.

### 15.5 Fancy drops

FancyDrops add beams, holograms, glow, and lootsplosion effects. They are presentation; the item grant is separate. A fancy drop can fail to render while the item is still granted. Do not use the visual as proof of the grant.

### 15.6 Loot bias

`LOOT_BIAS` shifts rare-item weights. It is a stat, not a guarantee. A bias of 100 roughly doubles rare weights; 1000 is about 10×; -100 favors the most common. Document the bias source (luck, pet, difficulty) so players can understand it.

### 15.7 Per-player drops

A per-player drop gives each eligible player their own roll. A shared drop gives one item to the party. Decide which one the encounter uses, and make it explicit in the loot table/function. A per-player table on a shared boss can multiply the reward by party size.

### 15.8 Equipment drops

If a mob drops its equipped item, the item may retain its Mythic identity. That is useful for a “take the boss’s weapon” moment and dangerous for a quest item. Use `PreventOtherDrops` or a dedicated drop table to control it.

### 15.9 Dungeon rewards

Dungeons has Rewards, Random Rewards, and Loot Table Rewards functions. They can open an inventory, roll a table, grant EXP, and apply cooldowns. The reward function should be the only grant point; do not also grant the same item from a Mythic drop.

### 15.10 Currency and experience

Grant currency through Vault/an economy plugin, not a scoreboard. Grant experience through the server API or a command with a validated player. A death or disconnect between the roll and the grant must not duplicate the reward; persist the grant or make it idempotent.

### 15.11 Anti-duplication

Use a unique run ID and a “rewarded” flag per player per run. Grant once, then mark. If the grant fails, retry from a persisted pending state. Do not grant on GUI open; grant on a server-validated completion and then show the GUI.

### 15.12 An example table

```yaml
F7_Goldor_Loot:
  - F7_WitherBlood 1to3 0.5
  - F7_WitherCatalyst 1 0.25
  - F7_ImplosionScroll 1 0.001
  - DIAMOND 8to16 1.0
```

Exact table syntax depends on the drop-table schema. The design point: common materials are guaranteed; the rare scroll is a low-probability weighted entry.

### 15.13 Testing loot

Run 1000 rolls in a test harness and compare counts to the expected distribution. Test with 1 and 5 players, with and without luck, with a full inventory, and with a disconnect during the grant. Log the run ID and the grant result.

### 15.14 Common errors

Item ID typo; weight misunderstood as chance; condition on the wrong entity; table referenced by the wrong name; duplicate grant from two systems; a GUI that shows an item but does not grant it; a rare item with a 0 weight.

### 15.15 Drop tables inside items

Some item fields accept a drop table or a `drop:` item variable. Use this for a loot bag or a chest item. The table rolls when the item is opened/used, not when it is created. Test the roll and the inventory space path.

### 15.16 Nested tables

A table can reference another table. Keep the nesting shallow; a deep chain is hard to audit and can multiply the expected drop count. Flatten a table if the nesting is only for organisation.

### 15.17 Amount ranges

`1to3` is a random amount; `1-3` may be parsed differently in some fields. Use the documented range syntax for that field. A negative or zero amount can delete items or produce an empty drop.

### 15.18 Announcements

A rare drop can broadcast a message, play a sound, or spawn a beam. Use the player’s name only if the event provides it. Do not broadcast a fake “player got X” for a reward that was not granted.

### 15.19 Audit trail

For a competitive server, log the run ID, player UUID, table ID, roll seed (if available), item, and timestamp. This is how you investigate a “I didn’t get my drop” report without guessing.

### 15.20 Loot checklist

One grant point; correct table; correct weights; conditions on the right entity; per-player vs shared decided; inventory-full path; disconnect path; duplicate prevention; audit log; test distribution.

---

## 16. Items, components, and item skills

Modern Minecraft items are data-component bags. Mythic exposes many components directly; Crucible adds skills, stats, equipment, augments, and world objects. Build items from the component up, not from a lore string.

### 16.1 Internal name and `Id`

```yaml
F7_WitherBlade:
  Id: NETHERITE_SWORD
  Display: "<dark_purple>Wither Blade"
```

The internal name is the key used by skills, drops, and conditions. `Id` is the base material. `Material` is often an alias; use one style consistently.

### 16.2 Display and lore

`Display` is the item name (italic by default in some contexts); `ItemName` sets the `item_name` component without the italic/custom-name behaviour. `Lore` is a list of lines. Use MiniMessage for gradients and hex colors. Keep lore readable at a glance; a 20-line tooltip is a design failure.

### 16.3 Custom model data

```yaml
Model: custom:item/f7_wither_blade
```

Modern versions expect a namespaced model key; older versions use an integer. Mythic supports both syntaxes in recent builds. Test the item in the inventory, on the ground, and in the player’s hand.

### 16.4 Attributes

```yaml
Attributes:
  MainHand:
    ATTACK_DAMAGE: 12
    ATTACK_SPEED: 1.6
```

Attributes are vanilla modifiers. Slot names and attribute keys are version-sensitive. Do not put a custom stat in `Attributes`; it will not resolve.

### 16.5 Enchantments

`Enchantments:` accepts a list of `NAME:level` entries. Some enchantments are registry keys with namespaces. A custom enchantment from another plugin may need that plugin’s syntax. Test the actual effect, not just the tooltip.

### 16.6 Components

Recent Mythic item options expose components such as `Consumable`, `Food`, `Equippable`, `UseCooldown`, `Tool`, `Weapon`, `BlocksAttacks`, `DeathProtection`, `Rarity`, `Repairable`, `Glider`, `PiercingWeapon`, `KineticWeapon`, `SwingAnimation`, and more. Use the component that matches the behaviour; do not simulate a component with lore and a command when the component exists.

### 16.7 Consumables

```yaml
Consumable:
  ConsumeSeconds: 1.5
  Animation: EAT
  Sound: entity.generic.eat
  ConsumeEffects:
    - potion{type=REGENERATION;d=100;l=1}
    - sound{s=entity.player.burp}
```

`ConsumeEffects` accepts a limited set of special mechanics (potion, random teleport, remove potion, clear effects, sound). Check the list; not every mechanic is allowed there.

### 16.8 Food

`Food` sets nutrition/saturation and whether it can always be eaten. A food item also needs `Consumable` to be edible if the base item is not food. Test the eating animation and the cooldown.

### 16.9 Equippable

`Equippable` sets the model, slot, camera overlay, equip sound, dispensability, swappability, damage-on-hurt, allowed entity types, and shear behaviour. This is how a custom hat renders without a helmet material. Test on a player and on a mob if `EntityTypes` includes mobs.

### 16.10 Tools and weapons

`Tool` defines mining rules, speed, and correct-for-block. `Weapon` defines durability per attack and blocking disable time. `BlocksAttacks` defines shield-like blocking. A “sword” that cannot block or a “pickaxe” that cannot mine is usually a missing component, not a bad material.

### 16.11 Use cooldown

```yaml
UseCooldown:
  CooldownGroup: f7_abilities
  CooldownSeconds: 3
```

A cooldown group shares the cooldown across items in the group. For sub-second ability cooldowns, use a plugin-side cooldown; the component may be integer-second only.

### 16.12 NBT and persistent data

`NBT` writes custom tags; modern Paper prefers PDC for plugin data. Use a namespaced key and a stable schema. Do not store a player’s UUID in a reusable item without validating it; a copied item would inherit the owner.

### 16.13 Options

Crucible options include `CancelDamage`, `Destroy`, `DestroyOnDrop`, `KeepOnDeath`, `PreventDropping`, `Permission`, `Placeable`, `PreventAnvil`, `PreventSmithing`, `PreventCrafting`, `PreventEnchanting`, `PreventTrading`, and `SkillType`. These control item lifecycle and economy. A `KeepOnDeath` quest item can bypass a death penalty; use it deliberately.

### 16.14 Item skills

```yaml
Skills:
  - skill{s=WitherImpact} @self ~onUse
  - skill{s=WitherPassive} @self ~onHold
```

Item triggers include `onUse`, `onRightClick`, `onLeftClick`, `onAttack`, `onDamaged`, `onEquip`, `onUnEquip`, `onHold`, `onUnHeld`, `onConsume`, `onPickup`, `onDrop`, `onPressQ`, and more. The exact list depends on the item type and installed plugins. A trigger that is not supported by the item type will not fire.

### 16.15 Stats on items

Stats require Crucible. The stat must be defined in `stats.yml` (or a pack) before the item references it. Use `ADDITIVE`/`ADDITIVE_MULTIPLIER`/`COMPOUND_MULTIPLIER`/`SETTER` deliberately. Display the final value in lore with the stat formatting, not a hard-coded string.

### 16.16 Rarity and presentation

`Rarity` affects the item name color and some vanilla behaviour. It is not a power tier by itself. Use a consistent rarity palette and a lore line that explains the item’s role. A legendary label on a starter item is a usability bug.

### 16.17 A complete ability item

```yaml
Hyperion:
  Id: NETHERITE_SWORD
  Type: ITEM
  Display: "<light_purple>Hyperion"
  Lore:
    - "<gray>Necron's Blade, reforged."
    - "<dark_gray>Right-click: Wither Impact"
  Attributes:
    MainHand:
      ATTACK_DAMAGE: 12
      ATTACK_SPEED: 1.6
  Options:
    KeepOnDeath: true
    PreventCrafting: true
  Skills:
    - skill{s=Hyperion_WitherImpact} @self ~onUse
```

The exact attribute and option keys must be checked against the installed build. The shape is: identity, presentation, combat stats, lifecycle rules, ability trigger.

### 16.18 Validating an item

Get it with `/mm items get`, check the material/model, equip it, use it, drop it, die with it, put it in a chest, reload, and restart. An item that works in the creator’s hand but disappears on restart has a persistence problem, not a skill problem.

### 16.19 Resource pack assets

Map every custom model to a texture and a model JSON. Test the item in a clean client, a cached client, and a client without the pack. Keep the fallback material recognizable. A missing model should not make the item invisible in the inventory.

### 16.20 Item checklist

ID/material; display/lore; model; attributes; enchantments; components; options; skills/triggers; stats; rarity; persistence; resource pack; test path.

---
## 17. MythicCrucible item system

Crucible is the item and world-asset layer. It extends Mythic items with equipment, augments, custom blocks, furniture, worldgen, and a resource-pack pipeline. Treat it as an extension of the item model, not a separate language.

### 17.1 What Crucible adds

Custom item types, item options, equipment activation, item skills and triggers, stats, augments, crafting recipes, workbenches, bags, hats, gems, furniture, custom blocks, paintings, world generation, loot injection, dynamic lore, and a resource-pack generator. Some features require a specific Crucible version; check the installed jar.

### 17.2 Item types

Documented types include `ITEM`, `HAT`, `BAG`, `GEM`, `FURNITURE`, `PAINT_BRUSH`, `BLOCK`, and `PAINTING`. Use the exact type for the behaviour: a `HAT` equips to the head; a `BAG` opens an inventory; a `GEM` is an augment; a `BLOCK` places a custom block; a `FURNITURE` places a prop.

### 17.3 Item options

Crucible options include `CancelDamage`, `Destroy`, `DestroyOnDrop`, `KeepOnDeath`, `PreventDropping`, `Permission`, `Placeable`, `PreventAnvil`, `PreventSmithing`, `PreventCrafting`, `PreventEnchanting`, `PreventTrading`, and `SkillType`. These are lifecycle rules, not cosmetics. A `Destroy` item is removed from every player; use it only for migrations.

### 17.4 Item sets

An item set groups pieces and can grant a bonus when all pieces are equipped. Implement the set bonus as a condition over the equipped pieces plus an aura/stat effect. Remove the bonus on unequip, death, or inventory change. Do not grant the set bonus from lore text alone.

### 17.5 Item levels

Crucible can define item levels and level requirements. Use levels for progression gating, not for hiding a stat discrepancy. A level requirement should be visible in the lore and enforced server-side on use/equip, not only in the GUI.

### 17.6 Durability

Custom durability can be a resource (a weapon that degrades) or a cosmetic (an unbreakable quest item). `MaxDurability`, `Durability`, and unbreakable options are available. Decide the repair path: anvil, item, currency, or none. A broken quest item that cannot be repaired is a softlock.

### 17.7 Crafting recipes

Crucible supports shaped/shapeless recipes and custom ingredients. A recipe is content: it needs a stable ID, a result, an amount, and a permission/condition path. Test the recipe with a full inventory, a stacked ingredient, and a custom item ingredient. Do not rely on the client’s recipe book for validation.

### 17.8 Workbenches

Larger workbenches allow custom grid sizes and recipe sets. Use them for a themed crafting station (a forge, an altar, a terminal). The workbench UI is a container; validate the recipe server-side and consume ingredients atomically. A client-side recipe display is not proof of a craft.

### 17.9 Item updater

The item updater migrates old item definitions to new ones. Use it when you rename an ID, change a component, or rebalance an item. Keep a version field in the item’s PDC/NBT and a migration table. Back up player data before running a migration.

### 17.10 Dynamic lore

Dynamic lore generates lines from placeholders, stats, augments, and levels. Use it for a live “current stats” panel, not for hidden logic. A dynamic lore line that reads a placeholder can be stale if the placeholder cache is not invalidated. Test after equip/unequip and after a stat change.

### 17.11 Bags

A bag is an item that opens an inventory. The inventory must be owned by the item/player and validated server-side. A bag that stores arbitrary items can duplicate them if two players open it, if the item is dropped while open, or if the server restarts mid-edit. Use a single-owner lock and persist the contents.

### 17.12 Hats

A hat equips to the head slot and can render a custom model. It may replace the helmet’s stats; decide whether it is cosmetic or functional. A hat that grants stats must be included in the stat aggregation and removed on unequip.

### 17.13 Gems

A gem is an augment item inserted into a compatible socket. It can grant stats, skills, or both. A gem should have a type, a tooltip, conditions, and a removal path. Do not let a gem be inserted into an incompatible item by name; check the socket type server-side.

### 17.14 Paint brush

The paint brush changes a furniture’s color/state. It is a creative tool and a potential exploit if it can repaint a functional block into a different state. Validate the target furniture, the allowed colors, and the player’s permission. Do not treat the brush’s lore as authority.

### 17.15 Furniture items

A furniture item places a prop. The item is consumed or retained based on the definition. The furniture has its own state, interactions, and cleanup. A furniture item that can be placed inside a dungeon instance must be removed when the instance is disposed, or it will leak into the next run.

### 17.16 Block items

A block item places a custom block. The block can have hardness, tools, drops, variants, and skills. The item’s `Type: BLOCK` and `CustomBlock` section define the placement. A custom block is a real block with a custom state; protect it from vanilla physics and from players without permission.

### 17.17 Paintings

A painting item places a custom painting variant. It is decorative. Use it for environmental storytelling in a dungeon or a lobby. Test the variant on the target client and the placement/removal path.

### 17.18 A Crucible utility item

```yaml
F7_TerminalKey:
  Id: TRIPWIRE_HOOK
  Type: ITEM
  Display: "<gold>Goldor's Key"
  Lore:
    - "<gray>Opens one terminal gate."
  Options:
    KeepOnDeath: true
    PreventDropping: true
    PreventCrafting: true
  Skills:
    - skill{s=F7_Key_Use} @self ~onUse
```

The key’s identity must be validated by the terminal plugin, not by its display name. A copied key with the same lore must not open a gate unless the plugin’s registry says it is valid for that instance.

### 17.19 Validation

Check the item type, required fields, material, model, options, skills, stats, and any referenced IDs. Then get the item in-game, equip/use/drop it, reload, and restart. A Crucible item can load without its model or skill if a reference is missing; the console is the source of truth.

### 17.20 Pitfalls

Using a vanilla item where a Crucible type is required; a `HAT` with no model; a `BAG` without an owner lock; a `GEM` with no socket; a block with no hardness/tool; a furniture item that leaks across instances; a `Destroy` option on a quest item.

---

## 18. Custom stats and the damage layer

Stats are the bridge between equipment, combat math, and custom resources. They are powerful because they aggregate; they are dangerous because a single unit error propagates through every item.

### 18.1 Where stats are defined

`stats.yml` can live in the MythicMobs root or in a pack folder. Crucible is required to use stats on items. Define a stat once, with a stable key, and reference it from items, mobs, auras, and formulas.

### 18.2 Stat options

`Enabled`, `AlwaysActive`, `Type`, `Display`, `Formatting`, `ShowInLore`, `Priority`, `MinValue`, `MaxValue`, `Triggers`, `ParentStats`, `TriggerStats`, `Formula`, `FormulaKey`, `BaseValue`, `ExecutionPoint`, and `Skills`. Only the fields you need; an incomplete stat may load but compute zero.

### 18.3 The four stat types

`STATIC` is a value you read with a placeholder. `DAMAGE_BONUS` adds flat damage of a `DamageType`. `DAMAGE_MODIFIER` transforms damage with a formula and conditions. `PROC` is a chance to execute skills. Choose the type that matches the question: “how much?”, “how much more?”, “how is it changed?”, or “how often does it trigger?”.

### 18.4 The four modifiers

`ADDITIVE` adds to the base. `ADDITIVE_MULTIPLIER` adds a multiplier to a pool (2 and 3 become 5, not 6). `COMPOUND_MULTIPLIER` multiplies the additive result. `SETTER` overrides everything. The documented calculation is:

```text
(base + additive + additive) * (additive_multiplier + additive_multiplier)
  * (compound_multiplier * compound_multiplier)
```

### 18.5 Calculation order matters

Additive first, then additive multipliers as a sum, then compound multipliers as a product. If you expect “+10%” and “+20%” to be +30%, use additive multipliers. If you expect them to be ×1.1×1.2, use compound. Document the intent next to the item.

### 18.6 Parent stats and formulas

A stat can depend on parent stats and a formula. The example `MOVEMENT_SPEED` uses `SPEED` and a logistic formula. Use parent stats for derived values (attack rating from strength and weapon damage), not for duplicating a value in two places.

### 18.7 Trigger stats

`TriggerStats` lets a stat read a stat from the triggering entity with a formula key. The example `ICE_DAMAGE` reads lightning/air/earth/fire/aether/void defense from the target and computes a multiplier. This is how you build elemental interactions without hard-coding every combination.

### 18.8 Damage types

`DamageType` can be `ALL` or a custom type. A damage mechanic’s `element=` and a mob’s `DamageModifiers` can use the same name. Use a small, documented taxonomy: `PHYSICAL`, `FIRE`, `ICE`, `LIGHTNING`, `CURSED`, `SOUL`, `VOID`, `HOLY`. Do not create a new type for every ability; use tags for variants.

### 18.9 Execution point

`PRE` runs before other mechanics; `POST` runs after. A mitigation stat usually wants `PRE` on `DAMAGED`; a bonus-damage stat usually wants `PRE` on `ATTACK`. Test the order with two stats that affect the same hit.

### 18.10 Built-in stats

`ATTACK_DAMAGE`, `ATTACK_SPEED`, `BONUS_DAMAGE`, `CRITICAL_STRIKE_CHANCE`, `CRITICAL_STRIKE_DAMAGE`, `CRITICAL_STRIKE_RESILIENCE`, `DAMAGE_REDUCTION`, `DEFENSE`, `DODGE_CHANCE`, `DODGE_NEGATION`, `HEALTH`, `HEALTH_REGENERATION`, `LIFESTEAL_CHANCE`, `LIFESTEAL_POWER`, `MOVEMENT_SPEED`, `PARRY_CHANCE`, `PARRY_COUNTERATTACK`, `PARRY_POWER`, `PARRY_NEGATION`, `SCALE`, and vanilla attributes. Some are disabled by default; enable only what the design uses.

### 18.11 Stats on items

```yaml
Stats:
  - CURSED_ENERGY_MAX 50 ADDITIVE
  - DAMAGE_CURSED 10 ADDITIVE
```

The stat must exist. The modifier must be valid for the stat. A `SETTER` on one item can override every other item’s contribution; use it for a transformation, not for a normal bonus.

### 18.12 Stats on mobs

```yaml
Stats:
  - CRITICAL_STRIKE_CHANCE 0.2
  - DAMAGE_REDUCTION 0.1
```

Mobs inherit base values from `stats.yml`, then apply their own. A mob’s `Health`/`Damage` are separate from the `HEALTH`/`ATTACK_DAMAGE` stats; do not double-apply both without understanding the interaction.

### 18.13 Stats on players

Players get base values from `stats.yml`, then equipment, auras, and temporary modifiers. A player’s current resource (mana, cursed energy) is not a stat; it is mutable state. The stat is the cap or the regen rate; the balance lives in the profile service.

### 18.14 A cursed-energy cap stat

```yaml
CURSED_ENERGY_MAX:
  Enabled: true
  Type: STATIC
  Display: 'Cursed Energy'
  BaseValue: 100
  MinValue: 0
  MaxValue: 1000
  Formatting:
    Additive: '+<value> Cursed Energy'
    Multiply: '+<value>% Cursed Energy'
    Compound: 'x<value>% Cursed Energy'
    Rounding: 0
```

This is a design example. The current pool is stored in the player profile, clamped to this cap. The stat is the cap; the pool is the resource.

### 18.15 A custom damage type

```yaml
DAMAGE_CURSED:
  Enabled: true
  Type: DAMAGE_BONUS
  Priority: 10
  Triggers:
    - ATTACK
  ExecutionPoint: PRE
  Display: 'Cursed Damage'
  DamageType: CURSED
  BaseValue: 0
  Formatting:
    Additive: '+<value> Cursed Damage'
```

Then a weapon can grant `DAMAGE_CURSED 20 ADDITIVE`, and a mob can resist `CURSED 0.5` in `DamageModifiers`. The names must match exactly.

### 18.16 A mitigation formula

```yaml
CURSED_RESISTANCE:
  Enabled: true
  Type: DAMAGE_MODIFIER
  Triggers:
    - DAMAGED
  ExecutionPoint: PRE
  DamageType: CURSED
  DamageFormula: 'd * (1 - v)'
  BaseValue: 0
  MinValue: 0
  MaxValue: 0.8
```

The clamp at 0.8 prevents immunity stacking. A negative value would heal; do not allow it unless that is the design and you have tested it.

### 18.17 Testing stats

Test with no gear, one item, two items, a set, a debuff, a full resource, an empty resource, and a dead target. Print the final stat value, not just the item lore. Test the cap and the floor. A stat that looks right on one item can break when aggregated.

### 18.18 Display and rounding

Use `Formatting.Rounding` for display, but keep the full precision in the calculation. A tooltip that shows `+10%` may be `10.4%` internally. Do not round the stored value; round the presentation. A player-visible discrepancy is a trust bug.

### 18.19 Pitfalls

Stat not defined; typo in the key; wrong modifier; `SETTER` overriding a set; `DAMAGE_MODIFIER` on the wrong trigger; a formula that divides by zero; a negative value on a heal; a stat shown in lore but not applied because Crucible is missing.

### 18.20 Stat checklist

Define; type; trigger; execution point; base; min/max; formula; parents; formatting; item/mob/player source; aggregation test; cap/floor test; display test; version.

---

## 19. Menus, dialogs, cinematics, and HUD

Mythic and Crucible can present information and accept input. Presentation is not state. The server must validate every input and own every timer.

### 19.1 Custom menus

Mythic custom menus define a title, size, buttons, and actions. Use them for a simple choice, a shop, a terminal launcher, or a class selector. A menu is a view; the authoritative state lives in the plugin or a variable with a clear owner.

### 19.2 Buttons

A button has a slot, an item, a name/lore, and actions. Actions can run commands, skills, or open another menu. Validate the player, the menu, and the action server-side. Do not let a button’s display name be the action’s identity.

### 19.3 Opening a menu

`OpenCustomMenu` opens a menu for the target player. A menu can be opened from a skill, an item, an NPC, or a dungeon function. Close any previous menu and record the session. A stale menu must not submit to a new session.

### 19.4 Setting a button at runtime

`SetCustomMenuButton` changes a slot. Use it for a live terminal display, a progress indicator, or a dynamic shop. Do not rebuild the whole inventory every tick; update only the changed slot and only when the state changes.

### 19.5 Dialogs

Dialogs are native input screens (text, number, option, etc.) in newer Minecraft versions. They are useful for a name, a code, or a confirmation. Treat the input as untrusted: length limits, character allowlist, rate limit, and server-side validation. A dialog is not a secure channel.

### 19.6 Dialog inputs

Validate the type (string/number/boolean), the range, and the context. A number input can be `NaN` or huge; clamp it. A string input can contain formatting, newlines, or commands; escape it. Do not concatenate raw input into a command.

### 19.7 Cinematics

`CinematicCamera` plays a camera path; `CinematicCancel` stops it. Use cinematics for an intro, a phase transition, or a lore moment. Always provide a skip path and a cleanup path. A player who disconnects mid-cinematic must not be stuck in a camera.

### 19.8 Camera paths

Define points, duration, easing, and look targets. Test the path with a player who is not at the expected position. A camera that clips through a wall is a presentation bug, not a state bug. Keep the path short; long cinematics are skipped or resented.

### 19.9 Titles and action bars

`SendTitle` and `SendActionMessage` are cheap and readable. Use a title for a phase change, an action bar for a persistent status. Do not spam the action bar every tick; update on change or at a low frequency.

### 19.10 Boss bars

A boss bar can show health, a phase, or a timer. Update it on change. A bar that is created on spawn and never removed leaks. A bar that is recreated every tick flickers. Use one bar per encounter, owned by the encounter.

### 19.11 Holograms

`Hologram` creates a text display at a location. Use it for a terminal label, a ritual instruction, or a shop sign. Holograms are entities; clean them up on instance end. A hologram with a player-specific placeholder can leak one player’s state to another.

### 19.12 Scoreboards and HUDs

Use a scoreboard/PAPI HUD for persistent display: dungeon timer, terminal count, cursed energy, domain time. Cache the values; do not query the database every tick. A HUD is read-only.

### 19.13 Placeholder integration

A menu or HUD can show `%md_dungeon_time_left%`, `%myplugin_ce_current%`, or a Mythic variable. If the placeholder returns blank, show a neutral value, not “null”. A visible raw placeholder is a bug.

### 19.14 Accessibility

Use color plus text, not color alone. Avoid flashing effects that could affect photosensitive players; provide a config to reduce particles. Keep font sizes readable. A cinematic should be skippable. A puzzle should have a text alternative to a color-only clue.

### 19.15 State ownership

The menu/HUD reads state; it does not own it. The terminal plugin owns terminal progress; the dungeon owns phase; the profile owns currency. If the UI and the state disagree, the state wins and the UI is refreshed.

### 19.16 Input security

Cancel inventory drags, shift-clicks, number-key swaps, offhand swaps, double-click collects, and drops in a managed menu. Resolve the open menu from a custom `InventoryHolder` or a server-side map, not the title. Validate the session nonce and the player’s distance.

### 19.17 A terminal launcher menu

```yaml
F7_TerminalMenu:
  Title: "<dark_gray>Terminal"
  Size: 27
  Buttons:
    '10':
      Item: F7_Terminal_Color
      Name: "<aqua>Color Terminal"
      Lore:
        - "<gray>Click to begin."
      Actions:
        - skill{s=F7_Terminal_Open;type=COLOR}
```

Exact menu schema is version-sensitive; the design point is a slot, an item, a label, and a server-validated action.

### 19.18 Testing presentation

Test with a player who has the resource pack, one who does not, one with a small GUI scale, one in a cinematic, and one who disconnects. Test the menu after a reload and a restart. A menu that only works for the creator is not tested.

### 19.19 Performance

Menus are cheap when idle; a menu refreshed every tick is not. Particles and holograms are per-player/per-entity costs. Cap the number of active cinematics and holograms. Profile with 20 players viewing the same HUD.

### 19.20 Pitfalls

Title as identity; stale menu; unvalidated dialog input; camera stuck on disconnect; boss bar leak; hologram leak; raw placeholder; color-only puzzle; HUD querying the database every tick.

---

## 20. Packs, naming, and asset governance

A pack is a product. It needs a version, a manifest, a file layout, an asset index, and a test procedure. Without governance, two packs will define the same ID and the server will behave differently after a load-order change.

### 20.1 Pack structure

A practical layout:

```text
plugins/MythicMobs/Packs/F7/
  packinfo.yml
  Mobs/
  Skills/
  Items/
  DropTables/
  Spawners/
  Stats/
  worldgen.yml
  schematics/
```

Crucible and Dungeons assets may live in their own plugin folders; confirm the loader for the installed versions.

### 20.2 `packinfo.yml`

Declare a name, version, description, author, and dependencies if the loader supports them. A pack without a version is impossible to roll back precisely. Keep the version in the filename of the released archive.

### 20.3 Load order

If two packs can define the same ID, load order is part of the behaviour. Document the order, or better, enforce a namespace per pack (`f7_`, `jj_`, `sb_`). A duplicate ID check belongs in CI.

### 20.4 Namespaces

Use a short prefix per content family: `f7_` for Floor VII, `jj_` for Jujutsu, `sb_` for SkyBlock-inspired, `hb_` for Herobrine. Prefix every mob, skill, item, function, room, and placeholder. A namespace makes a collision obvious.

### 20.5 File families

One file per feature family: `Maxor.yml`, `Storm.yml`, `Goldor.yml`, `Necron.yml`, `Terminals.yml`, `WitherBlades.yml`. A 2000-line `Skills.yml` is a merge conflict generator. Keep cross-references explicit.

### 20.6 Asset index

Maintain `docs/ASSET_INDEX.md`:

```text
F7_Terminal_Color -> item model f7/terminal_color -> texture f7/terminal_color.png
F7_Goldor_Gate    -> block model f7/gate -> texture f7/gate.png
```

Every custom model, texture, schematic, and furniture ID belongs in the index. An asset without an owner is an orphan.

### 20.7 ID conventions

IDs are lowercase snake case or PascalCase, stable, and descriptive. Display names can change; IDs cannot without a migration. Do not encode a version in an ID (`BossV2`); use a version field in the data if needed.

### 20.8 Templates

Use templates for shared mob/item defaults. Document the template chain. A template that changes a display name affects every child; that may be desired, but it must be intentional.

### 20.9 Versioning

Version the pack semantically: major for breaking ID changes, minor for content, patch for fixes. Keep a changelog with the date, the affected IDs, and the migration steps. A dungeon map and its pack should be versioned together.

### 20.10 Migration

When renaming an ID, write a migration: old ID -> new ID, update every reference, update player data/PDC, update dungeons, update placeholders. Test an old save. Do not rely on a “missing ID” fallback to hide a migration.

### 20.11 Documentation

Each pack needs a README: dependencies, install path, load order, commands, test steps, reset procedure, known limitations, and the exact versions tested. A future agent should not need the original author’s memory.

### 20.12 Test pack

Keep a `Test/` pack with a dummy mob, a test item, a test terminal, and a test room. It is loaded only on the test server. Do not ship test content to production; a test item with admin damage is a security hole.

### 20.13 Distribution

Distribute a zip with the pack folder, a manifest, and a checksum. Do not distribute a live server’s entire plugin folder. Do not include player data, logs, or secrets. Keep a rollback archive.

### 20.14 Reload procedure

Reload the relevant plugin, read the first error, and test one representative skill/item/room. Some files (notably spawners) should not be edited externally while loaded. If the pack loader caches, a restart may be required.

### 20.15 Resource pack

Ship the resource pack separately or via the server’s pack host. Keep a version and a SHA-1. Test a clean client and a cached client. A pack update that changes a model path must be coordinated with the item’s model component.

### 20.16 Schematics

Store schematics in the documented folder and index them. A schematic is a binary asset; version it with the pack. Test paste/undo, rotation, and block entities. A schematic with a command block or a chest can be a security risk.

### 20.17 Example tree

```text
Packs/F7/
  packinfo.yml
  Mobs/WitherLords.yml
  Skills/Maxor.yml
  Skills/Storm.yml
  Skills/Goldor.yml
  Skills/Necron.yml
  Skills/Terminals.yml
  Items/WitherBlades.yml
  Items/TerminalItems.yml
  DropTables/F7.yml
  Spawners/F7_Arena.yml
  Stats/stats.yml
  worldgen.yml
  schematics/f7_factory.schem
```

### 20.18 Review

Review for duplicate IDs, unknown references, missing assets, inconsistent namespaces, hard-coded coordinates, global variables, and test content. A second pair of eyes catches the “it works on my test world” assumptions.

### 20.19 CI

Add a pack build step that validates YAML, checks duplicate IDs, checks references, verifies asset paths, and produces a manifest. Run it on every pull request. A pack is code; treat it like code.

### 20.20 Pack checklist

Manifest; version; namespace; file families; asset index; IDs; templates; changelog; README; test pack; distribution; reload; resource pack; schematics; CI; review.

---

## 21. Crucible item skills and triggers

Item triggers are the bridge between a player action and a Mythic skill. The exact trigger set depends on the item type and the installed Crucible build. The item is an event source, not a global listener.

### 21.1 The item trigger model

An item’s `Skills:` list contains skill lines with item triggers. When the trigger fires, the item’s skill runs with the player as the caster/trigger context. Some triggers run only the item’s skills and do not automatically forward to the player’s other systems. Design for that isolation.

### 21.2 `onUse` and `onRightClick`

`onUse` fires when the player right-clicks while holding the item; `onRightClick` fires on a right-click (which may include a block/entity interaction). Use `onUse` for an ability, `onRightClick` for a context-sensitive interaction. Test both, because the event order differs.

### 21.3 `onLeftClick`, `onAttack`, `onSwing`

`onAttack` fires when the player hits an entity; `onSwing` fires on a left-click swing; `onLeftClick` fires on a left-click. A “charged attack” should use the event that actually carries a target. A swing with no target should not consume a resource.

### 21.4 `onDamaged`, `onDeath`

`onDamaged` fires when the holder takes damage; `onDeath` when the holder dies. Use them for a shield, a retaliatory effect, or a death-triggered curse. Cancel the damage event only if the skill runs synchronously and the API supports it.

### 21.5 `onEquip`, `onUnEquip`

These fire when the item is equipped/unequipped. Use them to apply/remove a passive aura or a stat. The unequip path must remove exactly the aura/modifier applied by the equip path. A player who dies with the item may unequip it through the death screen; test that path.

### 21.6 `onHold`, `onUnHeld`

`onHold` fires while the item is held; `onUnHeld` when it leaves the hotbar. Use a low-frequency tick or a state flag, not a per-tick effect. A “while held” passive should be a named aura with a clear removal condition.

### 21.7 `onConsume`

Fires when the item is eaten/consumed. Use it for a food buff, a potion, or a ritual component. The item may be removed before or after the skill; do not assume it is still in the hand. Test with a stack of items.

### 21.8 `onPickup`, `onDrop`, `onItemDrop`

Use these for a soulbound item, a quest item, or a “drop to activate” mechanic. A drop trigger can be used to place an item in a ritual slot. Validate the drop location and the item identity server-side.

### 21.9 Key triggers

`onPressQ`, `onPressCtrlQ`, `onPressF`, and the key press/release triggers require ProtocolLib or MythicKeys. They are client-input-adjacent: rate-limit, validate the held item, and never use them as the only proof of a completed action. A key press is a request, not a fact.

### 21.10 `onTimer`

`~onTimer:20` runs every 20 ticks while the item is held/equipped, depending on the trigger context. Use it for a regeneration tick or a charge build-up. Do not use it for a global scan. Stop the timer when the item is removed; the trigger should stop with it, but test.

### 21.11 Block triggers

Custom blocks support `onBlockPlace`, `onBlockBreak`, and interaction triggers. Use them for a terminal casing, a rune, or a door. The block’s skill runs with the player context. Validate the block’s registered ID, not its appearance.

### 21.12 Furniture triggers

Furniture supports place/break/rotate/sit/damage/state-change/inventory-open/close/interact/paint/timer. Use them for a console, a chair, a storage prop, or a ritual altar. A furniture inventory is a container; validate its contents server-side.

### 21.13 Target context

An item skill’s caster is the player; `@trigger` may be the player or the interacted entity. For `onAttack`, the target is the attacked entity. For `onDamaged`, the trigger is the damager. Test the context with a message before writing the effect.

### 21.14 Item-local versus player-global

Some item triggers execute only the item’s skills and do not fire the player’s other item/equipment skills. If the event must update a dungeon session or a quest, bridge it through a plugin listener or a custom mechanic. Do not assume a global listener saw the same event.

### 21.15 Cooldowns

Use the metaskill `Cooldown`, the item’s `UseCooldown` component, or a plugin-side timestamp. Do not stack all three with different values; choose one authority. For sub-second cooldowns, use a plugin tick timestamp. For a shared cooldown group, use the component’s group.

### 21.16 Cancelling events

An item skill can cancel an event if it runs synchronously and the event is cancellable. A parry that cancels damage must run at `onDamaged` without a delay. If you need a delay for presentation, cancel first, then play the presentation in a child skill.

### 21.17 A charged weapon

```yaml
F7_WitherBlade:
  Id: NETHERITE_SWORD
  Type: ITEM
  Skills:
    - skill{s=F7_Blade_Charge} @self ~onHold
    - skill{s=F7_Blade_Release} @target ~onAttack
    - skill{s=F7_Blade_Block} @self ~onDamaged
```

The charge skill builds a variable; the release consumes it; the block skill checks a stance. Each trigger has one job. Test the charge reset on swap, death, and reload.

### 21.18 Testing item triggers

Test in survival/adventure, with the item in mainhand/offhand, with a full inventory, while sneaking, while in a menu, while dead, while in a dungeon, and after a reload. A trigger that fires in creative but not survival is usually a permission or event-order issue.

### 21.19 Pitfalls

Using a trigger the item type does not support; assuming `onUse` fires for a block interaction; a key trigger without ProtocolLib; a timer that continues after unequip; a cooldown component that conflicts with a metaskill cooldown; an item skill that assumes the item is still held.

### 21.20 Trigger checklist

Item type; trigger support; caster/target context; cooldown authority; event cancellation; resource cost; cleanup; survival test; reload test; second-player test.

---

## 22. Augments and socket systems

Augments are the “gem in a socket” pattern. They are excellent for build customization and dangerous for duplication and tooltip lies. Model the socket as data, not as lore.

### 22.1 The concept

An augment type defines a socket category (`GEM`, `RUNE`, `SCROLL`). An item defines how many sockets of each type it has. An augment item defines what it grants. A remover extracts it. A socket unlocker adds capacity. Every step is server-validated.

### 22.2 Defining an augment type

```yaml
GEM:
  Enabled: true
  Display: 'Gem'
  Formatting:
    Empty: '<augment.icon> Empty <augment.type> Slot'
    Filled: '<augment.icon> <augment.type>: <augment.tooltip>'
  Icons:
    Empty: '☆'
    Filled: '★'
    Invalid: ''
```

The formatting placeholders (`<augment.icon>`, `<augment.type>`, `<augment.tooltip>`) are rendered from the socket state. Do not hard-code the tooltip in the item lore.

### 22.3 Socket formatting

A socket line can show empty/filled/invalid states. Use a consistent icon and color. A filled socket should name the augment and its effect. Do not hide an incompatible socket; show it as invalid so the player understands why insertion failed.

### 22.4 Adding sockets to an item

```yaml
F7_WitherBlade:
  Material: NETHERITE_SWORD
  AugmentationSlots:
    Type: GEM
    Amount: 1to2
    Chance: 1
    MaxAmount: 3
```

A single-type socket block or a list of types. `Amount` can be a range; `Chance` gates generation; `MaxAmount` caps unlocks. An item with no socket cannot accept an augment.

### 22.5 Socket generation

A random socket count is rolled when the item is generated. If the item is copied or migrated, preserve the socket data. A socket count in lore but not in data is a bug. Test generation, copy, upgrade, and reload.

### 22.6 Defining an augment

```yaml
F7_FireGem:
  Material: NETHERITE_SCRAP
  Display: '<red>Fire Gem'
  Augmentation:
    Type: GEM
    Tooltip: '<red>Fire Gem <gray>(On Use: Fireball)'
    Conditions:
      - day true
    Stats:
      - DAMAGE_FIRE 10 ADDITIVE
    Skills:
      - fireball @targetlocation ~onUse
```

The augment’s `Type` must match the socket. `Conditions` gate insertion/activation; `Stats` and `Skills` define the effect. A `ReplaceItemModel`/`ReplaceEquipModel` can change the host item’s appearance.

### 22.7 Insertion validation

Check the host item, socket type, remaining capacity, augment type, conditions, player permission, and inventory state. Consume the augment exactly once. If the insertion fails, return the augment and leave the host unchanged. Do not trust the client’s drag result.

### 22.8 Augment stats

An augment can add stats to the host item. The stat aggregation must include socketed augments and exclude removed ones. Test a stat change after insertion/removal and after a reload. A stat that only appears in lore is not applied.

### 22.9 Augment skills

An augment can grant a skill, often `~onUse` or a passive. The skill’s caster is the player; the item context may be the host. Test the skill after the host is dropped, stored, and re-equipped. A skill that still fires after removal is a duplication bug.

### 22.10 Removers

```yaml
F7_GemRemover:
  Material: NETHERITE_SCRAP
  Display: '<aqua>Gem Remover'
  AugmentationRemover:
    Type: GEM
    DestroySocket: false
    ReturnAugment: true
```

A remover can destroy the socket, return the augment, or both. Validate the host, the socket, and the player’s inventory space. A remover that returns an augment into a full inventory can drop it on the ground; define the behaviour.

### 22.11 Socket unlockers

```yaml
F7_GemSlotUnlocker:
  Material: NETHERITE_SCRAP
  Display: '<aqua>Gem Slot Unlocker'
  AugmentationSocket:
    Type: GEM
    MaxSockets: 3
```

An unlocker adds capacity up to `MaxSockets`. It must respect the host’s `MaxAmount`. A player can otherwise create infinite sockets. Test the cap and the “already at max” path.

### 22.12 Tooltips and truth

The tooltip must reflect the actual socket state. If an augment is removed, the line must change. If the host is copied, the socket data must copy. A tooltip that says “+10 Damage” while the stat is 0 is a trust bug; log the mismatch in development.

### 22.13 Nested and incompatible augments

Decide whether an augment can contain another augment, and whether a socket can accept a category. Reject incompatible types server-side. A recursive socket system can create infinite stat loops; cap the depth and the total modifiers.

### 22.14 Economy

Augments are tradeable unless the item says otherwise. A removable augment is a liquid asset; a bound augment is a progression reward. Decide the binding policy and enforce it on insertion/removal. A dupe in this system can destroy an economy.

### 22.15 A scroll-socket model for Wither Blades

```yaml
WitherScrollSlot:
  Type: WITHER_SCROLL
  Formatting:
    Empty: '<gray>Empty Scroll Slot'
    Filled: '<dark_purple><augment.tooltip>'
```

Three scroll augments (`Implosion`, `Wither Shield`, `Shadow Warp`) can be inserted. A custom condition checks all three and swaps the item to the `Wither Impact` variant, or a plugin checks the socket data and enables the combined ability. Do not rely on the item name alone.

### 22.16 Testing augments

Test valid/invalid type, full sockets, max sockets, insertion, removal, return, destroy, full inventory, item drop, death, reload, restart, copy, and a second player. Test the stat/skill after each step. A single missed path can duplicate an augment.

### 22.17 Anti-duplication

Lock the host item during the transaction; consume the augment once; write the socket data once; return the old augment once. Use a transaction ID or a server-side lock per item/player. Do not allow two GUIs to edit the same host concurrently.

### 22.18 Migration

If you change an augment type or a socket schema, migrate existing items. A socket with an unknown type should be preserved as “invalid” and not silently deleted. Back up player inventories before a migration.

### 22.19 Pitfalls

Socket in lore only; augment type mismatch; infinite unlocker; removal that returns two augments; a skill that stays active after removal; a copied host with the same socket data; a full inventory that deletes the augment.

### 22.20 Augment checklist

Type; socket; capacity; chance; conditions; stats; skills; remover; unlocker; tooltip; transaction; anti-dupe; migration; tests.

---

## 23. Equipment types, activation, and cosmetics

Equipment is how an item becomes part of a player’s build. The type decides the slot and the activation rules; the stats and skills decide the effect. Keep the three separate.

### 23.1 Type versus slot

An equipment type (e.g., `HAT`, `BAG`, `GEM`) is a Crucible concept; a slot (head, chest, hands) is a Minecraft/attribute concept. A `HAT` may occupy the head slot but have different activation rules. Do not assume `HAT` == helmet.

### 23.2 `ITEM`

The default item type. It can be held, used, dropped, and stored. It does not automatically activate on equip. Use `ITEM` for a weapon, a consumable, or a tool.

### 23.3 `HAT`

A hat equips to the head and can render a custom model. It may be cosmetic or functional. If functional, include it in the stat aggregation and remove its effects on unequip. A hat that replaces a helmet must decide whether it inherits the helmet’s armor.

### 23.4 `BAG`

A bag opens an inventory. It is a container, not a slot. The contents belong to the bag/player; validate ownership and persist atomically. A bag that can be opened by two players at once needs a lock.

### 23.5 `GEM`

A gem is an augment item. It is inserted into a socket, not equipped directly. Its `Augmentation` section defines the type and effect. A gem with no socket is inert.

### 23.6 Activation rules

Equipment can activate skills on equip, unequip, hold, tick, or a custom trigger. The activation rule must match the design: a passive aura on equip, a right-click on use, a proc on attack. Test the activation and deactivation.

### 23.7 Equip conditions

A condition can gate equipping (level, class, permission, dungeon). Enforce it server-side on the equip event, not only in the item lore. A player can bypass a lore-only requirement by moving the item directly.

### 23.8 Set bonuses

A set bonus is a condition over the equipped pieces plus an effect. Implement it as an aura with a unique name, applied when the set is complete and removed when it breaks. Test a partial set, a full set, a swap, death, and reload.

### 23.9 Cosmetics

Cosmetics should not grant stats or permissions. Keep them in a separate namespace and, if possible, a separate slot. A cosmetic that looks like a boss weapon can mislead players in PvP; use a clear name and a distinct model.

### 23.10 Durability and equipment

An equipped item can lose durability on damage. Decide whether a broken item unequips, stays equipped with no effect, or is destroyed. A broken quest item that disappears is a softlock; a broken cosmetic that stays is harmless.

### 23.11 Models and layers

Custom equipment models can use the `Equippable` component or an armor model layer. Test first-person, third-person, inventory, and dropped. A model that only works on one client version is a compatibility bug.

### 23.12 Trims and colors

Vanilla trims and dye colors can personalize equipment without a custom model. Use them for cosmetic progression. Do not use a color as the only identifier of a functional item.

### 23.13 API access

The Crucible API can resolve custom items, equipment, and stats. Use the provider after Crucible is enabled. Do not reflect into internals to force an equip; use the documented item/equipment path or a player inventory operation.

### 23.14 An equipment example

```yaml
F7_Necron_Chestplate:
  Id: NETHERITE_CHESTPLATE
  Type: ITEM
  Display: "<dark_purple>Necron's Chestplate"
  Equipment:
    Slot: CHEST
    Skills:
      - skill{s=F7_Necron_SetCheck} @self ~onEquip
      - skill{s=F7_Necron_SetRemove} @self ~onUnEquip
  Stats:
    - HEALTH 60 ADDITIVE
    - DEFENSE 20 ADDITIVE
```

The exact `Equipment` schema is version-sensitive; the design point is a slot, an equip/unequip pair, and stats.

### 23.15 Testing equipment

Test equip/unequip, death, respawn, world change, dungeon enter/leave, reload, restart, inventory full, and a second player. Test the set bonus with one piece missing. Test the stat total, not just the item lore.

### 23.16 Performance

Equipment checks on every inventory click are expensive. Use equip/unequip events and a periodic validation only where necessary. Cache the set state and invalidate on change. Do not scan all players’ inventories every tick.

### 23.17 Pitfalls

Type/slot confusion; a cosmetic with stats; a set bonus applied twice; an equip condition only in lore; a broken item that vanishes; a model without a pack; an unequip path that leaves the aura.

### 23.18 Migration

Changing an equipment type or slot is a data migration. Preserve the item identity and the player’s equipped state. Test an old item after the migration. Do not silently convert a functional item into a cosmetic.

### 23.19 Documentation

Document each equipment type: slot, activation, stats, skills, set, cosmetic/functional, repair path, and permissions. A player-facing guide should explain the set bonus and the source.

### 23.20 Equipment checklist

Type; slot; model; stats; skills; equip/unequip; conditions; set; durability; cosmetic policy; API path; tests; docs.

---

## 24. Custom blocks and furniture

Custom blocks and furniture turn a build into an interactive object. They are still blocks/entities with state; the plugin must own the mapping from appearance to logic.

### 24.1 What a custom block is

Crucible creates custom blocks from vanilla block states (mushroom block, note block, tripwire, chorus plant). The item places the block; the block can have textures, hardness, tools, drops, variants, and skills. It is not a new block registry entry; it is a disguised vanilla state.

### 24.2 Block types

`MUSHROOM` and `NOTEBLOCK` are solid; `TRIPWIRE` and `CHORUS` are non-solid. Solid blocks need a texture path; non-solid blocks can use the item model. Pick the type that matches the collision/render behaviour you need.

### 24.3 Solid versus non-solid

A solid block supports placement, collision, and resource-pack textures. A non-solid block is useful for decals, wires, and flat props. A non-solid terminal may be hard to click; test the hitbox and the interaction.

### 24.4 Textures and models

```yaml
CustomBlock:
  Type: NOTE_BLOCK
  Id: 30
  Parent: "minecraft:block/cube_top"
  Textures:
    top: block/terminal_top
    side: block/terminal_side
```

The texture path is relative to the resource pack. A solid block needs the texture; a non-solid block can use the item model. Test the block in the world and in the inventory.

### 24.5 Variants

Variants add random rotations or uv-lock. Use them for a weathered wall or a crate. Do not use a random variant for a functional block whose orientation matters; the player may not be able to tell which way it faces.

### 24.6 Hardness and tools

`Hardness` controls break time; `Tools` lists tool types and speed multipliers; `RequireToolForDrops` gates the drop. A terminal block should be unbreakable or require a specific tool, or players will break the puzzle.

### 24.7 Drops

The block can drop itself or another item/table. A custom block that drops a vanilla item can be farmed; decide the economy. A quest block should not drop a placeable copy unless that is intended.

### 24.8 Block skills

Blocks support place/break/interact triggers. Use a block skill for a rune, a terminal, or a door. The skill’s caster is the player; the block’s registered ID is the identity. Validate the ID, the instance, and the player’s distance.

### 24.9 Block registry and PDC

Store a logical ID in the block’s PDC or a plugin registry. The appearance is not the identity. A player can place the same vanilla state without the PDC; it must not count as a terminal. A copied block with the PDC but the wrong instance must not count either.

### 24.10 What furniture is

Furniture is a prop made of blocks/entities with a model, rotation, state, and interactions. It can be sat on, painted, stored, and used as a station. It is not a custom block; it has its own placement and cleanup.

### 24.11 Furniture options

Options include the model, hitbox, seat height, rotation, storage, light, and state. A furniture with an inventory is a container; validate the contents. A furniture with a seat must eject the player on removal.

### 24.12 Furniture states

`onFurnitureStateChange` fires when the state changes. Use states for a terminal on/off, a lever, a door, or a ritual stage. The state must be stored and rendered; a state that only changes the model is cosmetic.

### 24.13 Seats

A seat is an entity or a packet-based position. Eject the player when the furniture is broken, the chunk unloads, or the instance ends. A player stuck in a seat is a support ticket.

### 24.14 Furniture inventories

A furniture inventory is a container. Use a custom `InventoryHolder`, cancel unsafe actions, and persist atomically. Two players opening the same furniture can duplicate items if the inventory is not locked.

### 24.15 Paint brush

The paint brush changes a furniture’s color/state. Validate the furniture, the allowed palette, and the permission. A paint brush that can change a functional state (locked -> unlocked) is an exploit.

### 24.16 Interaction design

A terminal block should have a clear interaction (right-click), a label (hologram/sign), and feedback (sound/particle). A furniture console can open a menu. Avoid requiring a precise pixel click on a non-solid block; use an interaction entity or a larger hitbox.

### 24.17 A terminal casing

```yaml
F7_TerminalCasing:
  Id: NOTE_BLOCK
  Type: BLOCK
  Display: "<dark_gray>Terminal Casing"
  CustomBlock:
    Type: NOTE_BLOCK
    Id: 31
    Texture: block/f7_terminal
    Hardness: -1
    Drops: []
  Skills:
    - skill{s=F7_Terminal_Interact} @trigger ~onInteract
```

`Hardness: -1` may mean unbreakable in your build; verify. The interaction skill must resolve the block’s registered terminal ID and the player’s instance.

### 24.18 Testing blocks and furniture

Test placement, break, explosion, piston, chunk unload, reload, restart, rotation, water/lava, and a second player. Test the block without the resource pack. Test a copied block and a vanilla lookalike.

### 24.19 Performance

Custom blocks are cheap at rest; a block skill on a timer or a furniture with a ticking task is not. Cap the number of active furniture entities per chunk. Use interaction entities sparingly. Profile a room with 50 props.

### 24.20 Pitfalls

Appearance as identity; unbreakable block that is actually breakable; a copied PDC; a furniture seat that traps a player; an inventory that duplicates; a paint brush that changes logic; a model without a pack.

---
## 25. World generation with Crucible

Crucible worldgen places custom blocks, furniture, and schematics while chunks generate. It is excellent for environmental storytelling and terrible for deterministic quest progression. Know which one you are building.

### 25.1 The `worldgen.yml` contract

Worldgen is configured per pack in `worldgen.yml`, with sections for `CustomBlocks`, `Furniture`, and `Schematics`. The file is loaded with the pack; changes require the documented reload/restart. It runs during chunk generation, not on a command.

### 25.2 Custom block placement

```yaml
CustomBlocks:
  F7_Rune:
    Block: F7_RuneBlock
    Worlds:
      - f7_world
    Environment: NORMAL
    Chance: 0.2
    Depth:
      Min: -50
      Max: 20
    Vein:
      Count: 1
      Size: 5
    Replace:
      - STONE
      - DEEPSLATE
```

The block must be a defined Crucible block. `Chance` is per chunk/attempt; `Vein` controls count/size. Test the actual distribution, not one chunk.

### 25.3 Furniture placement

Furniture can be placed on a surface with a chance and a color palette. Use it for ruins, camps, and altars. A furniture placed by worldgen must be removable by the player or the instance cleanup; test the break path.

### 25.4 Schematic placement

```yaml
Schematics:
  HerobrineAltar:
    Schematic: herobrine_altar.schem
    OnBlock: GRASS_BLOCK
    OnSurface: true
    Chance: 0.005
    Amount: 1
    Depth:
      Min: 60
      Max: 120
    Offset:
      X: 0
      Y: 0
      Z: 0
    Worlds:
      - world
    Biomes:
      - FOREST
    RandomRotate: true
    CenterSchematic: true
```

Schematics load from the pack’s `schematics/` folder. The placement block, surface, depth, offset, rotation, and centering determine whether it looks intentional or broken.

### 25.5 Placement rules

`OnBlock` is the block the structure must sit on; `OnSurface` requires a surface; `Bordering`/`NotBordering` constrain neighbours; `Replace` constrains what can be replaced. A rule that never matches produces zero placements without an error.

### 25.6 Worlds and biomes

Filter by world and biome. A world name must match the server’s world folder, not its display name. A biome key must be a valid namespaced key on the target version. A typo silently disables the feature in that biome.

### 25.7 Depth

`Depth.Min`/`Max` limit the Y range. A structure with a large vertical span can be clipped by the world height. Keep the schematic compact and test at the minimum and maximum depth.

### 25.8 Chance and amount

`Chance` is a probability per attempt; `Amount` is how many placements are attempted. A chance of `0.01` is not “one per 100 chunks” unless the attempt frequency is known. Measure in a test world with a fixed seed.

### 25.9 Surface and bordering

`OnSurface: true` places on the first surface; `Bordering`/`NotBordering` can require air, water, or a specific block. A structure that requires air but is placed underground will not appear. Test the intended biome/terrain.

### 25.10 Rotation and centering

`RandomRotate: true` rotates the schematic; `CenterSchematic: true` centers it on the placement block. A structure with a directional entrance should either not rotate or have a rotation-aware design. Test all four rotations.

### 25.11 Slime chunks

`SlimeChunks: true` restricts placement to slime chunks. Use it for a rare easter egg, not for a main quest. The player cannot predict the location without external tools.

### 25.12 Conditions

Worldgen conditions can check the world, biome, block, or a plugin condition. Use them to avoid placing a nether structure in the overworld. A condition that depends on runtime state may not be available during chunk generation; keep it simple.

### 25.13 Deterministic versus probabilistic

Worldgen is probabilistic. If a quest requires the player to find an altar, either place it in a fixed authored location (dungeon room/adventure map) or provide a locator item. Do not make a main progression step depend on a 0.5% chunk roll.

### 25.14 A Herobrine altar use case

A rare altar in a dark forest is a perfect worldgen feature: low chance, surface placement, a schematic with a 5×5 netherrack platform, redstone torches, and a skull. The altar’s ritual logic is a separate interaction system; worldgen only places the set piece.

### 25.15 Dungeon rooms versus worldgen

A dungeon room is authored, instanced, and deterministic. Worldgen is global, probabilistic, and persistent. Use dungeon rooms for a boss arena or a terminal; use worldgen for ambient ruins and rare discoveries. Do not use worldgen to build a required dungeon room.

### 25.16 Testing worldgen

Create a test world with a fixed seed, fly through 200 chunks, and count placements. Test each biome, depth, rotation, and a chunk border. Test the block/furniture break path and a server restart. A single screenshot is not a distribution test.

### 25.17 Performance

Worldgen runs during chunk generation; a complex schematic with entities can slow chunk loads. Keep structures small, avoid heavy block entities, and test with a pregenerator. Do not place a ticking furniture in every chunk.

### 25.18 Versioning

Worldgen features depend on the pack version and the server’s world height/biome registry. A world generated with one version may not match after an upgrade. Record the version and avoid changing placement rules without a migration plan.

### 25.19 Pitfalls

World name vs display name; biome key typo; structure clipped by depth; a required quest in a rare roll; a schematic with a command block; a furniture that cannot be removed; a pack update that changes the schematic ID.

### 25.20 Worldgen checklist

Block/furniture/schematic defined; world/biome; depth; chance/amount; surface/bordering; rotation; conditions; deterministic path for quests; test distribution; performance; version.

---

## 26. Loot generation and resource-pack pipeline

Loot and assets are the two places where a server feels professional or broken. Both need a pipeline, not a one-off command.

### 26.1 Loot table sources

Loot can come from Mythic drop tables, Crucible loot tables, Dungeons loot tables, vanilla loot tables, or a plugin. Choose one source per container/encounter. Two sources on the same chest double the loot or overwrite it.

### 26.2 Chest injection

Crucible can inject drop tables into vanilla chests. Use it for dungeon chests, village loot, or a themed cache. The injection must be deterministic enough to test and rare enough to feel special. A chest that rolls on every open can be farmed.

### 26.3 Resource-pack generator

Crucible’s resource-pack generator can build item/block/furniture assets from definitions. Use it to keep models and textures in sync with IDs. Review the generated pack; a generator can produce a valid but ugly model.

### 26.4 Pack structure

```text
resourcepack/
  pack.mcmeta
  assets/<namespace>/
    models/item/
    models/block/
    textures/item/
    textures/block/
    textures/entity/
    sounds.json
    font/
```

Keep a namespace per content family. Do not put every model in `minecraft:`. A namespaced model path is easier to migrate and debug.

### 26.5 Models and textures

An item model references a texture; a block model references textures and a parent; a furniture model may use display entities or armor stands. Test the model in inventory, hand, ground, item frame, and GUI. A model can be correct in one context and wrong in another.

### 26.6 Item model components

Modern item models use `minecraft:item_model` or custom model data. Match the component to the server version. A legacy `CustomModelData` integer will not drive a modern item model. Test on the oldest and newest supported client.

### 26.7 Block models

A custom block’s model must match its vanilla base state (note block, mushroom block, tripwire, chorus). A block model with the wrong parent renders as a missing texture or an invisible block. Test placement and break particles.

### 26.8 Furniture models

Furniture can be built from blocks, item displays, or armor stands. A furniture with a large model needs a hitbox/interaction entity. Test collision, seating, rotation, and removal. A furniture that is only visual cannot be interacted with reliably.

### 26.9 Sounds

Custom sounds require a `sounds.json` entry and an OGG file. Use a namespaced key and a subtitle. Test the sound on a clean client; a missing sound is silent, not an error. Do not use a sound as the only feedback for a critical action.

### 26.10 Fonts

Custom fonts can render icons, runes, or a terminal glyph. They require a font provider and an asset. Use them for non-text symbols, not for essential instructions; a player without the pack sees a missing glyph.

### 26.11 Pack hosting

Host the pack on a stable URL with the correct MIME type and a SHA-1. A `localhost` URL will not work for remote players. Use HTTPS. Keep the old pack available for rollback.

### 26.12 SHA-1 and versioning

The server’s `resource-pack` setting includes a SHA-1; a mismatch causes a re-download or a rejection. Update the SHA-1 when the pack changes. Keep the pack version in the filename and in `pack.mcmeta`.

### 26.13 Client cache

A client caches the pack by hash/URL. If you change an asset without changing the hash, some clients keep the old asset. Bump the pack version and the hash. Test with a client that has the old pack cached.

### 26.14 Fallback assets

Every custom item should have a recognizable vanilla fallback. A missing model should not make the item invisible or unclickable. Use a base material that communicates the item’s role even without the pack.

### 26.15 Testing assets

Test first join, accept, decline, cached reconnect, pack update, model in all contexts, sound, font, block, furniture, and a second player. Test on the target client versions, not only the developer’s client.

### 26.16 Performance

A high-resolution pack increases download and memory. Keep textures reasonable; a 4K texture for a terminal is waste. A large pack can slow first join. Measure the download size and the join time.

### 26.17 Versioning and migration

When a model path changes, update the item/block definition and the pack together. A server with the new item and the old pack shows a missing model. Keep a compatibility table of pack version to plugin/pack version.

### 26.18 Licensing

Use assets you have the right to distribute. Keep a license/attribution file. Do not rip assets from another server or a paid pack. A resource pack is a distribution, not a private copy.

### 26.19 Pitfalls

Missing SHA; wrong namespace; legacy model data; a block model with the wrong parent; a sound without `sounds.json`; a font without a provider; a pack that only works on one client; a missing fallback.

### 26.20 Asset checklist

Pack structure; namespace; models; textures; item components; block models; furniture; sounds; fonts; hosting; SHA; cache; fallback; test matrix; license.

---

## 27. MythicCrucible API

The Crucible API is how a plugin resolves a custom item, block, or furniture and performs world operations. Treat it as a versioned dependency with a provider that may not be ready.

### 27.1 Provider access

Resolve the Crucible provider after Crucible is enabled. The docs warn that provider access before enable can fail. Cache the provider, but tolerate a reload that replaces it. If the provider is absent, disable only the Crucible-dependent feature.

### 27.2 Readiness check

Check `Bukkit.getPluginManager().isPluginEnabled("MythicCrucible")` and the provider’s availability before calling. A `null` provider should produce a clear log line, not a `NullPointerException` in a listener.

### 27.3 Item lookup

Use the documented item manager/provider to resolve a custom item by ID. An `Optional`/`null` result means the ID is missing or the item failed to load. Do not fall back to a material with the same name; that can grant the wrong item.

### 27.4 Block lookup

Resolve a custom block by its namespaced ID. A block has a type, a state, and a drop. Use the provider’s placement/removal methods rather than setting a raw block state; the provider maintains the mapping.

### 27.5 Furniture lookup

Resolve a furniture definition by ID. Some furniture helpers/overloads have explicit minimum Crucible versions. Check the installed jar/Javadocs before calling a method shown on the latest docs page.

### 27.6 Placement

Placement mutates the world: run it on the main server thread (or the correct region thread on Folia). Validate the location, the block/furniture ID, and the player’s permission. A failed placement should not consume the item.

### 27.7 Removal

Remove the exact furniture/block instance, not “whatever is at this location”. A copied or replaced block can belong to another player/instance. Use the registry/PDC identity. Restore the item if the removal is a pickup.

### 27.8 Footprints

A furniture can have a footprint larger than one block. Check the entire footprint for collisions and ownership before placement. Removing one block of a multi-block furniture must remove the whole object, not leave a ghost.

### 27.9 Thread rules

World, entity, and inventory operations belong on the server thread (or the region thread on Folia). Do not call a world-mutating method from an async database callback. Load data async, then schedule the mutation.

### 27.10 Version checks

The API can change between Crucible versions. Compile against the exact installed artifact; do not assume a method exists because it is in the latest Javadocs. If you need a newer method, upgrade Crucible and re-test.

### 27.11 Adapter pattern

Wrap Crucible calls in a `CrucibleBridge` interface:

```java
interface CrucibleBridge {
    boolean isAvailable();
    Optional<ItemStack> item(String id);
    boolean placeBlock(String id, Location location);
    boolean removeBlock(Location location);
    Optional<Furniture> furniture(String id);
}
```

The rest of the plugin depends on the interface, not on Crucible classes. A server without Crucible gets a no-op bridge.

### 27.12 Custom item checks

Do not identify a custom item by display name or lore. Use the provider’s item identity (Mythic type/PDC). A player can rename a vanilla item to match; the provider check will reject it. This is the correct behaviour.

### 27.13 Stats API

If the API exposes stat lookup, treat it as read-only. The authoritative current resource is your profile service; the stat is the cap/modifier. Do not write a player’s current mana into a stat and expect it to persist.

### 27.14 An example call

```java
Optional<ItemStack> item = bridge.item("F7_TerminalKey");
if (item.isEmpty()) {
    logger.warning("Missing Crucible item F7_TerminalKey");
    return;
}
player.getInventory().addItem(item.get());
```

The example is intentionally small: resolve, check, mutate on the server thread, log a missing ID.

### 27.15 Error handling

Catch `LinkageError`/`NoClassDefFoundError` at the bridge boundary if Crucible is optional. Disable the bridge and log the exact missing class. Do not catch a broad `Exception` and silently continue; that hides a broken item.

### 27.16 Testing the API

Test with Crucible present/absent, after a reload, after a restart, with a missing item ID, with a full inventory, and on the target thread model. Test the block/furniture placement and removal in a disposable world.

### 27.17 Fallback behaviour

If Crucible is absent, the plugin should still load. Disable custom item/block features, log a single clear warning, and keep the rest of the dungeon/terminal logic available. A hard dependency should be declared as `depend`, not `softdepend`.

### 27.18 Documentation

Record the exact Crucible version, the API methods used, the minimum version for each method, and the test result. A future upgrade can then check the compatibility table instead of reading the code.

### 27.19 Pitfalls

Calling before enable; using a raw block state; removing the wrong furniture; ignoring the footprint; world mutation off-thread; a missing item ID silently replaced; a broad catch that hides a broken API.

### 27.20 API checklist

Provider ready; version pinned; item/block/furniture lookup; placement/removal; footprint; thread; adapter; identity check; error handling; present/absent test; docs.

---

## 28. Client validation and resource-pack behaviour

The client is not the server. A model, sound, or GUI can be correct server-side and invisible client-side. Test the client experience as a separate layer.

### 28.1 Why client validation matters

A custom item with a missing model renders as a vanilla item or an invisible box. A custom block with a missing texture renders as a missing-texture checkerboard. A sound with a missing key is silent. None of these throw a server error.

### 28.2 First join and pack prompt

A new player must receive the pack prompt, accept it, and see the assets. Test the prompt, the decline path, and a reconnect. A player who declines should see a readable fallback, not a broken item.

### 28.3 Cached client

A returning player may have an old pack cached. Bump the pack version/hash and test the update. A client that keeps the old model can make a new item look wrong even though the server is correct.

### 28.4 Fallback presentation

Choose a base material that communicates the item’s role without the pack. A terminal key can be a tripwire hook; a sword can be a netherite sword. A fallback that looks like a different item is confusing.

### 28.5 Custom model data

Legacy integer model data and modern namespaced item models are different. Use the one supported by the target version. A mismatch produces a vanilla model with no error.

### 28.6 Item components

`item_model`, `equippable`, `tooltip_style`, and other components can change rendering. A component that references a missing asset may fail silently. Test the item in the inventory and in the world.

### 28.7 Block states

A custom block built on a note block/mushroom state must match the resource-pack blockstate. A wrong state renders the wrong texture or a missing model. Test placement, break particles, and the item icon.

### 28.8 Furniture entities

Furniture built from item displays/armor stands can be invisible if the item model is missing or the entity is not tracked. Test the furniture after chunk reload and from a distance.

### 28.9 Sounds

A custom sound needs a `sounds.json` entry and an OGG. A missing sound is silent. Use a vanilla fallback for critical feedback, or show a visual cue as well.

### 28.10 Fonts and glyphs

A custom font can render runes/icons. A player without the pack sees a missing glyph. Do not encode essential instructions only in a custom font; pair it with text.

### 28.11 GUI readability

Test the GUI at small/large GUI scale, with a long name, with a narrow window, and with color blindness simulation. A terminal that is unreadable at scale 2 is a usability bug.

### 28.12 Accessibility

Provide a text alternative for color-based puzzles, a non-flashing option for particle-heavy effects, and a skippable cinematic. Accessibility is part of the feature, not a post-launch patch.

### 28.13 Test matrix

Clean client, cached client, declined pack, old pack, target minimum version, target maximum version, low-end settings, high particle settings. Record the result for each.

### 28.14 Version range

A pack can target a range of client versions. Test the oldest and newest supported. A model format that works on the newest may not work on the oldest. If the range is too wide, split the pack.

### 28.15 Pack updates

Coordinate the pack update with the plugin/pack update. A server that updates the item but not the pack shows a missing model. Keep a rollback pack and a version manifest.

### 28.16 Debugging client issues

Check the client log for missing models/textures. Use the vanilla item model as a control. Check the pack order. Check the namespace/path case. A path is case-sensitive on some systems.

### 28.17 Performance

High-resolution textures, many models, and large fonts increase memory and load time. Optimize the pack; a 200MB pack is a barrier to entry. Test the join time on a cold cache.

### 28.18 Licensing and attribution

Keep a license file for textures/models/sounds. Do not distribute assets you do not own. Credit the authors in the pack metadata if required.

### 28.19 Pitfalls

Missing SHA; old cache; wrong namespace; legacy model data; a blockstate mismatch; a silent sound; a font-only instruction; a pack that only works on one client; an unlicensed asset.

### 28.20 Client checklist

Prompt; accept/decline; cache; fallback; model data; components; blockstate; furniture; sounds; fonts; GUI; accessibility; version range; update; debug; license.

---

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
## 41. “Netizens” and unknown NPC plugins

“Netizens” is not a documented MythicCraft integration in the sources reviewed for this manual. It may be a typo for Citizens, a private fork, a renamed build, or a plugin from another ecosystem. Do not invent an API for a name you cannot resolve.

### 41.1 The name problem

Searches for a Minecraft plugin called “Netizens” return Citizens results, not a distinct project. Treat the name as unresolved until you have an exact project URL, artifact coordinates, or a jar with a plugin name/version. A compatibility claim without that evidence is a guess.

### 41.2 What it could be

It could be Citizens, a Citizens fork for a newer server version, a private NPC plugin, or a misremembered name. The safe design is an NPC adapter with a Citizens implementation and a generic fallback. Do not hard-code a class name from a guess.

### 41.3 Do not call an unknown API

Reflection against an unknown class is not integration. If you cannot resolve the plugin’s classes, do not call them. Use a supported plugin (Citizens) or a Mythic mob/display entity. A `NoClassDefFoundError` at startup is worse than a missing cosmetic NPC.

### 41.4 The adapter pattern

```java
interface NpcBridge {
    boolean available();
    Optional<NpcHandle> create(String role, Location location, String skin);
    void remove(NpcHandle handle);
    void say(NpcHandle handle, Player player, String line);
}
```

The rest of the plugin depends on `NpcBridge`, not on Citizens or an unknown plugin. A `CitizensNpcBridge` is one implementation; a `MythicNpcBridge` (a Mythic mob with a display name) is another.

### 41.5 Capability detection

Detect by plugin name and a known class/method, not by a version string. Log the detected implementation and version. If detection fails, use the fallback. Do not silently disable dialogue; tell the operator which integration is missing.

### 41.6 NPC identity

An NPC needs a stable ID independent of the entity. Store the ID in your config/database and map it to the provider’s handle. A recreated NPC with a new provider ID must not break the dialogue/quest reference.

### 41.7 Interaction event

The bridge should emit one typed event: `NpcInteract(npcId, playerId, action)`. The dialogue/quest service listens to that event. The provider-specific event stays inside the bridge. This keeps the rest of the code testable without the NPC plugin.

### 41.8 Dialogue

Dialogue is a state machine: node, choices, conditions, effects. Store it in the plugin, not in the NPC’s display name. A dialogue can call a Mythic skill for presentation, but the quest state is the plugin’s. A player can close the dialogue at any node; handle it.

### 41.9 Navigation

If the provider supports navigation, use it for ambient movement, not for a precise cinematic. A navigation failure should fall back to a static NPC or a teleport. Test in the actual geometry; pathfinding is not guaranteed.

### 41.10 Persistence

Persist the NPC ID, role, location, skin, and dialogue node. Do not persist the live entity. On startup, resolve the ID; if missing, log and disable that NPC’s dialogue. Do not create a duplicate with the same name.

### 41.11 Cleanup

Remove temporary NPCs on dungeon end/reload. Cancel navigation tasks. Remove nametags/holograms. A permanent hub NPC should be marked as permanent and excluded from dungeon cleanup.

### 41.12 Fallback

If the NPC plugin is absent, use a Mythic mob with `NoAI`, a display name, and an interaction skill. It will not have traits/navigation, but the dialogue can still work. Document the fallback’s limitations.

### 41.13 Testing

Test provider present/absent, NPC missing, skin missing, click, dialogue open/close, navigation, dungeon clone, reload, restart, and a second player. Test the fallback path. Do not test only the happy path with the developer’s plugin set.

### 41.14 Security

Validate the NPC ID, the player’s distance, the dialogue node, and the reward. A client can click an NPC from far away or spoof an interaction; the server must check. Do not grant a quest reward from a dialogue packet alone.

### 41.15 Documentation

Record the exact plugin name/version, the API used, the fallback, and the known limitations. If “Netizens” is a private plugin, document its coordinates and keep the adapter versioned.

### 41.16 Migration

If you switch from Citizens to another provider, migrate the NPC IDs and roles. Keep the old IDs in a mapping table. Test an old save/dialogue state. Do not rename a role without updating the dialogue graph.

### 41.17 Version

The adapter must compile against the exact provider API. A method that exists in one Citizens version may not exist in another. Keep the provider-specific code in one package and version-check it at runtime.

### 41.18 An example fallback

```yaml
WayfinderFallback:
  Type: ALLAY
  Display: "<aqua>Wayfinder"
  Options:
    NoAI: true
    Silent: true
  Skills:
    - skill{s=Wayfinder_Talk} @trigger ~onInteract
```

The fallback is a Mythic mob; the dialogue service still owns the state. The player sees a wayfinder, not an error.

### 41.19 Pitfalls

Guessing an API; a hard dependency on an unknown plugin; a display name as identity; a missing NPC creating a duplicate; a navigation task that never stops; a dialogue reward without validation; a fallback that behaves differently from the main NPC.

### 41.20 Checklist

Resolve the name; adapter; capability detection; identity; event; dialogue; navigation; persistence; cleanup; fallback; tests; docs; version.

---

## 42. ModelEngine and visual integrations

ModelEngine adds custom models and animations. It is a presentation layer: it can make a boss look incredible, but it must not own phase, health, or puzzle state.

### 42.1 What ModelEngine does

It renders custom models for entities, replaces/augments hitboxes, and plays animations. It integrates with Mythic through custom mechanics, conditions, targeters, placeholders, and model assets. The exact integration names are versioned (the docs mention a `meg:` namespace).

### 42.2 Model assets

A model has bones, textures, animations, and a scale. Keep the source files in version control and the exported assets in the resource pack. A model without its texture renders as a missing/invisible entity.

### 42.3 Spawning a model

A Mythic mob can use a ModelEngine model as its visual. The underlying entity still exists for AI, health, and targeting. Do not assume the model’s visual size equals the hitbox; test melee/ranged interactions.

### 42.4 Animations

Animations can be looped, triggered by a skill, or driven by a state. Use a named animation per phase/attack. A missing animation should fall back to a static pose, not a frozen T-pose.

### 42.5 Animation state

The animation state is presentation; the phase is state. Store the phase in the encounter/plugin, then play the matching animation. A client that misses the animation packet should still see the correct phase via the boss bar/name.

### 42.6 Hitboxes

A custom model can have a hitbox different from the vanilla entity. Test melee, projectile, raycast, and targeter selection. A model that looks huge but has a tiny hitbox feels broken; a model with a huge hitbox can be hit through walls.

### 42.7 Namespaced components

When a custom mechanic/condition/targeter name collides with another plugin, use the documented namespace prefix (e.g., `meg:`). Do not rename a vanilla/Mythic component to “fix” a collision; use the namespace.

### 42.8 Skills

A skill can play an animation, change a model, or spawn a model projectile. Keep the skill short: `playanimation`, `sound`, `delay`, `damage`. The model does not need to know the combat math.

### 42.9 Cleanup

Remove the model/entity on death/despawn/dungeon end. A model entity left behind can block movement or leak. Cancel animation tasks. Test a chunk unload/reload.

### 42.10 Performance

Custom models are client-side rendering plus server-side entity/animation packets. Many models in one area can lag clients. Limit the number of model entities per player/room. Test on a low-end client.

### 42.11 Resource pack

The model/texture/animation must be in the pack. Test a clean client and a cached client. A model update needs a pack version/hash bump. A missing model should not crash the server.

### 42.12 Testing

Test spawn, idle, walk, attack, phase animation, death, despawn, chunk reload, resource pack absent, and a second player. Test the hitbox with a melee and a projectile. Test the model in a dungeon instance and after a restart.

### 42.13 Fallback

If ModelEngine is absent, use the vanilla entity/display name. The encounter must still be playable. A model is not a gameplay requirement unless the server declares it as one.

### 42.14 Pitfalls

Model as state; missing texture; hitbox mismatch; animation stuck; model leak; too many models; pack version mismatch; a namespace collision.

### 42.15 Bones and attachments

A model can have bones for a weapon, a hat, or an effect. Attach a particle/sound to a bone only if the integration supports bone tracking. Otherwise, use a fixed offset and test the animation.

### 42.16 Animation controllers

A controller can blend idle/walk/attack. Keep the controller simple; a complex blend tree is hard to debug in-game. A controller that overrides a phase animation can hide a telegraph.

### 42.17 Mounting and passengers

A model with a passenger (a rider, a weapon, a display) must handle the passenger’s removal. Test dismount, death, and chunk unload. A passenger left floating is a visual leak.

### 42.18 API

If the integration exposes an API, use the documented provider and thread rules. Do not reflect into the model’s internals. Keep the API behind a `ModelBridge` so the plugin loads without ModelEngine.

### 42.19 Documentation

Record the model ID, animation names, scale, hitbox, pack version, and the exact ModelEngine/Mythic versions. A future artist/agent needs the asset map.

### 42.20 Checklist

Model asset; texture; animation; state mapping; hitbox; namespace; skill; cleanup; performance; pack; fallback; tests; docs.

---

## 43. Other integrations and platform services

A production server is a stack, not one plugin. Each integration adds a dependency, a failure mode, and a security boundary.

### 43.1 Vault and economy

Vault is the common economy/permission bridge; a currency plugin must exist for `CurrencyGive`/`CurrencyTake`. Use the economy API for balances, not a scoreboard. A transaction must be atomic: withdraw, grant, rollback on failure.

### 43.2 Economy design

Define the currency’s sources/sinks. A dungeon reward that prints currency without a sink inflates the economy. A paid entry that can fail after payment needs a refund path. Log large transactions.

### 43.3 Permissions

Use LuckPerms or the server’s permission plugin. Grant the exact node, not `*`. Check permissions on the server for commands, items, and dungeon entry. A permission is not a substitute for a state check (a player can lose a permission mid-run).

### 43.4 MCPets

MCPets adds pets/companions. It is a presentation/companion layer; a pet should not be the only record of a player’s progression. Test pet summon/dismiss, combat, and dungeon entry. A pet can block interaction or be targeted; use filters.

### 43.5 MythicEnchantments

MythicEnchantments adds custom enchantments that can trigger Mythic skills. Use it for gear progression; test the enchantment’s trigger, cooldown, and stacking. Do not duplicate the same effect in a lore line and an enchantment.

### 43.6 ProtocolLib

ProtocolLib enables packet-level features (key presses, titles, displays). It is version-sensitive and can break on server updates. Use it only where a Bukkit/Paper API does not exist, and isolate it behind an adapter. A packet feature must fail gracefully.

### 43.7 MythicKeys

MythicKeys adds client key triggers. A key press is a request, not a fact. Rate-limit, validate the held item, and never use a key press as the only proof of a puzzle action. Test with the mod absent.

### 43.8 WorldEdit and FAWE

WorldEdit/FAWE are for schematic/region operations. Use FAWE’s async paste only where the API supports it, then schedule entity/block updates on the main thread. Define the region and an undo/cleanup path. Do not let a player paste an arbitrary schematic.

### 43.9 Multiverse and world management

Multiverse (or the server’s world manager) creates/loads worlds. A dungeon plugin may manage its own worlds; do not fight it with a second world manager. Test world unload, respawn, and portal routing.

### 43.10 PlaceholderAPI

PAPI is read-only presentation. See section 39. Do not use it as a command bus or a state store. Cache expensive values and test outside the expected context.

### 43.11 Party plugins

If the server uses a party plugin, choose one authority. MythicDungeons supports several; its internal party API may be disabled when another plugin is selected. Use the agnostic dungeon party view where possible.

### 43.12 Chat and format plugins

A chat plugin can format placeholders and player names. Escape player-controlled text. Do not let a chat format resolve a raw placeholder that contains an internal ID. A chat-based puzzle must rate-limit and validate input.

### 43.13 Holograms and displays

Hologram/display plugins create entities. They are presentation; clean them up on instance end. A display entity can be targeted by a Mythic targeter unless filtered; exclude `textdisplay`, `itemdisplay`, `blockdisplay`, and `interaction` where appropriate.

### 43.14 Scoreboards

A scoreboard plugin renders PAPI values. Keep the update interval reasonable and the line count small. A scoreboard is not a state store; if it disagrees with the plugin, the plugin wins.

### 43.15 Anti-cheat

An anti-cheat can cancel movement/combat events. A dungeon/terminal that assumes every click/move arrives may break. Test with the anti-cheat enabled. Do not whitelist a player to “fix” a false positive; fix the interaction.

### 43.16 Logging and metrics

Use the server logger and a metrics/counter system. Log stable IDs, not object dumps. A dungeon/terminal without metrics is invisible in production. Track sessions, completions, failures, and latency.

### 43.17 Integration test matrix

For each integration: present, absent, wrong version, reload, restart, permission denied, and a second player. A plugin that works only with the full developer stack is not production-ready.

### 43.18 Version compatibility

Every integration has its own version range. Pin the versions, read the changelogs, and test the exact combination. A “latest everything” server is a moving target; a pinned matrix is reproducible.

### 43.19 Pitfalls

Two economies; two party sources; a packet feature without a fallback; an anti-cheat that cancels a puzzle click; a display entity targeted as a mob; a chat format that leaks an ID; an integration tested only on the happy path.

### 43.20 Checklist

Vault/economy; permissions; MCPets; enchantments; ProtocolLib; keys; WorldEdit; worlds; PAPI; party; chat; displays; scoreboard; anti-cheat; logging; test matrix; versions.

---

## 44. MythicMobs API and custom components

The MythicMobs API lets a plugin spawn/query mobs and register custom mechanics, conditions, targeters, and triggers. Use the narrowest extension point; YAML is usually enough.

### 44.1 Dependency

Use the official Lumine Maven repository and `Mythic-Dist` with `provided`/`compileOnly` scope. Match the artifact to the installed MythicMobs build. Do not shade MythicMobs into your jar. Declare `depend`/`softdepend`.

### 44.2 Entry point

`MythicBukkit.inst()` is the documented entry point. Resolve it after MythicMobs is enabled. Check for null and log a clear message. Do not call it in `onLoad` before the plugin is ready.

### 44.3 Spawning a mob

```java
MythicMob mob = MythicBukkit.inst().getMobManager()
        .getMythicMob("SkeletalKnight").orElse(null);
if (mob != null) {
    ActiveMob active = mob.spawn(BukkitAdapter.adapt(location), 1);
    Entity entity = active.getEntity().getBukkitEntity();
}
```

The `Optional` handles a missing ID. The level parameter is the mob level. Spawn on the server thread (or the region thread on Folia).

### 44.4 Querying an active mob

`getMobManager().isMythicMob(entity)` and `getActiveMob(uuid)` return the Mythic identity. Use the `ActiveMob` for type/level/variables, and the Bukkit entity for world operations. Do not cast an arbitrary entity to a Mythic class.

### 44.5 Custom mechanic

Annotate a class with `@MythicMechanic`, extend `SkillMechanic`, and implement `INoTargetSkill`, `ITargetedEntitySkill`, or `ITargetedLocationSkill`. The constructor must match `(SkillExecutor, File, String, MythicLineConfig)`. Read attributes from `MythicLineConfig`.

### 44.6 Mechanic interfaces

`INoTargetSkill.cast(SkillMetadata)`, `ITargetedEntitySkill.castAtEntity(SkillMetadata, AbstractEntity)`, `ITargetedLocationSkill.castAtLocation(SkillMetadata, AbstractLocation)`. Return `SkillResult.SUCCESS`/`FAILURE`/`NO_TARGET` as appropriate. Do not throw for a normal miss.

### 44.7 Reading attributes

```java
this.amount = mlc.getDouble(new String[]{"amount", "a"}, 1.0);
this.element = mlc.getString(new String[]{"element", "e"}, "PHYSIC");
```

Use the alias arrays and defaults. Validate ranges. A missing required attribute should log a useful error at load, not fail at cast.

### 44.8 Registering components

```java
new CustomComponentRegistry(this, "com.example.myplugin.mythic");
```

The constructor scans the package for annotated mechanics, conditions, targeters, and drops. You can register a specific type/package. Register after MythicMobs is enabled.

### 44.9 Custom condition

Annotate with `@MythicCondition`, extend `SkillCondition`, implement `IEntityCondition`, `ILocationCondition`, or `ISkillMetaCondition`. Return a boolean/result. Conditions should be fast and side-effect free.

### 44.10 Custom targeter

Annotate with `@MythicTargeter`, extend `IEntitySelector` or `ILocationSelector`. Return the selected entities/locations. Respect the standard attributes (`r`, `limit`, filters) where applicable; do not invent a parallel filter language.

### 44.11 Custom trigger

```java
public static final SkillTrigger CUSTOM_EVENT =
        SkillTrigger.create("CUSTOMEVENT", "MYEVENT");

SkillTrigger.register(CUSTOM_EVENT);
```

Register in `onEnable`. Reference it in a mob as `~onCustomEvent` (Mythic strips `~on` and matches the rest). Dispatch it through the skill manager’s event bus with the caster and trigger entity.

### 44.12 Dispatching

```java
MythicBukkit.inst().getSkillManager().getEventBus()
    .processTrigger(CUSTOM_EVENT, activeMob, triggerEntity, false);
```

The caster must be a `SkillCaster` (an `ActiveMob` is one). `sync=false` processes asynchronously; use `true` if the skill must cancel the current event. Test the trigger with a mob that has the skill.

### 44.13 Events

Mythic events include reload/lifecycle, config loading, mob spawn/death/despawn/interact, skill/damage, and more. Register a normal Bukkit `Listener`. Null-check the mob/entity. Do not mutate the world in an async event without scheduling.

### 44.14 Thread rules

Spawn/remove/teleport/damage/inventory operations belong on the server thread. A custom mechanic runs in the skill thread/context; if it needs async I/O, do the I/O later and schedule the world mutation. Never block the skill thread on a database.

### 44.15 Errors

A missing ID, a bad attribute, a class-load failure, a missing dependency, a duplicate component name. Log the exact name and the file/line if available. A custom component that throws on every cast will spam the console; fail fast at load.

### 44.16 A custom condition example

```java
@MythicCondition(author = "You", name = "ceabove", aliases = {"ce"})
public class CursedEnergyAbove extends SkillCondition implements IEntityCondition {
    private final double threshold;
    public CursedEnergyAbove(SkillExecutor manager, File file, String line, MythicLineConfig mlc) {
        super(manager, file, line, mlc);
        this.threshold = mlc.getDouble(new String[]{"amount", "a"}, 0);
    }
    @Override
    public boolean check(AbstractEntity entity) {
        return profileService.cursedEnergy(entity.getUniqueId()) >= threshold;
    }
}
```

The example is a sketch; adapt the constructor/interface to the installed API. The condition reads a cached profile, not a database.

### 44.17 Testing

Test the component present/absent, a missing ID, a bad attribute, a valid/invalid target, a cooldown, a reload, and a second player. Use `/mm test cast` with a mob that has the skill. Check the console for load errors.

### 44.18 Version

The API changes across 5.x. Compile against the exact installed artifact. A method shown in the latest Javadocs may not exist in an older jar. Keep custom components in one package and document the minimum version.

### 44.19 Pitfalls

Calling `MythicBukkit.inst()` too early; shading the API; a component name collision; a condition that queries the database; a trigger not registered; a custom mechanic that throws on a normal miss; a missing dependency.

### 44.20 Checklist

Dependency; entry point; spawn/query; mechanic; condition; targeter; trigger; registration; dispatch; events; thread; errors; test; version.

---

## 45. Cross-plugin API architecture

A feature that spans MythicMobs, Crucible, Dungeons, Citizens, and PAPI needs one adapter layer, one readiness check, and one owner for state. Otherwise every feature becomes a dependency knot.

### 45.1 The service pattern

Each integration gets a bridge interface: `MythicBridge`, `DungeonBridge`, `CrucibleBridge`, `CitizensBridge`, `PlaceholderBridge`, `ModelBridge`. The core depends on the interfaces. A missing plugin gets a no-op/fallback bridge.

### 45.2 Dungeons service

Resolve `MythicDungeonsService` after enable. Use `isPlayerInDungeon`, `getDungeonInstance`, `initiateDungeonForPlayer`, `forceInitiateDungeonForPlayer`, `getAllDungeons`. Use the instance/location API for identity, not world names.

### 45.3 Dungeons events

Register a listener for start/end/player join/leave/finish/dispose/room events. Null-check the instance/dungeon. Use the event to update your session, not to mutate the world from an async thread.

### 45.4 Dungeons variables

Read/write instance variables through the API if available; otherwise use a signal/function. Keep the variable key namespaced (`myplugin_f7_gate`). Do not overwrite a variable the dungeon map owns.

### 45.5 Crucible provider

Resolve the Crucible provider after enable. Use it for item/block/furniture lookup and placement. Keep world mutations on the server thread. Handle a missing provider by disabling the Crucible-dependent feature.

### 45.6 Crucible identity

Use the provider’s item/block identity, not display names/lore. A block/furniture instance has an ID; store it in PDC or a registry. A copied item must not grant a terminal completion.

### 45.7 PAPI expansion

Register one expansion per plugin namespace (`myplugin`). Return cached values. Return `null` for unknown keys. Do not query a database per request. Test outside the expected context.

### 45.8 Citizens bridge

Resolve the NPC registry after enable. Emit a typed `NpcInteract` event. Store NPC IDs, not entities. Fall back to a Mythic mob if Citizens is absent.

### 45.9 ModelEngine bridge

Use the documented model/animation API if present. Treat the model as presentation. Fall back to a vanilla entity/display name. Test hitboxes and cleanup.

### 45.10 Adapters and DTOs

Do not leak plugin classes into your domain. Convert to your own types:

```java
record DungeonRef(UUID instanceId, String dungeonName, String difficulty) {}
record NpcRef(String npcId, String role) {}
```

The domain/state machine works with your types; the bridge converts.

### 45.11 Readiness

A bridge is ready when the plugin is enabled and the provider/service is available. Check at the start of each operation, or cache a `ready` flag updated on enable/disable/reload. Do not assume enable order.

### 45.12 Threading

World/entity/inventory mutations on the server/region thread. Async DB/network I/O, then schedule the mutation. A bridge should document which methods are thread-safe; when in doubt, schedule.

### 45.13 Error handling

Catch `LinkageError`/`NoClassDefFoundError` at the bridge boundary if the plugin is optional. Log the exact missing class/method. Disable the bridge, not the whole plugin. Do not catch a broad `Exception` and continue silently.

### 45.14 An example flow

```text
Player right-clicks terminal
  -> TerminalListener (Paper)
  -> TerminalService (domain state)
  -> DungeonBridge.instanceOf(player)
  -> TerminalMenu (Paper inventory)
  -> on solve: DungeonBridge.signal(instance, "terminal_color")
  -> Dungeons opens the gate
```

Each layer has one job. The domain service does not import a Dungeons class; the bridge does.

### 45.15 Testing

Test each bridge present/absent, wrong version, reload, restart, permission denied, and a second player. Test the fallback path. A bridge that only works with the full stack is not done.

### 45.16 Version

Pin every API artifact. Record the minimum version for each method. A method may be present in the latest docs but absent in the installed jar. Keep a compatibility table.

### 45.17 Documentation

Document the bridge interfaces, the provider versions, the readiness rules, the thread rules, and the fallbacks. A future agent should be able to add a new integration without reading every feature.

### 45.18 Pitfalls

Leaking plugin classes; calling before enable; world mutation off-thread; a broad catch; a missing fallback; two sources of truth; a placeholder as authorization; a bridge that blocks the main thread.

### 45.19 Checklist

Bridge interfaces; readiness; provider resolution; identity; threading; errors; fallback; DTOs; test matrix; version; docs.

### 45.20 Reference layout

```text
bridge/
  MythicBridge.java
  DungeonBridge.java
  CrucibleBridge.java
  CitizensBridge.java
  PlaceholderBridge.java
  ModelBridge.java
  impl/
    NoopDungeonBridge.java
    PaperDungeonBridge.java
```

The `impl` package is the only place that imports the external plugin classes.

---

## 46. Skill trees, progression, and ownership

Mythic’s `SkillTree` is an execution context, not a player-facing progression tree. Build progression separately, then call Mythic skills as effects.

### 46.1 The terminology trap

A Mythic `SkillTree` is created when a mechanic fires; it holds skill-scoped variables, event data, and metaskills. It is not a graph of unlocks. If a request says “skill tree”, clarify whether they mean the execution context or a player progression graph.

### 46.2 Player progression data

Model a player profile: UUID, unlocks, points, class, respec count, version. Store it in SQLite/PDC/another database. Cache it in memory. Expose read-only placeholders/skills. Do not store it in a `GLOBAL` variable.

### 46.3 The graph model

A progression graph has nodes and prerequisites. Validate it is acyclic at load. Each node has an ID, a cost, prerequisites, grants, and a display position. The graph is data; the UI is a view.

### 46.4 Nodes

A node can grant a stat, an ability, a passive, a recipe, or a cosmetic. The grant must be idempotent: unlocking the same node twice must not double the stat. Store the unlock, then apply the derived effects.

### 46.5 Prerequisites

A prerequisite is a node ID that must be unlocked. A node with multiple prerequisites requires all (or any, if the schema says so). Validate missing IDs at load; a dangling prerequisite makes a node unreachable.

### 46.6 Costs

A cost is points/currency/items. Spend atomically: check balance, deduct, unlock, apply grant. If the grant fails, roll back the spend or mark the node pending. Do not grant before deducting.

### 46.7 Respec

A respec refunds points and removes unlocks/grants. Define whether it costs currency, whether it is allowed in a dungeon, and what happens to derived stats. A respec during combat can desync a boss; gate it.

### 46.8 UI

The UI reads the canonical graph and the player’s unlocks. It does not decide prerequisites. A click sends a request; the service validates. Refresh the UI after a successful change, not on every tick.

### 46.9 Persistence

Persist the unlock set, points, class, and version. Migrate on schema change. Back up before a respec/migration. Do not persist the live UI or a computed stat; recompute on load.

### 46.10 Idempotent grants

A grant can be a stat modifier, an aura, a permission, or a recipe. Apply it once per unlock. On login, reconcile: if the unlock exists but the grant is missing, apply it; if the grant exists without the unlock, remove it.

### 46.11 Mythic hooks

The plugin can call a Mythic skill on unlock (`skill{s=Progression_UnlockFX}`), or expose a custom condition (`nodeunlocked`) for a skill. The plugin remains authoritative. Do not let a Mythic variable be the only unlock record.

### 46.12 Placeholders

`%myplugin_points%`, `%myplugin_node_<id>%`, `%myplugin_class%`. Cache them. A placeholder is display, not authorization.

### 46.13 Classes

A class is a bundle of nodes/permissions/stats. Switching a class may reset the tree or preserve it; define the rule. A class change during a run should be blocked or handled explicitly.

### 46.14 Ownership

Mythic’s owner concept associates a summoned/owned entity with an owner. Use it for companions, summons, and “who may command this entity”. It is not the same as vanilla taming or a dungeon party.

### 46.15 `setowner`

`setowner` assigns an owner to a mob/item. `@Owner` targets the owner; `@OwnerLocation` targets their location. Owner conditions/targeters let you restrict interaction. Test with a player, a mob, and no owner.

### 46.16 Owner targeters and filters

`@Owner`, `@OwnerLocation`, `@WolfOwner`, and owner filters. A targeter that excludes the owner can make a companion attack its summoner; test friendly fire. An owner can be offline; handle it.

### 46.17 Owner persistence

An in-memory owner relation may not survive a restart. Persist the owner UUID in the plugin/PDC if the relationship matters. A summoned companion that loses its owner on restart may become hostile or orphaned.

### 46.18 Party ownership

A party is a group, not an owner. A dungeon party can own a run/terminal; a Mythic owner is a single entity. Do not use `@Owner` to mean “the party”. Use the party API/instance state.

### 46.19 A progression example

```yaml
progression:
  cursed_path:
    nodes:
      sense_ce:
        cost: 1
        prerequisites: []
        grants: [ce_sense]
      reinforce:
        cost: 2
        prerequisites: [sense_ce]
        grants: [ce_reinforcement]
      simple_domain:
        cost: 4
        prerequisites: [reinforce]
        grants: [simple_domain]
```

This is authoring data for a plugin, not a Mythic schema. The plugin validates the graph and applies the grants.

### 46.20 Checklist

Execution vs progression; profile; graph; nodes; prerequisites; costs; respec; UI; persistence; idempotent grants; Mythic hooks; placeholders; classes; ownership; party; tests.

---

## 47. Bridge architecture and party synchronization

A bridge is not just a wrapper; it is the boundary where plugin-specific types, threads, and failures stop. Design it before the feature grows.

### 47.1 Why a bridge

Plugins change, APIs differ by version, and optional integrations must not break startup. A bridge isolates those concerns. The core feature should compile and test without the external plugin.

### 47.2 Interfaces first

Define the operations the core needs, not the provider’s full API. `DungeonBridge.instanceOf(player)`, `DungeonBridge.signal(instance, name)`, `NpcBridge.say(npc, player, line)`. A small interface is easier to fake in tests.

### 47.3 Dependency injection

Pass the bridge into the service constructor. Do not use a static singleton everywhere. In tests, pass a fake bridge. In production, pass the provider implementation or a no-op.

### 47.4 Event bus

Use a small internal event bus or typed events: `TerminalCompleted`, `PhaseChanged`, `DomainStarted`, `DomainEnded`, `CourseCheckpoint`. Events carry IDs, not live objects. A listener can be async if it only reads.

### 47.5 Domain events

A domain event should carry the instance ID, player/party ID, and a monotonic sequence/event ID. The handler must be idempotent; a duplicate event is normal under retries/reconnects.

### 47.6 Party sync

At dungeon start, snapshot the party: leader, members, roles. Treat the instance as canonical. On join/leave/death, update both views. If they disagree, the instance wins for the run; reconcile the party display after.

### 47.7 Instance sync

The dungeon plugin owns the instance lifecycle. Your session mirrors it: `instanceId`, `dungeon`, `difficulty`, `phase`, `participants`. On a dungeon event, update the mirror. Do not create a second instance registry.

### 47.8 Player sync

The profile service owns durable player state. The run session owns temporary state. On join, load the profile; on start, seed the run state; on finish, persist the results. A reconnect must load the same profile and the same run session.

### 47.9 Idempotency

Every bridge operation that mutates state should be idempotent or carry an idempotency key. `completeTerminal(instance, terminal, player, eventId)` should be a no-op if the event was already applied. This is how you survive duplicate Bukkit events.

### 47.10 Retries

Retry transient failures (a queue, a database write) with backoff. Do not retry a permanent failure (missing dungeon, permission denied). A retry must not duplicate a reward; use the idempotency key.

### 47.11 Threading

The bridge documents its thread rules. A DB write is async; the world mutation is scheduled. A dungeon signal is main-thread. A party API call may be main-thread. Do not assume one rule for all bridges.

### 47.12 Failure isolation

If Citizens is absent, dialogue falls back; if Dungeons is absent, the terminal runs in a “no gate” mode; if Crucible is absent, custom items are disabled. One missing integration should not take down the server.

### 47.13 Observability

Log the bridge name, operation, instance/player ID, and result. Count failures per bridge. A silent fallback is hard to diagnose; log it once at startup and once per session.

### 47.14 An example event

```java
record TerminalCompleted(
    UUID instanceId,
    String roomId,
    String terminalId,
    UUID actor,
    long eventId
) {}
```

The handler checks `eventId` against the session’s applied set, transitions the terminal once, and emits a dungeon signal. A duplicate is ignored.

### 47.15 Testing

Use fake bridges for unit tests: a fake dungeon that records signals, a fake party with 1/2/5 members, a fake NPC that records dialogue. Then run an integration test with the real plugins. Test a missing bridge.

### 47.16 Version

Each bridge implementation is compiled against a specific API version. Keep the implementation in one package and version-check at runtime. A new provider version may need a new implementation, not a rewrite of the core.

### 47.17 Documentation

Document the bridge contract: methods, thread rules, failure modes, fallbacks, and the exact provider versions. A sequence diagram for the terminal flow is worth more than a page of prose.

### 47.18 Pitfalls

A bridge that leaks provider types; a static singleton; a retry that duplicates; a party/instance disagreement; a missing fallback; a thread violation; a silent failure; a version mismatch.

### 47.19 Checklist

Interfaces; injection; events; party sync; instance sync; player sync; idempotency; retries; threading; isolation; observability; tests; version; docs.

### 47.20 Package layout

```text
core/
  terminal/TerminalService.java
  domain/DomainService.java
  session/RunSession.java
bridge/
  DungeonBridge.java
  impl/PaperDungeonBridge.java
  impl/NoopDungeonBridge.java
listener/
  TerminalListener.java
  DungeonLifecycleListener.java
```

The core has no `net.playavalon` or `io.lumine` imports. The bridge implementations do.

---

## 48. Testing, CI, and production operations

Testing is not a phase at the end; it is how you keep a complex server from regressing. Build a matrix and run it for every change that touches state.

### 48.1 Unit tests

Test puzzle rules, state transitions, progression prerequisites, resource clamping, cooldowns, and party calculations. These tests run without a server. If a rule is hard to unit test, it is probably entangled with the world/UI.

### 48.2 YAML validation

Parse with a duplicate-key-aware loader, check references, and check asset paths. Run it on every pack change. A YAML file that parses can still reference a missing skill.

### 48.3 Integration tests

Test the bridge with the real plugin present, then absent. Test service lookup, item/block lookup, dungeon queue/instance, and PAPI expansion registration. A mock is not a substitute for one real integration test.

### 48.4 Smoke tests

On a disposable server: spawn a mob, cast a skill, get/use an item, open a terminal, solve it, open a door, finish a run, claim a reward. This catches the “it loads but nothing works” class.

### 48.5 Party tests

Two players: shared terminal, simultaneous clicks, leader change, disconnect/reconnect, death/revive, leave, late join. A feature that works solo but not in a party is not done.

### 48.6 Instance isolation

Two instances in the same world with identical room/terminal IDs. Complete one; verify the other is unchanged. This catches world-name and coordinate-based bugs.

### 48.7 Restart tests

Restart during a terminal, a domain, a boss phase, and a reward grant. Verify resume/fail/cleanup and no duplicate reward. A restart is the most common production event that exposes persistence bugs.

### 48.8 Performance tests

Many active sessions, particles, timers, open inventories, and models. Measure tick time and memory. A feature that is fine with 1 player can be unacceptable with 40.

### 48.9 Security tests

Stale GUI, copied item, renamed item, client-supplied slot, distance check, permission bypass, command injection, placeholder spoofing. A server-side check must reject each.

### 48.10 Regression tests

Every bug fix gets a test that would have caught it. Keep the test in the matrix. A fix without a test is a temporary fix.

### 48.11 CI pipeline

Compile against pinned APIs, run unit tests, validate YAML/references/assets, package without shading provided APIs, emit the compatibility report. A green build is necessary, not sufficient.

### 48.12 Staging

Use a staging server with the same plugin matrix and a copy of the production pack. Test the exact dungeon map and resource pack. Do not promote from a developer’s single-player world.

### 48.13 Production rollout

Back up, deploy during low traffic, reload/restart as required, run a smoke test, and monitor logs/metrics. Keep the previous jar/pack for rollback. Do not deploy a new dungeon and a new plugin in the same window without a rollback plan.

### 48.14 Rollback

Stop new entries, dispose/stop affected instances, restore the previous pack/jar, restart, and re-test. A rollback is a deployment, not a “revert file” command. Verify the version after rollback.

### 48.15 Incident response

Identify the blast radius (which instances/players), disable the feature flag, let runs finish or dispose, communicate, fix, and re-test. Do not edit a live instance’s files while it is running.

### 48.16 Postmortem

Record symptom, root cause, fix, test gap, and version. Add the test. A postmortem that only says “fixed” will be repeated.

### 48.17 Documentation

Every feature has a README: dependencies, install, IDs, commands, test steps, reset, limitations, and versions. A runbook for operations (start/stop/rollback) is separate from the player guide.

### 48.18 The matrix

```text
[ ] 1 player happy path
[ ] 2 players shared state
[ ] 5 players / full party
[ ] leader change / kick / leave
[ ] disconnect / reconnect
[ ] death / revive / out of lives
[ ] dungeon end / timeout / dispose
[ ] reload / restart
[ ] two instances in one world
[ ] stale/copied GUI/item
[ ] missing plugin / wrong version
[ ] resource pack absent/cached
[ ] performance with 40 players
```

### 48.19 Sign-off

Record the date, versions, tester, commands, observed result, and known limitations. A feature is not “done” because the code merged; it is done when the matrix passes on the target server.

### 48.20 Checklist

Unit; YAML; integration; smoke; party; isolation; restart; performance; security; regression; CI; staging; rollout; rollback; incident; postmortem; docs; matrix; sign-off.

---
## 49. The damage pipeline

Damage is not one number. It is a sequence: base, additive bonuses, multipliers, mitigation, immunity, and credit. Debug it in order, or you will “fix” the wrong stage.

### 49.1 Vanilla damage first

Minecraft applies its own armor, enchantment, resistance, absorption, and immunity-tick rules. A Mythic `damage` mechanic is an event, not a raw health subtraction. If you set health directly, you bypass death events, credit, and mitigation.

### 49.2 The `damage` mechanic

```yaml
- damage{amount=12;element=CURSED;damagecause=MAGIC;ignoreArmor=false} @target
```

`amount` is the base. `element` becomes a damage tag for `DamageModifiers`/conditions. `damagecause` sets the Bukkit cause. `ignoreArmor`, `ignoreEnchantments`, `ignoreResistance`, `ignoreEffects`, `ignoreShield`, `preventKnockback`, and `preventImmunity` change the pipeline. Use only what you need.

### 49.3 Damage causes

`ENTITY_ATTACK`, `PROJECTILE`, `MAGIC`, `THORNS`, `SONIC_BOOM`, `ENTITY_EXPLOSION`, and others. Only some causes return an entity damager (so `<trigger.name>` works). A cause that does not carry a damager can break credit/aggro. Choose the cause that matches the fiction.

### 49.4 Elements and tags

`element`/`damagetype` becomes a tag used by `DamageModifiers` and `DamageTag` conditions. Use a small taxonomy and document it. Tags are arbitrary strings; a typo creates a damage type that nothing resists.

### 49.5 The stats layer

Stats can add flat damage (`DAMAGE_BONUS`), transform damage (`DAMAGE_MODIFIER`), or proc skills (`PROC`). The stat’s `Triggers` and `ExecutionPoint` decide when it runs. A stat on `ATTACK` may not apply to a skill’s `damage` mechanic unless the trigger matches.

### 49.6 `DamageModifiers` on the mob

A mob’s `DamageModifiers` multiply incoming damage by cause/element. `0.5` halves, `2` doubles, `0` negates the damage but plays the animation, and a negative value cancels/heals. Natural immunity cannot be overridden.

### 49.7 Armor and resistance

Vanilla armor/resistance apply unless ignored. A custom `DEFENSE` stat is not automatically vanilla armor; it only matters if a `DAMAGE_MODIFIER` formula uses it. Do not assume a “defense” number reduces damage without a formula.

### 49.8 Critical strikes

`CRITICAL_STRIKE_CHANCE`/`CRITICAL_STRIKE_DAMAGE` are stats. A crit can be a chance-based stat proc or a custom skill that multiplies damage. Do not double-apply a crit (once in the stat, once in the ability). Decide one authority.

### 49.9 True damage

True damage bypasses armor/resistance but should still respect a “true damage” immunity/phase. Implement it as `ignoreArmor=true;ignoreResistance=true;ignoreEnchantments=true` plus a tag, and document it. A true-damage laser that one-shots through a phase is a design bug.

### 49.10 Percent damage

`PercentDamage` damages a percent of the target’s health. It is dangerous on a boss with a huge health pool; a 10% hit is 100M. Cap it or use a flat “percent of max but no more than X” formula. Test on a low-health and high-health target.

### 49.11 Healing and lifesteal

`Heal`/`HealPercent` restore health; `LIFESTEAL_CHANCE`/`LIFESTEAL_POWER` are stats. A lifesteal proc can heal through a “no healing” phase unless you gate it. Test the heal cap and the death timing.

### 49.12 Absorption and shields

Absorption is a potion effect/attribute; a custom shield can be a variable or an aura with a damage-absorb component. A shield must have a value, a duration, a stacking rule, and a cleanup. Do not model a shield as “extra health” without a damage event hook.

### 49.13 Immunity ticks

Minecraft’s damage immunity ticks can swallow a multi-hit ability. `preventImmunity`/`ignoreInvulnerability` and `SetNoDamageTicks` change this. Use them deliberately; a “flurry” that only lands one hit is usually immunity ticks, not a targeter bug.

### 49.14 Knockback

`preventKnockback` stops the hit’s knockback. A custom velocity/throw can still move the target. A boss that should not be knocked back needs both the damage flag and a knockback-resistance attribute/option.

### 49.15 Death and credit

The killer/credit is derived from the damage event. A `damage` mechanic with a cause that carries no damager may not credit the player. A command/`SetHealth` kill may bypass death events and loot. Use a real damage event for credit.

### 49.16 Order of operations

A practical order: base -> additive -> additive multipliers -> compound multipliers -> armor/resistance -> shields/absorption -> immunity -> death. Your actual order depends on the stat triggers and the event pipeline. Write it down; test with one hit at each stage.

### 49.17 A documented formula

```text
hit = (weapon + attack_damage + flat_bonuses)
      * (1 + strength / 100)
      * (1 + crit_damage if crit)
      * (1 - defense / (defense + 100))
```

This is a design example. If you implement it as a `DAMAGE_MODIFIER`, the `d` variable is the incoming damage and `v` is the stat. Do not mix the two layers.

### 49.18 Testing damage

Test a normal hit, a crit, a shielded target, an armored target, an immune target, a true-damage hit, a percent hit, a multi-hit, a lifesteal hit, and a killing blow. Log the final damage and the credit. Test on a player and a Mythic mob.

### 49.19 Pitfalls

Double-applying a multiplier; ignoring immunity ticks; using `SetHealth` for a kill; a negative modifier that heals; a percent hit on a huge health pool; a true-damage hit during an immune phase; a stat trigger that never fires.

### 49.20 Checklist

Base; element; cause; stats; modifiers; armor; crit; true/percent; heal/shield; immunity; knockback; credit; order; tests.

---

## 50. Weapon design

A weapon is a role, a stat budget, an ability, a counterplay, and a progression path. The model and lore are the last layer, not the first.

### 50.1 Define the role

Is it a burst mage blade, a sustained bruiser axe, a support staff, or a mobility tool? The role determines the stat budget and the ability. A weapon that does everything is a balance failure.

### 50.2 The stat budget

Assign a budget: damage, strength/intelligence, crit, defense, speed. A weapon with top damage, top mobility, and top defense has no weakness. Use a spreadsheet/benchmark; do not eyeball it.

### 50.3 Base item and components

Choose a base material that communicates the role and supports the components (`NETHERITE_SWORD`, `TRIDENT`, `BOW`, etc.). Add `Attributes`, `Weapon`, `Tool`, `UseCooldown`, and model components. Test the item in survival.

### 50.4 The ability

An ability has a trigger, a cost, a cooldown, a target, an effect, and a counterplay. Write those six fields before the YAML. An ability without a counterplay is a cutscene, not combat.

### 50.5 The passive

A passive should reinforce the role, not replace it. A “+10% damage” passive is boring but safe; a “every third hit freezes” passive needs an internal cooldown and a visual. Test the proc rate in a long fight.

### 50.6 Combos

A combo is a sequence of abilities with a shared resource/state. Model it as a small state machine (`combo_step`), not a chain of hidden cooldowns. A combo that requires a specific order should show the next step.

### 50.7 Resource

Mana, energy, cursed energy, charges, or health. The resource determines the rhythm: a 300-mana nuke vs a 20-energy spam. Do not give a weapon two resources unless the interaction is the point.

### 50.8 Cooldown

A cooldown is a pacing tool. A 0.15s cooldown is a spam ability; a 20s cooldown is a burst window. Use a plugin-side timestamp for sub-second precision. A cooldown that is shorter than the animation feels weightless.

### 50.9 Counterplay

Counterplay can be distance, line of sight, a dodge window, a shield break, a resource cost, a cast time, or a positional tell. Every strong ability needs at least one. A “guaranteed hit” is a domain mechanic, not a weapon default.

### 50.10 Upgrades

Upgrades can be scrolls, gems, stars, reforges, or a crafting path. Each upgrade should change a number or add a behaviour, not just a color. A +1% upgrade is not content; a new interaction is.

### 50.11 Rarity and source

Rarity communicates power and scarcity. A legendary drop from a final boss should be stronger than a common drop, but not so strong that it invalidates the next tier. Document the source and the drop rate.

### 50.12 Lore and readability

Lore should explain the ability, the cost, and the cooldown in plain language. A player should not need a wiki to use the item. Use a consistent stat block and a short flavor line.

### 50.13 Model and sound

The model/sound should match the role. A mage blade can glow; a bruiser axe can be heavy. Test the model in first-person, third-person, and on the ground. A sound that plays on every swing can be fatiguing.

### 50.14 A Hyperion-shaped design

Role: mobility + AoE burst + short shield. Stats: high intelligence, medium damage, low defense. Ability: blink 10 blocks, implode in a 6-block radius, gain 10% DR + absorption for 5s. Cost: 300 mana + 50 vitality. Cooldown: 0.15s (or a plugin rate limit). Counterplay: the blink is disabled in the boss arena; the shield has a duration; the cost is high.

### 50.15 A Ragnarok-shaped design

Role: burst window on a strength weapon. Stats: high damage/strength, no mobility. Ability: channel for 3s without taking damage, then gain 1.5× weapon strength for 10s. Cost: 500 mana. Cooldown: 20s. Counterplay: any damage cancels the channel; switching the item cancels it; the buff is temporary.

### 50.16 Testing a weapon

Test the ability at full/empty resource, on a player/mob/boss, with a shield, with a dodge, in melee/ranged, while moving, while stunned, after a reload, and after a restart. Test the proc rate over 1000 hits. Test the item’s drop/repair path.

### 50.17 Balance pass

Compare the weapon’s DPS, burst, mobility, and utility to the tier’s baseline. A weapon can be above baseline in one axis if it is below in another. Run a duel/encounter test, not only a dummy parse.

### 50.18 Pitfalls

No counterplay; two resources; a hidden cooldown; a stat that only works on one trigger; a model without a pack; an upgrade that is only cosmetic; a drop rate that makes the item invisible; a lore that lies.

### 50.19 Checklist

Role; budget; base; ability; passive; combo; resource; cooldown; counterplay; upgrades; rarity; lore; model; tests; balance.

### 50.20 A design template

```text
Name:
Role:
Source:
Base stats:
Ability (trigger/cost/cooldown/effect):
Passive:
Counterplay:
Upgrade path:
Model/sound:
Test plan:
```

Fill this before writing YAML. If a field is blank, the weapon is not designed yet.

---

## 51. Ability economy: cost, cooldown, charges, and cast time

The ability economy is the rhythm of combat. It decides how often a player can press the fun button and how much the button matters.

### 51.1 Cost types

Mana, energy, cursed energy, health, item charges, durability, or a combo point. A cost can be paid on cast, on hit, or over time (channel). Choose one primary cost and, at most, one secondary.

### 51.2 Mana

A large pool with regeneration; good for mage blades and sustained casting. A 300-mana cost against a 1000-mana pool is a 30% commitment. Regen should be slow enough that the cost matters, fast enough that the player is not idle.

### 51.3 Cursed energy

A thematic pool with reinforcement/output/burnout. Use it for Jujutsu systems. The pool can be a stat cap + a profile balance. Regeneration can be meditation/out-of-combat. See section 54.

### 51.4 Cooldown

A time gate independent of resource. Use it for a burst window or a defensive tool. A short cooldown plus a high cost is a spam ability with a resource brake; a long cooldown plus a low cost is a tactical button.

### 51.5 Charges

Charges are a middle ground: 3 charges, each recharging every 10s. They reward planning and allow burst without infinite spam. A charge system needs a UI (charges/recharge) and a server-side timer.

### 51.6 Cast time

A cast time is a vulnerability window. A 1.5s cast for a big ability is counterplay; an instant big ability is not. Use a `delay`/channel, a movement check, and a cancel-on-damage rule.

### 51.7 Channel

A channel is a cast time with a persistent effect. Use an aura with `CancelOnTakeDamage`/`CancelOnMove` (if supported) and an `onEnd` to apply the payoff. Test interruption, death, and disconnect.

### 51.8 Upkeep

An upkeep ability drains resource per second while active. It needs a tick handler and a clean stop. A channel that continues after the player switches items is a leak. Test the stop conditions.

### 51.9 Global cooldown

A short global cooldown prevents macro-spamming multiple abilities in one tick. Use a plugin-side timestamp or a `globalcooldown` mechanic. Do not make it so long that it removes the combo feel.

### 51.10 Regeneration

Regen can be per-second, out-of-combat, on-hit, or from a resource item. A regen that is too high makes the cost meaningless; too low makes the player wait. Test the time-to-full and the time-to-empty.

### 51.11 Cost validation

Check the cost before the effect, deduct once, and clamp. A failed cast should not deduct. A cast that is interrupted should refund or not deduct depending on the design. Document the rule.

### 51.12 Refunds

A refund on a failed/interrupted cast is player-friendly but can be exploited if the failure is client-controlled. Refund only on server-detected failures (no target, line of sight, dead target). Do not refund on a “miss” the player chose.

### 51.13 UI

Show the resource, the cost, the cooldown/charges, and the “not ready” reason. A player should not have to guess why an ability did not fire. Use action bar/boss bar/scoreboard, updated on change.

### 51.14 Anti-spam

Rate-limit at the packet/click level and at the ability level. A 0.15s cooldown still needs a server tick check; a client can send multiple clicks in one tick. Drop duplicate actions with the same session/tick.

### 51.15 An example

```yaml
WitherImpact_Cost:
  Conditions:
    - variableInRange{var=caster.mana;value=300to999999} true
    - variableInRange{var=caster.vitality;value=50to999999} true
  Skills:
    - variablesubtract{var=caster.mana;amount=300} @self
    - variablesubtract{var=caster.vitality;amount=50} @self
```

The condition and the deduction are separate; a race between two clicks could pass both. Use a plugin-side atomic check for competitive play, or a single-threaded cooldown/lock.

### 51.16 Testing

Test full/empty resource, exactly the cost, one below, a failed cast, an interrupted cast, a double click, a reload, a disconnect, and a second player. Test the UI after each. A cost bug is often a race, not a formula.

### 51.17 Balance

An ability's value = effect / (cost + cooldown + risk). A strong effect needs a high cost, a long cooldown, or a risk. If all three are low, the ability is mandatory. If all three are high, it is unusable. Aim for a meaningful choice.

### 51.18 Pitfalls

Cost after effect; double deduction; no clamp; a cooldown shorter than the animation; a channel that never stops; a global cooldown that blocks the combo; a UI that hides the reason; a refund exploit.

### 51.19 Checklist

Cost; cooldown; charges; cast/channel; upkeep; global cooldown; regen; validation; refund; UI; anti-spam; tests; balance.

### 51.20 Template

```text
Ability:
Primary cost:
Secondary cost:
Cooldown:
Charges:
Cast/channel:
Upkeep:
Regen interaction:
Failure/refund rule:
UI:
Anti-spam:
```

---

## 52. Targeting and friendly fire

Targeting is where “it hit the wrong thing” and “it hit nothing” come from. Choose the targeter family, then the filters, then the limits.

### 52.1 Targeter families

Single entity (`@Self`, `@Target`, `@Trigger`), multi entity (`@PIR`, `@EIR`, `@EntitiesInRadius`), single location (`@SelfLocation`, `@TargetLocation`, `@Forward`), multi location (`@Line`, `@Ring`, `@Sphere`), meta targeters (`@LivingInLine`, `@LocationsOfTargets`), and special (`@None`, `@Region`). The mechanic must accept the target type.

### 52.2 Self, target, trigger

`@Self` is the caster; `@Target` is the caster’s current target; `@Trigger` is the cause of the skill tree. A mob’s `~onDamaged` trigger has the attacker as `@Trigger`; its `@Target` may be null. A player’s item `~onUse` has the player as caster and trigger; `@Target` may be the entity they are looking at.

### 52.3 Radius

`@PlayersInRadius{r=10}` / `@EntitiesInRadius{r=10}` select within a sphere. `useBoundingBox` changes the distance check to the target’s hitbox. A radius that is too large hits through walls; a radius that is too small misses a moving target.

### 52.4 Cone and line

`@LivingInCone{angle=90;range=10}` selects a cone; `@LivingInLine` selects a line between the caster and the inherited target. A cone is fixed on the y-axis and cannot be rotated up/down (documented), so it is not a 3D cone. Test the vertical case.

### 52.5 Ring and sphere

`@Ring` returns points on a ring; `@Sphere` returns points in a sphere; `@Rectangle`/`@Cube` returns a cuboid. These are location targeters; use them for particles, walls, and area effects, not for “hit all entities in a ring” unless you combine with an entity targeter.

### 52.6 Predicted location

`@TargetPredictedLocation` estimates where a moving target will be after N ticks. Use it for a slow projectile or a lead shot. It is a prediction, not a guarantee; test a strafing player.

### 52.7 Filters

`target=players,mythic`, `ignore=animals,monsters`, `targetsamefaction=false`, `targetowner=false`, `targetnpcs=true`, `targetarmorstands=false`, `targettextdisplays=false`, `targetitemdisplays=false`, `targetblockdisplays=false`, `targetcreative=false`, `targetspectator=false`. A filter is cheaper than selecting everything and rejecting in a condition.

### 52.8 Friendly fire

Decide whether a player’s AoE hits party members, other players, pets, or NPCs. Use `ignore=players` for a party-only heal, `target=players` for a hostile AoE, and `targetsamefaction=false` to avoid allies. Test with two players and a pet.

### 52.9 Owner and party

`@Owner` is the Mythic owner of a summon; a party is a dungeon/party concept. Do not use `@Owner` for “the player’s party”. If an ability should hit the party, use the Dungeons `@dungeonparty`/party API or a targeter that selects players in a radius with a party condition.

### 52.10 Factions

`targetsamefaction`, `ignore=faction`, and faction conditions. A boss and its adds in the same faction should not damage each other. A player is not in a mob faction unless the system supports it. Test the add/boss interaction.

### 52.11 Line of sight

Line of sight is usually a **condition** (`lineofsight`) or a projectile attribute (`requireLineOfSight`), not a universal targeter attribute. A wall should block a beam, but a “domain” sure-hit may ignore it. Decide per ability. A no-LOS AoE can hit through a floor; test the vertical geometry.

### 52.12 Limits and sort

`limit=3;sort=NEAREST`, `sort=LOWEST_HEALTH`, `sort=HIGHEST_THREAT`, `stuti=1` to skip the first. This is how you make a cleave hit 3 targets, a heal hit the 2 lowest, or a tank buster hit the highest threat. A limit without a sort is arbitrary.

### 52.13 Target conditions

`TargetConditions` can filter by health, distance, variable, aura, dungeon room, party, etc. Use it when the filter is dynamic. A condition that evaluates the caster instead of the target is a common bug.

### 52.14 “Only hitting entities so much”

To hit only entities (not blocks), use an entity targeter and a damage mechanic. To hit only players, `target=players`. To hit only Mythic mobs, `target=mythic`. To hit a limited number, `limit`. To avoid hitting the caster, `targetself=false`. To avoid hitting allies, `targetsamefaction=false`/`ignore=owner`. To avoid hitting through walls, add a `lineofsight` condition (or a projectile `requireLineOfSight`).

### 52.15 Damage caps per target

A multi-hit ability can delete a target if every tick lands. Use a per-target hit cap (a variable/aura with a cooldown), `preventImmunity=false` (respect immunity ticks), or a `limit` on the number of hits. A “damage over time” should tick at a defined interval, not every tick.

### 52.16 An example

```yaml
F7_Storm_Chain:
  Skills:
    - damage{a=8;element=LIGHTNING} @EntitiesInRadius{r=8;target=players;limit=3;sort=NEAREST}
    - particle{p=ELECTRIC_SPARK;a=30;hs=0.5;vs=0.5} @EntitiesInRadius{r=8;target=players;limit=3}
```

The damage and the particle use the same filter; the particle is presentation. The limit/sort makes the hit predictable.

### 52.17 Testing

Test one target, many targets, a target behind a wall, a target in another party, a pet, an NPC, an armor stand, a spectator, a creative player, a dead target, and a target at the radius edge. Test with two players.

### 52.18 Pitfalls

No targeter; `@Target` null; a radius through walls; a cone that is not 3D; a filter that excludes the intended entity; a limit without a sort; friendly fire; `@Owner` used for a party; damage every tick.

### 52.19 Checklist

Family; self/target/trigger; radius/cone/line; filters; friendly fire; owner/party; faction; LOS; limit/sort; conditions; hit cap; tests.

### 52.20 Decision tree

```text
Single enemy? -> @Target
Enemy near me? -> @EntitiesInRadius{target=...}
Enemy in front? -> @LivingInCone
Line to target? -> @LivingInLine
Random enemy? -> @EntitiesInRadius{sort=RANDOM;limit=1}
Lowest health? -> @EntitiesInRadius{sort=LOWEST_HEALTH;limit=1}
Party? -> @dungeonparty / party condition
```

---

## 53. Status effects, shields, stuns, and control

Control is the most fragile part of combat. A stun that never ends, a shield that never breaks, or a slow that stacks to immobilize will generate bugs and complaints.

### 53.1 Potion effects

`potion{type=SLOW;d=100;l=2}` applies a vanilla effect. It is simple and visible, but it can be cleansed by milk and may not stack as expected. Use it for common buffs/debuffs; use an aura for a custom rule.

### 53.2 Auras

An aura is a named, timed status with components. Use it for a custom shield, a damage-over-time, a “marked” state, or a buff that reacts to events. Auras support stacks, charges, refresh, and cancel conditions. Name them (`F7_Shocked`) so conditions can check them.

### 53.3 Stun

`stun` stops the target’s actions/movement for a duration, but the current docs mark the standalone mechanic as deprecated in favour of the aura `stun`/`stunaura` component. Verify the installed build; a plugin-side movement lock is the most reliable hard stun. Use a short, telegraphed control, not a long lock.

### 53.4 Freeze

`freeze` uses the powdered-snow freezing effect. It is a visual/slow, not a hard stun. Use it for ice themes. A frozen player can still take damage; test the interaction with fire/lava.

### 53.5 Slow

Slowness reduces movement speed. High levels can immobilize. A slow that stacks with another slow can reach a negative speed; clamp the total. Use a custom `MOVEMENT_SPEED` stat or a potion, not both without a cap.

### 53.6 Root

A root prevents movement but allows actions. Minecraft does not have a native root; implement it with a high slowness + jump prevention + teleport-back, or a plugin-side movement lock. A root that also silences is a stun.

### 53.7 Silence

A silence prevents abilities. Implement it as a condition (`silenced`) checked by every ability, not by cancelling chat. A silence that only hides the item lore is cosmetic. Test the “can still basic attack” rule.

### 53.8 Shields and absorption

A shield has a value, a duration, a stacking rule, and a damage event hook. Absorption is a vanilla effect; a custom shield can be a variable/aura. A shield that absorbs true damage may trivialize a mechanic; decide.

### 53.9 Damage reduction

A `DAMAGE_MODIFIER` stat or a potion resistance. Cap the total (e.g., 80%) so a player cannot become immune. A temporary 10% DR is easy; a stacking 10% DR from five sources is 50%+ and needs a cap.

### 53.10 Cleanse

A cleanse removes debuffs. Define which debuffs are cleanseable and whether it removes a domain’s sure-hit mark. A cleanse that removes a boss’s phase debuff can skip a mechanic; gate it.

### 53.11 Immunity

An immunity can be a condition, a damage modifier, or a phase. Show feedback (“IMMUNE”) and a duration. An invisible immunity looks like a bug. A permanent immunity must have a counterplay (a mechanic to break it).

### 53.12 Stacking

Decide: refresh duration, add stacks, or ignore. A stacking DoT can melt a boss; a stacking slow can immobilize. Cap stacks and duration. Test two casters applying the same aura.

### 53.13 Duration and tick rate

A 10s aura with a 1-tick interval is 200 executions; a 10s aura with a 20-tick interval is 10. Use the slowest tick rate that preserves the feel. A DoT should tick on a defined interval, not every tick.

### 53.14 Visual and audio

A status should be visible: particles, an icon, a boss bar, a sound. A hidden stun is frustrating. Use a consistent color/icon per status. Do not rely on the potion icon alone for a custom aura.

### 53.15 Cleanup

Remove the aura/effect on death, disconnect, dungeon end, reload, and cleanse. A stun that persists after death can trap a respawned player. Test the cleanup paths.

### 53.16 An example

```yaml
F7_FrozenFrame:
  Skills:
    - freeze{ticks=20} @target
    - potion{type=SLOW;d=20;l=6} @target
    - aura{auraName=F7_Frozen;duration=20} @target
    - particle{p=BLOCK_CRACK;m=ICE;a=30;hs=0.5;vs=0.5} @target
    - sound{s=block.glass.break;v=1;p=1.6} @target
```

The aura is a named marker; a later ability can check `F7_Frozen` and deal bonus damage. The `freeze`/slowness is the vanilla approximation; a plugin-side movement lock is the reliable hard stun. The visual/audio cue tells the player what happened.

### 53.17 Testing

Test apply, refresh, stack, cleanse, death, disconnect, dungeon end, reload, immunity, and a second caster. Test the duration at 1 tick, 20 ticks, and the max. Test the visual with a low particle setting.

### 53.18 Pitfalls

A stun with no duration; a slow that stacks to negative speed; a shield with no cap; a cleanse that removes a phase debuff; an immunity with no feedback; a DoT every tick; a status that survives death.

### 53.19 Checklist

Type; value; duration; tick rate; stacking; cap; visual; cleanse; immunity; cleanup; tests; docs.

### 53.20 Design table

```text
Status      | Effect                  | Duration | Stack | Cleanse | Cap
Stun        | no move/act             | 1-2s     | no    | no      | 2s
Slow        | -X% speed               | 3-5s     | refresh | yes   | 80%
Shield      | absorb X                | 5s       | refresh | no    | 2x HP
Silence     | no abilities            | 2-3s     | no    | yes     | 3s
Mark        | bonus damage taken      | 8s       | stacks | no     | 5
```

---

## 54. Cursed energy and elemental damage

Cursed energy is a resource model with a fiction. It should create decisions: reinforce, output, or save for a domain. The numbers matter less than the trade-off.

### 54.1 The resource model

A player has a current pool and a maximum. The maximum is a stat (equipment/training); the current pool is profile state. Regeneration can be passive, meditative, or on-hit. A domain/ultimate consumes a large portion.

### 54.2 Max and regen

`CURSED_ENERGY_MAX` as a `STATIC` stat; `CURSED_ENERGY_REGEN` as a stat or a configured value. The profile clamps the current pool to the max. A player with 0 max cannot use techniques; handle that gracefully.

### 54.3 Cost

A technique costs a flat amount, a percentage, or an upkeep. A flat cost is predictable; a percentage scales with the player’s power. A percentage cost can make a low-max player unable to use a basic technique; use a minimum.

### 54.4 Reinforcement

Reinforcement is defensive: spend CE to reduce incoming damage or increase resistance for a short window. Implement as a `DAMAGE_MODIFIER` aura with a cost/upkeep. A permanent reinforcement is just a stat; a temporary one is a decision.

### 54.5 Output

Output is offensive: spend CE to increase damage, add a property, or bypass a defense. Use a `DAMAGE_BONUS`/`DAMAGE_MODIFIER` aura with a duration. A “spend 50 CE for +50% damage” is easy to understand and balance.

### 54.6 Efficiency

Efficiency is the ratio of effect to cost. A technique with high efficiency is spammable; a low-efficiency technique is a burst. Give each technique a role. A domain should be the highest-cost, highest-impact option.

### 54.7 Black Flash

A critical hit that multiplies damage and distorts space. Implement as a chance proc (e.g., 10%) on a melee hit, with a visual (black/red lightning), a sound, and a short damage buff. Add an internal cooldown so it is a moment, not a constant.

### 54.8 Reverse cursed technique

Healing by reversing cursed energy. Implement as a high-cost self-heal over time, with a cast/channel. It should be inefficient in combat or require a setup. A free full heal trivializes a dungeon.

### 54.9 Burnout

After a domain/ultimate, the technique is unavailable for a period. Implement as a `burnout` variable/condition checked by every ability. Show the remaining time. Burnout is the cost that makes a domain a commitment.

### 54.10 Binding vows

A binding vow is a rule that grants power in exchange for a restriction. Examples: “only against curses”, “only while below 30% health”, “no weapons”. Implement as a conditional stat/ability with a clear tooltip. A vow that is always satisfied is free power.

### 54.11 Domain cost

A domain costs a large CE amount, a long cast, and a burnout. It may also require a hand sign/item. The cost should be visible before the commit. A failed domain should not consume the full cost unless that is the risk.

### 54.12 UI

Show current/max CE, the cost of the selected technique, the burnout timer, and the reinforcement state. Use a boss bar/action bar/scoreboard. A player who cannot see the resource cannot make the decision.

### 54.13 Persistence

Persist the current CE? Usually no: a player should start a run at full or a configured value. Persist the max/regen/unlocks. If you persist the current pool, log out/in can be exploited to refill; decide the rule.

### 54.14 A stat example

```yaml
CURSED_ENERGY_MAX:
  Enabled: true
  Type: STATIC
  Display: 'Cursed Energy'
  BaseValue: 100
  MinValue: 0
  MaxValue: 1000
  Formatting:
    Additive: '+<value> Cursed Energy'
    Rounding: 0
```

### 54.15 A technique example

```yaml
CE_Reinforce:
  Cooldown: 8
  Conditions:
    - variableInRange{var=caster.ce_current;value=30to999999} true
  Skills:
    - variablesubtract{var=caster.ce_current;amount=30} @self
    - aura{auraName=CE_Reinforced;duration=80;interval=20;
        components=[
          - stat{stat=DAMAGE_REDUCTION;type=ADDITIVE;value=0.15}
        ]} @self
    - sound{s=block.amethyst_block.chime;v=1;p=0.8} @self
```

The aura is named and timed; the cost is paid first. A second cast refreshes the aura and pays again.

### 54.16 Testing

Test full/empty, exactly the cost, a failed cast, a cleanse, a death, a disconnect, a domain burnout, a second player, and a reload. Test the UI and the damage reduction cap. Test the resource at max and over-max.

### 54.17 Balance

A resource system is balanced when the player has a meaningful choice between spending and saving. If the best play is always “spend everything immediately”, the regen/cost is wrong. If the best play is always “save for the domain”, the non-domain abilities are too weak.

### 54.18 Pitfalls

A pool that goes negative; a max of 0; a percentage cost on a low pool; a free heal; a permanent reinforcement; a domain with no burnout; a resource UI that lies; a logout refill exploit.

### 54.19 Checklist

Max/regen; current pool; cost; reinforcement; output; efficiency; black flash; RCT; burnout; vows; domain; UI; persistence; tests; balance.

### 54.20 Design notes

Use a small number of techniques with clear roles. A player should be able to explain their build in one sentence: “I reinforce, use Black Flash, and save for Malevolent Shrine.” If the build requires a spreadsheet, the UI/design is too complex.

---

## 55. Procs, affixes, augments, and build depth

Build depth comes from interactions, not from a long list of +5% stats. A proc is an interaction; an affix is a rule; an augment is a choice.

### 55.1 The `PROC` stat

A `PROC` stat has a chance to execute skills. Use it for “on hit, 10% chance to cast X”. The stat’s `Skills` list defines the effect. A proc needs an internal cooldown or a rate limit; otherwise it can chain infinitely.

### 55.2 Chance and internal cooldown

A 10% chance on every hit is frequent in a fast build. Add an internal cooldown (ICD) of 1–3s, or make the proc consume a charge. A proc without an ICD is a hidden DPS multiplier that is hard to balance.

### 55.3 Stacking

A proc can stack chance, damage, or duration. Cap the stacks. Two items with the same proc should refresh or add stacks by a defined rule, not multiply infinitely.

### 55.4 Affix pools

An affix is a random modifier on an item: `+10 Strength`, `+5% Crit`, `on hit: burn`. Define a pool per item tier/slot, with weights and exclusive groups. An affix that appears on every item is not an affix; it is a base stat.

### 55.5 Tiers

A tier gates the affix count/values. A higher tier can roll more affixes or higher ranges. Do not let a low-tier item roll a top-tier unique; use a tier weight/exclusive group.

### 55.6 Rerolling

A reroll consumes currency and rolls a new affix set. It needs a confirmation, a cost, and a server-side transaction. A reroll that can be cancelled after seeing the result is an exploit; apply the result atomically.

### 55.7 Augments

An augment is a player choice inserted into a socket. It can grant a stat, a skill, or a proc. The socket type/capacity is the constraint. A best-in-slot augment for every build is a design failure; give each a trade-off.

### 55.8 Set bonuses

A set bonus is an affix-like rule over multiple pieces. It should change a behaviour (e.g., “your shield explodes”) rather than only add stats. A set that is always best is not a choice.

### 55.9 Unique effects

A unique effect is a named behaviour that cannot be replicated: “your first hit after a domain deals double damage”. It needs a condition, a cooldown, and a clear tooltip. A unique effect that is invisible in combat is a wasted item.

### 55.10 Proc order

If multiple procs can trigger on the same hit, define the order and whether they can chain. A proc that triggers another proc can create an infinite loop. Use a “proc depth” guard and a per-tick cap.

### 55.11 Anti-loop

Track the number of proc chains per event/tick. Stop after N. Do not let a `PROC` stat call a skill that damages and re-triggers the same stat without a guard. Test with a high attack-speed build.

### 55.12 An example

```yaml
BURN_PROC:
  Enabled: true
  Type: PROC
  Triggers:
    - ATTACK
  Chance: 0.15
  Skills:
    - aura{auraName=Burning;duration=60;interval=20;onTick=BURN_TICK} @target

BURN_TICK:
  Skills:
    - damage{a=2;element=FIRE}
```

The exact `PROC` schema is version-sensitive; the design point is a chance, a trigger, and a timed effect. Add an ICD in the skill/condition if the stat supports it.

### 55.13 Testing

Test 1000 hits, a high attack-speed build, two players, a target with a shield, a target that dies, a reload, and a restart. Measure the proc rate and the DPS contribution. Test the anti-loop guard.

### 55.14 Balance

A proc’s value is `chance × effect × uptime`. A 15% chance for a 2-damage burn is weak; a 15% chance for a 50% damage nuke is strong. Compare the expected value to a flat stat. A proc should feel exciting, not mandatory.

### 55.15 Pitfalls

No ICD; infinite chain; a proc on a skill that triggers the same proc; a hidden multiplier; an affix pool with no weights; a reroll exploit; an augment with no trade-off; a set that is always best.

### 55.16 Checklist

Proc type; chance; trigger; ICD; stacking; affix pool; tiers; reroll; augment; set; unique; order; anti-loop; tests; balance.

### 55.17 Data model

```text
AffixDefinition(id, slot, tier, weight, exclusiveGroup, stats, skills)
ItemRoll(itemId, affixes[], sockets[], seed)
ProcState(playerId, procId, lastTriggeredAt, stacks)
```

Persist the roll/seed, not the rendered lore. Recompute the lore from the data.

### 55.18 Economy

An affix/augment is an asset. Bind-on-equip, tradeable, or account-bound; choose and enforce. A dupe in this layer is an economy break. Log high-value rolls and trades.

### 55.19 Player clarity

A tooltip should explain the proc chance, the ICD, and the effect. A player should not need a simulator to know whether an item is an upgrade. Provide a comparison/dummy.

### 55.20 Design

A good build has 2–3 interacting pieces, not 20 independent +5% stats. Design the interaction first (“burn + detonate”, “shield + reflect”, “domain + burnout refund”), then the items that enable it.

---

## 56. Balance, DPS modeling, and encounter tuning

Balance is not a single number. It is the relationship between damage, effective health, mobility, utility, and the encounter’s demands. Model it, then test it with players.

### 56.1 The DPS formula

```text
DPS = damage_per_hit * hits_per_second * (1 + crit_chance * (crit_multiplier - 1))
      * accuracy * uptime
```

This is a starting model. It ignores armor, resistances, movement, and cooldowns. Use it to compare builds, not to predict a real fight.

### 56.2 Effective health

```text
EHP = health * (1 + defense / 100) * (1 / (1 - damage_reduction))
```

Again, a model. A 50% reduction doubles EHP; a 80% reduction quintuples it. Cap reduction so EHP does not go to infinity.

### 56.3 Time to kill

`TTK = target_EHP / effective_DPS`. A boss with 10M EHP and a party with 100k DPS takes 100s. Use TTK to set health pools, not “this feels right”.

### 56.4 Burst versus sustain

A burst build wins a short window; a sustain build wins a long fight. If every boss dies in 10s, sustain is worthless. If every boss has a 5-minute immune phase, burst is worthless. Design windows.

### 56.5 AoE tax

An AoE ability should do less single-target damage than a single-target ability of the same cost. A cleave that does full damage to 5 targets is 5× the value. Apply a target-count falloff or a lower base.

### 56.6 Mobility tax

Mobility is power. A blink/teleport/dash should cost resource/cooldown or reduce damage. A weapon with top mobility and top damage has no weakness. Test it in a chase/escape.

### 56.7 Utility tax

Healing, shields, cleanses, and crowd control are power. A support item should not also be the top DPS item. Use a stat budget/role.

### 56.8 Defense curves

Mitigation should have diminishing returns. `defense / (defense + K)` is a common curve; it never reaches 100%. A flat “-50% damage” stacks additively and can reach immunity; use a cap or a multiplicative formula.

### 56.9 Scaling

A stat that scales linearly with level can outpace a boss’s health; an exponential stat can explode. Define the intended curve (linear, diminishing, capped) and test at the min/max level.

### 56.10 Power creep

Each new tier should not invalidate the previous one. A 10% upgrade is healthy; a 10× upgrade is a reset. Use a tier budget and a comparison table. Revisit old items when a new tier lands.

### 56.11 Benchmarks

Create a dummy with a known EHP and a player with a known build. Measure TTK/DPS. Use the same dummy for every tier. A benchmark is only useful if it is reproducible.

### 56.12 A simulation harness

A small Java/Python simulation can model hit chance, crit, proc uptime, and cooldowns. Use it to compare builds before a live test. Do not simulate the whole game; simulate the damage rotation.

### 56.13 A spreadsheet

Columns: item, stat budget, DPS, EHP, mobility, utility, source, tier. A spreadsheet is not a balance guarantee, but it exposes outliers. Keep it in the repo.

### 56.14 Encounter design

A boss’s damage/health should match the intended party’s TTK and survival. A phase that requires mobility should not also require a stationary channel. A DPS check should have a margin for a realistic party, not a perfect one.

### 56.15 Player skill

A headless simulation assumes perfect uptime. Real players move, miss, and die. Use a “realistic uptime” factor (60–80%) when tuning. A fight that is mathematically possible but mechanically miserable is not balanced.

### 56.16 Telemetry

Track attempts, clears, wipe phase, average TTK, and damage by ability. A boss with a 5% clear rate may be too hard or bugged. Telemetry is how you find the difference.

### 56.17 Tuning loop

Measure -> compare to the target -> change one variable -> re-measure. Do not change five numbers at once. Keep a changelog with the before/after.

### 56.18 Pitfalls

Balancing only on a dummy; ignoring uptime; no AoE tax; infinite mitigation; power creep; a DPS check with no margin; changing multiple variables; no telemetry.

### 56.19 Checklist

DPS model; EHP; TTK; burst/sustain; AoE/mobility/utility tax; defense curve; scaling; power creep; benchmark; simulation; spreadsheet; encounter; uptime; telemetry; tuning.

### 56.20 An example table

```text
Tier | Weapon DPS | EHP   | Mobility | Utility | Source
T1   | 100        | 1000  | low      | low     | dungeon 1
T2   | 150        | 1500  | medium   | low     | dungeon 2
T3   | 220        | 2200  | medium   | medium  | F7
T4   | 320        | 3200  | high     | medium  | M7
```

The numbers are illustrative. The point is a controlled curve, not a jump from 100 to 10,000.

---
## 57. Analysing Hypixel SkyBlock as a design source

SkyBlock is a reference for pacing, itemization, and encounter structure, not a codebase to copy. Translate its intent into your server’s scale and validate every number.

### 57.1 Why SkyBlock is useful

It demonstrates long-horizon item progression, class roles, dungeon phases, party play, and a clear “power fantasy” loop. It also has years of balance data. Study the structure, not the exact integers.

### 57.2 The translation layer

SkyBlock’s numbers are inflated (millions of damage, billions of health). A Minecraft server with 20–200 health cannot use them directly. Define a scale:

```text
minecraft_damage = skyblock_damage * DAMAGE_SCALE
minecraft_health = skyblock_health * HEALTH_SCALE
```

Pick scales that preserve the ratios (e.g., 0.001 for health, 0.01 for damage), then tune. Document the scale so a future agent does not mix units.

### 57.3 Stat inflation

SkyBlock’s strength/intelligence/crit are large numbers with percentage formulas. In Minecraft, use smaller numbers and percentage-based stats. A +350 intelligence item is meaningless if your mana pool is 100; convert it to a percentage or a smaller flat value.

### 57.4 Dungeon structure

A SkyBlock floor is a sequence: clear rooms → mini-boss → boss phases → loot. The boss is a state machine, not a single mob. Copy the state machine, not the exact arena.

### 57.5 Item progression

A floor unlocks a weapon/armor tier, which unlocks the next floor. The loop is: clear → loot → upgrade → clear faster. Your server needs a similar loop, or the content is a one-off.

### 57.6 Class roles

SkyBlock classes (mage, berserk, archer, tank, healer) create party composition. In Minecraft, roles can be soft (equipment/abilities) or hard (a class system). Do not force a role if the content can be soloed; design encounters that reward the role.

### 57.7 Mana

SkyBlock uses intelligence → mana with regeneration. In Minecraft, a mana pool + regen + costs is enough. Do not tie mana to vanilla XP; it creates a second progression system.

### 57.8 Cooldowns

SkyBlock has very short cooldowns on some items (0.15s) and long cooldowns on others. In Minecraft, a 0.15s cooldown needs a plugin-side tick check; a 20s cooldown can be a metaskill cooldown. Use the right clock.

### 57.9 Loot

SkyBlock’s loot is a chest with a roll, a cost, and a rare drop. In Minecraft, use a Dungeons reward function or a plugin GUI, with a server-side grant and a cooldown. Do not grant from the chest display alone.

### 57.10 Party

A SkyBlock dungeon is a party of up to 5. Your server needs a party source, a leader, a ready check, and a reconnect policy. Test a solo player and a full party; both are valid.

### 57.11 Difficulty

Normal vs Master Mode changes health/damage/mechanics. In Minecraft, use a difficulty object with multipliers and extra mechanics. Do not create a second dungeon for Master Mode unless the map differs.

### 57.12 Master Mode

Master Mode adds a fifth phase and stronger adds. Use it for a prestige mode with a separate loot table and a clear entry requirement. Do not make it the only way to experience the story.

### 57.13 Secrets and score

SkyBlock dungeons have secrets and a score. In Minecraft, secrets can be authored interactions (a lever, a chest, a hidden room) tracked by the plugin. Score can gate loot. Do not hide a required progression item behind an obscure secret.

### 57.14 Economy

SkyBlock’s economy is player-driven (auction/bazaar). A small server may not need that complexity. Start with a currency sink/source and a tradeable loot policy; add an auction only if the population supports it.

### 57.15 Anti-cheat

SkyBlock’s competitive content attracts cheaters. Your terminal/domain/dungeon must validate server-side: distance, line of sight, click rate, sequence, and session. A client-side mod that automates terminals should not be able to complete them faster than a human.

### 57.16 What not to copy

Do not copy exact item names, lore, textures, or code. Do not copy a 1B-health boss into a 20-health server. Do not copy a monetization system without a legal/ethical review. Use the design patterns and make original content.

### 57.17 Original design

Take “Hyperion” as a role: mobility + AoE + shield. Rename it, change the model, tune the numbers, and add a counterplay. The result should feel inspired, not cloned.

### 57.18 Scope

A full F7 recreation is months of work. Start with one phase, one terminal, one weapon. A vertical slice is more valuable than a half-built seven-floor dungeon.

### 57.19 Test

Test the slice with one player and a party. Measure clear time, deaths, and fun. If the slice is not fun, more phases will not fix it.

### 57.20 Checklist

Scale; stats; structure; progression; roles; mana; cooldowns; loot; party; difficulty; master; secrets; economy; anti-cheat; originality; scope; test.

---

## 58. Hyperion and Wither Impact

The Hyperion is a mobility/AoE mage blade. Its identity is “blink into a pack, implode, shield yourself”. The exact SkyBlock numbers are a reference; translate them.

### 58.1 SkyBlock reference

The Hyperion is a LEGENDARY sword: +260 Damage, +150 Strength, +30 Ferocity, +350 Intelligence; +50% damage to Wither mobs; +1 Damage and +2 Intelligence per Catacombs level; right-click class ability; accepts three Wither Scrolls.

### 58.2 The three scrolls

`Implosion`: 10,000 damage to mobs in a 6-block radius, 300 mana, 10s cooldown, 0.3 intelligence scaling. `Wither Shield`: 10% damage reduction for 5s + absorption based on Catacombs level, 150 mana + 50 vitality, 10s cooldown. `Shadow Warp`: a spatial distortion 10 blocks ahead that sucks enemies; recast within 5s to detonate for 10,000 damage, 300 mana, 10s cooldown, 0.3 intelligence scaling.

### 58.3 Wither Impact

With all three scrolls, the abilities combine into `Wither Impact`: teleport 10 blocks ahead, deal 10,000 damage to nearby enemies within 6 blocks, gain 10% damage reduction and an absorption shield for 5s, 300 mana + 50 vitality, 0.15s cooldown, 0.3 intelligence scaling. The teleport is disabled in the F7 boss fight.

### 58.4 The absorption formula

The reference absorption is `(12 + CatacombsLevel * 0.32) * 50`, giving 984 at level 24 and 1,400 at level 50. In Minecraft, use a smaller base + a level-scaled value, clamped to a sane maximum. Do not import 1,400 absorption into a 20-health server.

### 58.5 Translating the stats

If your damage scale is 0.01, 260 SkyBlock damage becomes 2.6 Minecraft damage — too low for a legendary. Use a role-based budget instead: high attack damage relative to your tier, high mana/intelligence, low defense. The exact ratio matters more than the source integer.

### 58.6 The trigger

The ability is a right-click (`~onUse`) with a mana/vitality check. A 0.15s cooldown is 3 ticks; use a plugin-side timestamp or a `UseCooldown` component with a 1-tick floor. Add a server rate limit so a macro cannot cast every tick.

### 58.7 The blink

A 10-block forward teleport must validate the destination: not inside a block, not into the void, not through a barrier, not outside the instance. Use a raycast/`@Forward{f=10}` with a safety check, or a plugin-side `teleportSafe`. If the destination is invalid, cast in place or fail without charging.

### 58.8 The implosion

The AoE is centered on the destination (after the blink), radius 6, targets enemies only. Use `@EntitiesInRadius{r=6;target=players,mythic;ignore=...}` and a damage mechanic with an element (`WITHER`/`CURSED`). Apply a falloff if the radius is large; a full-damage 6-block AoE is strong.

### 58.9 The shield

Apply 10% damage reduction for 5s and absorption. A `DAMAGE_MODIFIER` aura with a cap is cleaner than a potion resistance. The absorption can be a potion/attribute or a custom shield. Remove both on expiration/death.

### 58.10 The F7 restriction

The reference disables the teleport in the boss fight. In Minecraft, gate the blink with a dungeon condition (`dungeonis` + a phase flag) or a custom `no_blink` aura applied by the boss. Do not silently fail; show “The arena rejects your warp.”

### 58.11 An item skeleton

```yaml
Hyperion:
  Id: NETHERITE_SWORD
  Display: "<light_purple>Hyperion"
  Lore:
    - "<gray>Necron's Blade, reforged."
    - "<dark_gray>Right-click: Wither Impact"
  Attributes:
    MainHand:
      ATTACK_DAMAGE: 14
      ATTACK_SPEED: 1.6
  Options:
    KeepOnDeath: true
    PreventCrafting: true
  Skills:
    - skill{s=Hyperion_WitherImpact} @self ~onUse
```

The numbers are placeholders; tune them to your tier. The ability is the identity.

### 58.12 The metaskill skeleton

```yaml
Hyperion_WitherImpact:
  Cooldown: 0.15
  Conditions:
    - variableInRange{var=caster.mana;value=300to999999} true
    - variableInRange{var=caster.vitality;value=50to999999} true
  Skills:
    - skill{s=Hyperion_Pay}
    - skill{s=Hyperion_Blink}
    - delay 1
    - skill{s=Hyperion_Implode}
    - skill{s=Hyperion_Shield}
```

`Pay` deducts, `Blink` validates/moves, `Implode` damages, `Shield` applies the buff. Each child is testable alone.

### 58.13 The cost

300 mana + 50 vitality is a large commitment. In a 1000-mana pool, it is 30%; in a 300-mana pool, it is everything. Tune the pool/cost together. A 0.15s cooldown with a 300-mana cost means the resource, not the cooldown, is the real limit.

### 58.14 Balance

The combination of mobility, AoE, and defense is strong. Counterplay: the blink is blocked in the boss arena, the shield is short, the cost is high, and the AoE has falloff. A Hyperion should not also be the best single-target DPS; its role is pack clearing/burst.

### 58.15 Counterplay

Silence/burnout blocks the ability. A shield-break removes the absorption. A positional tell (a particle line) warns of the blink. A cooldown/rate limit stops macros. A “no teleport” zone stops the escape.

### 58.16 Testing

Test full/empty mana, blink into a wall/void/barrier, AoE on 1/5/20 targets, shield absorption, death, disconnect, F7 restriction, reload, restart, and a macro spam. Test the damage scale at the min/max tier.

### 58.17 Variants

An `Astraea`-like variant: more defense, less damage. A `Valkyrie`-like variant: more single-target, less AoE. A `Scylla`-like variant: more crit, less sustain. The variants share the scroll system but change the base stats/ability weights.

### 58.18 UI

Show the mana cost, the vitality cost, the cooldown, and the shield duration. A player should know why the ability failed. Use the action bar/boss bar, not chat spam.

### 58.19 Pitfalls

Importing 10,000 damage; a 0.15s cooldown without a server rate limit; a blink through walls; a shield that never expires; a teleport in a no-teleport phase; an AoE that hits allies; a cost check that races.

### 58.20 Checklist

Reference understood; scale; stats; scrolls; ability; cost; cooldown; blink; implosion; shield; restriction; YAML; balance; counterplay; tests; UI.

---

## 59. Ragnarok and the channeled burst window

The Ragnarok is a strength weapon with a channel that rewards not taking damage. Its identity is “set up, then burst”. The counterplay is interruption.

### 59.1 SkyBlock reference

The Ragnarock is a RARE sword: +200 Damage, +100 Strength. Ability (right-click): begin a channel; after not taking damage for 3s, gain 1.5× this weapon’s Strength for 10s. Mana cost 500, cooldown 20s. It was formerly the Ragnarock Axe; the item ID remains `RAGNAROCK_AXE`.

### 59.2 The channel

A 3s channel is 60 ticks. During the channel, taking damage cancels it. Switching the held item cancels it (per the reference tips). The payoff is a 10s buff. The channel should be visible: particles, a sound, a bar.

### 59.3 The strength snapshot

“1.5× this weapon’s Strength” means the weapon’s strength at activation, not the player’s total strength after buffs. Snapshot the value into a variable, then apply `1.5 × snapshot` as a temporary stat. If you use the player’s total, the buff scales with other buffs and can explode.

### 59.4 The buff

Apply a `STRENGTH`/`ATTACK_DAMAGE` additive multiplier for 10s. Use a named aura so it can be dispelled/checked. A 1.5× strength buff is strong; pair it with a 20s cooldown and a 500-mana cost.

### 59.5 The cancel rules

Cancel on damage, item switch, death, disconnect, and silence. A channel that continues after the player switches to another weapon is a bug. Test the exact cancel paths; a “no damage for 3s” check must not include the initial cast tick.

### 59.6 The item skeleton

```yaml
Ragnarok:
  Id: NETHERITE_AXE
  Type: ITEM
  Display: "<red>Ragnarok"
  Lore:
    - "<gray>Channel the storm. Do not falter."
    - "<dark_gray>Right-click: Ragnarok"
  Attributes:
    MainHand:
      ATTACK_DAMAGE: 12
      ATTACK_SPEED: 1.0
  Skills:
    - skill{s=Ragnarok_Channel} @self ~onUse
    - skill{s=Ragnarok_Cancel} @self ~onDamaged
```

The axe/sword base is a design choice; the reference changed the model from axe to sword. Test the attack speed/damage with the base.

### 59.7 The channel skill

```yaml
Ragnarok_Channel:
  Cooldown: 20
  Conditions:
    - variableInRange{var=caster.mana;value=500to999999} true
  Skills:
    - variablesubtract{var=caster.mana;amount=500} @self
    - setvariable{var=caster.ragna_str;type=DOUBLE;val=<caster.stat.STRENGTH>} @self
    - aura{auraName=Ragnarok_Channel;duration=60;interval=10;
        CancelOnTakeDamage=true;
        onEnd=Ragnarok_Payoff} @self
    - sound{s=block.beacon.activate;v=1;p=0.8} @self
```

The aura handles the 3s window and cancellation. `Ragnarok_Payoff` checks that the aura completed (not cancelled) and applies the buff. The exact `CancelOnTakeDamage`/`onEnd` behaviour is version-sensitive; test cancellation vs completion.

### 59.8 The payoff

```yaml
Ragnarok_Payoff:
  Skills:
    - aura{auraName=Ragnarok_Buff;duration=200;interval=20;
        components=[
          - stat{stat=ATTACK_DAMAGE;type=ADDITIVE_MULTIPLIER;value=0.5}
        ]} @self
    - sound{s=entity.lightning_bolt.thunder;v=1;p=1.2} @self
    - particle{p=ELECTRIC_SPARK;a=60;hs=1;vs=1} @self
```

The 0.5 additive multiplier is “+50% attack damage”, i.e., 1.5×, matching the reference’s strength buff if you model strength as attack damage. If you define a custom `STRENGTH` stat, use that key instead. A `SETTER` would overwrite other bonuses; do not use it.

### 59.9 The cancel skill

```yaml
Ragnarok_Cancel:
  Conditions:
    - hasaura{aura=Ragnarok_Channel} true
  Skills:
    - auraremove{aura=Ragnarok_Channel} @self
    - message{m="<red>Your focus breaks."} @self
    - sound{s=block.fire.extinguish;v=1;p=0.8} @self
```

The `auraremove` triggers the aura’s end; the payoff must know it was cancelled. Use a variable flag (`ragna_success`) set only by the completed aura, or a separate completion path. Test both.

### 59.10 The mana cost

500 mana is a large cost. In a 1000-mana pool, it is half; in a 500-mana pool, it is everything. The reference also has a 20s cooldown. Tune the pool/cost/cooldown together; a 500-mana cost with a 2s cooldown is a different item.

### 59.11 The buff duration

10s is 200 ticks. A 1.5× strength buff for 10s every 20s is a 50% uptime on a 50% buff, which is a large average DPS increase. If that is too strong, lower the multiplier or the duration, not the counterplay.

### 59.12 Balance

The item is a “setup burst” weapon. It should be weaker than a pure DPS weapon outside the window and stronger inside. The channel is the cost; interruption is the counterplay. Do not give it mobility or a shield as well.

### 59.13 Use cases

Use it before a boss spawns, during an immune/add phase, or between phases when the boss cannot damage you. The reference tips mention using it before an Ender Dragon/End Stone Protector spawn or during a phase where the boss cannot damage you.

### 59.14 Counterplay

Any damage cancels; a fast add or a DoT can interrupt. A silence/burnout blocks the cast. A dispel removes the buff. A positional pressure forces the player to move/take damage. Test the cancel with a DoT tick.

### 59.15 Testing

Test full/empty mana, a clean channel, a hit at 1s/2.9s/3.1s, an item switch, death, disconnect, silence, dispel, reload, restart, and a second player. Test the snapshot value with/without other buffs.

### 59.16 Variants

A “Ragnarok” axe variant with more damage/less speed; a “Ragnarok” sword variant with more speed/less damage. A “storm” variant that adds a lightning AoE on payoff. Keep the channel/cancel identity.

### 59.17 Pitfalls

Using the player’s total strength instead of the weapon snapshot; a channel that survives a hit; a buff that stacks; a 500-mana cost with no regen; a cancel that still pays; a buff that persists after death.

### 59.18 Checklist

Reference; channel; cancel; snapshot; buff; cost; cooldown; item; skills; balance; use cases; counterplay; tests; variants.

### 59.19 Comparison to Hyperion

Hyperion is mobility/AoE/defense with a short cooldown; Ragnarok is a stationary setup/burst with a long cooldown. Hyperion rewards aggression; Ragnarok rewards patience. They should not both be best at the same job.

### 59.20 Notes

The reference’s item ID remained `RAGNAROCK_AXE` after the model changed to a sword. In your server, use a stable ID and a display name; do not rename the ID when you change the model. A migration is more expensive than a slightly odd ID.

---

## 60. Necron’s Blade scrolls and item progression

The scroll system is a compact example of “collect three parts, combine into a new ability”. It is a good pattern for any modular weapon.

### 60.1 The design

A base weapon has three scroll slots. Each scroll grants one ability. All three combine into a single, stronger, lower-cooldown ability. The player chooses whether to use a partial or complete weapon. The scrolls are rare drops.

### 60.2 The three scrolls

`Implosion` (AoE damage), `Wither Shield` (defense/absorption), `Shadow Warp` (positioning/detonation). Each is useful alone; together they are a combo. This is better than three “+5% damage” scrolls.

### 60.3 Application

The scrolls are applied in an anvil/crafting UI. The application must be server-validated: the base item, the scroll, the slot, the player, and the result. A scroll is consumed on success. A failed application returns the scroll.

### 60.4 Combination

When all three are present, replace the three abilities with `Wither Impact` and reduce the cooldown to 0.15s. The combination is a state change, not a fourth item. A player who removes a scroll reverts to the partial abilities.

### 60.5 Cooldown

The reference reduces the cooldown from 10s to 0.15s when combined. That is a 66× change; it is the reward for completion. In Minecraft, a 0.15s cooldown needs a rate limit. The partial abilities can keep a 10s cooldown.

### 60.6 The augment model

Use Crucible augments: an item with three `WITHER_SCROLL` sockets; each scroll is an augment with a type/tooltip/skill. A custom condition checks all three and enables `Wither Impact`. This is the cleanest data model if augments fit your version.

### 60.7 The item-swap model

Use four items: `NecronBlade` (no scrolls), `NecronBlade_Implosion`, `NecronBlade_Shield`, `NecronBlade_Warp`, and `Hyperion` (all three). A crafting/forge recipe combines them. This is simpler but creates many item IDs and migration work.

### 60.8 The NBT/PDC model

Store three booleans/keys in the item’s PDC (`scroll_implosion`, `scroll_shield`, `scroll_warp`). A skill checks the PDC via a custom condition/placeholder and enables the combined ability. This is flexible but requires a plugin; it also makes copying/migration harder.

### 60.9 Validation

Never trust the item’s display name. Check the base item identity and the scroll flags/sockets. A copied “Hyperion” with a renamed vanilla sword must not cast Wither Impact. A scroll applied to the wrong base must be rejected.

### 60.10 Duplication

The application transaction must consume the scroll once and set the flag once. A player who closes the GUI mid-transaction, disconnects, or dies must not keep both the scroll and the flag. Use a lock and an idempotency key.

### 60.11 Loot

The scrolls are rare chest rewards. Use a loot table with a low weight and a cooldown. A scroll is tradeable unless bound. A “complete weapon” should not drop directly if the scrolls are the progression; otherwise the scrolls are worthless.

### 60.12 UI

Show the three slots, the current ability, and the combined ability. A player should see “2/3 scrolls” and what the third unlocks. Use a forge/anvil-like menu, not a lore-only hint.

### 60.13 Lore

List the abilities and the combination rule. A partial weapon should say which scrolls are missing. A complete weapon should say “Wither Impact” and the cooldown. Do not hide the combination in a wiki.

### 60.14 Testing

Test apply/remove, wrong base, wrong scroll, full slots, all three, partial, death, disconnect, reload, restart, copy, and a second player. Test the combined ability and the reverted partial abilities.

### 60.15 Balance

A partial weapon should be usable but weaker. The complete weapon should be a clear upgrade, not a different game. The 0.15s cooldown is the power; pair it with a high mana cost and a rate limit. Do not also give it the best single-target damage.

### 60.16 Variants

A “scroll” could be a gem, a rune, or a boss trophy. The combination could require a forge, an altar, or a dungeon completion. The pattern is modular; the fiction can change.

### 60.17 Pitfalls

Name-based validation; a scroll consumed twice; a combined item that keeps the partial abilities; a 0.15s cooldown without a rate limit; a scroll that drops from a trivial mob; a UI that lies about the slots.

### 60.18 Checklist

Base; slots; scrolls; abilities; combination; cooldown; model (augment/item/PDC); validation; dupe; loot; UI; lore; tests; balance.

### 60.19 An augment sketch

```yaml
NecronBlade:
  Material: NETHERITE_SWORD
  AugmentationSlots:
    - Type: WITHER_SCROLL
      Amount: 3
      MaxAmount: 3

ImplosionScroll:
  Material: PAPER
  Display: "<dark_purple>Implosion"
  Augmentation:
    Type: WITHER_SCROLL
    Tooltip: "<dark_purple>Implosion"
    Skills:
      - skill{s=Scroll_Implosion} @self ~onUse
```

The host item’s ability must check the socket count; a partial host uses the individual scroll abilities, a complete host uses Wither Impact. The exact `Augmentation` schema is version-sensitive.

### 60.20 Notes

The reference’s Wither Impact teleport is disabled in the F7 boss fight. In your server, gate the blink with an instance/phase condition. A combined weapon that can blink through a boss’s arena walls trivializes the encounter.

---

## 61. F7 phase 1: Maxor, crystals, and the laser

Maxor is a “collect and lure” encounter. The boss is invulnerable until the players complete the arena mechanic. The phase teaches coordination before the later terminal phase.

### 61.1 The reference

Maxor’s arena is a factory. Players collect two Energy Crystals from high ledges, place them on podiums at the sides, which activates a laser at the back. Maxor must be lured into the laser. The first laser makes him vulnerable until he loses 75% health; then he enrages and becomes invulnerable again. The second laser (or later) makes him vulnerable without a damage cap. Killing him progresses to Storm.

### 61.2 The arena

A rectangular factory with two high crystal ledges, two podiums, a rear laser, and a central space for Maxor. Add catwalks, pillars, and lava/void hazards. The geometry must support the lure path and the crystal parkour.

### 61.3 The crystals

Two crystals at the top of the arena. A player must parkour/climb to retrieve one, carry it (or touch it), and place it on a podium. In Minecraft, the “carry” can be a tag/variable + a visual (a glowing item/display entity). Do not require a precise pixel jump; use a forgiving hitbox.

### 61.4 The podiums

Two podiums at the sides. A player right-clicks with the crystal (or stands on a plate) to place it. The podium must validate the player, the crystal, and the instance. A copied crystal must not count. When both are placed, the laser activates.

### 61.5 The laser

A beam at the back of the arena. It is inactive until both crystals are placed. Maxor must be lured into it. The laser deals a large chunk of damage/removes invulnerability. A visual beam and a sound tell the player it is active.

### 61.6 The damage cap

The first laser makes Maxor vulnerable until he loses 75% of his health, then he enrages and becomes invulnerable. The second laser removes the cap. In Minecraft, use a phase variable + a health threshold + an immunity aura. A damage cap is a health floor, not a damage modifier.

### 61.7 The enrage

After the first laser, Maxor becomes enraged: frequent explosions around him. This is a movement/positioning check. Do not make the explosions invisible or instant; give a telegraph.

### 61.8 The attacks

Wither Skulls (3 rapid projectiles), Rapid Fire Skulls (stationary barrage), Detonate (TNT after a delay), and Rage (explosions after the beam). Each attack has a telegraph, a target, and a counterplay (dodge, hide, move).

### 61.9 The adds

Wither Miners, Wither Guards, and other factory mobs. They pressure the players during the crystal/lure. Do not let them block the only path or one-shot a player without a telegraph. Use a spawner/function with a cap.

### 61.10 The state machine

```text
INTRO -> CRYSTALS -> LASER_READY -> LURED_1 -> ENRAGED_1 -> CRYSTALS_2 -> LURED_2 -> VULNERABLE -> DEAD
```

Each state has an entry action, an exit condition, and a timeout. `LURED_1` must not skip `ENRAGED_1`. A repeated laser must not re-apply the first phase.

### 61.11 The functions

Use a Dungeons function/trigger for the crystal placement, the laser, the phase transition, and the adds. A `Mythic Skill` can run the visual/explosion sequence. The phase controller (plugin or dungeon variable) owns the state.

### 61.12 The Mythic skills

A `Maxor_SkullVolley` projectile skill, a `Maxor_Detonate` TNT warning, a `Maxor_Enrage` explosion aura, and a `Maxor_Beam` visual. Keep each skill short; the phase controller calls them.

### 61.13 The plugin

If you need a reliable crystal carry/placement and a phase state machine, use a plugin. The plugin owns: crystal entity/tag, podium state, laser state, phase, damage cap, and the transition. It calls Mythic skills for presentation.

### 61.14 Timings

The reference is fast; a Minecraft encounter can be 3–6 minutes. Give the crystal parkour a generous time, the laser a clear window, and the enrage a dodgeable rhythm. Do not copy a speedrun time as the design target.

### 61.15 Testing

Test solo (if allowed) and with 2–5 players. Test a player falling with a crystal, a crystal duplicated, a podium used twice, a laser missed, a damage cap skipped, a death during the lure, a disconnect, and a restart.

### 61.16 Tuning

Tune the crystal count (2 is a good start), the laser window, the damage cap (75% is a reference), the add count, and the enrage frequency. A solo player should be able to do the mechanic, even if slower.

### 61.17 Failure

If the players cannot complete the crystals/laser, the encounter stalls. Add a soft timeout that resets the crystals or spawns a hint. Do not softlock the run with an unreachable crystal.

### 61.18 Pitfalls

Invulnerable boss with no feedback; a crystal that can be duplicated; a laser that does not validate the instance; a damage cap that never lifts; adds that block the only path; an enrage that one-shots without a telegraph.

### 61.19 Checklist

Arena; crystals; podiums; laser; damage cap; enrage; attacks; adds; state machine; functions; plugin; timings; tests; tuning; failure.

### 61.20 A YAML sketch

```yaml
Maxor_BeamHit:
  Skills:
    - damage{a=25;element=WITHER;ignoreArmor=true} @EntitiesInRadius{r=4;target=mythic}
    - setvariable{var=caster.phase;type=STRING;val="ENRAGED"} @self
    - particle{p=END_ROD;a=80;hs=0.2;vs=0.2} @self
    - sound{s=entity.wither.shoot;v=2;p=0.6} @self
```

The skill is a single beam hit/phase flag. The arena/phase controller decides when it runs.

---

## 62. F7 phase 2: Storm, pillars, and Giga Lightning

Storm is a “lure and crush” encounter with a lethal arena-wide attack. The players must use the pillars both as cover and as a damage window.

### 62.1 The reference

Storm’s arena is a large hall with a central platform, four corner platforms, four pillars, and four pressure pads. Storm must be lured under a pillar; another player activates the corresponding pad to crush him. Storm must use Giga Lightning at least once before he can be crushed. Crushing him stuns him for 10s; two pillars (purple/green/yellow) plus enough damage progress the phase. The red crusher is broken.

### 62.2 The arena

A central platform with four pillars, four corner pads connected by bridges, and a lava ring. The geometry must let a player lure Storm while another reaches a pad. Add cover for Giga Lightning; the pillars are the cover.

### 62.3 The pillars

Four pillars, each with a corresponding pad. A pillar can crush Storm once; the red one is broken. A crushed pillar is destroyed/disabled. The players must manage the remaining pillars; if all are gone before Storm dies, the run softlocks.

### 62.4 The pads

A pad activates its pillar. The pad must be held/clicked by a player; the pillar must be over Storm. Validate the player, the pad, the pillar, and the boss position. A pad that can be activated from anywhere trivializes the mechanic.

### 62.5 Giga Lightning

Storm flies to the center, stops, and charges for 10s (5s in Master Mode), then lightning covers the arena; anyone not under a functional pillar dies. In Minecraft, use a countdown boss bar/title, a particle build-up, and a final damage check based on “under a pillar” (a region/condition). Do not use a real lightning strike as the only check.

### 62.6 The crush

When Storm is under a pillar and the pad is activated, the pillar crushes him: stun 10s, vulnerability, and a damage window. The crush must be a single transition; a second pad press during the stun must not stack.

### 62.7 The stun

A 10s boss stun is the damage window. Use a stun aura/plugin-side lock + a `VULNERABLE` stance + a damage-taken multiplier. The stun must end cleanly and restore AI. A stun that never ends is a softlock.

### 62.8 The attacks

Wither Skulls, Lightning Fireball, Static Field (arena lightning), Giga Lightning, and Rage (explosions after a crush). Each has a telegraph and a counterplay. Giga Lightning is the signature; make it readable.

### 62.9 The adds

Wither Miners, Withermancers, Wither Guards, and Shadow Assassins on the pads. They pressure the players and can interrupt a pad activation. Do not let an add one-shot a player without a telegraph.

### 62.10 The state machine

```text
INTRO -> LURE_1 -> CRUSH_1 -> STUN_1 -> LURE_2 -> CRUSH_2 -> STUN_2 -> BURN -> DEAD
```

`GIGA_LIGHTNING` can occur between states; it must not interrupt a crush transition. A `CRUSH` without a `LURE` is invalid. A `STUN` ends after 10s or on phase change.

### 62.11 The functions

Use triggers for the pads, the crush, the Giga Lightning countdown, and the phase transition. A Dungeons `AND Gate` can require “boss under pillar” + “pad pressed”. A `Mythic Skill` runs the visual/lightning.

### 62.12 The Mythic skills

`Storm_GigaLightning` (countdown + arena damage), `Storm_Crush` (stun + vulnerability), `Storm_SkullVolley`, `Storm_StaticField`. Keep the arena damage check in the plugin/dungeon condition, not only in a particle.

### 62.13 Timings

Giga Lightning 10s (5s Master), stun 10s, crush window 2–3s, pad cooldown 1–2s. A 10s stun is a long DPS window; tune the boss health so two crushes are meaningful.

### 62.14 The softlock

If the players destroy all pillars before killing Storm, the reference softlocks. In Minecraft, add a reset: a new pillar rises after a delay, or the encounter fails cleanly. Do not leave players in an unwinnable arena.

### 62.15 Testing

Test solo/party, a missed pad, a double pad, a crush without a lure, a Giga Lightning with/without cover, a death during the countdown, all pillars destroyed, a disconnect, a reload, and a restart.

### 62.16 Tuning

Tune the number of required crushes (2 is a reference), the stun duration, the Giga Lightning charge, the add count, and the pillar reset. A solo player should be able to lure/crush, even if slower.

### 62.17 Pitfalls

A pad that works from anywhere; a crush that stacks; a stun that never ends; a Giga Lightning with no cover; all pillars destroyed; adds that block the pad; a phase transition during a countdown.

### 62.18 Checklist

Arena; pillars; pads; Giga Lightning; crush; stun; attacks; adds; state machine; functions; skills; timings; softlock; tests; tuning.

### 62.19 A YAML sketch

```yaml
Storm_GigaLightning_Check:
  Skills:
    - message{m="<red>GIGA LIGHTNING"} @dungeonplayers
    - sound{s=entity.lightning_bolt.thunder;v=2;p=0.5} @dungeonplayers
    - delay 200
    - damage{a=999;element=LIGHTNING;ignoreArmor=true} @dungeonplayers
```

This is a simplified, lethal check. In production, replace the flat 999 with a “not under a pillar” targeter/condition and a configurable damage. Do not ship a 999 true-damage hit without a cover check.

### 62.20 Notes

The reference’s Giga Lightning is a true-damage check that can be bypassed by a few items. In your server, decide which defensive abilities can bypass it. A “one mechanic kills everyone” attack should have a clear, learnable counter.

---

## 63. F7 phase 3: Goldor, terminals, and the gate

Goldor is the terminal phase. The boss is a slow pressure clock while the party splits across sections to complete terminals, levers, and devices. This is the section that most directly informs the terminal plugin.

### 63.1 The reference

Goldor’s arena is a factory of four sections with three gates. Each section has four terminals, two levers, and one device (the second section has five terminals). Completing a section opens its gate after a 5s delay. Goldor advances slowly; damaging him slows him. After all sections, the core entrance opens and Goldor becomes vulnerable.

### 63.2 The arena

A square corridor with four sections, a lava moat, floating platforms, and TNT traps. The players move along the walls/platforms while Goldor advances behind them. The geometry must support splitting, backtracking, and a safe pad.

### 63.3 The sections

Each section is a self-contained objective set: terminals, levers, device. The gate opens only when all are complete. A section must not depend on a terminal in a later section. The second section’s five terminals is a difficulty spike; test it.

### 63.4 The terminals

Six terminal types + four device types (see section 70). Each terminal is a GUI/device with a task. A terminal completion is per-section and per-instance. The party sees who completed it; the gate controller counts it.

### 63.5 The levers

Two levers per section. A lever is a physical interaction; it must be flipped once. A lever that can be toggled off after completion can softlock the gate; latch it or count “ever flipped”.

### 63.6 The devices

A device is a physical minigame (Simon Says, Lights, Arrow Path, Sharpshooter). It is not a GUI; it uses blocks/entities and player actions. The device state is server-side; the visual is a render.

### 63.7 The gate delay

After all objectives in a section are complete, a 5s delay opens the gate. The delay is a tension tool; it also gives the party time to regroup. Do not let a player skip the delay unless the design allows a superboom/guided sheep equivalent.

### 63.8 The lava

Lava damages and launches the player upward. A “super bounce” looks up at a certain pitch for a higher launch. In Minecraft, use a slime/velocity pad or a custom launch; a real lava death is punishing. Test the launch geometry.

### 63.9 The TNT

TNT traps hang above the sections and detonate if hit by Goldor’s greatsword. They pressure the players without blocking the only path. A TNT that destroys a terminal is a softlock; make terminals immune or respawn them.

### 63.10 Goldor’s advance

Goldor advances slowly behind the party. He is invulnerable in the section phase; damaging him slows him. The pressure is time, not a direct fight. A player left behind is killed by the “behind the path” rule.

### 63.11 The damage slow

Damage to Goldor slows his advance. This is a DPS-to-time conversion: the party can trade damage for more terminal time. In Minecraft, use a movement speed attribute or a scripted advance; a damage event reduces the speed for a few seconds.

### 63.12 The core

After all sections, Goldor enters the core and becomes vulnerable. The party must kill him before the timer/arena kills them. This is the transition from puzzle to DPS check. Do not make the core a separate, disconnected boss.

### 63.13 The state machine

```text
INTRO -> SECTION_1 -> GATE_1 -> SECTION_2 -> GATE_2 -> SECTION_3 -> GATE_3 -> SECTION_4 -> CORE -> DEAD
```

Each section has `objectives` (terminals/levers/device) and a `gate` state. `CORE` is a DPS phase. A player who enters the core early is killed/teleported back.

### 63.14 The functions

Use a Dungeons variable for the section/terminal count; a `Conditional Function` for the gate; a `Signal Sender` for terminal completion; a `Mob Spawner` for adds; a `Boss Bar` for Goldor’s advance/time. The terminal plugin owns the terminal state.

### 63.15 The plugin

The terminal plugin (sections 67–72) owns: terminal definitions, sessions, validation, completion, gate counts. The dungeon owns: sections, doors, Goldor, lava, TNT. The plugin emits a signal/typed event; the dungeon opens the gate.

### 63.16 Timings

A section should take 30–90s for a competent party. The 5s gate delay is a reference; a longer delay is more forgiving. Goldor’s advance should give enough time to complete the section but not enough to ignore him.

### 63.17 Testing

Test each terminal type, each device, a wrong solve, a timeout, a disconnect, a death, a lever toggled off, a TNT hit, a player left behind, a full party split, a solo run, a reload, and a restart.

### 63.18 Pitfalls

A terminal that counts from the GUI title; a lever that can be unflipped; a TNT that destroys a terminal; a gate that opens without all objectives; Goldor killing a player who is completing a terminal through no fault; a section that depends on a later section.

### 63.19 Checklist

Arena; sections; terminals; levers; devices; gate delay; lava; TNT; Goldor advance; damage slow; core; state machine; functions; plugin; timings; tests.

### 63.20 A YAML sketch

```yaml
Goldor_GateCheck:
  Conditions:
    - stringequals{val1="<dungeon.var.goldor_section_1>";val2="COMPLETE"} true
  Skills:
    - dungeonsignal{signal=GOLDOR_GATE_1} @self
    - dungeonbroadcast{m="<green>Gate 1 open."} @self
```

The exact `dungeonsignal`/variable syntax is version-sensitive. The design point: the gate controller reads a section state, not the terminal GUI.

---

## 64. F7 phase 4: Necron and the core

Necron is a direct boss fight with a shrinking arena, a laser wall, and a “damage the frenzy” mechanic. It is the pure combat phase after the puzzle.

### 64.1 The reference

Necron’s arena is circular with a central platform and a lava moat. He is always damageable. At 80% health he teleports to the center, blinds the players, and begins a frenzy; the explosion radius grows over time and shrinks with damage. When it reaches 0, he destroys a section of the outer ring and resumes. This repeats at 5% health. The fight ends at 0.

### 64.2 The arena

A circular platform, a lava moat, a central platform, and an outer ring that can be destroyed. The geometry must support the laser wall (64 beams rotating clockwise) and the frenzy (a shrinking safe zone). Add pillars/cover for the skull volleys.

### 64.3 The phases

`INTRO -> 100-80 -> FRENZY_1 -> 80-5 -> FRENZY_2 -> 5-0 -> DEAD`. The frenzy is a sub-state, not a separate boss. The 80%/5% thresholds are triggers, not the only health gates.

### 64.4 The attacks

Wither Skulls (3 rapid), Empowered Greatsword (4 diamond swords), Lightning Fireball, Static Field, Laser Wall (64 rotating beams, 25% true damage), Nuclear Frenzy (explosions, shrink with damage), Rage (stationary skull barrage). Each has a telegraph and a counterplay.

### 64.5 The laser wall

64 beams rotate clockwise; contact deals 25% of the player’s health as true damage. In Minecraft, use a rotating particle/beam pattern and a periodic “in beam” check. A true-damage 25% hit is lethal at low health; give a gap/cover.

### 64.6 The frenzy

Necron teleports to the center, blinds the players, and explodes every second. The explosion radius grows if he is not damaged and shrinks when he is. When the radius reaches 0, the frenzy ends and a ring section is destroyed. This is a DPS check with a spatial consequence.

### 64.7 The 80%/5% triggers

At 80% and 5%, start a frenzy. The trigger must fire once; a damage-over-time tick can cross the threshold repeatedly. Use a phase flag and a health check. A second frenzy at 5% must not re-trigger the 80% one.

### 64.8 The damage

Necron has a huge health pool in the reference. In Minecraft, set health to your tier’s TTK. The frenzy is a DPS check; if the party cannot shrink it, they lose arena space. Do not make the health so high that the frenzy is unavoidable.

### 64.9 The state machine

```text
INTRO -> NORMAL -> FRENZY_1 -> NORMAL_2 -> FRENZY_2 -> NORMAL_3 -> DEAD
```

`FRENZY` has a `radius` variable, a `damage_taken` accumulator, and a `timeout`. It ends at radius 0 or a max duration. A timeout destroys a ring section and returns to normal.

### 64.10 The functions

Use a `Boss Bar` for the frenzy radius/health, a `Mythic Skill` for the laser wall, a `Dungeon Variable` for the ring state, and a `Conditional Function` for the threshold. The phase controller can be a plugin for reliability.

### 64.11 The Mythic skills

`Necron_SkullVolley`, `Necron_Greatswords`, `Necron_LaserWall`, `Necron_FrenzyTick`, `Necron_Rage`. Keep the laser/frenzy checks in the plugin/dungeon if they need precise geometry; use Mythic for visuals/damage.

### 64.12 The plugin

A plugin can own: phase, frenzy radius, ring sections, laser angle, damage accumulation, and the threshold triggers. It calls Mythic skills for the visuals. This is more reliable than a chain of delayed YAML skills for a precise shrinking zone.

### 64.13 Timings

Frenzy tick 1s, laser rotation speed, greatsword travel, skull volley interval, phase transition delay. A 10s frenzy is a reference; tune to your party’s DPS. A laser wall that rotates too fast is unfair; too slow is trivial.

### 64.14 Testing

Test solo/party, a threshold crossed by a DoT, a frenzy with no damage, a frenzy with high damage, a laser hit, a ring section destroyed, a death during a frenzy, a disconnect, a reload, and a restart.

### 64.15 Tuning

Tune health, frenzy shrink rate, laser speed, greatsword count, skull damage, and the ring sections. A party should be able to clear with a realistic uptime, not a perfect one. Test with a tank/healer composition.

### 64.16 Pitfalls

A threshold that re-triggers; a frenzy that never ends; a laser with no gap; a ring section that leaves the player in the void; a boss bar that lies; a phase transition during a death; a health pool that makes the frenzy impossible.

### 64.17 Checklist

Arena; phases; attacks; laser; frenzy; thresholds; damage; state machine; functions; skills; plugin; timings; tests; tuning.

### 64.18 A YAML sketch

```yaml
Necron_FrenzyTick:
  Skills:
    - variableadd{var=caster.necron_frenzy;amount=1} @self
    - damage{a=6;element=TRUE;ignoreArmor=true} @EntitiesInRadius{r=<caster.var.necron_frenzy>;target=players}
    - particle{p=EXPLOSION_EMITTER;a=1} @self
```

This is a simplified radius-as-variable sketch. A production frenzy should use a plugin-side radius and a safe-zone check, not a raw radius placeholder in a targeter.

### 64.19 Master Mode

Master Mode adds the fifth phase (Wither King/dragons) and stronger stats. Use a difficulty object with multipliers and an extra phase flag. Do not create a separate dungeon unless the map differs. Test the fifth phase only after the first four are stable.

### 64.20 Notes

The reference’s Necron is always damageable, unlike Maxor/Storm/Goldor. That makes the phase a pure DPS/movement test. If your server’s damage scale is low, the fight becomes a slog; tune health to TTK, not to the reference’s billions.

---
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
## 73. Cursed energy: a complete resource system

Cursed energy is the Jujutsu engine. It should force a choice between reinforcing, attacking, and saving for a domain. The fiction is dark; the mechanics must be legible.

### 73.1 The fantasy

A sorcerer draws on negative emotion, reinforces their body, channels a technique, and risks burnout. Cursed energy is not “mana with a dark name”; it should feel like a risk. A player who spends everything is vulnerable; a player who saves everything is passive.

### 73.2 The resource model

A profile has `ce_current`, `ce_max`, `ce_regen`, `burnout_until`, and `vow_flags`. `ce_max`/`ce_regen` are derived from stats/equipment/progression. `ce_current` is mutable state, clamped to `[0, ce_max]`. `burnout_until` is an epoch millis; a domain sets it.

### 73.3 Stat definitions

```yaml
CURSED_ENERGY_MAX:
  Enabled: true
  Type: STATIC
  Display: 'Cursed Energy'
  BaseValue: 100
  MinValue: 0
  MaxValue: 1000
  Formatting:
    Additive: '+<value> Cursed Energy'
    Rounding: 0

CURSED_ENERGY_REGEN:
  Enabled: true
  Type: STATIC
  Display: 'CE Regeneration'
  BaseValue: 2
  MinValue: 0
  MaxValue: 50
```

The max/regen are stats; the current pool is profile state. Do not store the current pool in a stat; a stat is a computed value, not a mutable balance.

### 73.4 The profile service

```java
final class CursedProfile {
    final UUID uuid;
    double current;
    double max;
    double regen;
    long burnoutUntil;
    Set<String> vows;
    long version;
}
```

Load on join, cache in memory, write asynchronously on change/death/logout. A write should include the version to avoid lost updates. Do not query the database per skill cast.

### 73.5 Regeneration

Regen can be passive (every N ticks), meditative (sneak/stand still), or on-hit. Use a scheduled task per online player at a low frequency (e.g., every 20 ticks), or an aura on the player. A per-tick task for every player is wasteful; 1s is enough for a resource that changes on cast.

### 73.6 Costs

A cost can be flat, percentage, or upkeep. A flat cost is predictable; a percentage scales with max. Use a `ce_cost` field on each technique and a single `trySpend` method. A failed spend returns false without side effects. A successful spend clamps and persists.

### 73.7 Reinforcement

Reinforcement is a defensive stance: spend CE to reduce incoming damage or increase resistance. Implement as a `DAMAGE_MODIFIER` aura with a duration/upkeep. A permanent reinforcement is a stat; a temporary one is a decision. Cap the reduction (e.g., 60%) so it cannot reach immunity.

### 73.8 Output

Output is offensive: spend CE to increase damage, add a property, or bypass a defense. Use a `DAMAGE_BONUS`/`DAMAGE_MODIFIER` aura. A “spend 50 CE for +50% damage for 5s” is legible. A hidden multiplier is not.

### 73.9 Black Flash

A critical hit that distorts space. Implement as a chance proc on melee hit (e.g., 10–15%), 2.5× damage, a black/red lightning visual, a sound, and a short “distortion” buff. Add an internal cooldown (2–5s) so it is a moment, not a constant. The reference is a 0.000001s timing window; a Minecraft chance is the practical translation.

### 73.10 Reverse cursed technique

RCT heals by reversing energy. Implement as a high-cost self-heal over time with a cast/channel. It should be inefficient in combat (e.g., 80 CE for 30% health over 5s) or require a setup. A free full heal trivializes a dungeon; a heal that can be interrupted is counterplay.

### 73.11 Burnout

After a domain/ultimate, set `burnout_until = now + 30_000` (configurable). Every technique checks `now >= burnout_until`; a blocked cast shows the remaining time. Burnout is the cost that makes a domain a commitment. A domain without burnout is a spammable win button.

### 73.12 Binding vows

A vow is a restriction that grants power. Examples: “only against curses +20% damage”, “no weapons +30% CE”, “below 30% health +50% output”. Implement as a `vow_flags` set and conditional stats/abilities. A vow that is always satisfied is free power; make it a real restriction.

### 73.13 Domain cost

A domain costs a large CE amount (e.g., 80% of max), a cast time (1–2s), and a burnout. It may require a hand sign/item and a clear arena. A failed domain should fail without consuming the full cost, or consume a partial cost; define the risk.

### 73.14 UI

Show current/max CE, the cost of the selected technique, the burnout timer, and the reinforcement/vow state. Use an action bar/boss bar/scoreboard. A player who cannot see the resource cannot make the decision. Update on change, not every tick.

### 73.15 Persistence

Persist `ce_max`, `ce_regen`, unlocks, and vows; usually do not persist `ce_current` (start a run at full or a configured value). If you persist current, log out/in can refill; decide the rule. Persist burnout only if it should survive a restart; a dungeon restart may reset it.

### 73.16 A full YAML sketch

```yaml
CE_Spend_50:
  Conditions:
    - variableInRange{var=caster.ce_current;value=50to999999} true
  Skills:
    - variablesubtract{var=caster.ce_current;amount=50} @self
    - message{m="<gray>CE: <aqua><caster.var.ce_current></aqua>/<caster.var.ce_max>"} @self
```

This is the simplest spend. For a competitive server, use a plugin-side `trySpend` to avoid a check-then-act race between two clicks.

### 73.17 The Java service

```java
boolean trySpend(UUID playerId, double cost) {
    CursedProfile p = cache.get(playerId);
    if (p == null || p.current < cost) return false;
    p.current -= cost;
    p.version++;
    markDirty(p);
    return true;
}
```

The service is the authority. Mythic skills call a custom mechanic/condition or a command bridge; they do not mutate the profile directly unless the variable is a mirror.

### 73.18 Testing

Test full/empty, exactly the cost, a failed cast, a double click, a domain burnout, a logout/login, a death, a reload, a restart, and a second player. Test the regen at 0/max, the cap, and the UI. Test Black Flash over 1000 hits.

### 73.19 Balance

A resource system is balanced when spending and saving are both viable. If the best play is always “dump everything”, the regen/cost is wrong. If the best play is always “save for the domain”, the non-domain techniques are too weak. Tune the cost/regen/impact triangle.

### 73.20 Checklist

Fantasy; profile; stats; regen; costs; reinforcement; output; Black Flash; RCT; burnout; vows; domain; UI; persistence; YAML; Java; tests; balance.

---

## 74. Projection Sorcery: the 24-frame path engine

Naoya’s Projection Sorcery is a movement technique with a ruleset: 24 frames per second, a pre-set path, and a freeze for anyone who disobeys. It is a perfect fit for a plugin-side path engine.

### 74.1 The source

Projection Sorcery divides one second into 24 frames using the user’s field of view. The user traces a predetermined set of movements into those frames and executes them in one second, appearing unnaturally fast. Anything touched by the user’s palm must also obey the 24 FPS rule while moving; failure freezes the subject inside a frame for one second. The path cannot be adjusted once started; ignoring physics can freeze the user.

### 74.2 The 24-frame rule

24 frames per second = one frame every ~41.67ms. Minecraft runs at 20 ticks/s (50ms). You cannot represent 24 frames exactly on the tick clock. Choose:

- **Rules-accurate:** a plugin interpolates 24 positions per second, independent of ticks.
- **Tick-native:** 24 frames over 24 ticks (1.2s), easier to implement but slower than the fiction.

Document the choice; do not mix them.

### 74.3 The predetermined path

At activation, capture/commit a path of 24 waypoints (or 24 velocity/position samples). Once committed, the player cannot steer. A path can be generated from the player’s current input/yaw or authored as a dash pattern. The commitment is the risk: a bad path is punished.

### 74.4 The touch rule

While active, any entity touched by the player’s palm must obey 24 FPS. In Minecraft, check entities within a small radius (1.0–1.5 blocks) on each frame. Apply a “frame” state to those entities. A player who is already moving normally is “disobeying”; the freeze is the enforcement.

### 74.5 The freeze

Freeze the target for 1 second (20 ticks): no movement/actions (stun), a glass/film visual, and a “frame” marker. The freeze is a punishment, not a stun-lock; after 1s, the target resumes. A boss may be immune or have a shortened freeze.

### 74.6 Hit the frame

Hitting a frozen target breaks the frame and deals bonus damage. In Minecraft, check a `FrozenFrame` aura/state on the target; the next hit deals 1.5×/2× and removes the state. The reference says hitting the frame heavily injures the target; a bonus-damage hit is the translation.

### 74.7 The risks

The path cannot be adjusted; a wall/void collision can freeze the user. If the path ignores physics too much, the user freezes. Add a collision check; if the next frame is inside a block/outside the world, end the path and apply a self-freeze/cooldown. This is the counterplay.

### 74.8 The Minecraft mapping

A plugin-side `ProjectionSession` stores: player, start time, 24 waypoints, frame index, hit set, speed stage, and a task handle. The task runs at the frame interval (or every tick with interpolation), moves the player, checks collisions, and applies touch effects. A Mythic skill provides the visuals/sounds.

### 74.9 The tick math

If using tick-native: 24 frames over 24 ticks, one frame per tick. If rules-accurate: a repeating task every 1 tick moves the player along an interpolated path; the “frame” index advances by `24/20 = 1.2` per tick. Use a fractional accumulator; do not round each tick or the path will drift.

### 74.10 The path engine

```java
final class ProjectionPath {
    final List<Vector> frames; // 24 offsets or absolute points
    final long startNanos;
    final double frameNanos = 1_000_000_000d / 24d;
    int frameAt(long now) { return (int)((now - startNanos) / frameNanos); }
}
```

The path is immutable. The session advances the frame index from the clock, not from a counter that can drift. A pause/lag spike should skip frames, not slow the path.

### 74.11 Input capture

To feel like the fiction, the path should reflect the player’s intended movement. Capture the player’s yaw/input for a short “planning” window (e.g., 0.5s) and build 24 waypoints from the movement vector. Or use a fixed dash pattern (forward 10 blocks, then curve). A fully free path is hard to validate; a semi-fixed path is more reliable.

### 74.12 Execution

On activation: check cooldown/CE, capture the path, freeze the player’s normal movement (if possible), start the task, play the “projection” sound, and show a trail. On each frame: move to the next point, check collision, select entities in touch radius, apply the frame state, play the glass SFX. On end: restore movement, start the cooldown.

### 74.13 Collision and physics

Check the next point for a solid block, lava, void, or a protected region. If blocked, stop at the last safe point and apply a self-freeze/cooldown. Do not teleport through walls; that is the exploit. A path that ends inside a block should push the player to the nearest safe location.

### 74.14 The glass SFX

The user asked for “glass sfx speed them up gradually”. Use a glass chime per frame or per few frames, with pitch rising as the speed stage increases:

```yaml
- sound{s=block.glass.break;v=0.6;p=1.0} @self
- sound{s=block.amethyst_block.chime;v=0.4;p=1.2} @self
```

For a rising pitch, send a different sound line per stage or compute the pitch in the plugin and pass it as a skill parameter. Do not play 24 loud sounds per second; use every 2nd/3rd frame and a volume that does not clip.

### 74.15 The speed ramp

Each successful frame/checkpoint increases a `proj_stage` (0–4). Apply a temporary `MOVEMENT_SPEED` modifier per stage, capped. The ramp rewards a clean path; a collision resets/ends it. Restore the baseline on every exit path. Do not apply a permanent speed modifier.

### 74.16 The freeze implementation

Options: `stun` (Mythic), a high slowness + jump prevention, a plugin-side movement lock, or a `Freeze` mechanic. The most reliable is a plugin-side lock: cancel movement/teleport the player back, block actions, and show a glass cage. A pure potion slow can be countered by jumping/items. Test the exact lock.

### 74.17 The domain

Naoya’s domain, `Time Cell Moon Palace`, is a womb-like barrier with a giant eye; its sure-hit is unblockable film gauges that apply Projection Sorcery on a cellular level. In Minecraft: a closed domain where every player is forced into 24-frame movement; failing a frame freezes/damages; film-gauge particles; a sure-hit damage tick. See section 77.11.

### 74.18 Testing

Test a clean path, a wall collision, a void, a lag spike, a target at the edge, a target already frozen, a boss immune, a disconnect, a death, a reload, and a second player. Test the sound pitch/volume and the speed ramp. Test the freeze lock with a player trying to jump/use items.

### 74.19 Balance

A 1s freeze is strong; a 24-frame dash with a 1s freeze on touch can chain-lock a group. Add a per-target freeze cooldown (e.g., 3s), a boss immunity/shortened duration, and a path cooldown. The counterplay is the committed path and the collision risk.

### 74.20 A Java sketch

```java
final class ProjectionSession {
    final Player player;
    final List<Location> frames;
    final long startNanos;
    final Set<UUID> hit = new HashSet<>();
    int stage;
    BukkitTask task;

    void tick() {
        int frame = (int)((System.nanoTime() - startNanos) / (1_000_000_000d / 24d));
        if (frame >= frames.size()) { end(); return; }
        Location next = frames.get(frame);
        if (blocked(next)) { selfFreeze(); end(); return; }
        player.teleport(next);
        for (Entity e : next.getWorld().getNearbyEntities(next, 1.2, 1.2, 1.2)) {
            if (e.equals(player) || hit.contains(e.getUniqueId())) continue;
            hit.add(e.getUniqueId());
            freeze(e, 20);
            playGlass(player, stage);
        }
        stage = Math.min(4, stage + 1);
    }
}
```

This is a sketch, not production code: it needs thread safety, a safe teleport, a movement lock, and cleanup. The design is the point.

---

## 75. Domain Expansion framework

A domain is a temporary, bounded ruleset with a sure-hit. In Minecraft, it is a session with a barrier, a radius, a duration, a cost, a sure-hit effect, and a burnout.

### 75.1 The definition

A domain definition: ID, owner, barrier type (closed/open), radius, duration, CE cost, cast time, sure-hit skill, visual/sound, clash strength, and counterplay flags. The definition is content; the session is runtime.

### 75.2 The requirements

The caster must have enough CE, not be in burnout, be in a valid area, and not be in another domain. A domain may require a hand sign/item, a clear line of sight, or a minimum mastery. Fail with a clear reason.

### 75.3 The barrier

A closed barrier is a bounded arena (walls/ceiling/floor) that traps participants. An open barrier has no outer shell but still has a sure-hit (Sukuna/Kenjaku in the reference). In Minecraft, a closed domain can use barrier blocks/glass/world border; an open domain uses a radius + a visual shell.

### 75.4 The innate domain

The environment reflects the caster: a shrine, a void, a coast, a courtroom, a film reel. Build it with blocks/tiles/schematics/particles. The environment is presentation; the sure-hit is the rule. Do not let the build block the sure-hit or trap the caster.

### 75.5 The sure-hit

Within the domain, the caster’s technique is guaranteed to hit. In Minecraft, apply a targeted effect to all valid entities in the domain, ignoring dodge/cover/invulnerability (or respecting a countermeasure). The sure-hit can be damage, a status, a rule, or an information transfer. It must be periodic or triggered, not a single instant.

### 75.6 Lethal versus non-lethal

A lethal domain has a sure-kill/damage effect; a non-lethal domain enforces a rule (a trial, a game, a wager). A non-lethal domain can still be dangerous. Choose the type and make it clear to the player.

### 75.7 Incomplete domains

An incomplete domain has no full barrier or no embedded technique, so no sure-hit (in the reference, Megumi’s Chimera Shadow Garden). In Minecraft, an incomplete domain can be a partial arena with a buff but no guaranteed hit. Use it as a progression step.

### 75.8 Open barrier

An open domain has no outer shell but retains the sure-hit. In Minecraft, use a radius/particle shell and a “domain core” object; players can flee the radius, but the sure-hit applies while inside. An open domain is harder to trap players in; give it a larger radius or a pull.

### 75.9 Activation

A cast time (1–2s), a hand sign/item, a sound/title, and a CE cost. During the cast, the caster is vulnerable/interruptible. On completion, create the session, build/visualize the barrier, apply the sure-hit, and start the duration. A failed cast refunds/partially refunds.

### 75.10 Lifecycle

```text
IDLE -> WINDUP -> EXPANDING -> ACTIVE -> COLLAPSING -> BURNOUT
                      |            |
                      v            v
                   ABORTED      EXPIRED
```

Every state has a timeout and a cleanup. `endDomain(id, reason)` is idempotent. A disconnect/death/dungeon end must end the domain or transfer it safely.

### 75.11 The sure-hit implementation

A repeating task (every 10–20 ticks) selects valid entities in the domain and applies the effect. For a damage domain, use `damage` with `ignoreArmor`/true damage and a per-target tick cap. For a control domain, apply a stun/slow/aura. For a rule domain, open a GUI/dialog and enforce the choice.

### 75.12 Domain clash

When two domains overlap, the sure-hits cancel and the barriers strain. Compare `clashStrength` (mastery × CE spent × relic/terrain). The stronger domain overwhelms the weaker; the loser’s sure-hit is disabled and the barrier may collapse. In Minecraft, a plugin can compare values, disable both sure-hits, and play a clash animation. Do not let two domains stack sure-hits.

### 75.13 Countermeasures

Simple Domain (a small barrier that neutralizes the sure-hit for a short time), Hollow Wicker Basket (a stationary older counter), Falling Blossom Emotion (auto-counter), and Domain Amplification (a shroud that neutralizes techniques, not a domain). Implement as auras/items with a duration, a movement restriction, and a break condition.

### 75.14 Burnout

After the domain ends, the caster’s technique is unstable/burned out for a period. Set `burnout_until`; block techniques; show the timer. A domain without burnout is a spammable win button. The reference says even an incomplete domain exhausts the technique.

### 75.15 Visuals

Use a skybox/particle shell, a custom block build, a title, a sound, and a boss bar. A closed domain can use a schematic/tile; an open domain uses particles/display entities. The visual should communicate the boundary and the sure-hit. Do not rely on a single particle.

### 75.16 Cleanup

Remove the barrier/blocks, restore the skybox, remove auras, cancel tasks, close menus, restore gravity/flight, and clear the boss bar. Restore any blocks the domain replaced (use a snapshot/undo). A domain that leaves a wall behind is a grief.

### 75.17 Testing

Test activation, interruption, duration, sure-hit, countermeasure, clash, burnout, death, disconnect, dungeon end, reload, restart, and two domains. Test the barrier with a player trying to escape/enter. Test the cleanup.

### 75.18 Balance

A domain is a high-cost, high-impact ability. It should have a cast time, a large cost, a duration, a burnout, and a counterplay. A domain that one-shots a boss without a mechanic is a design failure; a domain that does nothing is a waste.

### 75.19 Pitfalls

No sure-hit; a sure-hit that stacks; a barrier that traps the caster; a domain that survives death; a clash that doubles damage; no burnout; a cleanup that leaves blocks; a visual that hides the hit.

### 75.20 Checklist

Definition; requirements; barrier; innate domain; sure-hit; lethal/non-lethal; incomplete/open; activation; lifecycle; implementation; clash; counters; burnout; visuals; cleanup; tests; balance.

---

## 76. Sukuna’s Malevolent Shrine

Malevolent Shrine is the canonical open-barrier lethal domain. In Minecraft, it is a 200-block-radius shrine that repeatedly cleaves/dismantles everything inside. It is a server-wide event, not a duel cooldown.

### 76.1 The source

Sukuna’s domain manifests a distorted Buddhist shrine. It is an open-barrier domain with a 200-meter radius; anything inside is repeatedly slashed by Cleave and Dismantle. Cleave adjusts to the target’s toughness; Dismantle is a ranged slash. The sure-hit is the slashes.

### 76.2 The 200-block radius

A 200-block radius is enormous in Minecraft (400 blocks across). It can cover a boss arena, a town, or a dungeon. Use a configurable radius (e.g., 30–80 for a server) and a clear boundary. Do not literally cleave a 200-block radius on a survival server without protection.

### 76.3 The open barrier

No outer shell. Use a particle/visual boundary and a “shrine” core. Players can run out of the radius, but the sure-hit applies while inside. An open domain is harder to trap; pair it with a pull/slow or a confined arena if the design needs a duel.

### 76.4 The shrine build

A bone/obsidian/nether-brick shrine with a torii-like frame, skulls, and red lighting. Use a schematic/tile for the core; the radius is particles. The shrine should be visible from the center and despawn on collapse. Do not build a 200-block shrine of blocks; use a compact center + a visual shell.

### 76.5 Cleave

Cleave adjusts to the target’s toughness: a fragile target is cut easily, a tough target takes a deeper cut. In Minecraft, use `PercentDamage` (a % of max health) capped, or a damage formula based on the target’s defense/health. A flat damage that one-shots a low-health player but not a boss is the wrong feel.

### 76.6 Dismantle

Dismantle is a ranged slash: a projectile/line that cuts targets at a distance. In Minecraft, use a `slash`/`projectile`/`@LivingInLine` effect with a visual arc. It should hit multiple targets in a line, not just one.

### 76.7 The sure-hit

Every valid entity in the radius is hit on an interval (e.g., every 10 ticks). The sure-hit ignores dodge/cover but can be reduced by reinforcement/domain countermeasures. Apply a per-target tick cap; do not hit every tick. Use a `domain_hit` aura to track the interval.

### 76.8 Duration

A domain lasts a configured duration (e.g., 20–30s). The reference is a battle-length domain; a Minecraft domain should be shorter. A boss domain can last a phase. End with a collapse animation and burnout.

### 76.9 Cost

A large CE cost (e.g., 80% max), a cast time, and a burnout. Sukuna is an exception in the fiction; a player should not spam it. If the server has a “Sukuna” boss, the boss can ignore the cost; a player cannot.

### 76.10 Activation

A hand sign (sneak + item), a title (“Malevolent Shrine”), a shrine build, a sound, and a CE deduction. The caster is vulnerable during the cast. A failed cast refunds/partially refunds. A domain in a protected region/dungeon may be blocked by the region owner.

### 76.11 Targets

`@EntitiesInRadius{r=<radius>;target=players,mythic;ignore=...}`. Exclude the caster, party members (if a friendly domain), and protected NPCs. A domain that hits allies is a design choice; state it. A domain that hits through walls is the sure-hit; state it.

### 76.12 Damage math

A practical formula:

```text
cleave = clamp(target.maxHealth * 0.04, 2, 40)
dismantle = weaponDamage * 1.5
hit = (cleave + dismantle) * (1 - target.reinforcement)
```

This is a design example. A 4% max-health cleave is dangerous on a boss but capped; a flat dismantle keeps it threatening. Test on a player, a mob, and a boss.

### 76.13 Visuals

A red/black skybox, a shrine, bone particles, slash arcs, screen shake (careful), and a boss bar with the domain name/time. The sure-hit should have a visible slash, not just a health drop. A player should know they are inside.

### 76.14 Sound

A low drone, a bell, a slash, and a collapse. Use a custom sound if available; a vanilla combination can work. Do not play a loud sound every tick; use an interval.

### 76.15 Domain clash

Against another domain, compare clash strength. If Malevolent Shrine wins, the other sure-hit is disabled; if it loses, its sure-hit is disabled. Both barriers strain; the loser may collapse. Do not let both sure-hits apply. A clash is a dramatic moment; give it a visual/sound.

### 76.16 Counterplay

Run out of the radius, use Simple Domain/Hollow Wicker Basket, reinforce, or break the shrine core (if the design allows). A domain with no counterplay is a cutscene. A 200-block radius with no exit is a server event; use a smaller radius for a duel.

### 76.17 The plugin

The plugin owns: domain session, radius, target set, tick interval, damage, clash, cleanup, burnout. Mythic owns: shrine visual, slash particles, sounds, the caster’s animation. Dungeons owns: the arena/instance if used. Do not put the sure-hit only in a delayed YAML chain.

### 76.18 A YAML sketch

```yaml
MalevolentShrine_Tick:
  Skills:
    - slash{y=1;w=6;h=3;a=180;radius=3;oP=[ - particle{p=SWEEP_ATTACK;a=5} ]} @EntitiesInRadius{r=40;target=players,mythic}
    - damage{a=8;element=SLASH;ignoreArmor=true} @EntitiesInRadius{r=40;target=players,mythic}
    - sound{s=entity.player.attack.sweep;v=1;p=0.6} @self
```

This is a simplified tick. In production, use a plugin-side radius/interval and a per-target cap; the YAML tick can double-hit.

### 76.19 Testing

Test inside/outside, a party member, a protected NPC, a boss, a countermeasure, a clash, a death, a disconnect, a dungeon end, a reload, a restart, and a 40-player radius. Test the damage on low/high health and the cleanup.

### 76.20 Checklist

Source; radius; open barrier; shrine; cleave; dismantle; sure-hit; duration; cost; activation; targets; damage; visuals; sound; clash; counterplay; plugin; tests.

---

## 77. Other domains and anti-domain techniques

Use these as design templates, not as a checklist to implement all at once. Each domain should have a distinct rule, not just a damage number.

### 77.1 Unlimited Void (Gojo)

A void of infinite information; the target is overwhelmed and immobilized. In Minecraft: a closed domain that applies a stun/slow + blindness/nausea, no direct damage, and an “information” boss bar. The sure-hit is the stun; a lethal follow-up is separate. Counterplay: a domain clash or an anti-domain technique.

### 77.2 Chimera Shadow Garden (Megumi)

An incomplete shadow domain with clones and shadows. In Minecraft: a partial arena with shadow clones, a movement slow, and no sure-hit (incomplete). Use it as a progression step: the player learns the barrier before the sure-hit.

### 77.3 Horizon of the Captivating Skandha (Dagon)

A coastal domain with endless fish shikigami. In Minecraft: a water/coast arena, a sure-hit swarm, and a “death by a thousand fish” DoT. The sure-hit is the swarm; a player can fight the shikigami but not escape the rule easily.

### 77.4 Self-Embodiment of Perfection (Mahito)

A domain of soul touch. In Minecraft: a sure-hit that applies a “soul transfiguration” debuff (max health/speed changes) or a forced shape. Use a custom aura and a visual hand. Counterplay: an anti-domain technique or a strong will check.

### 77.5 Coffin of the Iron Mountain (Jogo)

A volcano domain. In Minecraft: a closed arena with heat/lava, a sure-hit burn, and a “the floor is lava” rule. Use a fire resistance check or a safe platform. The sure-hit is the heat; the arena is the hazard.

### 77.6 Deadly Sentencing (Higuruma)

A courtroom domain that puts the target on trial. In Minecraft: a non-lethal domain with a GUI/dialog, a charge, a verdict, and a penalty (confiscation/death penalty). The sure-hit is the rule, not damage. This is a great template for a non-combat domain.

### 77.7 Idle Death Gamble (Hakari)

A pachinko domain with a jackpot. In Minecraft: a non-lethal domain with a minigame, a jackpot buff (infinite CE/regen), and a fail state. The sure-hit is the information/rule. Use a GUI or a physical machine. It is a template for a “gambling” support domain.

### 77.8 Authentic Mutual Love (Yuta)

A domain of copied techniques. In Minecraft: a domain that grants the caster a random copied ability from a pool, or applies a “copy” debuff to the target. The sure-hit is the technique; the pool is the content. Use a cooldown/limit.

### 77.9 Womb Profusion (Kenjaku)

A gravity/curse domain. In Minecraft: a closed arena with gravity manipulation (levitation/pull), a sure-hit crush, and a “womb” visual. Use a plugin-side gravity/velocity control; test the player’s ability to move.

### 77.10 Threefold Affection (Yorozu)

A construction domain with a perfect sphere. In Minecraft: a domain that builds a construct/arena and a sure-hit “perfect sphere” attack. Use a schematic/tile and a charge-up. The construction is the visual; the sphere is the hit.

### 77.11 Time Cell Moon Palace (Naoya)

A womb-like domain with a giant eye; the sure-hit is unblockable film gauges that apply Projection Sorcery on a cellular level. In Minecraft: a closed domain where every player is forced into 24-frame movement; failing a frame freezes/damages; film-gauge particles; a sure-hit tick. Pair it with the Projection Sorcery path engine (section 74).

### 77.12 Domain clash

When two domains overlap, the sure-hits cancel; compare mastery/CE/terrain. The stronger domain overwhelms the weaker. In Minecraft, disable both sure-hits, play a clash animation, and resolve after a short contest. Do not let both sure-hits stack.

### 77.13 Simple Domain

A small personal barrier that neutralizes the sure-hit for a short time. In Minecraft: an aura/item that blocks the domain’s sure-hit, with a movement restriction and a duration. A Simple Domain can be broken by a stronger domain/clash.

### 77.14 Hollow Wicker Basket

An older anti-domain technique: a stationary basket that neutralizes the sure-hit. In Minecraft: a stationary aura with a “don’t move” rule; moving breaks it. It is a counterplay for a player who needs to survive, not escape.

### 77.15 Falling Blossom Emotion

An auto-counter that attacks the barrier. In Minecraft: a reactive aura that reduces/negates the sure-hit and reflects a portion. Use a short duration and a cooldown; a permanent reflect is too strong.

### 77.16 Domain Amplification

A shroud that neutralizes techniques, not a domain. In Minecraft: an aura that reduces incoming technique damage and prevents sure-hit marks, at the cost of not using your own technique. It is a trade-off, not a free defense.

### 77.17 A design table

```text
Domain              | Type      | Sure-hit              | Counterplay
Unlimited Void      | Lethal    | stun/info overload    | clash, simple domain
Malevolent Shrine   | Lethal    | cleave/dismantle      | leave radius, anti-domain
Chimera Shadow      | Incomplete| clones/shadows        | no sure-hit
Horizon Skandha     | Lethal    | fish swarm            | anti-domain, AoE
Self-Embodiment     | Lethal    | soul touch            | anti-domain, will
Coffin Iron Mountain| Lethal    | heat/burn             | fire resistance, anti-domain
Deadly Sentencing   | Non-lethal| trial/verdict         | argue, evidence
Idle Death Gamble   | Non-lethal| pachinko/jackpot      | play, survive
Authentic Mutual    | Lethal    | copied technique      | clash, anti-domain
Womb Profusion      | Lethal    | gravity crush         | anti-domain, mobility
Threefold Affection | Lethal    | perfect sphere        | anti-domain, cover
Time Cell Moon      | Lethal    | 24-frame freeze       | anti-domain, frame skill
```

### 77.18 Implementation notes

Each domain needs a session, a sure-hit interval, a countermeasure check, a clash check, and a cleanup. Do not build 12 domains before one works. Implement `Unlimited Void` (stun) and `Malevolent Shrine` (damage) first; they cover the two main patterns.

### 77.19 Testing

Test each domain’s activation, sure-hit, countermeasure, clash, death, disconnect, dungeon end, reload, and restart. Test the visual boundary and the cleanup. Test a non-lethal domain’s GUI/verdict.

### 77.20 Checklist

Rule; type; sure-hit; counterplay; clash; cost; duration; burnout; visual; cleanup; tests.

---

## 78. Original ability design and idea catalogue

The goal is not to copy a character; it is to design a coherent ability that fits your server. Use the fiction as a constraint, then invent the mechanics.

### 78.1 Design principles

Every ability needs: a fantasy, a trigger, a cost, a target, an effect, a counterplay, a cooldown, and a cleanup. If one is missing, the ability is incomplete. A good ability is readable in one sentence.

### 78.2 Cursed energy ideas

- **Reinforcement stance:** toggle a damage-reduction aura at an upkeep cost.
- **Output burst:** spend CE for a short damage buff.
- **Black Flash:** chance crit with a visual and a short buff.
- **RCT:** high-cost heal over time.
- **Burnout:** a domain/ultimate locks techniques for 30s.
- **Binding vow:** “no weapon” for +CE, or “only vs curses” for +damage.
- **CE sense:** detect nearby cursed entities (glowing).
- **CE concealment:** hide your CE from sense for a duration.

### 78.3 “Deal more damage to XYZ”

Use `DamageModifiers` on the target (`CURSED 1.5`), a `DAMAGE_MODIFIER` stat with a condition (`target is a curse`), or a conditional `damage` bonus. Define the category with a tag/faction/type, not a display name. Test the condition on the intended and unintended targets.

### 78.4 “Only hit entities”

Use an entity targeter (`@EntitiesInRadius`, `@LivingInLine`), a filter (`target=players,mythic`), and a damage mechanic. Exclude `armorstand`, `marker`, `textdisplay`, `itemdisplay`, `blockdisplay`, `interaction`, `npc` unless intended. For blocks, use a location targeter only when the mechanic needs a block.

### 78.5 Condition-based abilities

Conditions can check health %, distance, elevation, time, weather, biome, faction, aura, variable, dungeon phase, party size, or a placeholder. Use a condition to create a “setup” ability: “if the target is frozen, deal double damage”. This is build depth without a new item.

### 78.6 Resource trade-offs

A health-cost ability, a CE-cost ability, a charge-based ability, and a cooldown ability should feel different. A health cost is risky; a CE cost is recoverable; a charge is planning; a cooldown is pacing. Do not make every ability a mana cost.

### 78.7 Movement abilities

Blink, dash, grapple, wall-run, double-jump, phase. Each needs a collision/safe-destination check and a cooldown. A movement ability that goes through walls is an exploit; a movement ability that ignores the arena is a design problem.

### 78.8 Defensive abilities

Shield, parry, dodge, counter, cleanse, immunity, damage reduction. Each needs a duration, a cap, and a counterplay (shield break, guard break, dispel). A permanent defense is a stat; a temporary defense is a decision.

### 78.9 Summons

A summon needs an owner, a lifetime, a target rule, a command rule, and a cleanup. Use Mythic `setowner`/`@Owner` for a companion; use a party/instance for a group. A summon that outlives its owner or duplicates is a bug.

### 78.10 Domains

A domain needs a rule, a barrier, a sure-hit, a clash, a countermeasure, a cost, and a burnout. Start with one domain; do not build a domain for every character. A domain is an encounter, not a weapon skin.

### 78.11 PvE versus PvP

A PvE ability can have a long cast/telegraph; a PvP ability needs a shorter window and a clear counterplay. A sure-hit is fine in PvE; in PvP, it needs a countermeasure. Test both, or explicitly scope the ability to one.

### 78.12 Itemization

An ability can live on an item, a class, a skill tree, or a domain. An item ability is tradeable/stealable; a class ability is persistent; a skill-tree node is progression. Choose the source that matches the economy.

### 78.13 Progression

A player should unlock abilities in a meaningful order: sense → reinforcement → output → black flash → simple domain → domain. A skill tree with prerequisites creates a journey; a random drop table creates a lottery. Use both sparingly.

### 78.14 Encounter ideas

- A curse that mirrors the player’s last ability.
- A domain that forces a 1v1.
- A boss that steals CE on hit.
- A room that seals techniques (no CE).
- A “black flash only” trial.
- A chase through a collapsing domain.
- A ritual altar with a watching entity.

### 78.15 Event ideas

A server-wide “domain surge” where CE regen doubles but domains are unstable. A “curse night” where mobs spawn with random techniques. A “binding vow” vendor that trades power for a restriction. A “domain clash” tournament.

### 78.16 Anti-cheat

A movement ability needs a safe-destination check; a domain needs a server-side target set; a CE cost needs an atomic spend; a GUI needs a nonce; a reward needs an idempotency key. Assume the client is hostile.

### 78.17 Balance

A strong ability needs a cost, a cooldown, a cast time, a counterplay, or a risk. If it has none, it is mandatory. A weak ability needs a low cost or a utility. Test the ability in a real encounter, not only on a dummy.

### 78.18 Content pipeline

Idea → one-sentence fantasy → trigger/cost/effect/counterplay → YAML/Java → test on a dummy → test with a party → balance → document → ship. Do not skip the one-sentence step; it catches incoherent abilities early.

### 78.19 Twenty ability prompts

1. A slash that travels through walls but only hits cursed entities.
2. A counter that freezes the attacker for 1s if they hit during the window.
3. A dash that leaves a glass trail; touching it slows.
4. A domain that turns the floor into film frames.
5. A vow that doubles damage but disables healing.
6. A summon that copies the owner’s last hit.
7. A shield that explodes when broken.
8. A black flash that refunds CE on a kill.
9. A beam that chains to the nearest 3 cursed targets.
10. A ritual that requires four offerings and a witness.
11. A terminal that resets the room’s time if solved.
12. A boss phase that steals the party’s CE.
13. A domain that forces a 24-frame parkour.
14. A curse that mirrors the player’s weapon.
15. A healing technique that transfers the damage to the caster.
16. A binding vow that blocks items but boosts CE.
17. A “simple domain” that protects only while standing still.
18. A domain clash that creates a neutral arena.
19. A loot table that rolls an ability scroll.
20. A Herobrine altar that grants an ambiguous “eye”.

### 78.20 Checklist

Fantasy; trigger; cost; target; effect; counterplay; cooldown; cleanup; PvE/PvP; item/class; progression; anti-cheat; balance; test; doc.

---

## 79. Open-source references, licences, and roadmap

Use open-source projects to learn patterns, not to copy a server’s identity. Check the licence, the version, and the maintenance before adopting code.

### 79.1 How to evaluate a repository

Check the last commit/release, the supported Minecraft/Java range, the licence, the API stability, the tests, the open issues, and whether it uses NMS/internal classes. A popular repo can be abandoned; a small repo can be a gem. Read the code before copying a pattern.

### 79.2 MythicMobs API examples

The official API page links an older `xikage/MythicMobs-API-Examples` repository. Use it to understand the shape of custom mechanics/conditions/targeters, not as a current-version contract. The current wiki API page and Javadocs are the authority.

### 79.3 Citizens2

`CitizensDev/Citizens2` is the reference for NPC identity, traits, navigation, events, and the API. It is a large codebase; read the API package and the trait examples. Follow the licence. Do not shade Citizens.

### 79.4 Triumph GUI

`TriumphTeam/triumph-gui` is an MIT-licensed GUI library with per-item actions, slot actions, pagination, and builders. The docs split 3.x and 4.x; pin the major version. Use it for a terminal/shop menu if you do not want to hand-roll inventories.

### 79.5 InventoryGui

`Phoenix616/InventoryGui` is an alternative inventory framework. Check maintenance, API, and licence. It is useful for multi-page menus and animations. Do not mix two GUI frameworks in one plugin.

### 79.6 Paper

`PaperMC/Paper` is the server API reference. Prefer the Paper API docs/Javadocs over NMS. If you need a packet feature, use ProtocolLib or a Paper API first; NMS is version-locked and fragile.

### 79.7 Hypixel SkyBlock recode projects

`Swofty-Developments/HypixelSkyblockRecode`, `r3back/the-core`, and `IanTapply22/Dungeons` are community recreations/experiments. They are useful for seeing how others model items, stats, and dungeons. They are not official, may be incomplete, and have their own licences. Do not copy their assets or branding.

### 79.8 Dungeon/terminal projects

Search GitHub for “minecraft dungeon terminal puzzle”, “MythicMobs dungeon”, and “party dungeon”. Most are small; read the state model, not the UI. A simple, well-tested state machine is more valuable than a feature list.

### 79.9 JujutsuCraft and mod inspiration

`JujutsuCraft` (a Minecraft mod) and various JJK plugins show how fans translate techniques into Minecraft. Use them for inspiration; do not copy code/assets without a licence. A mod’s client-side rendering is not a Bukkit plugin architecture.

### 79.10 Licence compliance

Keep a `THIRD_PARTY.md` with the project, URL, licence, version, and what you used. Do not copy code from a no-licence repo. Do not redistribute paid assets. If in doubt, reimplement the pattern.

### 79.11 Version compatibility

A reference repo may target an older Minecraft/Java version. Do not assume its NMS/API calls work on your server. Use it to understand the design, then implement against your pinned APIs.

### 79.12 Copying policy

Copy patterns, not identities. Rename, re-model, re-tune, and add original mechanics. Do not use another server’s logos, item names, lore, or map files. A “recreation” should be a homage, not a clone.

### 79.13 Roadmap phase 0: foundations

Pin versions, build the compatibility matrix, create a test server, a test world, a test dummy, and a YAML/CI pipeline. No content until the foundations are reproducible.

### 79.14 Phase 1: vertical slice

One mob, one skill, one item, one terminal, one gate, one reward. Test with one player and a party. This is the proof that the stack works.

### 79.15 Phase 2: combat layer

Stats, damage types, a weapon (Hyperion/Ragnarok-inspired), a resource (CE), a status (freeze), and a dummy benchmark. Tune the numbers before building a dungeon around them.

### 79.16 Phase 3: dungeon layer

One classic dungeon with 3 rooms, a boss phase, a checkpoint, a reward, and a restart test. Then add procedural rooms/tiles if needed. Do not start with F7.

### 79.17 Phase 4: terminal/domain layer

The terminal suite (3 puzzles + a gate), one domain (Unlimited Void or Malevolent Shrine), one anti-domain, and a clash. Test the security and the cleanup.

### 79.18 Staffing

One content author (YAML), one Java engineer (state/UI/API), one builder (rooms/assets), one tester (matrix). A solo developer can do it sequentially; parallel work needs file ownership and interfaces.

### 79.19 Risks

Version drift, API breakage, resource-pack mismatch, dupe/exploit, performance, scope creep, and licence issues. Mitigate with pinning, tests, a rollback plan, and a small vertical slice.

### 79.20 Final checklist

References evaluated; licences recorded; versions pinned; vertical slice; combat layer; dungeon layer; terminal/domain layer; tests; docs; rollback; scope.

---

## 80. Appendices, cheat sheets, and operating instructions

This section is the quick-reference layer. Use it when you know the concept but need the exact shape.

### 80.1 File map

```text
plugins/MythicMobs/
  Mobs/ Skills/ Items/ Spawners/ DropTables/ RandomSpawns/ Stats/
  Packs/<pack>/...
plugins/MythicCrucible/
  items/ augments/ blocks/ furniture/ worldgen.yml
plugins/MythicDungeons/
  maps/<dungeon>/config.yml functions.yml rooms/ generation.yml
  tiles/<pack>/<name>.tile
```

The exact loader differs by version; confirm before authoring.

### 80.2 Command cheat sheet

```text
/mm test cast <skill> <caster>
/mm mobs spawn <mob> <world> <x> <y> <z>
/mm items get <item>
/mm reload
/md reload
/md testdoor <name>
/papi parse me <placeholder>
```

Add your plugin’s `/terminal`, `/domain`, and `/dungeon` admin commands.

### 80.3 Trigger cheat sheet

```text
Mob: ~onSpawn ~onDeath ~onAttack ~onDamaged ~onInteract ~onTimer:20
Item: ~onUse ~onRightClick ~onAttack ~onDamaged ~onEquip ~onUnEquip ~onHold
Dungeon: ~onDungeonStart ~onDungeonPlayerEnter ~onRoomEnter ~onRoomFirstEnter
```

Triggers go on the mob/item, not inside a metaskill. Use the full `~onX` form for dungeon integration.

### 80.4 Targeter cheat sheet

```text
@Self @Target @Trigger @Origin
@PlayersInRadius{r=10} @EntitiesInRadius{r=10;target=...}
@LivingInCone{angle=90;range=10} @LivingInLine
@Ring @Sphere @Line @Forward{f=10}
@ThreatTablePlayers{sort=HIGHEST_THREAT;limit=1}
```

Entity targeters for entities; location targeters for locations. A mechanic must accept the target type.

### 80.5 Condition cheat sheet

```text
health{h=>10} distance{d=<5} day true night true
variableequals{var=...;value=...} variableInRange{var=...;value=...to999999}
haspotion{type=...} hasaura{aura=...}
dungeonisstarted true inroom{name=...} roomcleared true
```

Conditions check the caster in `Conditions`, the target in `TargetConditions`, the trigger in `TriggerConditions`. Use an action (`true`/`false`/`cast`/`castinstead`/`orElseCast`).

### 80.6 Stat cheat sheet

```text
Type: STATIC | DAMAGE_BONUS | DAMAGE_MODIFIER | PROC
Modifier: ADDITIVE | ADDITIVE_MULTIPLIER | COMPOUND_MULTIPLIER | SETTER
Calc: (base + add) * (addMult sum) * (compound product)
```

Use a stat for a computed value; use a profile for a mutable balance.

### 80.7 Placeholder cheat sheet

```text
<caster.hp> <target.php> <caster.var.ce_current>
<caster.item.itemstack.HAND> <caster.skill.skill.cooldown>
<dungeon.var.X> %md_in_dungeon% %myplugin_ce_current%
<&sq> <&co> <&sc> <&lc> <&rc> <&nl>
```

Use the right scope; test with `/papi parse me`.

### 80.8 A YAML skeleton

```yaml
MyMob:
  Type: ZOMBIE
  Display: "<gray>My Mob"
  Health: 100
  Damage: 8
  Options:
    NoAI: false
    Despawn: NEVER
  Skills:
    - skill{s=MyMob_Attack} @target ~onAttack
    - skill{s=MyMob_Phase} @self <50%

MyMob_Attack:
  Cooldown: 3
  Skills:
    - sound{s=entity.zombie.attack_iron_door;v=1;p=1} @self
    - damage{a=8;element=PHYSICAL} @target
```

### 80.9 A Java skeleton

```java
public final class MyPlugin extends JavaPlugin {
    @Override public void onEnable() {
        if (Bukkit.getPluginManager().isPluginEnabled("MythicMobs")) {
            new CustomComponentRegistry(this, "com.example.myplugin.mythic");
        }
        getServer().getPluginManager().registerEvents(new TerminalListener(this), this);
    }
}
```

Add a bridge, a service, a repository, and a command. Keep the `onEnable` short.

### 80.10 A terminal schema

```text
TerminalDefinition(id, type, title, rows, interactiveSlots, settings)
TerminalSession(sessionId, instanceId, sectionId, terminalId, owner, participants,
                seed, step, attempts, state, openedAt, lastActionAt)
GateDefinition(id, sectionId, requiredTerminals, requiredLevers, requiredDevices, delay)
```

Persist `terminal_progress(instance_id, section_id, terminal_id, state, completed_by, completed_at)`.

### 80.11 A domain schema

```text
DomainDefinition(id, owner, barrier, radius, duration, ceCost, castTime,
                 sureHitSkill, clashStrength, counterFlags)
DomainSession(id, instanceId, casterId, participants, state, startedAt, endsAt, core)
```

Persist only what is needed to resume/fail; a domain is usually run-scoped.

### 80.12 The test matrix

```text
[ ] 1 player happy path
[ ] 2 players shared
[ ] 5 players full party
[ ] wrong target/condition
[ ] death/revive/out of lives
[ ] disconnect/reconnect
[ ] dungeon end/timeout/dispose
[ ] reload/restart
[ ] two instances one world
[ ] stale/copied GUI/item
[ ] missing plugin/wrong version
[ ] resource pack absent/cached
[ ] performance 40 players
```

### 80.13 Compatibility template

```text
Minecraft:      <version>
Server:         <Paper/Purpur/Folia build>
Java:           <runtime/compiler>
MythicMobs:     <version>
MythicCrucible: <version>
MythicDungeons: <version>
Citizens:       <version/absent>
PlaceholderAPI: <version/absent>
ModelEngine:    <version/absent>
Party plugin:   <name/version>
Test date:      <date>
```

### 80.14 Glossary

`Metaskill` = named reusable skill list. `SkillTree` = one execution context, not a progression tree. `Sure-hit` = a domain effect that cannot be dodged. `Burnout` = post-domain technique lock. `Instance` = one live dungeon run. `Session` = one player’s interaction/terminal/domain state. `Bridge` = an adapter around an external plugin API. `Idempotent` = safe to call twice.

### 80.15 A 30-day plan

Week 1: foundations, compatibility, test server, YAML/CI. Week 2: one mob/skill/item/terminal. Week 3: one dungeon phase/gate/reward. Week 4: one domain/CE resource, tests, docs. Ship a vertical slice, not a half-world.

### 80.16 A 90-day plan

Month 1: vertical slice + combat layer. Month 2: dungeon layer + terminal suite + persistence. Month 3: domains + clash + anti-domain + polish + load test. Add content only after the foundations pass the matrix.

### 80.17 Prompt library

- “Read sections 5–8, design a metaskill for X with cost/cooldown/cleanup.”
- “Read sections 29–40, choose a dungeon model and draw the phase graph.”
- “Read sections 67–72, implement a terminal puzzle with a nonce and a gate.”
- “Read sections 73–77, design a domain with a sure-hit and a countermeasure.”
- “Read sections 49–56, build a DPS/EHP benchmark and tune X.”
- “Read section 79, evaluate this GitHub repo for licence/version/pattern.”

### 80.18 Final rules

1. The jar is the contract. 2. One owner per state. 3. Fail closed. 4. Validate twice. 5. Cleanup before effect. 6. Idempotent transitions. 7. No placeholder as authorization. 8. No title as identity. 9. Test with two players. 10. Document the reset.

### 80.19 Index of sections

Part I Foundations: 1–10. Part II Content: 11–20. Part III Crucible/world: 21–28. Part IV Dungeons: 29–40. Part V Integrations: 41–48. Part VI Combat: 49–56. Part VII SkyBlock: 57–64. Part VIII Dragons/terminal: 65–72. Part IX Jujutsu: 73–77. Part X Design/ops: 78–80.

### 80.20 Closing note

A server is not a pile of YAML; it is a set of promises to players. The promise is: the button works, the reward is real, the run can be recovered, and the world is fair. Build the smallest version that keeps that promise, test it with a friend, and only then add the shrine, the dragons, and the domain.

---

### Source index (research trail)

**MythicMobs wiki** — [Skills](https://wiki.mythiccraft.io/mythicmobs/Skills/Skills), [Mechanics](https://wiki.mythiccraft.io/mythicmobs/Skills/Mechanics), [Targeters](https://wiki.mythiccraft.io/mythicmobs/Skills/Targeters), [Triggers](https://wiki.mythiccraft.io/mythicmobs/Skills/Triggers), [Conditions](https://wiki.mythiccraft.io/mythicmobs/Skills/Conditions), [Metaskills](https://wiki.mythiccraft.io/mythicmobs/Skills/Metaskills), [Variables](https://wiki.mythiccraft.io/mythicmobs/Skills/Variables), [Placeholders](https://wiki.mythiccraft.io/mythicmobs/Skills/Placeholders), [Math](https://wiki.mythiccraft.io/mythicmobs/Skills/Math), [SkillTree](https://wiki.mythiccraft.io/mythicmobs/Skills/SkillTrees), [Stats](https://wiki.mythiccraft.io/mythicmobs/Stats), [Mobs](https://wiki.mythiccraft.io/mythicmobs/Mobs/Mobs), [Equipment](https://wiki.mythiccraft.io/mythicmobs/Mobs/Equipment), [Spawners](https://wiki.mythiccraft.io/mythicmobs/Spawners), [Items](https://wiki.mythiccraft.io/mythicmobs/Items/Items), [API](https://wiki.mythiccraft.io/mythicmobs/API).

**MythicCrucible wiki** — [Home](https://wiki.mythiccraft.io/mythiccrucible), [Items](https://wiki.mythiccraft.io/mythiccrucible/Items/Items), [Item Skills](https://wiki.mythiccraft.io/mythiccrucible/Skills/Skills), [Augments](https://wiki.mythiccraft.io/mythiccrucible/Items/Augments), [Stats](https://wiki.mythiccraft.io/mythicmobs/Stats#items), [Equipment Types](https://wiki.mythiccraft.io/mythiccrucible/Items/Items#equipment-activation), [Custom Blocks](https://wiki.mythiccraft.io/mythiccrucible/WorldData/Custom-Blocks), [Furniture](https://wiki.mythiccraft.io/mythiccrucible/Furniture/Furniture), [World Generation](https://wiki.mythiccraft.io/mythiccrucible/WorldData/World-Generation), [API](https://wiki.mythiccraft.io/mythiccrucible/API).

**MythicDungeons wiki** — [Home](https://wiki.mythiccraft.io/mythicdungeons), [Dungeon Types](https://wiki.mythiccraft.io/mythicdungeons/Dungeon-Types), [Functions](https://wiki.mythiccraft.io/mythicdungeons/Functions), [Triggers](https://wiki.mythiccraft.io/mythicdungeons/Triggers), [Conditions](https://wiki.mythiccraft.io/mythicdungeons/Conditions), [Dungeon Rooms](https://wiki.mythiccraft.io/mythicdungeons/Dungeon-Rooms), [Procedural Dungeons](https://wiki.mythiccraft.io/mythicdungeons/Procedural-Dungeons), [Hierarchical Tilesets](https://wiki.mythiccraft.io/mythicdungeons/Hierarchical-Tilesets), [Tile Tool](https://wiki.mythiccraft.io/mythicdungeons/Tile-Tool), [MythicMobs Integration](https://wiki.mythiccraft.io/mythicdungeons/Mythic-Mobs-Integration), [PlaceholderAPI](https://wiki.mythiccraft.io/mythicdungeons/PlaceholderAPI), [API Methods](https://wiki.mythiccraft.io/mythicdungeons/Methods), [API Events](https://wiki.mythiccraft.io/mythicdungeons/Events).

**SkyBlock reference pages** — [Hyperion](https://hypixelskyblock.minecraft.wiki/w/Hyperion), [Wither Impact / Necron's Blade Scrolls](https://hypixelskyblock.minecraft.wiki/w/Wither_Impact), [Ragnarock](https://hypixelskyblock.minecraft.wiki/w/Ragnarock), [Terminal](https://hypixelskyblock.minecraft.wiki/w/Terminal), [The Catacombs - Floor VII](https://hypixelskyblock.minecraft.wiki/w/The_Catacombs_-_Floor_VII), [The Wither King](https://hypixelskyblock.minecraft.wiki/w/The_Wither_King), [Power Dragon](https://hypixelskyblock.minecraft.wiki/w/Power_Dragon).

**Jujutsu Kaisen reference pages** — [Projection Sorcery](https://jujutsu-kaisen.fandom.com/wiki/Projection_Sorcery), [Domain Expansion](https://jujutsu-kaisen.fandom.com/wiki/Domain_Expansion).

**Open-source and platform references** — [Citizens2](https://github.com/CitizensDev/Citizens2), [Triumph GUI](https://github.com/TriumphTeam/triumph-gui), [InventoryGui](https://github.com/Phoenix616/InventoryGui), [Paper](https://github.com/PaperMC/Paper), [MythicMobs API Examples](https://github.com/xikage/MythicMobs-API-Examples), [HypixelSkyblockRecode](https://github.com/Swofty-Developments/HypixelSkyblockRecode), [the-core](https://github.com/r3back/the-core), [Dungeons](https://github.com/IanTapply22/Dungeons), [MythicMobs-Files](https://github.com/SXRWahrheit/MythicMobs-Files).

**Verification note:** the official Hypixel wiki redirected to a forum notice during this research (July 2026 closure). The SkyBlock facts above were cross-checked against the community wiki pages listed here and are treated as design references, not as a compatibility promise for a Hypixel replica.

---

## Supplement A — SkyBlock Affix Formatting and Modular Item Implementations

> **Additive module.** This supplement does not modify the 80 sections of `AGENTS.md`. It adds a display contract, five item implementation cards, and a verified reference for the Weeb Mything / IonTech module ecosystems.
>
> **What is verified:** the Hypixel rarity colors and the general `Display`/`Lore` component model; the IonTech module list and licence; the Weeb Mything variable-list, parameterized-handler, and Wave Altar patterns; the standard MythicMobs syntax used in the corrected YAML.
>
> **What is a project convention:** the exact glyph/color mapping in the screenshots, the “SWING >> / USE >>” header style, the `Relic` type label, and the five item names/numbers. Hypixel overhauled its stat icons/colors in 2026; verify the exact glyphs against the target client/resource pack before shipping.
>
> **What the five items are:** original designs derived from the supplied screenshots, not official Hypixel items. Treat them as a server-specific item family; do not present them as canonical Hypixel content.

---

### A.1 — The lore display contract

The lore is a **presentation contract**, not an item schema. The server-side item still needs real attributes, stats, skills, and permissions. If the lore says `+8 Attack Damage`, the item must actually grant that value; otherwise the tooltip is a lie.

#### A.1.1 Rarity and title

The item name is the `Display` field, not the first `Lore` line. In a tooltip, Minecraft renders the display name as the title; a duplicate name in lore appears twice. The template in the supplied module put the name in the lore list; the corrected form is:

```yaml
Display: '&bThe Terroriser'
Lore:
  - '&7Relic'
  - ''
  - '&c❁ +8 Attack Damage'
```

Hypixel rarity colors (project palette, 2026 snapshot):

| Rarity | Code | Typical use |
|---|---|---|
| Common | `&f` | starter gear |
| Uncommon | `&a` | early drops |
| Rare | `&9` | mid-tier |
| Epic | `&5` | late-tier |
| Legendary | `&6` | floor rewards |
| Mythic | `&d` | prestige |
| Divine | `&b` | relic/aspirational |
| Special | `&c` | event/admin |
| Very Special | `&c` | event/admin |

`Relic` is a **type label**, not a Hypixel rarity. It belongs on the `&7` type line, not in the name color. If your server treats `Relic` as a rarity, define it explicitly in your own palette and document it.

#### A.1.2 Type line

The type line is a `&7` lore line immediately below the name:

```yaml
- '&7Relic'
- '&7Sword'
- '&7Knife'
- '&7Staff'
```

Do not use the item’s YAML `Type:` field for this; `Type: ITEM`/`BLOCK` is a Crucible item type. The lore label is display only.

#### A.1.3 Stat block

One stat per line, with a color, an icon, a value, and a label:

```yaml
- '&c❁ +8 Attack Damage'
- '&e⚔ ×40% Attack Speed'
```

The supplied icon table is a screenshot-derived palette, not a universal Hypixel contract:

| Display label | Supplied icon | Supplied color | Note |
|---|---|---|---|
| Attack Damage | `❁` | `&c` | Hypixel’s canonical `❁` is **Strength**, not “Attack Damage”; see A.1.9 |
| Attack Speed | `⚔` | `&e` | plausible; verify the current client glyph |
| Healing / Health | `❤` | `&a` | `❤` is Health-family; Mending/Health Regen may use a different glyph |
| Magic / special damage | `✧` | `&b` or `&d` | use one color consistently per damage family |

The value format is `+N` for flat stats and `×N%` for multipliers. Do not mix `+40%` and `×40%` unless the underlying stat actually differs; document the operation.

#### A.1.4 Ability header

Each ability starts with a trigger label, the ability name, and the cooldown/charge state:

```text
&9SWING >> &bSonic Pulse
&9USE >> &bSonic Scream &a16s
```

- Trigger label: `&9`.
- Ability name: `&b` or `&6` (pick one per rarity/theme).
- Cooldown: `&a16s`.
- Charges: `&a3 Charges`.
- Charges + cooldown: `&a3 Charges &7, 10s`.

The `>>` separator is a project convention. It is readable and compact; keep it consistent across the item family.

#### A.1.5 Ability type line

The next line is an indented `&7` type label:

```yaml
- '&7  └ [ ATTACK ]'
- '&7  └ [ ATTACK MOVESET ]'
- '&7  └ [ POWER ABILITY ]'
- '&7  └ [ DEFENSE ABILITY ]'
```

Use a fixed vocabulary: `ATTACK`, `ATTACK MOVESET`, `POWER ABILITY`, `DEFENSE ABILITY`, `UTILITY`, `PASSIVE`. A player should be able to scan the type without reading the description.

#### A.1.6 Description

The description is a `&7` paragraph, with damage numbers in the theme color (`&b`, `&6`, `&c`, etc.):

```yaml
- '&7Shatter the surrounding air with'
- '&7echoes of the deep, dealing &b8x40%'
- '&7Damage.'
```

Rules:

- Wrap at a readable width; do not rely on the client to wrap a single 200-character line.
- Put the damage number on the same line as its noun when possible.
- Use `x` for hit counts (`8x40%`) and `%` for percentages (`250%`).
- Do not put a cooldown in the description if it is already in the header.
- Do not put a hidden mechanic in the description that the item does not actually implement.

#### A.1.7 Flavor text

End the lore with a blank line and one `&8&o` line (or two if wrapped):

```yaml
- '&8&oThe Ancient City still mourns what it'
- '&8&oused to be...'
```

Flavor text is optional. Do not use it to explain a mechanic; use the description for that. Keep it short enough to fit the tooltip without scrolling.

#### A.1.8 Spacing

Use one blank lore line between blocks:

```text
name (Display)
type
(blank)
stat
stat
(blank)
ability header
ability type
(blank)
description
(blank)
ability header
ability type
(blank)
description
(blank)
flavor
```

Do not use multiple consecutive blank lines; some clients collapse them. Do not put a blank line between the ability header and its type line; they are one visual unit.

#### A.1.9 The `❁`/Strength caveat

Hypixel’s canonical `❁` icon represents **Strength**, a stat that increases damage dealt. “Attack Damage” is a weapon stat (the damage number on the sword), not the same thing. If you want Hypixel-faithful lore:

```yaml
- '&c❁ +8 Strength'
```

If you want the screenshot’s “Attack Damage” label, either:

1. Use a custom `ATTACK_DAMAGE` stat with the `❁` glyph and accept that it is a project convention, or
2. Rename the line to `Strength` and wire it to a `STRENGTH` stat that feeds your damage formula.

Do not ship a line that says “Attack Damage” while the item grants a `STRENGTH` stat; the tooltip will not match the math. Pick one and document it.

#### A.1.10 Trigger vocabulary

| Trigger | Label | Use |
|---|---|---|
| Left-click / swing | `SWING >>` | air slashes, attack movesets |
| Right-click / use | `USE >>` | power/defense abilities |
| Passive | `PASSIVE >>` | always-on effects |
| On-hit | `HIT >>` | effects that require a landed hit |

`SWING` and `HIT` are not interchangeable. A swing can occur with no entity; an on-hit effect requires a target. If the ability summons a skull on hit, label it `HIT >>`, not `SWING >>`.

#### A.1.11 Cooldown and charge display

- Cooldown only: `&a16s`.
- Charges only: `&a3 Charges`.
- Charges with recharge: `&a3 Charges &7, 10s`.
- No cooldown: omit the suffix; do not write `&a0s`.

If the ability has an internal cooldown (ICD) that is not the same as the item cooldown, show the ICD in the description, not in the header. A player should know whether the number is “per use” or “per target”.

#### A.1.12 Full corrected template

```yaml
TheTerroriser:
  Id: NETHERITE_SWORD
  Type: ITEM
  Display: '&bThe Terroriser'
  Lore:
    - '&7Relic'
    - ''
    - '&c❁ +8 Attack Damage'
    - '&e⚔ ×40% Attack Speed'
    - ''
    - '&9SWING >> &bSonic Pulse'
    - '&7  └ [ ATTACK ]'
    - ''
    - '&7Shatter the surrounding air with'
    - '&7echoes of the deep, dealing &b8x40%'
    - '&7Damage.'
    - ''
    - '&9USE >> &bSonic Scream &a16s'
    - '&7  └ [ POWER ABILITY ]'
    - ''
    - '&7Unleash a terrifying scream, dealing'
    - '&b150% &7Damage per second. Finishes with'
    - '&7a sonic blast that inflicts &b250%'
    - '&7Damage.'
    - ''
    - '&8&oThe Ancient City still mourns what it'
    - '&8&oused to be...'
```

#### A.1.13 Legacy codes versus MiniMessage

The examples use legacy `&` codes because that is the supplied style. Modern Mythic also supports MiniMessage (`<aqua>`, `<gradient:...>`). Pick one per pack:

- **Legacy `&`**: shorter, familiar, works in most fields; escape apostrophes/colons with `<&sq>`/`<&co>`.
- **MiniMessage**: richer gradients/click/hover; more verbose; verify the target field parses it.

Do not mix `&b` and `<aqua>` on the same item unless you have tested the parser. Do not use a raw `&` in a MiniMessage string; it is a literal.

#### A.1.14 Dynamic values

If the item’s lore shows a live value (e.g., “Current charges: 3”), use a dynamic lore/placeholder mechanism, not a hard-coded line. The static line is the base contract; the dynamic line is a live overlay. Test the item after a reload; a stale dynamic line is worse than no line.

#### A.1.15 Width and truncation

A long ability name can push the cooldown off-screen. Test the tooltip at GUI scale 1/2/3 and with a narrow window. Keep the header under ~45 visible characters; move the cooldown to the type line if needed. A truncated cooldown looks like a bug.

#### A.1.16 Accessibility

- Do not use color alone to distinguish damage types; include a word (`Fire`, `Sonic`, `Void`).
- Keep contrast readable for `&8&o` flavor text; dark gray on a dark tooltip is hard to read.
- Avoid flashing glyphs; the client renders them statically.
- Provide a text description of any symbol-based mechanic.

#### A.1.17 Localization

If the server supports multiple languages, keep the item ID and the numeric values language-independent; localize only the display/lore strings. Do not translate the `&` codes or the `<&sq>` escapes. A translated lore line that changes the number is a balance bug.

#### A.1.18 Validation

A simple lore validator should check:

- `Display` exists and is not duplicated as the first lore line.
- Every ability header has a type line and a description.
- Every `&` code is followed by a valid code character.
- Every `%`/`x` number is plausible and matches the configured skill.
- No raw `%placeholder%` is left unresolved in a static line.
- No line exceeds the client’s readable width at scale 2.

#### A.1.19 Anti-patterns

- Name in `Display` and again in `Lore`.
- `&7Relic` used as the Minecraft `Type:` field.
- A stat line that does not match the actual attribute/stat.
- A cooldown shown as `16` with no `s`, or `0s` for no cooldown.
- A `SWING` label on an on-hit summon.
- A description that promises a 250% blast but the skill deals flat 2.5 damage.
- A flavor line longer than the description.

#### A.1.20 Checklist

Display; type; blank; stats; blank; ability header; type; blank; description; blank; ability header; type; blank; description; blank; flavor. Every number matches the implementation. Every trigger label matches the actual trigger. Every cooldown/charge is displayable. Test at three GUI scales.

---

### A.2 — Correct Mythic implementation grammar

The supplied appendix mixed a **display contract** with **pseudo-YAML**. The following table converts the common patterns to standard MythicMobs syntax. The exact build may vary; test each.

#### A.2.1 The translation table

| Supplied pattern | Why it fails or misleads | Correct pattern |
|---|---|---|
| `Skills: - onSwing: - skill:SonicPulse` | `onSwing:` is not a mapping key in a skill list; `skill:SonicPulse` is not a meta mechanic | `- skill{s=SonicPulse} @self ~onSwing` |
| `Skills: - onUse: - skill:SonicScream` | same | `- skill{s=SonicScream} @self ~onUse` |
| `repeat{times=4;interval=20}:` + nested list | `repeat` is a universal attribute on a mechanic, not a block-style meta mechanic | `- damage{...;repeat=4;repeatInterval=20} @target` or a named metaskill loop |
| `damage{amount=1.5}` for “150%” | `damage` is flat damage; 1.5 is 0.75 hearts, not 150% | `- damage{a=<caster.damage> * 1.5} @target` |
| `Attributes: AttackDamage: 8` | Missing slot; wrong key casing/operation | `Attributes: MainHand: ATTACK_DAMAGE: 8 ADD` |
| `AttackSpeed: 0.4` for “×40%” | Flat 0.4 is not a 40% multiplier; base attack speed is ~4.0 | `ATTACK_SPEED: 0.4 MULTIPLY_BASE` (or `ADD 0.64` on a 1.6 base) |
| `sound{s=ENTITY_WARDEN_SONIC_BOOM}` | Bukkit sound keys are lowercase/namespaced | `sound{s=entity.warden.sonic_boom}` |
| `charges: 3` on an item | No native item-charge field | A variable (`caster.dodge_charges`), an aura with charges, or IonTech Spell Casting Handler |
| `dodge.active=true` checked by a global `onDamaged` | Item skills are local; there is no global item `onDamaged` across all items | An aura with an `OnDamaged` component, or a plugin listener |
| `@Target{r=3;front=false}` | `@Target` is a single-entity targeter; `front` is not a standard attribute | `fieldofview` condition or a plugin-side angle check |
| `setblock` | Valid alias for `setblocktype`, but it does not restore the block | `setblock` + a delayed restore, `BlockMask`/`BlockUnmask`, or a plugin |
| `onLand` | Not a generic trigger; projectiles use `onHitBlock`/`onEnd` | Projectile `onHitBlock`/`onEnd`, or a summoned mob’s `~onDeath`/timer |
| `summon 20` | Not a mechanic call | `summon{type=EnlightenedSkull;amount=20;radius=5}` |
| `onHit` as a nested key | Not a generic item trigger | `~onAttack` for melee hits, or a projectile’s `onHit` |
| `skill{s=spell_cast;...}` | `spell_cast` is not a built-in Mythic mechanic; it is an IonTech module name | Call the installed IonTech module, or use a metaskill + variable for cooldowns/charges |

#### A.2.2 Percentage damage: choose the right mechanic

Mythic has several “damage” concepts. They are not interchangeable:

- `damage{a=N}`: flat damage `N`.
- `PercentDamage`: a percentage of the **target’s health**.
- `BaseDamage`: a percentage of the **caster’s damage stat** (mainly for mobs).
- `damage{a=<caster.damage> * 1.5}`: 150% of the caster’s `ATTACK_DAMAGE` attribute, using a math expression (premium-aware in current builds).
- A custom `DAMAGE_MODIFIER` stat: transforms an incoming damage event with a formula.

For a player weapon’s “150% Damage”, use `<caster.damage> * 1.5` (or a custom `ATTACK_DAMAGE` stat). Do not use `PercentDamage`; that would deal 150% of the boss’s health.

#### A.2.3 Multi-hit: repeat and immunity

A multi-hit skill has three independent questions:

1. **How many hits?** `repeat=N`.
2. **How far apart?** `repeatInterval=T` ticks.
3. **Does each hit bypass immunity ticks?** `preventImmunity=true` or `SetNoDamageTicks`.

`repeat` is a universal attribute. With a non-zero interval, `repeat=N` often means “initial execution + N repetitions” (N+1 total); with `repeatInterval=0`, it can become “N executions”. Test the off-by-one in your build. A practical 8-hit pattern:

```yaml
- damage{a=<caster.damage> * 0.40;
         repeat=8;
         repeatInterval=1;
         preventImmunity=true;
         element=SONIC} @EntitiesInRadius{r=4;target=players,mythic}
```

This is 8–9 hits depending on the build; start with `repeat=7` if you need exactly 8 and verify. Do not use `repeatInterval=0` for a visual multi-hit unless you want all hits in one tick; it can look like a single damage spike.

#### A.2.4 Cooldowns versus charges

A cooldown is time-based eligibility; a charge is a stored use. They can coexist, but they are not the same:

- Metaskill `Cooldown: 16` = 16 seconds per caster.
- A variable `caster.charges` + a timer = stored uses.
- An aura with `charges=3` + `auraremove{stacks=1}` = stored uses on the entity.
- IonTech Spell Casting Handler = a ready-made cooldown/charge handler.

Do not put `charges=3` on an item and expect Mythic to enforce it. There is no native item-charge field in the documented item schema.

#### A.2.5 Backstab: angle, not a targeter flag

“From behind” is a geometric relationship between the attacker’s position and the target’s facing. A targeter selects entities; it does not know “behind” unless it evaluates an angle. Options:

- A custom condition (`backstab`) that computes the dot product of the target’s look vector and the vector from the target to the attacker; if the attacker is behind, the dot product is negative.
- A `fieldofview`/`fovoffset` approximation, with the caveat that it checks the caster’s view, not the target’s back.
- A plugin listener that cancels/boosts the damage event after the angle check.

Do not ship `@Target{front=false}`; it is not a documented attribute.

#### A.2.6 Dodge immunity: aura or listener

A 0.5s damage immunity can be:

- An aura with an `OnDamaged` component that sets `cancelEvent=true` (verify the exact component attributes).
- A `DAMAGE_MODIFIER` stat/aura with a 100% reduction for 10 ticks.
- A plugin listener that cancels `EntityDamageEvent` while the session is active.

A variable flag alone does not cancel damage; something must read the flag in the damage event. Use an aura component or a listener.

#### A.2.7 Summons and projectiles

- `summon{type=EnlightenedSkull;amount=20;radius=5}` summons 20 Mythic mobs in a radius.
- `projectile{bulletType=MOB;mob=MagmaBlob;...}` fires a mob as a projectile.
- A summoned mob can have `~onSpawn`, `~onTimer`, `~onDeath` skills; use those for “arm, launch, explode”.
- There is no generic `onLand` trigger. Use a projectile’s `onHitBlock`/`onEnd`, or a mob’s `~onDeath`/timer.

#### A.2.8 Temporary blocks and pools

`setblock` is a valid alias for `setblocktype`. It changes one block and does not restore it. For a temporary lava/magma pool:

1. Snapshot the original block (a variable or a plugin registry).
2. `setblock{m=MAGMA_BLOCK;physics=false}` at the location.
3. Run a repeating damage/ignite aura for the duration.
4. Restore the original block with `setblock` after N ticks.
5. On server restart, restore any pools still marked active.

A `BlockMask`/`BlockUnmask` pair is a cleaner temporary visual if it fits the build. A plugin is the reliable option for multi-block pools and restart safety.

#### A.2.9 Sound keys

Use the namespaced lowercase key: `entity.warden.sonic_boom`, `block.glass.break`, `entity.wither.spawn`. `ENTITY_WARDEN_SONIC_BOOM` is an enum-like label, not a Bukkit sound key. Test the sound on a clean client; a missing key is silent.

#### A.2.10 Attribute operations

`ATTACK_DAMAGE: 8 ADD` adds 8 to the base. `ATTACK_SPEED: 0.4 MULTIPLY_BASE` adds 40% of the base attack speed (for a 1.6 base, +0.64). `MULTIPLY` is a different compounding operation. Do not write `AttackSpeed: 0.4` and expect a percentage.

#### A.2.11 Item skill line placement

The trigger belongs on the item’s skill line, not inside a metaskill:

```yaml
Skills:
  - skill{s=Terroriser_SonicPulse} @self ~onSwing
  - skill{s=Terroriser_SonicScream} @self ~onUse
```

A trigger inside a metaskill is ignored or falls back to the default. Use `~onAttack` for a landed hit, `~onSwing` for an air swing, `~onUse` for right-click, `~onDamaged` for taking damage.

#### A.2.12 Parameters are a contract

A reusable module is only reusable if its parameters are documented and validated. For example:

```yaml
MultiHit:
  Skills:
    - damage{a=<caster.damage> * <skill.damage_per_hit>;
             repeat=<skill.hits>;
             repeatInterval=1;
             preventImmunity=true} @target
```

Call it with `skill{s=MultiHit;hits=8;damage_per_hit=0.40}`. If `hits` is missing, the expression fails; add a default or a guard. Do not use reserved parameter names (`skill`, `s`, `cooldown`, `delay`, `repeat`, `power`, etc.).

#### A.2.13 The “module first” rule

Before writing a new item, check whether the behavior already exists as a module:

- Multi-hit → `MultiHit` / IonTech Damage Core.
- Percentage damage → IonTech Damage Core.
- Cooldown/charges → IonTech Spell Casting Handler.
- Buff/debuff → IonTech Modifier Handler.
- Backstab → Hit Evaluation / a custom condition.
- Dodge → Modifier Handler / a plugin listener.
- VFX → Particle Spiral/Shockwave.

If you copy the same 20 lines into five items, you have created five future bugs.

#### A.2.14 Validation

Test the corrected syntax on the target build:

1. Does the item load with the expected attributes?
2. Does the trigger fire on the intended action?
3. Does the damage match the lore percentage?
4. Does the cooldown/charge enforce correctly after a relog?
5. Does the summon/projectile clean up?
6. Does the sound key resolve?
7. Does the temporary block restore after a restart?

#### A.2.15 Translation checklist

Every supplied pattern is either converted or explicitly rejected. No `onSwing:` mapping, no `skill:Name`, no `repeat{}` block, no flat `damage{amount=1.5}` for a percentage, no uppercase sound key, no `charges` on the item, no `front=false`, no `onLand`, no `setblock` without restore.

---

### A.3 — The Terroriser

#### A.3.1 Role

A Divine relic built around sonic pressure: a fast air-slash that hits a small area, and a channeled scream that ramps into a blast. It is a mobile skirmisher weapon, not a single-target boss killer.

#### A.3.2 Reference stat block

| Stat | Display | Implementation |
|---|---|---|
| Attack Damage | `+8` | `ATTACK_DAMAGE: 8 ADD` |
| Attack Speed | `×40%` | `ATTACK_SPEED: 0.4 MULTIPLY_BASE` (if +40%) |

Clarify the `×40%` semantics before shipping. If it means “40% of base” (a slowdown), use a `SETTER`/different operation; if it means “+40%”, use `MULTIPLY_BASE 0.4`. The two produce very different items.

#### A.3.3 Sonic Pulse

- Trigger: `~onSwing`.
- Type: `[ ATTACK ]`.
- Cooldown: none in the supplied spec; see the balance warning.
- Effect: 8 hits of 40% attack damage in a small radius.
- Counterplay: melee range; the player must be next to the target.

Corrected implementation:

```yaml
Terroriser_SonicPulse:
  Skills:
    - damage{a=<caster.damage> * 0.40;
             repeat=8;
             repeatInterval=1;
             preventImmunity=true;
             element=SONIC} @EntitiesInRadius{r=4;target=players,mythic}
    - particle{p=SONIC_BOOM;a=1} @self
    - sound{s=entity.warden.sonic_boom;v=1;p=1.4} @self
```

This is 8–9 hits depending on the build. If you need exactly 8, use `repeat=7` and test. The `element=SONIC` tag is custom; define it in your damage taxonomy or use `MAGIC`.

#### A.3.4 Sonic Scream

- Trigger: `~onUse`.
- Type: `[ POWER ABILITY ]`.
- Cooldown: 16s.
- Effect: 150% per second for 3–4 seconds, then a 250% blast in a 10-block radius.
- Counterplay: the damage-over-time is centered on the caster; kiting/interrupting the channel reduces the total.

Corrected implementation:

```yaml
Terroriser_SonicScream:
  Cooldown: 16
  Skills:
    - sound{s=entity.warden.sonic_boom;v=2;p=0.8} @self
    - damage{a=<caster.damage> * 1.50;
             repeat=3;
             repeatInterval=20;
             element=SONIC} @EntitiesInRadius{r=8;target=players,mythic}
    - delay 65
    - damage{a=<caster.damage> * 2.50;
             element=SONIC;
             ignoreArmor=true} @EntitiesInRadius{r=10;target=players,mythic}
    - particle{p=SONIC_BOOM;a=3} @self
```

The `delay 65` after a repeated mechanic is queue-sensitive; test whether it waits for the repeat to finish or runs concurrently. If it is concurrent, use a separate metaskill with a `delay` and call it after the DoT.

#### A.3.5 Balance warning

8×40% = 320% per swing with no cooldown is likely the strongest item in the family. At ×40% attack speed, it will out-damage every single-target weapon and clear packs instantly. Options:

- Lower each hit to 8×15% (120% total) and keep no cooldown.
- Keep 8×40% but add a 1s internal cooldown (ICD) per target.
- Make the pulse single-target (a line/cone) and keep the scream as the AoE.
- Add a resource cost (mana/charge) so it is not free.

Do not ship “no cooldown + 320% AoE” without a playtest; it is a balance bug waiting to happen.

#### A.3.6 Lore block

```yaml
Display: '&bThe Terroriser'
Lore:
  - '&7Relic'
  - ''
  - '&c❁ +8 Attack Damage'
  - '&e⚔ ×40% Attack Speed'
  - ''
  - '&9SWING >> &bSonic Pulse'
  - '&7  └ [ ATTACK ]'
  - ''
  - '&7Shatter the surrounding air with'
  - '&7echoes of the deep, dealing &b8x40%'
  - '&7Damage.'
  - ''
  - '&9USE >> &bSonic Scream &a16s'
  - '&7  └ [ POWER ABILITY ]'
  - ''
  - '&7Unleash a terrifying scream, dealing'
  - '&b150% &7Damage per second. Finishes with'
  - '&7a sonic blast that inflicts &b250%'
  - '&7Damage.'
  - ''
  - '&8&oThe Ancient City still mourns what it'
  - '&8&oused to be...'
```

#### A.3.7 Tests

- Swing with no target: does the pulse still fire? Should it?
- Swing in a pack: 8 hits per target, no double-dip.
- Use at 16s/15.9s/16.1s: cooldown boundary.
- DoT + blast on a moving target: does the blast miss?
- Relog during cooldown: is the cooldown persisted?
- Reload/restart: no orphaned particles/sounds.
- Two players: friendly fire?

---

### A.4 — Nether Star Greatsword

#### A.4.1 Role

A Legendary two-handed sword that trades speed for reach/pressure: a cleaving moveset that summons seeking skulls, and a storm that fills the arena with delayed explosives.

#### A.4.2 Reference stat block

| Stat | Display | Implementation |
|---|---|---|
| Attack Damage | `+10` | `ATTACK_DAMAGE: 10 ADD` |
| Attack Speed | `×30%` | `ATTACK_SPEED: 0.3 MULTIPLY_BASE` (if +30%) |

#### A.4.3 Cleaving Light

- Trigger: `~onAttack` (requires a landed hit).
- Type: `[ ATTACK MOVESET ]`.
- Cooldown: none.
- Effect: 100% damage; hits summon an Enlightened Skull.
- Counterplay: the skull is a slow seeker; move behind cover or kill it.

Corrected implementation:

```yaml
NSG_CleavingLight:
  Skills:
    - damage{a=<caster.damage>;element=HOLY} @target
    - summon{type=EnlightenedSkull;amount=1;radius=1;
             } @target
```

#### A.4.4 The Enlightened Skull

Do not use `WITHER_SKULL` as a living mob unless your build supports it as a summonable entity. A safe design is a `WITHER_SKELETON` with a player-head/model, `NoAI`, `Silent`, and a short lifetime:

```yaml
EnlightenedSkull:
  Type: WITHER_SKELETON
  Display: '&eEnlightened Skull'
  Health: 4
  Options:
    NoAI: true
    Silent: true
    Despawn: NEVER
    Invisible: true
  Equipment:
    - PLAYER_HEAD{name="Enlightened Skull"} HEAD
  Skills:
    - skill{s=EnlightenedSkull_Arm} @NearestPlayer{r=30} ~onSpawn
    - skill{s=EnlightenedSkull_Explode} @self ~onTimer:60
```

`PLAYER_HEAD{name=...}` is an inline item; for a real texture, use `skullTexture`/`skullOwner`. A ModelEngine model is a better visual if available.

#### A.4.5 Wither Storm

- Trigger: `~onUse`.
- Type: `[ POWER ABILITY ]`.
- Cooldown: 16s.
- Effect: 8×25% damage in a pillar, then 20 skulls that arm and explode for 20% + Wither.
- Counterplay: the skulls are delayed; move out of the landing zone or kill them.

Corrected implementation:

```yaml
NSG_WitherStorm:
  Cooldown: 16
  Skills:
    - damage{a=<caster.damage> * 0.25;
             repeat=8;
             repeatInterval=2;
             element=HOLY} @EntitiesInRadius{r=5;target=players,mythic}
    - summon{type=EnlightenedSkull;amount=20;radius=5;
             yvelocity=0.3;
             } @self
    - particle{p=END_ROD;a=80;hs=0.5;vs=2} @self
    - sound{s=entity.wither.spawn;v=1;p=0.8} @self
```

`summon` supports `amount`, `radius`, `velocity`, `yvelocity`, and `onSummon`; use them instead of 20 separate lines.

#### A.4.6 Skull arming and explosion

```yaml
EnlightenedSkull_Arm:
  Skills:
    - setvariable{var=skill.skull_target;type=STRING;val=<target.uuid>} @self
    - delay 20
    - velocity{v=1.2;y=0.2} @target
    - delay 20
    - skill{s=EnlightenedSkull_Explode} @self

EnlightenedSkull_Explode:
  Skills:
    - damage{a=<caster.damage> * 0.20;element=HOLY} @EntitiesInRadius{r=3;target=players,mythic}
    - potion{type=WITHER;d=100;l=1} @EntitiesInRadius{r=3;target=players}
    - particle{p=EXPLOSION_EMITTER;a=1} @self
    - remove @self
```

The `setvariable`/`@target` context in a summoned mob is version-sensitive; simpler: give the skull a `~onSpawn` skill with `@NearestPlayer` and a `delay`, then `velocity` toward that player. If the target moves, the skull may miss; that is acceptable counterplay. Do not use a global variable for the target; each skull needs its own target.

#### A.4.7 Balance warning

8×25% = 200% plus 20×20% = 400% potential is a 600% burst if all skulls connect. Cap the total:

- Only 5 skulls can hit the same target (a `limit`/per-target aura).
- Each skull deals 10% to players, 20% to mobs.
- The skulls have a 1.5s arm time and a visible trail.
- The 8×25% pillar has a 2-tick interval; it is a channel, not an instant.

#### A.4.8 Lore block

```yaml
Display: '&6Nether Star Greatsword'
Lore:
  - '&7Sword'
  - ''
  - '&c❁ +10 Attack Damage'
  - '&e⚔ ×30% Attack Speed'
  - ''
  - '&9SWING >> &bCleaving Light'
  - '&7  └ [ ATTACK MOVESET ]'
  - ''
  - '&7Perform a series of attacks for'
  - '&b100% &7Damage. Hits summon'
  - '&eEnlightened Skulls&7.'
  - ''
  - '&9USE >> &bWither Storm &a16s'
  - '&7  └ [ POWER ABILITY ]'
  - ''
  - '&7Unleash a pillar of light for'
  - '&b8x25% &7Damage and call forth'
  - '&e20 Enlightened Skulls&7.'
  - '&7They launch after a short delay and'
  - '&7explode, dealing &b20% &7Damage and'
  - '&7inflicting &8Wither&7.'
  - ''
  - '&8&oA star fell. Something answered.'
```

#### A.4.9 Tests

- `~onAttack` only on a landed hit; no skull on air swing.
- 20 skulls: do they stack? Add `radius` and `yvelocity`.
- A skull with no target: does it despawn cleanly?
- A skull that hits a block: does it explode or vanish?
- The 8×25% pillar: 8 hits, not 9, and not one tick.
- Relog/restart: no orphaned skulls.
- Party/friendly fire: the skulls should not hit allies unless intended.

---

### A.5 — Dodge Dagger

#### A.5.1 Role

A Rare mobility knife: a backstab burst and a short dash with damage immunity. It rewards positioning and timing, not face-tanking.

#### A.5.2 Reference stat block

| Stat | Display | Implementation |
|---|---|---|
| Attack Damage | `+6` | `ATTACK_DAMAGE: 6 ADD` |
| Attack Speed | `×40%` | `ATTACK_SPEED: 0.4 MULTIPLY_BASE` (if +40%) |

#### A.5.3 Backstab

- Trigger: `~onAttack`.
- Type: `[ ATTACK ]`.
- Cooldown: 13s.
- Effect: 300% damage if the attacker is behind the target.
- Counterplay: face the attacker; the backstab does not trigger from the front.

Corrected implementation (custom condition):

```yaml
DodgeDagger_Backstab:
  Cooldown: 13
  Conditions:
    - backstab{angle=90} true
  Skills:
    - damage{a=<caster.damage> * 3.00;element=PHYSICAL} @target
    - sound{s=entity.player.attack.crit;v=1;p=1.2} @target
```

`backstab` is a **project-authored custom condition**, not a built-in. It computes the angle between the target’s facing and the vector from the target to the attacker. If you do not want a custom condition, use a plugin listener or a `fieldofview` approximation; do not use `@Target{front=false}`.

#### A.5.4 Quick Dodge

- Trigger: `~onUse`.
- Type: `[ DEFENSE ABILITY ]`.
- Cooldown: 15s per charge; 3 charges.
- Effect: a 3–5 block dash in the movement direction; 0.5s damage immunity.
- Counterplay: the dash is short; a chase/CC can punish the recovery.

Corrected implementation (variable charges + aura immunity):

```yaml
DodgeDagger_QuickDodge:
  Cooldown: 1
  Conditions:
    - variableInRange{var=caster.dodge_charges;value=1to3} true
  Skills:
    - variablesubtract{var=caster.dodge_charges;amount=1} @self
    - directionalvelocity{v=1.2;y=0.2} @self
    - aura{auraName=DodgeImmunity;duration=10;
        components=[
          - ondamaged{cancelEvent=true}
        ]} @self
    - sound{s=entity.ender_dragon.flap;v=1;p=1.4} @self
```

`directionalvelocity` is a real mechanic; the exact attributes depend on the build. A safe dash still needs a collision check; a plugin-side `dashSafe` is more reliable than a raw velocity. `cancelEvent=true` is an aura `OnDamaged` component attribute; verify the exact casing in your build.

Charge recharge:

```yaml
DodgeDagger_Recharge:
  Skills:
    - variableadd{var=caster.dodge_charges;amount=1} @self
    - variablemath{var=caster.dodge_charges;equation="min(<caster.var.dodge_charges>,3)"} @self
```

Call `DodgeDagger_Recharge` from a `~onTimer:300` on the item, or from a plugin task while the item is equipped. Item timers only run while the item is held/equipped; test the unequip path.

#### A.5.5 The immunity trap

A variable `dodge.active=true` does **not** cancel damage. Something must read it in the damage event. Use an aura with an `OnDamaged` component (`cancelEvent=true`), a `DAMAGE_MODIFIER` with `v=1`, or a plugin listener. The aura is the cleanest pure-YAML option; the listener is the most reliable.

#### A.5.6 Balance

- 300% backstab every 13s is a burst tool; it should not also be the best sustained DPS.
- 3 dash charges with 0.5s immunity is strong; add a 1s recovery where the player cannot dash again.
- The dash should not go through walls; a safe-destination check is mandatory.
- Do not let the immunity cancel a domain’s sure-hit; domain damage should bypass or consume the immunity.

#### A.5.7 Lore block

```yaml
Display: '&9Dodge Dagger'
Lore:
  - '&7Knife'
  - ''
  - '&c❁ +6 Attack Damage'
  - '&e⚔ ×40% Attack Speed'
  - ''
  - '&9SWING >> &bBackstab &a13s'
  - '&7  └ [ ATTACK ]'
  - ''
  - '&7Attacks from behind deal &b300%'
  - '&7Damage every &a13s&7.'
  - ''
  - '&9USE >> &bQuick Dodge &a3 Charges &7, 15s'
  - '&7  └ [ DEFENSE ABILITY ]'
  - ''
  - '&7Perform a quick dodge towards your'
  - '&7current movement direction. Dodging'
  - '&7negates damage taken.'
  - ''
  - '&8&oStep lightly. The grave is patient.'
```

#### A.5.8 Tests

- Front attack: no 300%; back attack: 300%.
- Angle at exactly 90°: define inclusive/exclusive.
- Dash into a wall/void: no clip, no fall damage.
- Immunity at 0.4s/0.6s: does a hit land?
- Charge at 0/1/3: cannot use at 0; refills to max 3.
- Relog: charges persisted? Cooldown persisted?
- Domain sure-hit: does immunity cancel it? It should not.

---

### A.6 — Netherite Crucible

#### A.6.1 Role

A Legendary relic hammer/axe: slow, heavy hits, a one-in-three magma lob, and a molten slam that creates temporary hazard pools.

#### A.6.2 Reference stat block

| Stat | Display | Implementation |
|---|---|---|
| Attack Damage | `+8` | `ATTACK_DAMAGE: 8 ADD` |
| Attack Speed | `×25%` | `ATTACK_SPEED: 0.25 MULTIPLY_BASE` (if +25%) |

#### A.6.3 Crucible Swing

- Trigger: `~onAttack`.
- Type: `[ ATTACK MOVESET ]`.
- Cooldown: none.
- Effect: 100% damage; 33% chance to lob a Magma Blob.
- Counterplay: the blob is slow and visible; move out of the landing zone.

Corrected implementation:

```yaml
NC_CrucibleSwing:
  Skills:
    - damage{a=<caster.damage>;element=FIRE} @target
    - skill{s=NC_MagmaBlob} @target 0.33
```

The trailing `0.33` is the skill-line chance; it is evaluated per execution. A `chance{chance=0.33}` condition is equivalent; use one, not both.

#### A.6.4 Magma Blob

```yaml
NC_MagmaBlob:
  Skills:
    - summon{type=MagmaBlob;amount=1;radius=1;
             velocity=0.8;yvelocity=0.4;
             onSummon=MagmaBlob_Arm} @target
```

A `MagmaBlob` mob can be a small `MAGMA_CUBE` with `NoAI`, a fire trail, and a `~onDeath`/timer that creates a pool. Do not use a raw `setblock` on every tick; use a temporary block + a timed restore.

#### A.6.5 Molten Crush

- Trigger: `~onUse`.
- Type: `[ POWER ABILITY ]`.
- Cooldown: 16s.
- Effect: 250% damage in a 4-block radius; 5–10 Magma Blobs; each leaves a 5–8s molten pool that ignites/damages.
- Counterplay: the slam has a wind-up; the pools are stationary.

Corrected implementation:

```yaml
NC_MoltenCrush:
  Cooldown: 16
  Skills:
    - delay 10
    - damage{a=<caster.damage> * 2.50;element=FIRE} @EntitiesInRadius{r=4;target=players,mythic}
    - summon{type=MagmaBlob;amount=8;radius=3;
             yvelocity=0.5;
             onSummon=MagmaBlob_Arm} @self
    - particle{p=LAVA;a=80;hs=0.5;vs=0.5} @self
    - sound{s=entity.generic.explode;v=1;p=0.8} @self
```

#### A.6.6 The molten pool

```yaml
MagmaBlob_Arm:
  Skills:
    - delay 20
    - skill{s=MagmaPool_Create} @self

MagmaPool_Create:
  Skills:
    - setblock{m=MAGMA_BLOCK;physics=false} @selflocation
    - totem{md=100;r=2;i=20;onHit=MagmaPool_Tick} @selflocation
    - delay 100
    - setblock{m=AIR;physics=false} @selflocation

MagmaPool_Tick:
  Skills:
    - damage{a=2;element=FIRE}
    - ignite{ticks=40}
```

`setblock` is valid (alias of `setblocktype`), but it does not restore the original block. Snapshot it first, or use a plugin/temporary-block service. Restoring to `AIR` can delete a player’s build; do not ship that without a region/permission guard.

#### A.6.7 Performance

- 8 blobs × a pool aura × a 20-tick tick = 8 damage scans per second. That is fine, but cap the number of pools per player/instance (e.g., 8).
- Do not use a global repeating task scanning all entities; use the pool aura’s `@EntitiesInRadius`.
- Remove the pool on death/despawn/restart; a pool that outlives its caster is a hazard leak.

#### A.6.8 Lore block

```yaml
Display: '&6Netherite Crucible'
Lore:
  - '&7Relic'
  - ''
  - '&c❁ +8 Attack Damage'
  - '&e⚔ ×25% Attack Speed'
  - ''
  - '&9SWING >> &bCrucible Swing'
  - '&7  └ [ ATTACK MOVESET ]'
  - ''
  - '&7Swing the Crucible for &b100% &7Damage.'
  - '&7Has a &b1/3 &7Chance to lob a'
  - '&6Magma Blob&7.'
  - ''
  - '&9USE >> &bMolten Crush &a16s'
  - '&7  └ [ POWER ABILITY ]'
  - ''
  - '&7Raise the Crucible, then slam it down'
  - '&7for &b250% &7Damage, launching a spray'
  - '&7of &6Magma Blobs &7into the air. They'
  - '&7leave behind pools of molten netherite,'
  - '&7igniting and damaging enemies within.'
  - ''
  - '&8&oThe forge did not cool. It waited.'
```

#### A.6.9 Tests

- 1/3 chance over 300 hits: ~100 procs.
- Blob lands on a slab/stairs/water: pool placement.
- Pool restore: original block preserved.
- Pool on a player block: no grief.
- 8 blobs: no stack, no duplicate pools.
- Death/despawn/restart: pools cleaned.
- Fire immunity: does the pool still damage? Define.

---

### A.7 — The Missing Scepter

#### A.7.1 Role

An Epic/Mythic staff: a rapid glitch projectile and a charged area corruption. It is a caster item, not a melee weapon.

#### A.7.2 Reference stat block

| Stat | Display | Implementation |
|---|---|---|
| Attack Damage | `+6` | `ATTACK_DAMAGE: 6 ADD` |
| Attack Speed | `×40%` | `ATTACK_SPEED: 0.4 MULTIPLY_BASE` (if +40%) |

#### A.7.3 Glitch

- Trigger: `~onSwing` (or `~onUse` if the staff should not melee).
- Type: `[ ATTACK ]`.
- Cooldown: 1s.
- Effect: a fast projectile with a glitch trail, 100% damage.
- Counterplay: the projectile is fast but noisy; strafe or block.

Corrected implementation:

```yaml
Scepter_Glitch:
  Cooldown: 1
  Skills:
    - projectile{bulletType=ITEM;material=ENDER_PEARL;
                 velocity=18;
                 accuracy=0.85;
                 horizontalNoise=3;
                 verticalNoise=2;
                 onTick=Scepter_Glitch_Tick;
                 onHit=Scepter_Glitch_Hit} @target

Scepter_Glitch_Tick:
  Skills:
    - particle{p=PORTAL;a=3;hs=0.2;vs=0.2} @origin

Scepter_Glitch_Hit:
  Skills:
    - damage{a=<caster.damage>;element=VOID}
    - sound{s=block.amethyst_block.break;v=1;p=0.6}
```

`projectile` attributes: `velocity`, `accuracy`, `horizontalNoise`, `verticalNoise`; verify the exact names in the build. The projectile’s `onHit` inherits the hit target; do not add a targeter that overrides it.

#### A.7.4 Corrupt

- Trigger: `~onUse`.
- Type: `[ POWER ABILITY ]`.
- Cooldown: 3 charges, 10s recharge.
- Effect: corrupt an area at the target location, 300% damage.
- Counterplay: the area is telegraphed; move out.

Corrected implementation (origin at the target location):

```yaml
Scepter_Corrupt:
  Cooldown: 1
  Conditions:
    - variableInRange{var=caster.corrupt_charges;value=1to3} true
  Skills:
    - variablesubtract{var=caster.corrupt_charges;amount=1} @self
    - damage{a=<caster.damage> * 3.00;
             element=VOID;
             origin=@TargetLocation} @EntitiesInRadius{r=4;target=players,mythic}
    - particle{p=SPELL_WITCH;a=60;hs=1;vs=0.5} @TargetLocation
    - sound{s=entity.wither.shoot;v=1;p=0.6} @self
```

A totem at a location pulses its `onHit` to entities in radius. The exact totem radius attribute may be `r`/`hRadius`; verify. If the totem does not accept a location target, use `@TargetLocation` with a `damage` at `@EntitiesInRadius` and an `origin` override.

Charge recharge:

```yaml
Scepter_Recharge:
  Skills:
    - variableadd{var=caster.corrupt_charges;amount=1} @self
    - variablemath{var=caster.corrupt_charges;equation="min(<caster.var.corrupt_charges>,3)"} @self
```

Call from `~onTimer:200` on the item (10s) or a plugin task. The 1s metaskill cooldown prevents double-click spam; the charges are the real limit. Do not also add a 10s metaskill cooldown unless you intend two gates.

#### A.7.5 Balance

- 3×300% area damage with a 10s recharge is a strong burst; the totem delay is the counterplay.
- The glitch projectile at 1s cooldown is a sustained DPS tool; it should not out-DPS a dedicated single-target weapon.
- The staff should have low defense/melee; it is a caster item.

#### A.7.6 Lore block

```yaml
Display: '&5The Missing Scepter'
Lore:
  - '&7Staff'
  - ''
  - '&c❁ +6 Attack Damage'
  - '&e⚔ ×40% Attack Speed'
  - ''
  - '&9SWING >> &bGlitch &a1s'
  - '&7  └ [ ATTACK ]'
  - ''
  - '&7Launch a contained glitch for'
  - '&b100% &7Damage.'
  - ''
  - '&9USE >> &bCorrupt &a3 Charges &7, 10s'
  - '&7  └ [ POWER ABILITY ]'
  - ''
  - '&7Corrupt an area, striking it for'
  - '&b300% &7Damage.'
  - ''
  - '&8&oIt was not lost. It was hidden.'
```

#### A.7.7 Tests

- Projectile hits a wall/entity: correct onHit/onEnd.
- 1s cooldown: no double-cast.
- Charges at 0/1/3: no use at 0; recharge to 3.
- Totem at a target location: correct radius, no double-hit.
- Relog: charges persisted? Cooldown?
- Area damage: friendly fire? Block protection?

---

### A.8 — Weeb Mything: verified patterns

#### A.8.1 What it is

A GitBook of MythicMobs/MythicCrucible/ModelEngine systems and ideas, aimed at users who already know Mythic and use Premium. It is not a plugin or a formal API; it is a pattern library.

#### A.8.2 The parameterized handler

The “Universal dmg animation” page is a **parameterized attack handler**, not a literal damage-number animation. It shows one `attack_handler` skill called with parameters:

```yaml
- skill{s=attack_handler;animation_name=atk;damage_amount=10;
         sound_effect=entity.illusioner.cast_spell;
         animation_time=15;skill_cooldow=50} ~onAttack
```

The handler uses `<skill.animation_name>`, `<skill.damage_amount>`, etc. This is the pattern to reuse for `MultiHit`, `SonicScream`, and any item family with per-item numbers. The supplied page’s `sound{s=sound_effect=...}` line is a typo; use `sound{s=<skill.sound_effect>}`.

#### A.8.3 Variable lists

The “Simple quest mob” page uses list variables for quests, items, quantities, and rewards, and one `Quests_Skill` to handle all interactions. The pattern:

- `common_quests: list/...`
- `common_quest_items: list/...`
- `common_quest_item_quantities: list/...`
- `common_quest_rewards: list/...`
- A random index selects a quest; `.get{index=...}` reads the other lists.

Use this for item families: a list of ability IDs, a list of cooldowns, a list of costs. It keeps the YAML compact. Do not use it for security-critical state; a list is content, not a transaction log.

#### A.8.4 Wave Altar

The Wave Altar page confirms `wave_difficulty` and `wave_difficulty_scale`, `max_waves`, `spawning_tokens`, rarity weights, and `wave_difficulty * WAVE_NUMBER * wave_difficulty_scale`. Use the same pattern for a horde arena: a token budget, a weighted rarity pool, and a per-wave difficulty multiplier. Keep the lists aligned; a missing entry shifts every later index.

#### A.8.5 Caveat: dialect

The Weeb snippets use a non-standard alias style (`skill{skill=...}`, `varadd{name=...}`, `message{message=...}`). Standard Mythic uses `skill{s=...}`, `variableadd{var=...}`, `message{m=...}`. Do not copy the snippets verbatim; translate them to the installed schema. The *patterns* are valuable; the exact keys are not a compatibility contract.

---

### A.9 — IonTech Modular Systems: verified modules

#### A.9.1 What it is

`I0nTech/IonTech-s-Modular-Systems` is a MythicMobs **YAML pack** of modular systems, licensed under the Unlicense. It is not a Java API. It uses skill parameters to nest modules. The README warns that documentation is sparse and that you should not call a modifier within a modifier (“you will nuke your server”).

#### A.9.2 Verified module table

| Module | What it does | Use in this item family |
|---|---|---|
| Weapon Movesets | Flowing combos integrated with vanilla hit types | Cleaving Light, Backstab |
| Click Comboes | Wynncraft-style LLL/RRR/SWAP+DROP casting | future combo items |
| Spell Cycling | Up to 9 skills on one item, cycle with right-click/shift-right-click | future scepter variants |
| Hit Evaluation | Checks CRIT/SPRINT/WEAK/etc. | Backstab, crit riders |
| Spell Casting Handler | Cooldowns, charges, cast VFX, stats/damage | Sonic Scream, Quick Dodge, Corrupt |
| Modifier Handler | Saves logic between skill trees; stacks buffs/debuffs | Dodge immunity, molten stance |
| Set Random ID | Unique damage instance IDs | 8-hit Sonic Pulse, 8-hit Wither Storm |
| Damage Core | Percentage-of-base damage, damage indicators | all “% Damage” abilities |
| Knockback Core | Deterministic/directional knockback | Sonic Scream blast, Molten Crush |
| Melee Core | Simulates vanilla melee 1:1 | Cleaving Light base hit |
| Advanced Slashes | Accurate slash VFX/hitboxes | Cleaving Light moveset |
| Projectile Skills | Arcing spreads, radial barrages, piercing | Glitch, Magma Blob |
| Custom Stuns | Blocks Spell Handler casts/channels | control variants |
| Vector Mechanics | Distance/direction/velocity helpers | Backstab, dash |
| Particle Spiral / Shockwave | VFX handlers | Sonic Scream, Corrupt |
| Custom Healing | Heal-over-time with interrupt threshold | future sustain items |

#### A.9.3 The integration contract

Adopt these rules for every new item:

1. **Percentage damage** → call Damage Core, not a raw flat `damage`.
2. **Multi-hit** → pair Damage Core with Set Random ID so each hit is a separate instance.
3. **Cooldown/charges** → call Spell Casting Handler; do not invent a second charge system.
4. **Buff/debuff** → call Modifier Handler; do not nest a modifier inside itself.
5. **Backstab/hit type** → use Hit Evaluation/Weapon Movesets.
6. **Dodge/immunity** → Modifier Handler or a plugin listener; a variable alone does not cancel damage.
7. **VFX** → Particle Spiral/Shockwave; keep the hitbox and the visual in sync.
8. **Projectiles** → Projectile Skills; define a max hit count and a despawn.
9. **Knockback** → Knockback Core; define an origin/target location for direction.
10. **Melee base** → Melee Core if you need 1:1 vanilla behavior.

#### A.9.4 Caveat: module names are not stable API

The pack’s module names/parameters can change between commits. Read the pack’s README and demo skills before calling a module. Do not assume `spell_cast`, `damage_core`, or `set_random_id` is a built-in Mythic mechanic; they are pack-defined skills.

#### A.9.5 What not to do

- Do not copy the pack into your own pack without preserving the Unlicense notice/attribution.
- Do not call a modifier within a modifier; the README explicitly warns it can break the server.
- Do not use a module as a black box for a security-critical action (rewards, terminal completion); keep that state in a plugin.

---

### A.10 — Corrected YAML skeletons

#### A.10.1 The Terroriser

```yaml
TheTerroriser:
  Id: NETHERITE_SWORD
  Type: ITEM
  Display: '&bThe Terroriser'
  Lore:
    - '&7Relic'
    - ''
    - '&c❁ +8 Attack Damage'
    - '&e⚔ ×40% Attack Speed'
    - ''
    - '&9SWING >> &bSonic Pulse'
    - '&7  └ [ ATTACK ]'
    - ''
    - '&7Shatter the surrounding air with'
    - '&7echoes of the deep, dealing &b8x40%'
    - '&7Damage.'
    - ''
    - '&9USE >> &bSonic Scream &a16s'
    - '&7  └ [ POWER ABILITY ]'
    - ''
    - '&7Unleash a terrifying scream, dealing'
    - '&b150% &7Damage per second. Finishes with'
    - '&7a sonic blast that inflicts &b250%'
    - '&7Damage.'
    - ''
    - '&8&oThe Ancient City still mourns what it'
    - '&8&oused to be...'
  Attributes:
    MainHand:
      ATTACK_DAMAGE: 8 ADD
      ATTACK_SPEED: 0.4 MULTIPLY_BASE
  Skills:
    - skill{s=Terroriser_SonicPulse} @self ~onSwing
    - skill{s=Terroriser_SonicScream} @self ~onUse

Terroriser_SonicPulse:
  Skills:
    - damage{a=<caster.damage> * 0.40;
             repeat=8;
             repeatInterval=1;
             preventImmunity=true;
             element=SONIC} @EntitiesInRadius{r=4;target=players,mythic}
    - particle{p=SONIC_BOOM;a=1} @self
    - sound{s=entity.warden.sonic_boom;v=1;p=1.4} @self

Terroriser_SonicScream:
  Cooldown: 16
  Skills:
    - sound{s=entity.warden.sonic_boom;v=2;p=0.8} @self
    - damage{a=<caster.damage> * 1.50;
             repeat=3;
             repeatInterval=20;
             element=SONIC} @EntitiesInRadius{r=8;target=players,mythic}
    - delay 65
    - damage{a=<caster.damage> * 2.50;
             element=SONIC;
             ignoreArmor=true} @EntitiesInRadius{r=10;target=players,mythic}
```

#### A.10.2 Nether Star Greatsword

```yaml
NetherStarGreatsword:
  Id: NETHERITE_SWORD
  Type: ITEM
  Display: '&6Nether Star Greatsword'
  Lore:
    - '&7Sword'
    - ''
    - '&c❁ +10 Attack Damage'
    - '&e⚔ ×30% Attack Speed'
    - ''
    - '&9SWING >> &bCleaving Light'
    - '&7  └ [ ATTACK MOVESET ]'
    - ''
    - '&7Perform a series of attacks for'
    - '&b100% &7Damage. Hits summon'
    - '&eEnlightened Skulls&7.'
    - ''
    - '&9USE >> &bWither Storm &a16s'
    - '&7  └ [ POWER ABILITY ]'
    - ''
    - '&7Unleash a pillar of light for'
    - '&b8x25% &7Damage and call forth'
    - '&e20 Enlightened Skulls&7.'
    - '&7They launch after a short delay and'
    - '&7explode, dealing &b20% &7Damage and'
    - '&7inflicting &8Wither&7.'
    - ''
    - '&8&oA star fell. Something answered.'
  Attributes:
    MainHand:
      ATTACK_DAMAGE: 10 ADD
      ATTACK_SPEED: 0.3 MULTIPLY_BASE
  Skills:
    - skill{s=NSG_CleavingLight} @self ~onAttack
    - skill{s=NSG_WitherStorm} @self ~onUse

NSG_CleavingLight:
  Skills:
    - damage{a=<caster.damage>;element=HOLY} @target
    - summon{type=EnlightenedSkull;amount=1;radius=1;
             } @target

NSG_WitherStorm:
  Cooldown: 16
  Skills:
    - damage{a=<caster.damage> * 0.25;
             repeat=8;
             repeatInterval=2;
             element=HOLY} @EntitiesInRadius{r=5;target=players,mythic}
    - summon{type=EnlightenedSkull;amount=20;radius=5;
             yvelocity=0.3;
             } @self
```

#### A.10.3 Dodge Dagger

```yaml
DodgeDagger:
  Id: IRON_SWORD
  Type: ITEM
  Display: '&9Dodge Dagger'
  Lore:
    - '&7Knife'
    - ''
    - '&c❁ +6 Attack Damage'
    - '&e⚔ ×40% Attack Speed'
    - ''
    - '&9SWING >> &bBackstab &a13s'
    - '&7  └ [ ATTACK ]'
    - ''
    - '&7Attacks from behind deal &b300%'
    - '&7Damage every &a13s&7.'
    - ''
    - '&9USE >> &bQuick Dodge &a3 Charges &7, 15s'
    - '&7  └ [ DEFENSE ABILITY ]'
    - ''
    - '&7Perform a quick dodge towards your'
    - '&7current movement direction. Dodging'
    - '&7negates damage taken.'
    - ''
    - '&8&oStep lightly. The grave is patient.'
  Attributes:
    MainHand:
      ATTACK_DAMAGE: 6 ADD
      ATTACK_SPEED: 0.4 MULTIPLY_BASE
  Skills:
    - skill{s=DodgeDagger_Backstab} @self ~onAttack
    - skill{s=DodgeDagger_QuickDodge} @self ~onUse

DodgeDagger_Backstab:
  Cooldown: 13
  Conditions:
    - backstab{angle=90} true
  Skills:
    - damage{a=<caster.damage> * 3.00;element=PHYSICAL} @target

DodgeDagger_QuickDodge:
  Cooldown: 1
  Conditions:
    - variableInRange{var=caster.dodge_charges;value=1to3} true
  Skills:
    - variablesubtract{var=caster.dodge_charges;amount=1} @self
    - directionalvelocity{v=1.2;y=0.2} @self
    - aura{auraName=DodgeImmunity;duration=10;
        components=[
          - ondamaged{cancelEvent=true}
        ]} @self
```

#### A.10.4 Netherite Crucible

```yaml
NetheriteCrucible:
  Id: NETHERITE_AXE
  Type: ITEM
  Display: '&6Netherite Crucible'
  Lore:
    - '&7Relic'
    - ''
    - '&c❁ +8 Attack Damage'
    - '&e⚔ ×25% Attack Speed'
    - ''
    - '&9SWING >> &bCrucible Swing'
    - '&7  └ [ ATTACK MOVESET ]'
    - ''
    - '&7Swing the Crucible for &b100% &7Damage.'
    - '&7Has a &b1/3 &7Chance to lob a'
    - '&6Magma Blob&7.'
    - ''
    - '&9USE >> &bMolten Crush &a16s'
    - '&7  └ [ POWER ABILITY ]'
    - ''
    - '&7Raise the Crucible, then slam it down'
    - '&7for &b250% &7Damage, launching a spray'
    - '&7of &6Magma Blobs &7into the air. They'
    - '&7leave behind pools of molten netherite,'
    - '&7igniting and damaging enemies within.'
    - ''
    - '&8&oThe forge did not cool. It waited.'
  Attributes:
    MainHand:
      ATTACK_DAMAGE: 8 ADD
      ATTACK_SPEED: 0.25 MULTIPLY_BASE
  Skills:
    - skill{s=NC_CrucibleSwing} @self ~onAttack
    - skill{s=NC_MoltenCrush} @self ~onUse

NC_CrucibleSwing:
  Skills:
    - damage{a=<caster.damage>;element=FIRE} @target
    - skill{s=NC_MagmaBlob} @target 0.33

NC_MagmaBlob:
  Skills:
    - summon{type=MagmaBlob;amount=1;radius=1;
             velocity=0.8;yvelocity=0.4;
             onSummon=MagmaBlob_Arm} @target

NC_MoltenCrush:
  Cooldown: 16
  Skills:
    - delay 10
    - damage{a=<caster.damage> * 2.50;element=FIRE} @EntitiesInRadius{r=4;target=players,mythic}
    - summon{type=MagmaBlob;amount=8;radius=3;
             yvelocity=0.5;
             onSummon=MagmaBlob_Arm} @self
```

#### A.10.5 The Missing Scepter

```yaml
TheMissingScepter:
  Id: BLAZE_ROD
  Type: ITEM
  Display: '&5The Missing Scepter'
  Lore:
    - '&7Staff'
    - ''
    - '&c❁ +6 Attack Damage'
    - '&e⚔ ×40% Attack Speed'
    - ''
    - '&9SWING >> &bGlitch &a1s'
    - '&7  └ [ ATTACK ]'
    - ''
    - '&7Launch a contained glitch for'
    - '&b100% &7Damage.'
    - ''
    - '&9USE >> &bCorrupt &a3 Charges &7, 10s'
    - '&7  └ [ POWER ABILITY ]'
    - ''
    - '&7Corrupt an area, striking it for'
    - '&b300% &7Damage.'
    - ''
    - '&8&oIt was not lost. It was hidden.'
  Attributes:
    MainHand:
      ATTACK_DAMAGE: 6 ADD
      ATTACK_SPEED: 0.4 MULTIPLY_BASE
  Skills:
    - skill{s=Scepter_Glitch} @self ~onSwing
    - skill{s=Scepter_Corrupt} @self ~onUse

Scepter_Glitch:
  Cooldown: 1
  Skills:
    - projectile{bulletType=ITEM;material=ENDER_PEARL;
                 velocity=18;
                 accuracy=0.85;
                 horizontalNoise=3;
                 verticalNoise=2;
                 onTick=Scepter_Glitch_Tick;
                 onHit=Scepter_Glitch_Hit} @target

Scepter_Corrupt:
  Cooldown: 1
  Conditions:
    - variableInRange{var=caster.corrupt_charges;value=1to3} true
  Skills:
    - variablesubtract{var=caster.corrupt_charges;amount=1} @self
    - damage{a=<caster.damage> * 3.00;
             element=VOID;
             origin=@TargetLocation} @EntitiesInRadius{r=4;target=players,mythic}
    - particle{p=SPELL_WITCH;a=60;hs=1;vs=0.5} @TargetLocation
```

---

### A.11 — Test and balance checklist

#### A.11.1 Syntax

- Every skill line has a trigger only on the item/mob, not inside the metaskill.
- Every meta call uses `skill{s=...}`, not `skill:...`.
- Every repeated mechanic uses `repeat`/`repeatInterval`, not a `repeat{}` block.
- Every percentage damage uses a math expression or Damage Core, not a flat `1.5`.
- Every attribute has a slot and an operation.
- Every sound key is lowercase/namespaced.
- Every temporary block has a restore path.

#### A.11.2 Combat

- The total burst matches the lore (8×40% = 320%, not 8×40 flat).
- Multi-hit respects immunity ticks or intentionally bypasses them.
- Cooldowns/charges survive relog/restart where intended.
- Friendly fire is defined.
- The item has a counterplay (range, cast time, charge, angle, line of sight).

#### A.11.3 Performance

- 20 skulls/projectiles do not all tick every tick.
- Pools use a bounded radius and a finite duration.
- No global player scan per tick.
- Particles/sounds are rate-limited.

#### A.11.4 Security

- The item identity is checked by PDC/Mythic type, not display name.
- Charges/cooldowns are server-side.
- A copied item cannot bypass the gate/charge.
- A client cannot set `dodge.active` or `charges`.

#### A.11.5 Balance

- 320% no-cooldown AoE is flagged; add an ICD or lower the per-hit.
- 600% burst (greatsword) is capped by hit count/target limit.
- 300% backstab is positional; it should not be the best sustained DPS.
- 3×300% scepter burst is charge-gated.
- The family has a clear role hierarchy: Terroriser (AoE), Greatsword (burst/summon), Dagger (mobility/backstab), Crucible (hazard/area), Scepter (ranged/control).

---

### A.12 — Source index

**Hypixel SkyBlock community wiki** — [Stats](https://hypixelskyblock.minecraft.wiki/w/Stats), [Hyperion](https://hypixelskyblock.minecraft.wiki/w/Hyperion), [Wither Impact](https://hypixelskyblock.minecraft.wiki/w/Wither_Impact), [Ragnarock](https://hypixelskyblock.minecraft.wiki/w/Ragnarock). Used for rarity/stat context and the existing item family; the five items in this supplement are original designs.

**Weeb Mything** — [Home](https://weeb.gitbook.io/weeb-mything), [Working on variable lists](https://weeb.gitbook.io/weeb-mything/systems/working-on-variable-lists..md), [Simple quest mob](https://weeb.gitbook.io/weeb-mything/systems/simple-quest-mob.md), [Universal dmg animation](https://weeb.gitbook.io/weeb-mything/guides-2.0/introduction-to-complex-systems/universal-dmg-animation..md).

**IonTech's Modular Systems** — [Repository](https://github.com/I0nTech/IonTech-s-Modular-Systems), [README](https://github.com/I0nTech/IonTech-s-Modular-Systems/blob/main/README.md). Unlicense; YAML pack, not a Java API.

**MythicMobs wiki** — [Items](https://wiki.mythiccraft.io/mythicmobs/Items/Items), [Item Attributes](https://wiki.mythiccraft.io/mythicmobs/Items/Attributes), [Damage](https://wiki.mythiccraft.io/mythicmobs/Skills/Mechanics/Damage), [Projectile](https://wiki.mythiccraft.io/mythicmobs/Skills/Mechanics/Projectile), [Summon](https://wiki.mythiccraft.io/mythicmobs/Skills/Mechanics/Summon), [Aura](https://wiki.mythiccraft.io/mythicmobs/Skills/Mechanics/Aura), [Repeat/universal attributes](https://wiki.mythiccraft.io/mythicmobs/Skills/Mechanics), [Chance condition](https://wiki.mythiccraft.io/mythicmobs/skills/conditions/chance), [SetBlockType](https://wiki.mythiccraft.io/mythicmobs/Skills/Mechanics/SetBlockType).

**Verification note:** Weeb’s snippets use a non-standard alias dialect; translate them before use. IonTech’s module names/parameters are pack-defined and can change.
