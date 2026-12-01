# MythicCraft Ecosystem & Advanced Ability Engineering Bible (`SKILLS.md`)

> **Scope:** Comprehensive technical reference covering **MythicMobs**, **MythicCrucible**, **MythicDungeons**, **ModelEngine 4**, third-party hook-ins, **Paper/Spigot Java API**, **Hypixel Skyblock F7 & Terminal Simulation**, and **Anime Ability Engineering (Projection Sorcery to Sukuna's Malevolent Shrine)**.

---

## 1. Ecosystem Overview & Directory Architecture

### 1.1 Core Plugins & Add-ons
The MythicCraft suite operates as a modular event-and-skill engine on Paper/Spigot 1.21+ (Java 21). **MythicMobs** provides the entity, skill, variable, stat, and spawning engine; **MythicCrucible** extends it to player-held items, custom blocks, furniture, augments, and resource packs; **MythicDungeons** provides instanced/procedural worlds and party state; **ModelEngine 4** handles Blockbench rigged models and animations.

### 1.2 MythicMobs Folder Structure
`plugins/MythicMobs/` contains `config.yml`, `stats.yml`, and typed subfolders: `Mobs/`, `Skills/`, `Items/`, `DropTables/`, `Spawners/`, `RandomSpawns/`, `Menus/`, `Dialogs/`, and `Packs/`. Any `.yml` file inside a subfolder (including nested subdirectories) is recursively loaded on `/mm reload`.

### 1.3 Pack-Based Modular Organization
For large RPG servers or anime ability packs, use `plugins/MythicMobs/Packs/<PackName>/`. Inside a Pack, mirror the root structure (`Mobs/`, `Skills/`, `Items/`, `DropTables/`, `stats.yml`). Packs allow drag-and-drop distribution and clean namespace separation.

### 1.4 MythicCrucible Directory Layout
Crucible shares `MythicMobs/Items/` for item definitions and adds `plugins/MythicCrucible/` for `config.yml`, `recipes/`, `furniture/`, `blocks/`, `sets/`, `augments/`, `workbenches/`, and `worldgen/`.

### 1.5 MythicDungeons Directory Layout
Dungeons live in `plugins/MythicDungeons/dungeons/<DungeonName>/`. Each dungeon folder contains `config.yml`, `functions.yml` (for Classic/Continuous/Persistent), `generation.yml` (for Procedural), and `rooms/` (YAML + `.schem`/structure files).

### 1.6 Load Order & Soft Dependencies
In custom Java plugins, declare `depend: [MythicMobs]` or `softdepend: [MythicMobs, MythicCrucible, MythicDungeons, ProtocolLib, PlaceholderAPI, ModelEngine]`. Note that `MythicDungeonsService` is registered at the very end of MythicDungeons' `onEnable()`.

### 1.7 Performance & Reload Hygiene
Never edit `Spawners/*.yml` while the server is running (MythicMobs caches spawner state in memory and overwrites files on shutdown/save). Use `/mm reload` for Mobs, Skills, Items, and DropTables; use `/md reload` for dungeon configs.

---

## 2. YAML Syntax, Parsing Engine & Validation Rules

### 2.1 Indentation & Whitespace Strictness
Use **2 spaces** per indentation level. Tabs (`\t`) cause immediate SnakeYAML parse failures. List items (`- `) must align cleanly under their parent key.

### 2.2 Internal Name Constraints
Top-level keys (e.g., `Malevolent_Shrine:`, `Hyperion_Sword:`) are **Internal Names**. They must be globally unique across all loaded files of that type and contain **no spaces** (use `PascalCase` or `snake_case`).

### 2.3 Quoting & Special Characters
Wrap values in double quotes `"..."` or single quotes `'...'` whenever they contain `: `, `#`, `{`, `}`, `<`, `>`, `&`, or `%`. Inside Mythic mechanic strings, escape inner quotes or alternate `'...'` and `"..."`.

### 2.4 Commenting Rules (Standard vs. Inline)
Standard YAML uses `# comment`. Inside **Inline Metaskills** (`skill{s=[ ... ]}`), `#` breaks the single-line parser—use `<#>` or `<&nm>` before a mechanic line to disable it safely.

### 2.5 Inline Condition Spacing Trap
When embedding conditions inside a targeter (`@PIR{r=10;conditions=[  - cond true ]}`), Mythic's parser requires **two spaces** after `[`, **two spaces** between multiple conditions, and **one space** before `]`. Missing spaces silently fail condition parsing.

### 2.6 Variable Naming Rules
Never use dots (`.`) inside a variable name (e.g., `cursed_energy` is valid; `cursed.energy` is invalid because `.` is the scope/map/list delimiter).

### 2.7 Trigger Placement Rule
`~onTrigger` clauses belong **exclusively** on Mob `Skills:`, Crucible Item `Skills:`, Block `Skills:`, or Furniture `Skills:`. Placing `~onTimer:20` inside a `Metaskill` in `Skills/` is a syntax error and will not fire.

### 2.8 Pre-Deployment Validation Checklist
1. Validate YAML syntax (no tabs, balanced quotes/braces).
2. Confirm every `@Targeter` matches the mechanic's expected type (Entity vs. Location).
3. Verify variable scopes (`skill.` vs `caster.` vs `target.`).
4. Check `TargetConditions` vs `Conditions` (Caster) vs `TriggerConditions`.

---

## 3. Mob Configuration & Core Options

### 3.1 Entity Type & Display Properties
```yaml
Cursed_Spirit:
  Type: WITHER_SKELETON
  Display: "<dark_purple>Special Grade Cursed Spirit"
  Health: 1200
  Damage: 24
  Armor: 10
```
`Type` accepts any Bukkit `EntityType` (e.g., `ZOMBIE`, `ARMOR_STAND`, `INTERACTION`, `BLOCK_DISPLAY`, `ITEM_DISPLAY`).

### 3.2 Movement, Knockback & Combat Options
Under `Options:`, configure `MovementSpeed: 0.32`, `KnockbackResistance: 0.75`, `FollowRange: 40`, `AttackSpeed: 1.2`, `NoDamageTicks: 10`, and `PreventOtherDrops: true`.

### 3.3 Persistence, Despawning & Chunk Behavior
Use `Despawn: false` (or `persistent`) for bosses; `Despawn: chunk` for dungeon trash mobs; `PreventSunburn: true` for undead mobs; `Silent: true` to mute vanilla mob groans.

### 3.4 Equipment & Hand/Armor Slots
```yaml
  Equipment:
    - Sukuna_Blade HAND
    - Cursed_Helm HEAD
    - Cursed_Chest CHEST
```
Slots: `HAND` (`MAINHAND`), `OFFHAND`, `HEAD`, `CHEST`, `LEGS`, `FEET`.

### 3.5 BossBar Configuration
```yaml
  BossBar:
    Enabled: true
    Title: "<dark_red><caster.name> <gray>| <red><caster.hp>/<caster.mhp>"
    Range: 48
    Color: RED        # PINK, BLUE, RED, GREEN, YELLOW, PURPLE, WHITE
    Style: SEGMENTED_10
    CreateFog: true
    DarkenSky: true
```

### 3.6 Custom Kill Messages
Under `KillMessages:`, define a list of chat messages using `<target.name>` and `<caster.name>` when the mob kills a player.

### 3.7 Display Entities & Mannequin Options
MythicMobs supports `ITEM_DISPLAY`, `BLOCK_DISPLAY`, and `TEXT_DISPLAY` as mob `Type:` values, configurable via `DisplayOptions:` (billboard, scale, translation, brightness, interpolation) for zero-entity-lag VFX anchors.

### 3.8 Mob Variables Initialization
Pre-initialize mob-scoped variables at spawn time:
```yaml
  Variables:
    phase: int/1
    enraged: boolean/false
    cursed_energy: float/100.0
```

---

## 4. Mob Levels, Power Scaling & Damage Modifiers

### 4.1 Level Modifiers (`LevelModifiers:`)
Scale `Health`, `Damage`, `Armor`, `KnockbackResistance`, and `MovementSpeed` per mob level:
```yaml
  LevelModifiers:
    Health: 50          # +50 HP per level above 1
    Damage: 2.5         # +2.5 Damage per level
    Armor: 0.5
```

### 4.2 Per-Level Skill & Drop Scaling
Gate skills by level using `?level{l=>5}` and scale damage inside skills via `<caster.level>` in math expressions: `damage{a="10 + (<caster.level> * 2.5)"}`.

### 4.3 World Scaling
Configure distance-from-spawn or region-based level scaling in `config.yml` or enable `UseWorldScaling: true` on Spawners.

### 4.4 Power Scaling (`<skill.power>`)
When a skill or spawner passes `power=1.5`, mechanics scale accordingly or reference `<skill.power>` in formulas.

### 4.5 Vanilla Damage Modifiers (`DamageModifiers:`)
Multiply or nullify specific Bukkit `DamageCause` values:
```yaml
  DamageModifiers:
    - FIRE 0            # Immune to fire
    - FALL 0            # Immune to fall damage
    - PROJECTILE 0.5    # 50% arrow resistance
    - MAGIC 1.5         # 1.5x magic weakness
    - ENTITY_ATTACK 0.8
```

### 4.6 Custom Damage Types (`damage{type=SLASH}`)
Define custom damage types (e.g., `SLASH`, `CURSED`, `TRUE`) in `damage{a=20;type=CURSED}` and match them in `DamageModifiers:` or `stats.yml` (`DAMAGE_MODIFIER` / `DAMAGE_BONUS`).

### 4.7 Armor & Immunity Bypass
Use `ignoreArmor=true` (`ia=true`) and `preventImmunity=true` (`pi=true`) on rapid multi-hit skills (like Sukuna's Dismantle) so vanilla 10-tick invulnerability frames don't swallow slashes.

---

## 5. Mob Factions, Threat Tables & Immunity Tables

### 5.1 Faction Assignment & Alliances
Assign `Faction: CursedSpirits` on mobs. Mobs in the same faction ignore each other in `AITargetSelectors` and can be filtered in skills with `?@faction{f=CursedSpirits}` or `?@samefaction false`.

### 5.2 Threat Tables (`Modules.ThreatTable: true`)
Enables RPG aggro tracking. Players generate threat via damage, healing, or `threat{amount=500}` / `taunt` mechanics. Mobs automatically target the highest-threat entity.

### 5.3 Threat Targeters & Manipulation
Target `@ThreatTable` (all entities on table), `@ThreatTablePlayers`, or `@TopThreat`. Reset threat on phase transitions with `resetthreat @Self`.

### 5.4 Immunity Tables (`Modules.ImmunityTable: true`)
Tracks per-entity hit cooldowns independently, allowing custom AoE skills to hit multiple players simultaneously without vanilla hit-delay interference.

### 5.5 Leashing & Threat Reset
Combine `LeashRange: 32`, `HealOnLeash: true`, and `ResetThreatOnLeash: true` on Spawners so bosses reset cleanly if kited out of their arena.

### 5.6 Player Factions & Variables
Simulate player factions via player variables (`caster.var.faction`) or permission groups, then filter AoE skills with `TargetConditions` checking `varEquals`.

### 5.7 Anti-Friendly-Fire Patterns
Always combine `@ENO{r=15}` (Entities Near Origin) with `TargetConditions: - samefaction false` and `- isLiving true` to guarantee AoE skills never hit allies or dropped items.

---

## 6. Custom AI Goals & AI Target Selectors

### 6.1 AI Goal Architecture (`AIGoalSelectors:`)
Always start with `- clear` to strip vanilla AI goals, then add goals in priority order (index 0 = highest):
```yaml
  AIGoalSelectors:
    - clear
    - float
    - meleeattack
    - randomstroll
    - lookatplayers
```

### 6.2 AI Target Architecture (`AITargetSelectors:`)
Always start with `- clear`, then define what the mob aggros onto:
```yaml
  AITargetSelectors:
    - clear
    - attacker
    - players
    - nearestotherfactionmonsters{r=24}
```

### 6.3 Ranged, Bow & Caster AI
Use `bowshoot` / `crossbowattack` or `goto{r=...}` + `clear` melee goals for ranged mages that kite players instead of walking into melee range.

### 6.4 Stun, Root & AI Suppression
Use `stun{duration=40}` or `setAI{ai=false}` to freeze mobs during cinematic intros, 2D Projection Sorcery frames, or boss phase transitions.

### 6.5 Custom Patrol & Waypoint AI
Use `gotolocation` / `patrol` AI goals or `lunge` / `velocity` mechanics on `~onTimer` for custom flight paths (e.g., Floor 7 Dragons).

### 6.6 Passive / Non-Combat NPCs
Set `AIGoalSelectors: [clear, lookatplayers]` and `AITargetSelectors: [clear]` for quest givers, shopkeepers, or altar statues.

### 6.7 Faction-vs-Faction Warfare
Combine `Faction: Sorcerers` with `AITargetSelectors: [clear, nearestotherfactionmonsters{r=32}]` and `Faction: CursedSpirits` for autonomous NPC battles.

### 6.8 Pathfinding Performance Limits
Avoid `r > 48` on target selectors in high-density dungeons; use MythicDungeons room triggers to activate AI only when players enter the room.

---

## 7. Templates, Vanilla Overrides & Disguises/Mannequins

### 7.1 Single & Multi-Template Inheritance
```yaml
Base_Shikigami:
  Type: WOLF
  Options:
    PreventOtherDrops: true
  Faction: Sorcerers

Divine_Dog_Totality:
  Template: Base_Shikigami
  Health: 600
  Damage: 30
```
Mobs can inherit from a list: `Templates: [Base_Boss, Fire_Immune]`.

### 7.2 Overriding Templates
Any field defined on the child mob overrides the template's value; `Skills:` lists are merged unless explicitly cleared.

### 7.3 Vanilla Mob Overrides
Naming a MythicMob after a vanilla `EntityType` (e.g., `Creeper:`) replaces vanilla spawns of that mob globally.

### 7.4 LibsDisguises Integration
```yaml
Herobrine_Boss:
  Type: ZOMBIE
  Disguise:
    Type: PLAYER
    Player: Herobrine
    Skin: Herobrine
```
Supports `PLAYER`, `FALLING_BLOCK`, `ARROW`, and `BLOCK_DISPLAY` disguises.

### 7.5 Mannequin Options (1.21+)
Native player-like mannequin entity options for skin/cape/model layers without external disguise plugins when running modern Paper builds.

### 7.6 Invisible Hitbox Anchors
Use `Type: ARMOR_STAND` with `Options.Invisible: true`, `Options.Marker: true`, and `Options.Invincible: true` as invisible skill/domain anchors.

### 7.7 Rideable & Passenger Entities
Use `mount` / `dismount` mechanics to attach visual display entities or ModelEngine props onto moving projectiles or bosses.

---

## 8. ModelEngine 4 Integration & Animation State Machines

### 8.1 Attaching a Model (`Model{mid=...}`)
```yaml
Mahoraga_Boss:
  Type: IRON_GOLEM
  Options:
    Silent: true
  Skills:
    - model{mid=mahoraga;n=false} @Self ~onSpawn
```

### 8.2 Playing & Blending Animations (`State`)
```yaml
- state{mid=mahoraga;s=wheel_spin;li=2;lo=2;sp=1.0} @Self
```
`li` = lerp-in, `lo` = lerp-out, `sp` = speed multiplier.

### 8.3 Namespace Conflict Resolution (`meg:`)
Because both MythicMobs and ModelEngine define some overlapping mechanic names, prefix ModelEngine mechanics with `meg:` (e.g., `meg:state`, `meg:model`, `meg:partvisibility`).

### 8.4 Sub-Hitboxes & Bone Targeting
Target specific Blockbench bones with `@ModelPart{mid=mahoraga;p=wheel}` to emit particles or spawn slashes directly from the Dharma Wheel or Sukuna's shrine roof.

### 8.5 Bone Visibility & Enchant/Color Tints
Use `meg:partvisibility{p=arm;v=false}` for severing limbs in combat, and `meg:tint{c=#FF0000}` for hit-flash or rage states.

### 8.6 Player Models & Morphs
Apply `meg:model` to `@Self` (a player) via Crucible items to transform players into Sukuna, Gojo, or Mahoraga with custom attack animations.

### 8.7 MoLang Add-on Expressions
Drive procedural bone rotations (e.g., floating rings or spinning wheels) using ModelEngine 4's MoLang add-on bound to Mythic variables.

### 8.8 Mounts & Seat Bones
Configure `seat` bones in Blockbench and use `meg:mountmodel` for rideable dragons or boss grab attacks.

---

## 9. MythicMobs Stats System (`stats.yml`)

### 9.1 Defining Stats (`stats.yml`)
Stats are defined in `plugins/MythicMobs/stats.yml` or `Packs/<Pack>/stats.yml`. Crucible is required to apply stats to player items.

### 9.2 Custom Stat Types
- `STATIC`: Stored numeric value; read via `<caster.stat.NAME>` or parent formulas.
- `DAMAGE_BONUS`: Adds flat bonus damage for a `DamageType`.
- `DAMAGE_MODIFIER`: Modifies damage via `DamageFormula` (`d` = incoming/outgoing damage, `v` = stat value).
- `PROC`: Chance-based trigger executing `Skills:` on `Triggers:`.

### 9.3 Stat Modifiers & Exact Math Formula
$$\text{Final} = (\text{Base} + \sum \text{ADDITIVE}) \times (\sum \text{ADDITIVE\_MULTIPLIER}) \times (\prod \text{COMPOUND\_MULTIPLIER})$$
`SETTER` overrides all other modifiers and forces the exact value.

### 9.4 `ParentStats` & `FormulaKey`
Derive stats from other stats:
```yaml
MOVEMENT_SPEED:
  Enabled: true
  ParentStats:
    - SPEED
  Formula: "0.2 + (0.2 / (1 + e^(-0.005 * (SPD - 1000))))"
```
Where `SPEED` defines `FormulaKey: 'SPD'`.

### 9.5 `TriggerStats` (Cross-Entity Stat Formulas)
Compare attacker vs. defender stats inside `DamageFormula`:
```yaml
ICE_DAMAGE:
  Type: DAMAGE_MODIFIER
  Triggers: [ATTACK]
  ExecutionPoint: PRE
  TriggerStats:
    - ICE_DEFENSE ID
  DamageFormula: "d * (1 + (v - ID) / 100)"
```

### 9.6 `ExecutionPoint` & `Priority`
Set `ExecutionPoint: PRE` or `POST` and `Priority: 10` (lower runs first) to control whether flat bonuses apply before percentage multipliers.

### 9.7 Dynamic Lore Formatting (`Formatting:` & `ShowInLore:`)
Customize `Additive`, `Multiply`, `Compound`, `Setter`, and `Rounding` so Crucible's `{stats-each}` lore tag renders clean RPG tooltips.

### 9.8 Applying Stats via Auras & Items
Items use `Stats: [CRITICAL_STRIKE_CHANCE 0.25 ADDITIVE]`. Temporary buffs use `aurastat{stat=ATTACK_DAMAGE;amount=50;type=ADDITIVE;duration=200}`.

---

## 10. Built-In Stats Reference & Custom Stat Formulas

### 10.1 Core Combat Stats
`ATTACK_DAMAGE`, `ATTACK_SPEED`, `BONUS_DAMAGE`, `CRITICAL_STRIKE_CHANCE`, `CRITICAL_STRIKE_DAMAGE`, `CRITICAL_STRIKE_RESILIENCE`, `DAMAGE_REDUCTION`, `DEFENSE`.

### 10.2 Evasion & Parry Stats
`DODGE_CHANCE`, `DODGE_NEGATION` (Accuracy), `PARRY_CHANCE`, `PARRY_POWER`, `PARRY_COUNTERATTACK`, `PARRY_NEGATION` (Expertise), `FrontAngle`, `UsableMaterials`.

### 10.3 Sustain & Vitality Stats
`HEALTH`, `HEALTH_REGENERATION` (`Frequency: 60`), `LIFESTEAL_CHANCE`, `LIFESTEAL_POWER`.

### 10.4 Vanilla Attribute-Backed Stats (1.21+)
`SCALE`, `STEP_HEIGHT`, `ARMOR`, `ARMOR_TOUGHNESS`, `BURNING_TIME`, `EXPLOSION_KNOCKBACK_RESISTANCE`, `FALL_DAMAGE_MULTIPLIER`, `GRAVITY`, `JUMP_STRENGTH`, `KNOCKBACK_RESISTANCE`, `MOVEMENT_EFFICIENCY`, `OXYGEN_BONUS`, `SAFE_FALL_DISTANCE`, `SNEAKING_SPEED`, `WATER_MOVEMENT_EFFICIENCY`.

### 10.5 Interaction & Utility Stats
`BLOCK_BREAK_SPEED`, `BLOCK_INTERACTION_RANGE`, `ENTITY_INTERACTION_RANGE`, `FLYING_SPEED`, `FOLLOW_RANGE`.

### 10.6 `LOOT_BIAS` (Weighted DropTables)
Default `0`. `-100` drops only the most common item; `100` makes rare weighted items 2x as common; `1000` makes them 10x as common.

### 10.7 Custom Elemental Resistance Pattern
```yaml
CURSED_RESISTANCE:
  Enabled: true
  Type: DAMAGE_MODIFIER
  Triggers: [DAMAGED]
  ExecutionPoint: PRE
  DamageType: CURSED
  DamageFormula: "d * (1 - clamp(v, 0, 0.85))"
```

### 10.8 Mob vs. Player Stat Inheritance
Players inherit all `BaseValue`s from `stats.yml`. Mobs only inherit defaults not overridden by their `Health:`, `Damage:`, or `Stats:` block.
## 11. Skill Line Anatomy & Execution Pipeline

### 11.1 Complete Skill Line Syntax
```yaml
- mechanic{key=value;key2="val 2"} @targeter{arg=val} ~onTrigger [health_mod] [chance] ?condition ?~triggerCond ?@targetCond
```
Every component after `mechanic{...}` is optional and position-independent (except `@targeter` before inline conditions if omitted), though keeping the canonical order prevents parser ambiguity.

### 11.2 Health Modifiers (`[health_mod]`)
Restrict mob skills by HP thresholds: `=50%` (triggers once when crossing 50%), `<30%` (below 30%), `>75%`, `25%-50%`, `=200` (exact HP). Essential for multi-phase boss transitions (e.g., Floor 7 Necron or Sukuna Phase 2).

### 11.3 Probability Modifiers (`[chance]`)
A decimal `0.0` to `1.0` (e.g., `0.25` = 25% chance). Evaluated after conditions pass.

### 11.4 Synchronous vs. Asynchronous Execution
By default, skills run asynchronously where safe, while Bukkit world/entity mutations auto-sync. Use `sync=true` on `skill{s=...;sync=true}` when using `cancelevent` or modifying block/entity state in the same tick.

### 11.5 Universal Mechanic Attributes
All mechanics support universal attributes: `delay=<ticks>`, `repeat=<count>`, `repeatInterval=<ticks>`, `cooldown=<sec>`, `origin=@Targeter`, `targetcreative=<true/false>`.

### 11.6 Delays & Branching Execution Order
Inside a `Skills:` list, `- delay 20` pauses the remaining mechanics in *that* Metaskill. If it calls `- skill{s=SubSkill}` which has a `delay`, the parent Metaskill **resumes immediately** unless `sync` or sequential chaining is used.

### 11.7 `CancelEvent` & Damage Interception
In `~onAttack` or `~onDamaged`, `- cancelevent` (with `sync=true`) cancels the underlying Bukkit event—ideal for Gojo's *Infinity* (nullifying incoming hits) or custom parry systems.

### 11.8 `CustomCommands` (Skill Commands)
Bind any Metaskill to a `/command` in `Skills/*.yml` using `Commands:` or Mythic's custom command config so players can cast `/domain` or `/f7test` directly.

---

## 12. Metaskills & SkillTree Architecture

### 12.1 Metaskill Header Options
```yaml
My_Metaskill:
  Hidden: true
  CancelIfNoTargets: true
  Cooldown: 5
  OnCooldownSkill: Cooldown_Feedback
  Conditions:
    - crouching true
  TargetConditions:
    - isLiving true
  TriggerConditions:
    - isPlayer true
  FailedConditionsSkill: Failed_Feedback
  Skill: Pre_Skill_No_Cooldown_Check
  Skills:
    - damage{a=10}
```

### 12.2 Target Inheritance & Override
Mechanics inside a Metaskill with **no `@targeter`** inherit the parent's resolved targets. Specifying `@Self` or `@NearestPlayer` overrides inheritance for that single line only.

### 12.3 Multi-Stage Target Filtering
Chain Metaskills with `TargetConditions:` to progressively narrow targets (e.g., `Skill_1` hits `@PIR{r=15}` -> `delay 20` -> `Skill_2` with `TargetConditions: - distance{d=<5} true` hits only players who stayed close).

### 12.4 Inline Metaskills (`s=[ ... ]`)
```yaml
- skill{s=[
    - message{m="Casting..."} @Self
    - delay 20
    - damage{a=30} @ENO{r=6}
  ]} @Self
```
Inline metaskills share the parent SkillTree and `skill.var.*` scope, but cannot declare `Cooldown:` or `Conditions:` headers.

### 12.5 Skill Parameters `[Premium]`
Pass reusable parameters down a skill call:
```yaml
- skill{s=Cursed_Slash;dmg=45;rad=6} @Self
```
Read inside `Cursed_Slash` via `<skill.dmg>` and `<skill.rad>`. **Never** use reserved names (`skill`, `s`, `meta`, `m`, `mechanics`, `cooldown`, `cd`, `delay`, `repeat`, `power`, `sync`, `origin`, `branch`, `fork`, `targetcreative`).

### 12.6 `SkillTree` Context Pointers
A `SkillTree` is instantiated per trigger fire and holds: `SkillScopedVariables`, `EventData`, `Caster`, `Target`, `Trigger`, `Origin`, and `SkillParameters`.

### 12.7 `Branch=true` vs. Shared Tree
Setting `branch=true` on `skill{s=Sub;branch=true}` forks an independent sub-tree so delays or `stop` inside `Sub` do not halt the caller.

### 12.8 `OnCooldownSkill` Chaining
Chain `OnCooldownSkill: SecondarySkill` -> `SecondarySkill` (`Cooldown: 3; OnCooldownSkill: TertiarySkill`) to build combo chains or multi-tier fallback alerts.

---

## 13. Targeters, Meta-Targeters & Filters

### 13.1 Core Entity Targeters
`@Self`, `@Target`, `@Trigger`, `@Owner`, `@Parent`, `@Children`, `@Mount`, `@Passenger`, `@NearestPlayer{r=10}`, `@PlayersInRadius{r=20}` (`@PIR`), `@EntitiesInRadius{r=20}` (`@ENO` / `@EIR`), `@MobsInRadius{r=20}` (`@MIR`), `@LivingEntitiesInRadius{r=20}` (`@LEIR`).

### 13.2 Core Location Targeters
`@SelfLocation`, `@TargetLocation`, `@TriggerLocation`, `@Origin`, `@Forward{f=5;y=0}`, `@Ring{radius=10;points=32}`, `@Sphere{radius=8;points=60}`, `@Line{r=0.5}`, `@RandomLocationsNearTargets{r=10;a=5}` (`@RLNT`).

### 13.3 Meta-Targeters (Target-of-Target)
Meta-targeters evaluate the *inherited* target and transform it: `@Line{r=0.2}` draws from `@Origin` to each inherited target; `@EntitiesNearOrigin{r=5}` (`@ENO`) targets around the projectile/totem origin.

### 13.4 Targeter Filters & Sorting
Every radius targeter supports `sort=NEAREST` (or `FURTHEST`, `RANDOM`, `HIGHEST_HEALTH`, `LOWEST_HEALTH`), `limit=3`, `ignore=caster,players`, `targetcitizens=false`, `targetcreative=false`.

### 13.5 `Entity-Only` & `Living-Only` Filtering
To guarantee a domain or AoE **only hits living combat entities** (never dropped items, XP orbs, item frames, or armor stands):
```yaml
@ENO{r=20;conditions=[  - isLiving true  - entitytype{t=ARMOR_STAND,ITEM_FRAME} false ]}
```

### 13.6 Raycast & Line-of-Sight Targeters
`@TargetBlock{maxdistance=30}` targets the block the player is looking at; `@EntitiesInCone{angle=60;range=10}` targets a frontal arc.

### 13.7 Variable Location Targeters
`@VariableLocation{var=caster.saved_pos}` resolves a `LOCATION` variable directly as a target.

### 13.8 Audience Filtering (`audience=`)
Control who sees particles/sounds/messages with `audience=@PIR{r=30}` or `audience=@Self` (e.g., private HUD/ghost-trail particles visible only to the caster).

---

## 14. Triggers Reference (Mob, Player & World)

### 14.1 Combat Triggers
`~onAttack`, `~onDamaged`, `~onKill`, `~onKillPlayer`, `~onDeath`, `~onExplode`, `~onShoot`, `~onBowHit`, `~onProjectileHit`.

### 14.2 Lifecycle & Spawning Triggers
`~onSpawn`, `~onFirstSpawn`, `~onDespawn`, `~onLoad`, `~onChunkLoad`, `~onEnterCombat`, `~onDropCombat`, `~onLeash`.

### 14.3 Interaction & Proximity Triggers
`~onInteract` (right-click mob), `~onPlayerEnter{r=10}`, `~onPlayerLeave{r=10}`, `~onTimer:<ticks>` (`~onTimer:20` = once per second).

### 14.4 Signal Triggers (`~onSignal:<signal>`)
Receives signals from other mobs (`signal{s=PHASE_2} @MIR{r=50}`), players, or **MythicDungeons** (`Mythic Signal` dungeon function).

### 14.5 Crucible Player Triggers
`~onUse`, `~onSwing`, `~onHold`, `~onUnHeld`, `~onEquip`, `~onUnEquip`, `~onCrouch`, `~onUnCrouch`, `~onJump`, `~onJoin`, `~onRespawn`, `~onItemDrop`, `~onItemPickup`.

### 14.6 Packet & Keybind Triggers
`~onPressQ`, `~onPressCtrlQ` *(ProtocolLib)*, `~onPressF`, `~onPressF_HAND`, `~onPressF_OFFHAND`, `~onPress` / `~onRelease` *(MythicKeys mod + plugin)*.

### 14.7 Block & Furniture Triggers
`~onBlockPlace`, `~onBlockBreak`, `~onBlockRotate`, `~onBlockSit`, `~onFurnitureStateChange`, `~onFurnitureInventoryOpen`.

### 14.8 Custom Java Triggers
Register `SkillTrigger.create("MYTRIGGER")` and dispatch via `EventBus.processTrigger(...)` -> referenced in YAML as `~onMyTrigger`.

---

## 15. Conditions & Inline Condition Algebra

### 15.1 Condition Scopes (`?`, `?~`, `?@`)
- `?cond` -> Evaluates **Caster**
- `?~cond` -> Evaluates **Trigger**
- `?@cond` -> Evaluates **Target** (filters targets out of the targeter!)

### 15.2 Condition Actions (In `Conditions:` Blocks)
`true` (require pass), `false` (require fail), `required`, `cast <skill>`, `castInstead <skill>`, `power <num>`, `orelse <skill>`.

### 15.3 Spatial & Environmental Conditions
`distance{d=<10}`, `inblock{m=WATER}`, `onground true`, `day true`, `night true`, `raining true`, `height{h=>64}`, `inregion{r=boss_arena}`, `blocktype{m=GOLD_BLOCK;y=-1}`.

### 15.4 Entity & State Conditions
`isLiving true`, `isPlayer true`, `crouching true`, `gliding true`, `burning true`, `hasaura{aura=SimpleDomain}`, `haspotioneffect{type=SPEED}`, `stance{s=phase2}`, `faction{f=CursedSpirits}`, `holding{m=NETHERITE_SWORD}`.

### 15.5 Variable Conditions
`varisset{var=caster.cursed_energy}`, `varequals{var=caster.phase;val=2}`, `varinrange{var=caster.cursed_energy;value=>=100}`, `varcontains{var=caster.tags;val=sukuna}`.

### 15.6 Boolean Logic (`&&`, `||`, `!`)
Combine inline conditions or stat conditions:
```yaml
Conditions:
  - (damageCause FIRE || damageCause FIRE_TICK)
```
Invert inline conditions with `!`: `?!crouching`, `?@!samefaction`.

### 15.7 Line-of-Sight & Ray Conditions
`lineofsight true` checks unobstructed sight between Caster and Target before firing beams or targeted slashes.

### 15.8 Item & Equipment Conditions
`hasitem{m=mythic:Key_F7;a=1}` or `wearing{slot=HEAD;m=mythic:Cursed_Helm}` checks player/mob inventories.

---

## 16. Variables System: Scopes, Types & Persistence

### 16.1 The 5 Variable Scopes
| Scope | Lifetime | Attached To |
| :--- | :--- | :--- |
| `SKILL` | Current SkillTree only (ephemeral) | SkillTree instance |
| `CASTER` | Persistent on Player/Mob | `ActiveMob` / `PlayerData` |
| `TARGET` | Persistent on Target | Target entity |
| `WORLD` | Persistent per World | World |
| `GLOBAL` | Server-wide | Global registry |

### 16.2 All 14 Variable Types
`INTEGER`, `FLOAT`, `LONG`, `DOUBLE`, `STRING`, `BOOLEAN`, `SET`, `LIST`, `MAP`, `LOCATION`, `VECTOR`, `TIME`, `METASKILL`, `ITEM`.

### 16.3 Variable Mechanics
`setvariable` (`setvar`), `setvarloc`, `variableadd`, `variablesubtract`, `variablemath`, `variableunset`.
```yaml
- setvariable{var=caster.ce;type=INTEGER;val=100;save=true} @Self
- variablemath{var=caster.ce;equation="clamp(x - 25, 0, 200)"} @Self
```

### 16.4 Collections (`LIST`, `SET`, `MAP`)
- `LIST`: Ordered; index via `<skill.var.mylist.0>`, remove by index via `variablesubtract{amount=0}`.
- `SET`: Unique unordered values; ideal for tracking tagged entities or unlocked dungeon keys.
- `MAP`: Key-value pairs (`"a=1;b=2"`), read via `<skill.var.mymap.a>`.

### 16.5 `LOCATION` & `VECTOR` Variables
Store positions with `setvarloc{var=caster.anchor;val=@SelfLocation}` and recall via `@VariableLocation{var=caster.anchor}`. Add/subtract offsets with `variableadd{var=caster.anchor;amount=0,2,0}`.

### 16.6 `TIME` Variables & Epoch Math
Initialize with `<utils.epoch.timestamp>`, format with `<skill.var.t.duration>` or `<skill.var.t.formatted.Z>`.

### 16.7 `ITEM` & `METASKILL` Variables
Store `ItemStack`s (`val=mythic:Hyperion`, `val=slot:HAND`) or inline skills (`type=METASKILL;val=[ - message{m=hi} ]`) and execute via `vskill{variable=skill.x}`.

### 16.8 Nested Variables & Parsing Safety
Variables resolve innermost-to-outermost (`<caster.var.<caster.var.key>>`). Never place `<skill.var.x>` and `<skill.var.<skill.var.x>>` in the same mechanic string—resolve the nested one into a temporary variable first.

---

## 17. Placeholders, Meta-Placeholders & Parsing Order

### 17.1 Strict 3-Stage Parsing Order
1. **Mythic Placeholders** (`<caster.hp>`, `<skill.var.x>`)
2. **PlaceholderAPI** (`%player_name%`, `%md_in_dungeon%`)
3. **Math (`exp4j`)** — Only in numeric fields (`PlaceholderInt`, `PlaceholderFloat`, etc.)

### 17.2 Compound Parsing (`PAPI` inside `Mythic`)
Because Mythic runs first, `%stat_<caster.var.selected>%` resolves `<caster.var.selected>` before PAPI runs. Conversely, a PAPI placeholder returning `<caster.hp>` will **not** be re-parsed by Mythic.

### 17.3 Common Entity Placeholders
`<caster.name>`, `<caster.uuid>`, `<caster.hp>`, `<caster.mhp>`, `<caster.php>` (percent HP), `<caster.l.x>`, `<caster.l.y>`, `<caster.l.z>`, `<caster.l.yaw>`, `<caster.l.pitch>`, `<caster.level>`, `<caster.stat.NAME>`.

### 17.4 Target & Trigger Placeholders
`<target.name>`, `<target.hp>`, `<target.mhp>`, `<trigger.name>`, `<origin.x>`, `<origin.y>`, `<origin.z>`.

### 17.5 Variable Fallbacks
Always provide safe defaults: `<caster.var.cursed_energy{default=0}>`.

### 17.6 Meta-Placeholders (Chained Transforms)
Chain modifiers onto placeholders: `<skill.var.text.uppercase>`, `<skill.var.num.round.2>`, `<skill.var.item.withname.CustomName>`.

### 17.7 Skill Cooldown Placeholders
Display remaining cooldowns cleanly: `<caster.skill.Malevolent_Shrine_Cast.cooldown>`.

### 17.8 Utility & Random Placeholders
`<random.1to10>`, `<random.uuid>`, `<utils.epoch.timestamp>`, `<world.time>`, `<server.tps>`.

---

## 18. Math Engine (`exp4j`), Vectors, Pins & Shapes

### 18.1 Arithmetic & Boolean Operators
Operators: `+`, `-`, `*`, `/`, `^` (power), `%` (modulo). Boolean operators (`<`, `<=`, `>`, `>=`, `==`) return `1` (true) or `0` (false), enabling branchless math formulas like `10 * (<target.hp> < 50)`.

### 18.2 Built-In Functions
`abs(x)`, `sqrt(x)`, `cbrt(x)`, `floor(x)`, `ceil(x)`, `sin(x)`, `cos(x)`, `tan(x)`, `asin(x)`, `acos(x)`, `atan(x)`, `atan2(y,x)`, `toradian(x)`, `todegree(x)`, `min(x,y)`, `max(x,y)`, `clamp(val,min,max)`, `random(min,max)`, `log(x)`, `log2(x)`, `log10(x)`, `exp(x)`, `signum(x)`.

### 18.3 Directional & Knockback Vectors
Use `velocity{m=set;x=...;y=...;z=...}` or `lunge{velocity=1.5;velocityY=0.2}` and `pull{velocity=1.2}` / `throw{velocity=2.0;velocityY=0.8}`.

### 18.4 Trigonometry for Domain & Slash Geometry
Generate rotated slash arcs or shrine pillars using `cos(toradian(angle)) * radius` and `sin(toradian(angle)) * radius` inside `repeat` loops with a counter variable.

### 18.5 Pins (Saved Reusable Locations)
Pins let mobs/skills store named locations (`setpin{pin=shrine_center}`) and target them later via `@Pin{pin=shrine_center}`.

### 18.6 Shape Mechanics & Targeters
Use `effect:particlering`, `effect:particleline`, `effect:particlesphere`, `effect:particleorbital`, and `Shape` configurations for rings, helices, and barriers without manual math loops.

### 18.7 Distance & Angle Calculations
Compute 3D distance or yaw deltas using `<caster.l.distance{to=@Target}>` or `atan2(dz, dx)` for homing projectiles and laser beams.

### 18.8 Clamping & Safe Division
Always wrap denominators in `max(val, 0.001)` and final multipliers in `clamp(x, 0.1, 10.0)` to prevent `NaN` or infinite damage spikes.

---

## 19. Projectiles, Totems, Auras & Orbitals

### 19.1 Projectile Mechanic
```yaml
- projectile{onTick=Slash_Tick;onHit=Slash_Hit;onEnd=Slash_End;v=30;i=1;hR=1.5;vR=1.5;md=20;g=0;se=false;sb=true;hnp=true} @TargetLocation
```
`v`=velocity, `i`=tick interval, `hR`/`vR`=hit radius, `md`=max duration (ticks), `g`=gravity, `se`=stopAtEntity, `sb`=stopAtBlock, `hnp`=hitNonPlayers.

### 19.2 Totem Mechanic (Stationary Zones)
```yaml
- totem{ch=0;i=4;md=200;r=20;hs=true;hfs=0.1;onTick=Domain_Tick;onHit=Domain_Hit;onEnd=Domain_End} @Self
```
`ch=0` = infinite charges until `md` expires. Ideal for Ground Slams, Healing Circles, and **Domain Expansions**.

### 19.3 Aura Mechanic (Buffs, Debuffs & State Tags)
```yaml
- aura{auraName=SimpleDomain;duration=100;onTick=SD_Tick;onEnd=SD_End;maxStacks=1} @Self
```
Auras can attach `onAttack`, `onDamaged`, `onTick` skills and be checked with `?@hasaura{aura=SimpleDomain}`.

### 19.4 Orbital Mechanic
`orbital{...}` spawns a projectile that orbits `@Self` or `@Target`—perfect for Gojo's *Red/Blue* orbiting spheres, Sukuna's orbiting Dismantle rings, or Floor 7 Energy Crystals.

### 19.5 Homing & Bounce Projectiles
Enable `ty=HOMING` / `ht=true` (high-precision tracking) or `bounce=true;bounces=3` for ricocheting anime slashes.

### 19.6 `AuraStat` & `AuraDamageModifier`
Temporarily buff or debuff stats (`aurastat`) or incoming damage (`auradamagemodifier`) for the duration of an aura.

### 19.7 Entity-Only & Ally-Safe Totems
Always set `TargetConditions: - isLiving true` and `- samefaction false` on `onHit` metaskills attached to totems.

### 19.8 Cleanup on Death/Despawn
Use `executeafterdeath=false` on totems/orbitals, or clear active domain totems on `~onDeath` / `~onQuit` to prevent orphaned effects.

---

## 20. Advanced User Techniques (Intratick, Dynamic Metaskills, Sudoskill)

### 20.1 Intratick Scheduling (`delay 0`)
Placing `- delay 0` inside a Metaskill defers the rest of that Metaskill to the **end of the exact same server tick**, after all synchronous triggers/damage events have resolved.

### 20.2 Dynamic Metaskills (`METASKILL` Variable + `vskill`)
Construct or store inline metaskills dynamically in a `METASKILL` variable and invoke them with `vskill{variable=skill.dyn}`. Wait 15–21 ticks if the dynamic skill itself invokes nested metamechanics.

### 20.3 `Sudoskill` (Context Shifting)
`sudoskill{s=SomeSkill;casterastrigger=true}` forces the *Target* to become the *Caster* of `SomeSkill`—essential for making an enemy mob execute a knockback relative to itself, or claiming ownership of dropped items.

### 20.4 `Skill` Header Pre-Execution
In a Metaskill, `Skill: OtherSkill` runs `OtherSkill` asynchronously **before** `Skills:` while **bypassing** `OtherSkill`'s `Cooldown:` and `Conditions:`.

### 20.5 Snapshot Caster/Trigger Stats
Use `snapshotcasterstats=true` (`scs=true`) on projectiles/totems so if the caster swaps weapons mid-flight, the projectile still uses the stats from the moment it was fired.

### 20.6 Packet-Level & BlockMask Visuals
Use `blockmask{m=BLACK_CONCRETE;r=20;d=200}` to send client-side-only domain barriers or arena walls without modifying actual world blocks or risking griefing.

### 20.7 Performance Profiling & Tick Budgeting
Avoid `~onTimer:1` on large mobs; prefer `~onTimer:4` or `~onTimer:10` and `CheckForPlayers: true` on spawners.
