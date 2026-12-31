# Part II — Content authoring (§11–20)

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
