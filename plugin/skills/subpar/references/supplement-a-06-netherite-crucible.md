# Supplement A — A.6 — Netherite Crucible

### A.6 — Netherite Crucible

#### A.6.1 Role

A Legendary relic hammer/axe: slow, heavy hits, a one-in-three magma lob, and a molten slam that creates temporary hazard pools.

#### A.6.2 Reference stat block

| Stat | Display | Implementation |
|---|---|---|
| Attack Damage | `+8` | `ATTACK_DAMAGE: 8 ADD` |
| Attack Speed | `×25%` | `ATTACK_SPEED: 0.25 MULTIPLY_BASE` (if +25%) |

#### A.6.3 Crucible Swing

- Trigger: `~onAttack`.
- Type: `[ ATTACK MOVESET ]`.
- Cooldown: none.
- Effect: 100% damage; 33% chance to lob a Magma Blob.
- Counterplay: the blob is slow and visible; move out of the landing zone.

Corrected implementation:

```yaml
NC_CrucibleSwing:
  Skills:
    - damage{a=<caster.damage>;element=FIRE} @target
    - skill{s=NC_MagmaBlob} @target 0.33
```

The trailing `0.33` is the skill-line chance; it is evaluated per execution. A `chance{chance=0.33}` condition is equivalent; use one, not both.

#### A.6.4 Magma Blob

```yaml
NC_MagmaBlob:
  Skills:
    - summon{type=MagmaBlob;amount=1;radius=1;
             velocity=0.8;yvelocity=0.4;
             onSummon=MagmaBlob_Arm} @target
```

A `MagmaBlob` mob can be a small `MAGMA_CUBE` with `NoAI`, a fire trail, and a `~onDeath`/timer that creates a pool. Do not use a raw `setblock` on every tick; use a temporary block + a timed restore.

#### A.6.5 Molten Crush

- Trigger: `~onUse`.
- Type: `[ POWER ABILITY ]`.
- Cooldown: 16s.
- Effect: 250% damage in a 4-block radius; 5–10 Magma Blobs; each leaves a 5–8s molten pool that ignites/damages.
- Counterplay: the slam has a wind-up; the pools are stationary.

Corrected implementation:

```yaml
NC_MoltenCrush:
  Cooldown: 16
  Skills:
    - delay 10
    - damage{a=<caster.damage> * 2.50;element=FIRE} @EntitiesInRadius{r=4;target=players,mythic}
    - summon{type=MagmaBlob;amount=8;radius=3;
             yvelocity=0.5;
             onSummon=MagmaBlob_Arm} @self
    - particle{p=LAVA;a=80;hs=0.5;vs=0.5} @self
    - sound{s=entity.generic.explode;v=1;p=0.8} @self
```

#### A.6.6 The molten pool

```yaml
MagmaBlob_Arm:
  Skills:
    - delay 20
    - skill{s=MagmaPool_Create} @self

MagmaPool_Create:
  Skills:
    - setblock{m=MAGMA_BLOCK;physics=false} @selflocation
    - totem{md=100;r=2;i=20;onHit=MagmaPool_Tick} @selflocation
    - delay 100
    - setblock{m=AIR;physics=false} @selflocation

MagmaPool_Tick:
  Skills:
    - damage{a=2;element=FIRE}
    - ignite{ticks=40}
```

`setblock` is valid (alias of `setblocktype`), but it does not restore the original block. Snapshot it first, or use a plugin/temporary-block service. Restoring to `AIR` can delete a player’s build; do not ship that without a region/permission guard.

#### A.6.7 Performance

- 8 blobs × a pool aura × a 20-tick tick = 8 damage scans per second. That is fine, but cap the number of pools per player/instance (e.g., 8).
- Do not use a global repeating task scanning all entities; use the pool aura’s `@EntitiesInRadius`.
- Remove the pool on death/despawn/restart; a pool that outlives its caster is a hazard leak.

#### A.6.8 Lore block

```yaml
Display: '&6Netherite Crucible'
Lore:
  - '&7Relic'
  - ''
  - '&c❁ +8 Attack Damage'
  - '&e⚔ ×25% Attack Speed'
  - ''
  - '&9SWING >> &bCrucible Swing'
  - '&7  └ [ ATTACK MOVESET ]'
  - ''
  - '&7Swing the Crucible for &b100% &7Damage.'
  - '&7Has a &b1/3 &7Chance to lob a'
  - '&6Magma Blob&7.'
  - ''
  - '&9USE >> &bMolten Crush &a16s'
  - '&7  └ [ POWER ABILITY ]'
  - ''
  - '&7Raise the Crucible, then slam it down'
  - '&7for &b250% &7Damage, launching a spray'
  - '&7of &6Magma Blobs &7into the air. They'
  - '&7leave behind pools of molten netherite,'
  - '&7igniting and damaging enemies within.'
  - ''
  - '&8&oThe forge did not cool. It waited.'
```

#### A.6.9 Tests

- 1/3 chance over 300 hits: ~100 procs.
- Blob lands on a slab/stairs/water: pool placement.
- Pool restore: original block preserved.
- Pool on a player block: no grief.
- 8 blobs: no stack, no duplicate pools.
- Death/despawn/restart: pools cleaned.
- Fire immunity: does the pool still damage? Define.

---
