# Supplement A — A.2 — Correct Mythic implementation grammar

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
