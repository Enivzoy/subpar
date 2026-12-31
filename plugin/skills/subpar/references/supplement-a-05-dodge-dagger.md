# Supplement A — A.5 — Dodge Dagger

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
