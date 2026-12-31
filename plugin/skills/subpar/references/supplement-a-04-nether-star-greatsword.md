# Supplement A — A.4 — Nether Star Greatsword

### A.4 — Nether Star Greatsword

#### A.4.1 Role

A Legendary two-handed sword that trades speed for reach/pressure: a cleaving moveset that summons seeking skulls, and a storm that fills the arena with delayed explosives.

#### A.4.2 Reference stat block

| Stat | Display | Implementation |
|---|---|---|
| Attack Damage | `+10` | `ATTACK_DAMAGE: 10 ADD` |
| Attack Speed | `×30%` | `ATTACK_SPEED: 0.3 MULTIPLY_BASE` (if +30%) |

#### A.4.3 Cleaving Light

- Trigger: `~onAttack` (requires a landed hit).
- Type: `[ ATTACK MOVESET ]`.
- Cooldown: none.
- Effect: 100% damage; hits summon an Enlightened Skull.
- Counterplay: the skull is a slow seeker; move behind cover or kill it.

Corrected implementation:

```yaml
NSG_CleavingLight:
  Skills:
    - damage{a=<caster.damage>;element=HOLY} @target
    - summon{type=EnlightenedSkull;amount=1;radius=1;
             } @target
```

#### A.4.4 The Enlightened Skull

Do not use `WITHER_SKULL` as a living mob unless your build supports it as a summonable entity. A safe design is a `WITHER_SKELETON` with a player-head/model, `NoAI`, `Silent`, and a short lifetime:

```yaml
EnlightenedSkull:
  Type: WITHER_SKELETON
  Display: '&eEnlightened Skull'
  Health: 4
  Options:
    NoAI: true
    Silent: true
    Despawn: NEVER
    Invisible: true
  Equipment:
    - PLAYER_HEAD{name="Enlightened Skull"} HEAD
  Skills:
    - skill{s=EnlightenedSkull_Arm} @NearestPlayer{r=30} ~onSpawn
    - skill{s=EnlightenedSkull_Explode} @self ~onTimer:60
```

`PLAYER_HEAD{name=...}` is an inline item; for a real texture, use `skullTexture`/`skullOwner`. A ModelEngine model is a better visual if available.

#### A.4.5 Wither Storm

- Trigger: `~onUse`.
- Type: `[ POWER ABILITY ]`.
- Cooldown: 16s.
- Effect: 8×25% damage in a pillar, then 20 skulls that arm and explode for 20% + Wither.
- Counterplay: the skulls are delayed; move out of the landing zone or kill them.

Corrected implementation:

```yaml
NSG_WitherStorm:
  Cooldown: 16
  Skills:
    - damage{a=<caster.damage> * 0.25;
             repeat=8;
             repeatInterval=2;
             element=HOLY} @EntitiesInRadius{r=5;target=players,mythic}
    - summon{type=EnlightenedSkull;amount=20;radius=5;
             yvelocity=0.3;
             } @self
    - particle{p=END_ROD;a=80;hs=0.5;vs=2} @self
    - sound{s=entity.wither.spawn;v=1;p=0.8} @self
```

`summon` supports `amount`, `radius`, `velocity`, `yvelocity`, and `onSummon`; use them instead of 20 separate lines.

#### A.4.6 Skull arming and explosion

```yaml
EnlightenedSkull_Arm:
  Skills:
    - setvariable{var=skill.skull_target;type=STRING;val=<target.uuid>} @self
    - delay 20
    - velocity{v=1.2;y=0.2} @target
    - delay 20
    - skill{s=EnlightenedSkull_Explode} @self

EnlightenedSkull_Explode:
  Skills:
    - damage{a=<caster.damage> * 0.20;element=HOLY} @EntitiesInRadius{r=3;target=players,mythic}
    - potion{type=WITHER;d=100;l=1} @EntitiesInRadius{r=3;target=players}
    - particle{p=EXPLOSION_EMITTER;a=1} @self
    - remove @self
```

The `setvariable`/`@target` context in a summoned mob is version-sensitive; simpler: give the skull a `~onSpawn` skill with `@NearestPlayer` and a `delay`, then `velocity` toward that player. If the target moves, the skull may miss; that is acceptable counterplay. Do not use a global variable for the target; each skull needs its own target.

#### A.4.7 Balance warning

8×25% = 200% plus 20×20% = 400% potential is a 600% burst if all skulls connect. Cap the total:

- Only 5 skulls can hit the same target (a `limit`/per-target aura).
- Each skull deals 10% to players, 20% to mobs.
- The skulls have a 1.5s arm time and a visible trail.
- The 8×25% pillar has a 2-tick interval; it is a channel, not an instant.

#### A.4.8 Lore block

```yaml
Display: '&6Nether Star Greatsword'
Lore:
  - '&7Sword'
  - ''
  - '&c❁ +10 Attack Damage'
  - '&e⚔ ×30% Attack Speed'
  - ''
  - '&9SWING >> &bCleaving Light'
  - '&7  └ [ ATTACK MOVESET ]'
  - ''
  - '&7Perform a series of attacks for'
  - '&b100% &7Damage. Hits summon'
  - '&eEnlightened Skulls&7.'
  - ''
  - '&9USE >> &bWither Storm &a16s'
  - '&7  └ [ POWER ABILITY ]'
  - ''
  - '&7Unleash a pillar of light for'
  - '&b8x25% &7Damage and call forth'
  - '&e20 Enlightened Skulls&7.'
  - '&7They launch after a short delay and'
  - '&7explode, dealing &b20% &7Damage and'
  - '&7inflicting &8Wither&7.'
  - ''
  - '&8&oA star fell. Something answered.'
```

#### A.4.9 Tests

- `~onAttack` only on a landed hit; no skull on air swing.
- 20 skulls: do they stack? Add `radius` and `yvelocity`.
- A skull with no target: does it despawn cleanly?
- A skull that hits a block: does it explode or vanish?
- The 8×25% pillar: 8 hits, not 9, and not one tick.
- Relog/restart: no orphaned skulls.
- Party/friendly fire: the skulls should not hit allies unless intended.

---
