# Supplement A — A.3 — The Terroriser

### A.3 — The Terroriser

#### A.3.1 Role

A Divine relic built around sonic pressure: a fast air-slash that hits a small area, and a channeled scream that ramps into a blast. It is a mobile skirmisher weapon, not a single-target boss killer.

#### A.3.2 Reference stat block

| Stat | Display | Implementation |
|---|---|---|
| Attack Damage | `+8` | `ATTACK_DAMAGE: 8 ADD` |
| Attack Speed | `×40%` | `ATTACK_SPEED: 0.4 MULTIPLY_BASE` (if +40%) |

Clarify the `×40%` semantics before shipping. If it means “40% of base” (a slowdown), use a `SETTER`/different operation; if it means “+40%”, use `MULTIPLY_BASE 0.4`. The two produce very different items.

#### A.3.3 Sonic Pulse

- Trigger: `~onSwing`.
- Type: `[ ATTACK ]`.
- Cooldown: none in the supplied spec; see the balance warning.
- Effect: 8 hits of 40% attack damage in a small radius.
- Counterplay: melee range; the player must be next to the target.

Corrected implementation:

```yaml
Terroriser_SonicPulse:
  Skills:
    - damage{a=<caster.damage> * 0.40;
             repeat=8;
             repeatInterval=1;
             preventImmunity=true;
             element=SONIC} @EntitiesInRadius{r=4;target=players,mythic}
    - particle{p=SONIC_BOOM;a=1} @self
    - sound{s=entity.warden.sonic_boom;v=1;p=1.4} @self
```

This is 8–9 hits depending on the build. If you need exactly 8, use `repeat=7` and test. The `element=SONIC` tag is custom; define it in your damage taxonomy or use `MAGIC`.

#### A.3.4 Sonic Scream

- Trigger: `~onUse`.
- Type: `[ POWER ABILITY ]`.
- Cooldown: 16s.
- Effect: 150% per second for 3–4 seconds, then a 250% blast in a 10-block radius.
- Counterplay: the damage-over-time is centered on the caster; kiting/interrupting the channel reduces the total.

Corrected implementation:

```yaml
Terroriser_SonicScream:
  Cooldown: 16
  Skills:
    - sound{s=entity.warden.sonic_boom;v=2;p=0.8} @self
    - damage{a=<caster.damage> * 1.50;
             repeat=3;
             repeatInterval=20;
             element=SONIC} @EntitiesInRadius{r=8;target=players,mythic}
    - delay 65
    - damage{a=<caster.damage> * 2.50;
             element=SONIC;
             ignoreArmor=true} @EntitiesInRadius{r=10;target=players,mythic}
    - particle{p=SONIC_BOOM;a=3} @self
```

The `delay 65` after a repeated mechanic is queue-sensitive; test whether it waits for the repeat to finish or runs concurrently. If it is concurrent, use a separate metaskill with a `delay` and call it after the DoT.

#### A.3.5 Balance warning

8×40% = 320% per swing with no cooldown is likely the strongest item in the family. At ×40% attack speed, it will out-damage every single-target weapon and clear packs instantly. Options:

- Lower each hit to 8×15% (120% total) and keep no cooldown.
- Keep 8×40% but add a 1s internal cooldown (ICD) per target.
- Make the pulse single-target (a line/cone) and keep the scream as the AoE.
- Add a resource cost (mana/charge) so it is not free.

Do not ship “no cooldown + 320% AoE” without a playtest; it is a balance bug waiting to happen.

#### A.3.6 Lore block

```yaml
Display: '&bThe Terroriser'
Lore:
  - '&7Relic'
  - ''
  - '&c❁ +8 Attack Damage'
  - '&e⚔ ×40% Attack Speed'
  - ''
  - '&9SWING >> &bSonic Pulse'
  - '&7  └ [ ATTACK ]'
  - ''
  - '&7Shatter the surrounding air with'
  - '&7echoes of the deep, dealing &b8x40%'
  - '&7Damage.'
  - ''
  - '&9USE >> &bSonic Scream &a16s'
  - '&7  └ [ POWER ABILITY ]'
  - ''
  - '&7Unleash a terrifying scream, dealing'
  - '&b150% &7Damage per second. Finishes with'
  - '&7a sonic blast that inflicts &b250%'
  - '&7Damage.'
  - ''
  - '&8&oThe Ancient City still mourns what it'
  - '&8&oused to be...'
```

#### A.3.7 Tests

- Swing with no target: does the pulse still fire? Should it?
- Swing in a pack: 8 hits per target, no double-dip.
- Use at 16s/15.9s/16.1s: cooldown boundary.
- DoT + blast on a moving target: does the blast miss?
- Relog during cooldown: is the cooldown persisted?
- Reload/restart: no orphaned particles/sounds.
- Two players: friendly fire?

---
