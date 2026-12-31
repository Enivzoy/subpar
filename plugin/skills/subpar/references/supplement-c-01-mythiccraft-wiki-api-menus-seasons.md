# Supplement C.1 — MythicCraft Official Wiki API, SkillTrees, Custom Menus & MythicSeasons

Compiled from official MythicCraft wiki pages (`wiki.mythiccraft.io`). Always verify method signatures and YAML fields against your server's installed plugin JARs (**Verify on server**).

Sources covered:
- `https://wiki.mythiccraft.io/mythicdungeons/Introduction-to-API`
- `https://wiki.mythiccraft.io/mythicmobs/Skills/SkillTrees`
- `https://wiki.mythiccraft.io/mythicmobs/Custom-Menus`
- `https://wiki.mythiccraft.io/mythicmobs/API`
- `https://wiki.mythiccraft.io/mythicmobs/API/Placeholders`
- `https://wiki.mythiccraft.io/mythicseasons`
- `https://wiki.mythiccraft.io/mythiccrucible/API`

---

## 1. MythicDungeons Java API (`MythicDungeonsService`)

**Documented** — The published API artifact exposes `net.playavalon.mythicdungeons.api.**` and `net.playavalon.mythicdungeons.player.**`. The main plugin class `MythicDungeons.inst()` is excluded from the API-only jar.

### Gradle / Maven Setup (`compileOnly` / `provided`)
```kotlin
repositories {
    maven("https://mvn.lumine.io/repository/maven/")
}
dependencies {
    compileOnly("net.playavalon:MythicDungeons:2.1.0-SNAPSHOT")
}
```

### Retrieving `MythicDungeonsService`
```java
RegisteredServiceProvider<MythicDungeonsService> provider =
    Bukkit.getServicesManager().getRegistration(MythicDungeonsService.class);

if (provider != null) {
    MythicDungeonsService dungeons = provider.getProvider();
    // Resolve the active party and run with the installed service API before proposing a prompt.
}
```
- **Timing caveat**: `MythicDungeonsService` registers at the end of MythicDungeons' `onEnable()`. If your plugin uses `softdepend`, look up inside a 1-tick delayed task or listen to Bukkit's `ServiceRegisterEvent`, or declare hard `depend: [MythicDungeons]` in `plugin.yml`.
- **Events**: Listen to `DungeonStartEvent`, `PlayerLeaveDungeonEvent`, and party lifecycle events to trigger SAO Last Attack rewards, Anti-Crystal region flags, and proxy synchronization.

---

## 2. MythicMobs SkillTrees (Execution Contexts)

**Documented** — In MythicMobs, a **SkillTree** is the runtime execution context created whenever a trigger fires a skill, mechanic, or metaskill (player-facing RPG talent trees belong to add-ons like MythicRPG).

- Holds **execution flow** (delays, sub-metaskills, branching).
- Holds **skill-scoped variables** (`skill.var.<name>`), isolated from other concurrent runs.
- Tracks **event metadata** (`cancelevent`, trigger entity, targeter context).

### Skill Parameters & Scoped Variables
```yaml
SAO_SwitchStrike:
  Skills:
    - setvariable{var=skill.bonus_mult;val=<skill.mult|1.25>}
    - skill{s=SAO_SwitchFollowup;damage=<skill.damage|12>}
    - message{m="Bonus multiplier: <skill.var.bonus_mult>"} @self
```

### Controlling Branching & Thread Safety
- **`branch=true` / `fork=true`**: Spawns an isolated clone of the SkillTree so variable writes inside the sub-skill do not mutate the parent tree.
- **`forcesync=true` / `sync=true`**: Forces the SkillTree (and inherited child calls) onto the main server tick thread.
- **`delay{ticks=40}`**: Pauses progression of that SkillTree branch without blocking the server thread.

---

## 3. MythicMobs Custom Menus (`plugins/MythicMobs/menus/*.yml`)

**Documented** — Available in MythicMobs Premium (or MythicRPG with MythicMobs Free). Places interactive GUI definitions inside `menus/*.yml`.

```yaml
SAO_TeleportGateMenu:
  Display: "&6Aincrad Teleport Gate"
  Size: 27
  Shared: false
  Schema:
    - '1 1 1 1 1 1 1 1 1'
    - '0 0 A 0 B 0 C 0 0'
    - '1 1 1 1 1 1 1 1 1'
  Icons:
    FILLER:
      Mapping: 1
      Material: GRAY_STAINED_GLASS_PANE
      Display: ''
    FLOOR_1:
      Mapping: A
      Material: EMERALD
      Display: '&aFloor 1 — Town of Beginnings'
      Lore:
        - '&7Safe Zone · Rec. Lv. 2'
      Skills:
        - sound{s=block.portal.travel;p=1.2;v=0.6} @self
        - message{m="Warping to Floor 1..."} @self
    FLOOR_74:
      Mapping: B
      Material: NETHER_STAR
      Display: '&cFloor 74 — Kamdet'
      Skills:
        - setcustommenubutton{slot=13;icon=LOCKED_ICON}
    FLOOR_100:
      Mapping: C
      Material: RED_STAINED_GLASS
      Display: '&4Floor 100 — Ruby Palace'
    LOCKED_ICON:
      Material: BARRIER
      Display: '&cFloor Locked'
```

