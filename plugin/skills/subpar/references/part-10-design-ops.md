# Part X — Design, delivery and operations (§78–80)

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
