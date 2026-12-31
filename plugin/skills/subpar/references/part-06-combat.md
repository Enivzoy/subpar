# Part VI — Combat systems (§49–56)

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