- **Dynamic updates**: `setcustommenubutton{slot=<index>;icon=<KEY>}` updates an open menu slot live.
- **Opening via MythicRPG**: `/mythicrpg menus open [name] (player)`.
- **Security rule**: Never trust menu item display names as proof of authorization — validate floor unlocks server-side!

---

## 4. MythicMobs Java API (`MythicBukkit`)

```java
import io.lumine.mythic.bukkit.MythicBukkit;
import io.lumine.mythic.bukkit.BukkitAPIHelper;

BukkitAPIHelper api = MythicBukkit.inst().getAPIHelper();
```
- Dynamic YAML values parse through `io.lumine.mythic.api.skills.placeholders.*`:
  - `PlaceholderString`
  - `PlaceholderDouble`
  - `PlaceholderInt`
- Register custom conditions/mechanics by listening to `MythicConditionLoadEvent` / `MythicMechanicLoadEvent` during startup.

---

## 5. MythicMobs Placeholders & PAPI Integration

**Documented** — Remember **Core Rule #10**: PlaceholderAPI is **display only** (never for authorization, costs, rewards, or gates).

| Pattern | Meaning |
|---|---|
| `%mythic_var_<name>%` | Scoped Mythic variable |
| `%mythic_var_world_<name>%` | World-scoped variable |
| `%mythic_var_global_<name>%` | Global variable |
| `%mythic_var_<UUID>_<name>%` | Entity/player UUID-scoped variable |
| `%mythic_spawner_<name>_cooldown%` | Remaining spawner cooldown |
| `%mythic_spawner_<name>_warmupleft%` | Remaining spawner warmup |
| `%mythic_stat_<name>%` | Player stat value |

Custom inline placeholders can be declared in a pack's `placeholders.yml` without Java code.

---

## 6. MythicSeasons (`plugins/MythicSeasons/`)

**Documented** — Client-side seasonal rendering and atmospheric simulation for Paper (leaves physical world chunks unmodified).

- **Seasons & Sub-Seasons**: Spring, Summer, Fall, Winter (`seasons/*.yml`), each split into 5 phases: `START`, `EARLY`, `MIDDLE`, `LATE`, `END`.
- **Visuals & Volumetric Clouds**: Recolors sky, water, grass, foliage, fog, and client-side snow/leaf blocks. On Minecraft 1.21.1+, supports custom ground fog, cumulus, and high cirrus layers.
- **Atmosphere & Claims**: Simulates local temperature, wind, humidity, rain, snow, and storms. WorldGuard / GriefPrevention regions can lock floors to a specific season (ideal for Floor 47 Floria eternal spring or Floor 55/Alpine winter tiers!).
- **Crops & Agriculture**: Controlled via MythicMobs skill rules checking season, sky access, biome, light level, and weather.
- **Configs**: `config.yml`, `calendar.yml`, `temperature.yml`, `seasons/*.yml`, plus bundled `plugins/MythicMobs/packs/MythicSeasons/`.
- **Placeholders & Triggers**: `%ms_...%` (active season, next season, local temperature, calendar date), plus `seasonchanged`, `startEvent_<id>`, `endEvent_<id>`.

---

## 7. MythicCrucible public API

For the provider lookup below, target MythicCrucible 5.13.1 or later. Match the artifact to the installed plugin and retest on the actual Paper build. See the [public API and migration notes](https://wiki.mythiccraft.io/mythiccrucible/API).

### Maven / Gradle Dependency
```kotlin
repositories {
    maven("https://mvn.lumine.io/repository/maven-public/")
}
dependencies {
    compileOnly("io.lumine:MythicCrucible-API:5.13.1-SNAPSHOT")
}
```

### Usage Example
```java
import io.lumine.mythiccrucible.api.MythicCrucibleProvider;
import org.bukkit.inventory.ItemStack;

final class ItemLookup {
    static boolean recognized(ItemStack held) {
        return held != null && MythicCrucibleProvider.get().getItem(held).isPresent();
    }
}
```
For required integrations declare MythicMobs and MythicCrucible dependencies. Resolve the provider during or after your own enable. Refresh caches when items reload. Recognition alone does not grant a reward or establish item ownership.
