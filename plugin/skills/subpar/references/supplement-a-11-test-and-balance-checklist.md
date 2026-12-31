# Supplement A — A.11 — Test and balance checklist

### A.11 — Test and balance checklist

#### A.11.1 Syntax

- Every skill line has a trigger only on the item/mob, not inside the metaskill.
- Every meta call uses `skill{s=...}`, not `skill:...`.
- Every repeated mechanic uses `repeat`/`repeatInterval`, not a `repeat{}` block.
- Every percentage damage uses a math expression or Damage Core, not a flat `1.5`.
- Every attribute has a slot and an operation.
- Every sound key is lowercase/namespaced.
- Every temporary block has a restore path.

#### A.11.2 Combat

- The total burst matches the lore (8×40% = 320%, not 8×40 flat).
- Multi-hit respects immunity ticks or intentionally bypasses them.
- Cooldowns/charges survive relog/restart where intended.
- Friendly fire is defined.
- The item has a counterplay (range, cast time, charge, angle, line of sight).

#### A.11.3 Performance

- 20 skulls/projectiles do not all tick every tick.
- Pools use a bounded radius and a finite duration.
- No global player scan per tick.
- Particles/sounds are rate-limited.

#### A.11.4 Security

- The item identity is checked by PDC/Mythic type, not display name.
- Charges/cooldowns are server-side.
- A copied item cannot bypass the gate/charge.
- A client cannot set `dodge.active` or `charges`.

#### A.11.5 Balance

- 320% no-cooldown AoE is flagged; add an ICD or lower the per-hit.
- 600% burst (greatsword) is capped by hit count/target limit.
- 300% backstab is positional; it should not be the best sustained DPS.
- 3×300% scepter burst is charge-gated.
- The family has a clear role hierarchy: Terroriser (AoE), Greatsword (burst/summon), Dagger (mobility/backstab), Crucible (hazard/area), Scepter (ranged/control).

---
