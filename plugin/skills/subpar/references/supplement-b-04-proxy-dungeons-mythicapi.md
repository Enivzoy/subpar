# Supplement B — B.4 — Proxy Dungeons & MythicAPI Integration

> **Cross-references:** Read `§30` (Instance lifecycle), `§37` (MythicDungeons ↔ MythicMobs), `§38` (`MythicDungeonsService`), `§44` (MythicMobs API), `§47` (Bridge architecture), and `§72` (Persistence) before implementing.

## B.4.1 Multi-Node Proxy Architecture (`Architecture recommendation`)

```text
[ Velocity / BungeeCord Proxy ]
        │
        ├── aincrad-hub       (Towns, Citizens NPCs, Teleport Gate, Col Shop, PAPI HUD)
        ├── aincrad-inst-01   (MythicDungeons worker: Floors 1–49 Labyrinth & Bosses)
        ├── aincrad-inst-74   (MythicDungeons worker: Floors 50–99 High-Risk Raids)
        └── aincrad-apex-100  (Dedicated shard: Floor 100 Ruby Palace finale)
                │
                ▼
      [ Redis Pub/Sub: cardinal:floor_events ]
      [ PostgreSQL / Atomic JSON Ledger     ]
```

**Why split onto proxy nodes:**
- Avoids the **one-world caveat (`§37.10`)** where dungeon-scope triggers leak across concurrent parties' instances.
- Avoids the **`roomdoor` caveat (`§37.11`)** by giving each boss raid an isolated instance world.
- Keeps boss-raid lag spikes and particle barrages isolated from bustling Town of Beginnings trading hubs.

## B.4.2 MythicDungeons ↔ MythicMobs ↔ Crucible Contract

1. **Full `~onX` Trigger Prefix (`§37.8`):** Always write `~onDungeonStart`, `~onRoomEnter`, `~onRoomEmptied`, `~onDungeonComplete`. Never drop `on`.
2. **Scoped Instance Variables (`§37.7`):** Store boss phase, Anti-Crystal flag, and lever counts with `setdungeonvariable{var=anticrystal;value=true}` — never `GLOBAL`.
3. **Crucible Item Hooks:** Weapon skills read `<dungeon.var.anticrystal>` or a plugin condition before firing Teleport/Healing Crystals or restricted relics.
4. **Mob Placement (`§37.9`):** Room-trigger announcer mobs must physically stand inside the room bounds (+1 block tolerance).

### Boss Room Controller Mob (`Verified pattern`)

```yaml
SAO_BossRoomController_F74:
  Type: ALLAY
  Display: '<gold>Chamber Controller'
  Options:
    Invincible: true
    Silent: true
    NoAI: true
  Skills:
    - setdungeonvariable{var=anticrystal;value=true} @self ~onDungeonStart
    - dungeonbroadcast{m="&c[Cardinal] Anti-Crystal field engaged."} @self ~onRoomFirstEnter
    - summon{type=SAO_Boss_GleamEyes;amount=1;radius=0} @self ~onRoomFirstEnter
    - setdungeonvariable{var=anticrystal;value=false} @self ~onDungeonComplete
```

### Floor Boss Completion Hook (`Verify on server`)

```yaml
SAO_Boss_GleamEyes:
  Type: WITHER_SKELETON
  Display: '&c[F74] The Gleam Eyes'
  Health: 620000
  Level: 82
  BossBar:
    Enabled: true
    Title: '&cThe Gleam Eyes'
    Color: RED
    Style: SEGMENTED_10
  Options:
    PreventOtherDrops: true
    KnockbackResistance: 0.85
  Skills:
    - dungeonbroadcast{m="&6[Cardinal] Floor 74 cleared! Syncing Teleport Gate..."} @self ~onDeath
    - dungeonsignal{signal=floor_74_cleared} @self ~onDeath
    - dungeoncomplete @self ~onDeath
```

## B.4.3 Java Bridge: `MythicDungeonsService` + `MythicMobs` + Redis (`§38`, `§44`, `§45`)

> **Verify on server:** Confirm exact package imports and method signatures against your installed Paper/MythicDungeons/MythicMobs jars before compiling.

```java
// 1. Resolve MythicDungeonsService cleanly through Bukkit ServicesManager (§38.1)
RegisteredServiceProvider<MythicDungeonsService> rsp =
    Bukkit.getServicesManager().getRegistration(MythicDungeonsService.class);
if (rsp == null) {
    logger.severe("MythicDungeonsService missing — failing closed.");
    return;
}
MythicDungeonsService dungeons = rsp.getProvider();

// 2. Listen for MythicMobDeathEvent for idempotent Last Attack (LA) relic award (§44)
@EventHandler
public void onBossDeath(MythicMobDeathEvent event) {
    String mobId = event.getMobType().getInternalName();
    if (!mobId.startsWith("SAO_Boss_")) return;
    if (!(event.getKiller() instanceof Player killer)) return;

    UUID killerId = killer.getUniqueId();
    // Resolve active instance id without guessing world names
    String instanceKey = dungeons.getPlayerInstance(killer)
        .map(inst -> inst.getInstanceId().toString())
        .orElse("hub");

    // Atomic check-and-insert in PostgreSQL/SQLite before granting Crucible item
    boolean newlyClaimed = ledger.recordFirstClearOrLastAttack(instanceKey, mobId, killerId);
    if (!newlyClaimed) return;

    // Publish unlock to Velocity/Bungee hub + sibling nodes
    redis.publish("cardinal:floor_events", JsonPayload.floorCleared(mobId, killerId));
    // Grant Crucible relic server-side using MythicCrucible API (§27)
    crucibleBridge.giveItemSafely(killer, laRewardTable.get(mobId));
}
```

## B.4.4 Proxy Transfer & Failure Recovery Checklist

- [ ] Party snapshot serialized to Redis **before** issuing proxy transfer packet (TTL 30s).
- [ ] Destination worker rejects transfer if instance slot is full or shutting down (`Core Rule 7`: fail closed).
- [ ] Disconnect or timeout inside Anti-Crystal zone returns player safely to the last unlocked town gate on hub reconnect.
- [ ] Floor clear unlock event is **idempotent**: replaying `CARDINAL_FLOOR_CLEARED` twice does not duplicate Col or LA rewards.
- [ ] Temporary blocks (`setblock` / `BlockMask`) and boss bars are cleaned up in `onDungeonEnd`, `onTimeout`, and `onDisable()`.
