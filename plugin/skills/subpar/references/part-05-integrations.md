# Part V — Integrations and architecture (§41–48)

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
