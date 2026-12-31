# Part VII — SkyBlock recreations (§57–64)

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
