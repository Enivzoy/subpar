# Part III — Crucible and world (§21–28)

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
