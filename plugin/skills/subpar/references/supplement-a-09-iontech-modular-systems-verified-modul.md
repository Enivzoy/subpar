# Supplement A — A.9 — IonTech Modular Systems: verified modules

### A.9 — IonTech Modular Systems: verified modules

#### A.9.1 What it is

`I0nTech/IonTech-s-Modular-Systems` is a MythicMobs **YAML pack** of modular systems, licensed under the Unlicense. It is not a Java API. It uses skill parameters to nest modules. The README warns that documentation is sparse and that you should not call a modifier within a modifier (“you will nuke your server”).

#### A.9.2 Verified module table

| Module | What it does | Use in this item family |
|---|---|---|
| Weapon Movesets | Flowing combos integrated with vanilla hit types | Cleaving Light, Backstab |
| Click Comboes | Wynncraft-style LLL/RRR/SWAP+DROP casting | future combo items |
| Spell Cycling | Up to 9 skills on one item, cycle with right-click/shift-right-click | future scepter variants |
| Hit Evaluation | Checks CRIT/SPRINT/WEAK/etc. | Backstab, crit riders |
| Spell Casting Handler | Cooldowns, charges, cast VFX, stats/damage | Sonic Scream, Quick Dodge, Corrupt |
| Modifier Handler | Saves logic between skill trees; stacks buffs/debuffs | Dodge immunity, molten stance |
| Set Random ID | Unique damage instance IDs | 8-hit Sonic Pulse, 8-hit Wither Storm |
| Damage Core | Percentage-of-base damage, damage indicators | all “% Damage” abilities |
| Knockback Core | Deterministic/directional knockback | Sonic Scream blast, Molten Crush |
| Melee Core | Simulates vanilla melee 1:1 | Cleaving Light base hit |
| Advanced Slashes | Accurate slash VFX/hitboxes | Cleaving Light moveset |
| Projectile Skills | Arcing spreads, radial barrages, piercing | Glitch, Magma Blob |
| Custom Stuns | Blocks Spell Handler casts/channels | control variants |
| Vector Mechanics | Distance/direction/velocity helpers | Backstab, dash |
| Particle Spiral / Shockwave | VFX handlers | Sonic Scream, Corrupt |
| Custom Healing | Heal-over-time with interrupt threshold | future sustain items |

#### A.9.3 The integration contract

Adopt these rules for every new item:

1. **Percentage damage** → call Damage Core, not a raw flat `damage`.
2. **Multi-hit** → pair Damage Core with Set Random ID so each hit is a separate instance.
3. **Cooldown/charges** → call Spell Casting Handler; do not invent a second charge system.
4. **Buff/debuff** → call Modifier Handler; do not nest a modifier inside itself.
5. **Backstab/hit type** → use Hit Evaluation/Weapon Movesets.
6. **Dodge/immunity** → Modifier Handler or a plugin listener; a variable alone does not cancel damage.
7. **VFX** → Particle Spiral/Shockwave; keep the hitbox and the visual in sync.
8. **Projectiles** → Projectile Skills; define a max hit count and a despawn.
9. **Knockback** → Knockback Core; define an origin/target location for direction.
10. **Melee base** → Melee Core if you need 1:1 vanilla behavior.

#### A.9.4 Caveat: module names are not stable API

The pack’s module names/parameters can change between commits. Read the pack’s README and demo skills before calling a module. Do not assume `spell_cast`, `damage_core`, or `set_random_id` is a built-in Mythic mechanic; they are pack-defined skills.

#### A.9.5 What not to do

- Do not copy the pack into your own pack without preserving the Unlicense notice/attribution.
- Do not call a modifier within a modifier; the README explicitly warns it can break the server.
- Do not use a module as a black box for a security-critical action (rewards, terminal completion); keep that state in a plugin.

---
