# Supplement A — A.7 — The Missing Scepter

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
