# Supplement B — B.1 — SAO Cardinal Core Mechanics

> **Additive module.** Preserves all 80 sections of the SubPar manual and Supplement A (`A.1`–`A.12`) unchanged. All YAML patterns here follow `A.1` (Lore Display Contract) and `A.2` (Correct Mythic implementation grammar). Tag every build-sensitive mechanic **Verify on server**.

## B.1.1 Ownership map (`§1`, `Core Rule 4`)

| Concept | Authoritative owner | Never store in |
|---|---|---|
| Floor unlocks, Clear ledger, Col, player XP | Custom Cardinal plugin (atomic JSON/SQL + Redis cache) | `GLOBAL` Mythic variable |
| Sword Skills, Boss AI, combat phases | MythicMobs (`~onUse`, `~onAttack`, `~onDamaged`, `~onTimer`) | Client lore or GUI title |
| Weapons, armor, crystals, Durability/Priority | MythicCrucible (`Type: ITEM`, `Attributes:`) | Static string lore alone |
| Labyrinth towers, Floor Boss chambers, lockouts | MythicDungeons + Proxy Router (Velocity/Bungee) | World-name guessing in one-world mode |
| Town NPCs, Teleport Gatekeepers, Info Brokers | Citizens NPCs + Mythic/Dungeon API | Unbound armor stands |
| HUD strings (Floor, Col, HP%, Switch ready) | PlaceholderAPI (display only — **Core Rule 10**) | Cost/gate/reward checks |

## B.1.2 Anti-Crystal Zones (`Verified pattern`)

Boss rooms and lethal labyrinth traps disable Healing and Teleport Crystals.

1. Define the region via **WorldGuard** or **MythicDungeons** instance variable `AntiCrystalZone: true`.
2. Condition every crystal skill with `!inregion` / `!dungeon.var.anticrystal`:

```yaml
SAO_UseHealingCrystal:
  Conditions:
    - variableequals{var=dungeon.var.anticrystal;value=true} false
  CancelConditions:
    - variableequals{var=dungeon.var.anticrystal;value=true} true
  Skills:
    - message{m="&7[&cCardinal&7] &cCrystal usage is blocked in this zone."} @self ?variableequals{var=dungeon.var.anticrystal;value=true}
    - heal{amount=<caster.mhp> * 0.45} @self
    - sound{s=block.glass.break;p=1.35;v=0.8} @self
    - effect:particles{p=dust;color=#5ea8d8;amount=18;speed=0.1;hS=0.5;vS=0.6} @self
```

> **Fail closed (`Core Rule 7`):** If the region lookup throws or the instance cannot be resolved, reject the teleport crystal and log `CARDINAL_CRYSTAL_UNRESOLVED` instead of warping to spawn.

## B.1.3 Switch! Aggro Handoff (`Architecture recommendation`)

Core two-player frontline mechanic replacing raw stat-checking with timed threat swapping.

- **Trigger:** Off-tank activates `SAO_SwitchCombo` (`~onUse` while sneaking) within 6 blocks of the current target holder.
- **State (`CASTER` / `TARGET` scoped):**
  - Previous tank receives `SAO_SwitchRecovery` aura (1.5s knockback resistance + stamina regen + 20% incoming damage reduction).
  - Switching player receives `SAO_SwitchAggro` aura (3.0s threat bonus via `threat{amount=2500;mode=ADD}`) and haste (`speed` amplifier 1, 20 ticks).
- **Cleanup (`Core Rule 6`):** Both auras auto-expire cleanly on duration, death, quit, or boss wipe (`auraremove`).

## B.1.4 Last Attack (LA) Bonus & Deduplication (`Architecture recommendation`)

1. Do **not** grant unique boss relics (e.g., *Coat of Midnight*, *Elucidator*) from a client-clicked reward GUI or unguarded `~onDeath` drop line.
2. Track damage contributors and the final blow UUID inside the **custom plugin listener** watching `MythicMobDeathEvent` (see `§44`).
3. Persist a unique `runId + bossId + killerUuid` idempotency key atomically before awarding the item so crashes or reloads never duplicate LA rewards.

## B.1.5 Object Priority & Durability (Aincrad + Alicization)

| Tier | Priority Range | Example Items | Base Durability |
|---|---|---|---|
| Starter Steel | 1–19 | Anneal Blade | 600–850 |
| Frontline Tempered | 20–39 | Scarlet Lotus Katana | 950–1,200 |
| Legendary Drop / Masterwork | 40–47 | Elucidator, Dark Repulser, Lambent Light, Liberator | 1,180–1,850 |
| Divine Object (Alicization Echo) | 48–55 | Night Sky Sword, Blue Rose Sword, Fragrant Olive Sword, Time Piercing Sword | 1,800–2,000+ |

- Store repair count and current Priority in PDC/Crucible custom NBT, never only inside Lore (`A.1.14`).
- Armament Full Control (`Enhance Armament` / `Release Recollection`) consumes stamina/MP **and** applies a cooldown aura rather than hardcoding `charges: N` on the item (`A.2.4`).

## B.1.6 Persistent Server Storage Pattern (`§72`, `Core Rule 6`)

Replace naive direct `writeFileSync` / in-memory HashMap persistence with **atomic snapshots + rotating backup**:

1. Serialize state to `cardinal-store.tmp.json`.
2. Copy existing `cardinal-store.json` → `cardinal-store.backup.json`.
3. Atomically rename `.tmp` → `cardinal-store.json`.
4. On multi-node proxy deployments, move authoritative writes to **PostgreSQL** with **Redis pub/sub** (`cardinal:floor_events`) for instant cross-server Teleport Gate unlocks.
5. Never flush player data on the main server tick thread; batch writes asynchronously with a clean shutdown flush hook in `onDisable()`.

## B.1.7 Validation Checklist

- [ ] No `GLOBAL` variables hold party, puzzle, or floor-boss instance state.
- [ ] Anti-Crystal enforcement runs server-side before consuming the crystal item.
- [ ] Last Attack relic award uses an idempotent `runId` key in durable storage.
- [ ] Sound keys are lowercase namespaced Bukkit strings (`block.glass.break`).
- [ ] PlaceholderAPI values are read-only HUD labels, never authorization gates.
