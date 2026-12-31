# Part IX — Jujutsu-style systems (§73–77)

## 73. Cursed energy: a complete resource system

Cursed energy is the Jujutsu engine. It should force a choice between reinforcing, attacking, and saving for a domain. The fiction is dark; the mechanics must be legible.

### 73.1 The fantasy

A sorcerer draws on negative emotion, reinforces their body, channels a technique, and risks burnout. Cursed energy is not “mana with a dark name”; it should feel like a risk. A player who spends everything is vulnerable; a player who saves everything is passive.

### 73.2 The resource model

A profile has `ce_current`, `ce_max`, `ce_regen`, `burnout_until`, and `vow_flags`. `ce_max`/`ce_regen` are derived from stats/equipment/progression. `ce_current` is mutable state, clamped to `[0, ce_max]`. `burnout_until` is an epoch millis; a domain sets it.

### 73.3 Stat definitions

```yaml
CURSED_ENERGY_MAX:
  Enabled: true
  Type: STATIC
  Display: 'Cursed Energy'
  BaseValue: 100
  MinValue: 0
  MaxValue: 1000
  Formatting:
    Additive: '+<value> Cursed Energy'
    Rounding: 0

CURSED_ENERGY_REGEN:
  Enabled: true
  Type: STATIC
  Display: 'CE Regeneration'
  BaseValue: 2
  MinValue: 0
  MaxValue: 50
```

The max/regen are stats; the current pool is profile state. Do not store the current pool in a stat; a stat is a computed value, not a mutable balance.

### 73.4 The profile service

```java
final class CursedProfile {
    final UUID uuid;
    double current;
    double max;
    double regen;
    long burnoutUntil;
    Set<String> vows;
    long version;
}
```

Load on join, cache in memory, write asynchronously on change/death/logout. A write should include the version to avoid lost updates. Do not query the database per skill cast.

### 73.5 Regeneration

Regen can be passive (every N ticks), meditative (sneak/stand still), or on-hit. Use a scheduled task per online player at a low frequency (e.g., every 20 ticks), or an aura on the player. A per-tick task for every player is wasteful; 1s is enough for a resource that changes on cast.

### 73.6 Costs

A cost can be flat, percentage, or upkeep. A flat cost is predictable; a percentage scales with max. Use a `ce_cost` field on each technique and a single `trySpend` method. A failed spend returns false without side effects. A successful spend clamps and persists.

### 73.7 Reinforcement

Reinforcement is a defensive stance: spend CE to reduce incoming damage or increase resistance. Implement as a `DAMAGE_MODIFIER` aura with a duration/upkeep. A permanent reinforcement is a stat; a temporary one is a decision. Cap the reduction (e.g., 60%) so it cannot reach immunity.

### 73.8 Output

Output is offensive: spend CE to increase damage, add a property, or bypass a defense. Use a `DAMAGE_BONUS`/`DAMAGE_MODIFIER` aura. A “spend 50 CE for +50% damage for 5s” is legible. A hidden multiplier is not.

### 73.9 Black Flash

A critical hit that distorts space. Implement as a chance proc on melee hit (e.g., 10–15%), 2.5× damage, a black/red lightning visual, a sound, and a short “distortion” buff. Add an internal cooldown (2–5s) so it is a moment, not a constant. The reference is a 0.000001s timing window; a Minecraft chance is the practical translation.

### 73.10 Reverse cursed technique

RCT heals by reversing energy. Implement as a high-cost self-heal over time with a cast/channel. It should be inefficient in combat (e.g., 80 CE for 30% health over 5s) or require a setup. A free full heal trivializes a dungeon; a heal that can be interrupted is counterplay.

### 73.11 Burnout

After a domain/ultimate, set `burnout_until = now + 30_000` (configurable). Every technique checks `now >= burnout_until`; a blocked cast shows the remaining time. Burnout is the cost that makes a domain a commitment. A domain without burnout is a spammable win button.

### 73.12 Binding vows

A vow is a restriction that grants power. Examples: “only against curses +20% damage”, “no weapons +30% CE”, “below 30% health +50% output”. Implement as a `vow_flags` set and conditional stats/abilities. A vow that is always satisfied is free power; make it a real restriction.

### 73.13 Domain cost

A domain costs a large CE amount (e.g., 80% of max), a cast time (1–2s), and a burnout. It may require a hand sign/item and a clear arena. A failed domain should fail without consuming the full cost, or consume a partial cost; define the risk.

### 73.14 UI

Show current/max CE, the cost of the selected technique, the burnout timer, and the reinforcement/vow state. Use an action bar/boss bar/scoreboard. A player who cannot see the resource cannot make the decision. Update on change, not every tick.

### 73.15 Persistence

Persist `ce_max`, `ce_regen`, unlocks, and vows; usually do not persist `ce_current` (start a run at full or a configured value). If you persist current, log out/in can refill; decide the rule. Persist burnout only if it should survive a restart; a dungeon restart may reset it.

### 73.16 A full YAML sketch

```yaml
CE_Spend_50:
  Conditions:
    - variableInRange{var=caster.ce_current;value=50to999999} true
  Skills:
    - variablesubtract{var=caster.ce_current;amount=50} @self
    - message{m="<gray>CE: <aqua><caster.var.ce_current></aqua>/<caster.var.ce_max>"} @self
```

This is the simplest spend. For a competitive server, use a plugin-side `trySpend` to avoid a check-then-act race between two clicks.

### 73.17 The Java service

```java
boolean trySpend(UUID playerId, double cost) {
    CursedProfile p = cache.get(playerId);
    if (p == null || p.current < cost) return false;
    p.current -= cost;
    p.version++;
    markDirty(p);
    return true;
}
```

The service is the authority. Mythic skills call a custom mechanic/condition or a command bridge; they do not mutate the profile directly unless the variable is a mirror.

### 73.18 Testing

Test full/empty, exactly the cost, a failed cast, a double click, a domain burnout, a logout/login, a death, a reload, a restart, and a second player. Test the regen at 0/max, the cap, and the UI. Test Black Flash over 1000 hits.

### 73.19 Balance

A resource system is balanced when spending and saving are both viable. If the best play is always “dump everything”, the regen/cost is wrong. If the best play is always “save for the domain”, the non-domain techniques are too weak. Tune the cost/regen/impact triangle.

### 73.20 Checklist

Fantasy; profile; stats; regen; costs; reinforcement; output; Black Flash; RCT; burnout; vows; domain; UI; persistence; YAML; Java; tests; balance.

---

## 74. Projection Sorcery: the 24-frame path engine

Naoya’s Projection Sorcery is a movement technique with a ruleset: 24 frames per second, a pre-set path, and a freeze for anyone who disobeys. It is a perfect fit for a plugin-side path engine.

### 74.1 The source

Projection Sorcery divides one second into 24 frames using the user’s field of view. The user traces a predetermined set of movements into those frames and executes them in one second, appearing unnaturally fast. Anything touched by the user’s palm must also obey the 24 FPS rule while moving; failure freezes the subject inside a frame for one second. The path cannot be adjusted once started; ignoring physics can freeze the user.

### 74.2 The 24-frame rule

24 frames per second = one frame every ~41.67ms. Minecraft runs at 20 ticks/s (50ms). You cannot represent 24 frames exactly on the tick clock. Choose:

- **Rules-accurate:** a plugin interpolates 24 positions per second, independent of ticks.
- **Tick-native:** 24 frames over 24 ticks (1.2s), easier to implement but slower than the fiction.

Document the choice; do not mix them.

### 74.3 The predetermined path

At activation, capture/commit a path of 24 waypoints (or 24 velocity/position samples). Once committed, the player cannot steer. A path can be generated from the player’s current input/yaw or authored as a dash pattern. The commitment is the risk: a bad path is punished.

### 74.4 The touch rule

While active, any entity touched by the player’s palm must obey 24 FPS. In Minecraft, check entities within a small radius (1.0–1.5 blocks) on each frame. Apply a “frame” state to those entities. A player who is already moving normally is “disobeying”; the freeze is the enforcement.

### 74.5 The freeze

Freeze the target for 1 second (20 ticks): no movement/actions (stun), a glass/film visual, and a “frame” marker. The freeze is a punishment, not a stun-lock; after 1s, the target resumes. A boss may be immune or have a shortened freeze.

### 74.6 Hit the frame

Hitting a frozen target breaks the frame and deals bonus damage. In Minecraft, check a `FrozenFrame` aura/state on the target; the next hit deals 1.5×/2× and removes the state. The reference says hitting the frame heavily injures the target; a bonus-damage hit is the translation.

### 74.7 The risks

The path cannot be adjusted; a wall/void collision can freeze the user. If the path ignores physics too much, the user freezes. Add a collision check; if the next frame is inside a block/outside the world, end the path and apply a self-freeze/cooldown. This is the counterplay.

### 74.8 The Minecraft mapping

A plugin-side `ProjectionSession` stores: player, start time, 24 waypoints, frame index, hit set, speed stage, and a task handle. The task runs at the frame interval (or every tick with interpolation), moves the player, checks collisions, and applies touch effects. A Mythic skill provides the visuals/sounds.

### 74.9 The tick math

If using tick-native: 24 frames over 24 ticks, one frame per tick. If rules-accurate: a repeating task every 1 tick moves the player along an interpolated path; the “frame” index advances by `24/20 = 1.2` per tick. Use a fractional accumulator; do not round each tick or the path will drift.

### 74.10 The path engine

```java
final class ProjectionPath {
    final List<Vector> frames; // 24 offsets or absolute points
    final long startNanos;
    final double frameNanos = 1_000_000_000d / 24d;
    int frameAt(long now) { return (int)((now - startNanos) / frameNanos); }
}
```

The path is immutable. The session advances the frame index from the clock, not from a counter that can drift. A pause/lag spike should skip frames, not slow the path.

### 74.11 Input capture

To feel like the fiction, the path should reflect the player’s intended movement. Capture the player’s yaw/input for a short “planning” window (e.g., 0.5s) and build 24 waypoints from the movement vector. Or use a fixed dash pattern (forward 10 blocks, then curve). A fully free path is hard to validate; a semi-fixed path is more reliable.

### 74.12 Execution

On activation: check cooldown/CE, capture the path, freeze the player’s normal movement (if possible), start the task, play the “projection” sound, and show a trail. On each frame: move to the next point, check collision, select entities in touch radius, apply the frame state, play the glass SFX. On end: restore movement, start the cooldown.

### 74.13 Collision and physics

Check the next point for a solid block, lava, void, or a protected region. If blocked, stop at the last safe point and apply a self-freeze/cooldown. Do not teleport through walls; that is the exploit. A path that ends inside a block should push the player to the nearest safe location.

### 74.14 The glass SFX

The user asked for “glass sfx speed them up gradually”. Use a glass chime per frame or per few frames, with pitch rising as the speed stage increases:

```yaml
- sound{s=block.glass.break;v=0.6;p=1.0} @self
- sound{s=block.amethyst_block.chime;v=0.4;p=1.2} @self
```

For a rising pitch, send a different sound line per stage or compute the pitch in the plugin and pass it as a skill parameter. Do not play 24 loud sounds per second; use every 2nd/3rd frame and a volume that does not clip.

### 74.15 The speed ramp

Each successful frame/checkpoint increases a `proj_stage` (0–4). Apply a temporary `MOVEMENT_SPEED` modifier per stage, capped. The ramp rewards a clean path; a collision resets/ends it. Restore the baseline on every exit path. Do not apply a permanent speed modifier.

### 74.16 The freeze implementation

Options: `stun` (Mythic), a high slowness + jump prevention, a plugin-side movement lock, or a `Freeze` mechanic. The most reliable is a plugin-side lock: cancel movement/teleport the player back, block actions, and show a glass cage. A pure potion slow can be countered by jumping/items. Test the exact lock.

### 74.17 The domain

Naoya’s domain, `Time Cell Moon Palace`, is a womb-like barrier with a giant eye; its sure-hit is unblockable film gauges that apply Projection Sorcery on a cellular level. In Minecraft: a closed domain where every player is forced into 24-frame movement; failing a frame freezes/damages; film-gauge particles; a sure-hit damage tick. See section 77.11.

### 74.18 Testing

Test a clean path, a wall collision, a void, a lag spike, a target at the edge, a target already frozen, a boss immune, a disconnect, a death, a reload, and a second player. Test the sound pitch/volume and the speed ramp. Test the freeze lock with a player trying to jump/use items.

### 74.19 Balance

A 1s freeze is strong; a 24-frame dash with a 1s freeze on touch can chain-lock a group. Add a per-target freeze cooldown (e.g., 3s), a boss immunity/shortened duration, and a path cooldown. The counterplay is the committed path and the collision risk.

### 74.20 A Java sketch

```java
final class ProjectionSession {
    final Player player;
    final List<Location> frames;
    final long startNanos;
    final Set<UUID> hit = new HashSet<>();
    int stage;
    BukkitTask task;

    void tick() {
        int frame = (int)((System.nanoTime() - startNanos) / (1_000_000_000d / 24d));
        if (frame >= frames.size()) { end(); return; }
        Location next = frames.get(frame);
        if (blocked(next)) { selfFreeze(); end(); return; }
        player.teleport(next);
        for (Entity e : next.getWorld().getNearbyEntities(next, 1.2, 1.2, 1.2)) {
            if (e.equals(player) || hit.contains(e.getUniqueId())) continue;
            hit.add(e.getUniqueId());
            freeze(e, 20);
            playGlass(player, stage);
        }
        stage = Math.min(4, stage + 1);
    }
}
```

This is a sketch, not production code: it needs thread safety, a safe teleport, a movement lock, and cleanup. The design is the point.

---

## 75. Domain Expansion framework

A domain is a temporary, bounded ruleset with a sure-hit. In Minecraft, it is a session with a barrier, a radius, a duration, a cost, a sure-hit effect, and a burnout.

### 75.1 The definition

A domain definition: ID, owner, barrier type (closed/open), radius, duration, CE cost, cast time, sure-hit skill, visual/sound, clash strength, and counterplay flags. The definition is content; the session is runtime.

### 75.2 The requirements

The caster must have enough CE, not be in burnout, be in a valid area, and not be in another domain. A domain may require a hand sign/item, a clear line of sight, or a minimum mastery. Fail with a clear reason.

### 75.3 The barrier

A closed barrier is a bounded arena (walls/ceiling/floor) that traps participants. An open barrier has no outer shell but still has a sure-hit (Sukuna/Kenjaku in the reference). In Minecraft, a closed domain can use barrier blocks/glass/world border; an open domain uses a radius + a visual shell.

### 75.4 The innate domain

The environment reflects the caster: a shrine, a void, a coast, a courtroom, a film reel. Build it with blocks/tiles/schematics/particles. The environment is presentation; the sure-hit is the rule. Do not let the build block the sure-hit or trap the caster.

### 75.5 The sure-hit

Within the domain, the caster’s technique is guaranteed to hit. In Minecraft, apply a targeted effect to all valid entities in the domain, ignoring dodge/cover/invulnerability (or respecting a countermeasure). The sure-hit can be damage, a status, a rule, or an information transfer. It must be periodic or triggered, not a single instant.

### 75.6 Lethal versus non-lethal

A lethal domain has a sure-kill/damage effect; a non-lethal domain enforces a rule (a trial, a game, a wager). A non-lethal domain can still be dangerous. Choose the type and make it clear to the player.

### 75.7 Incomplete domains

An incomplete domain has no full barrier or no embedded technique, so no sure-hit (in the reference, Megumi’s Chimera Shadow Garden). In Minecraft, an incomplete domain can be a partial arena with a buff but no guaranteed hit. Use it as a progression step.

### 75.8 Open barrier

An open domain has no outer shell but retains the sure-hit. In Minecraft, use a radius/particle shell and a “domain core” object; players can flee the radius, but the sure-hit applies while inside. An open domain is harder to trap players in; give it a larger radius or a pull.

### 75.9 Activation

A cast time (1–2s), a hand sign/item, a sound/title, and a CE cost. During the cast, the caster is vulnerable/interruptible. On completion, create the session, build/visualize the barrier, apply the sure-hit, and start the duration. A failed cast refunds/partially refunds.

### 75.10 Lifecycle

```text
IDLE -> WINDUP -> EXPANDING -> ACTIVE -> COLLAPSING -> BURNOUT
                      |            |
                      v            v
                   ABORTED      EXPIRED
```

Every state has a timeout and a cleanup. `endDomain(id, reason)` is idempotent. A disconnect/death/dungeon end must end the domain or transfer it safely.

### 75.11 The sure-hit implementation

A repeating task (every 10–20 ticks) selects valid entities in the domain and applies the effect. For a damage domain, use `damage` with `ignoreArmor`/true damage and a per-target tick cap. For a control domain, apply a stun/slow/aura. For a rule domain, open a GUI/dialog and enforce the choice.

### 75.12 Domain clash

When two domains overlap, the sure-hits cancel and the barriers strain. Compare `clashStrength` (mastery × CE spent × relic/terrain). The stronger domain overwhelms the weaker; the loser’s sure-hit is disabled and the barrier may collapse. In Minecraft, a plugin can compare values, disable both sure-hits, and play a clash animation. Do not let two domains stack sure-hits.

### 75.13 Countermeasures

Simple Domain (a small barrier that neutralizes the sure-hit for a short time), Hollow Wicker Basket (a stationary older counter), Falling Blossom Emotion (auto-counter), and Domain Amplification (a shroud that neutralizes techniques, not a domain). Implement as auras/items with a duration, a movement restriction, and a break condition.

### 75.14 Burnout

After the domain ends, the caster’s technique is unstable/burned out for a period. Set `burnout_until`; block techniques; show the timer. A domain without burnout is a spammable win button. The reference says even an incomplete domain exhausts the technique.

### 75.15 Visuals

Use a skybox/particle shell, a custom block build, a title, a sound, and a boss bar. A closed domain can use a schematic/tile; an open domain uses particles/display entities. The visual should communicate the boundary and the sure-hit. Do not rely on a single particle.

### 75.16 Cleanup

Remove the barrier/blocks, restore the skybox, remove auras, cancel tasks, close menus, restore gravity/flight, and clear the boss bar. Restore any blocks the domain replaced (use a snapshot/undo). A domain that leaves a wall behind is a grief.

### 75.17 Testing

Test activation, interruption, duration, sure-hit, countermeasure, clash, burnout, death, disconnect, dungeon end, reload, restart, and two domains. Test the barrier with a player trying to escape/enter. Test the cleanup.

### 75.18 Balance

A domain is a high-cost, high-impact ability. It should have a cast time, a large cost, a duration, a burnout, and a counterplay. A domain that one-shots a boss without a mechanic is a design failure; a domain that does nothing is a waste.

### 75.19 Pitfalls

No sure-hit; a sure-hit that stacks; a barrier that traps the caster; a domain that survives death; a clash that doubles damage; no burnout; a cleanup that leaves blocks; a visual that hides the hit.

### 75.20 Checklist

Definition; requirements; barrier; innate domain; sure-hit; lethal/non-lethal; incomplete/open; activation; lifecycle; implementation; clash; counters; burnout; visuals; cleanup; tests; balance.

---

## 76. Sukuna’s Malevolent Shrine

Malevolent Shrine is the canonical open-barrier lethal domain. In Minecraft, it is a 200-block-radius shrine that repeatedly cleaves/dismantles everything inside. It is a server-wide event, not a duel cooldown.

### 76.1 The source

Sukuna’s domain manifests a distorted Buddhist shrine. It is an open-barrier domain with a 200-meter radius; anything inside is repeatedly slashed by Cleave and Dismantle. Cleave adjusts to the target’s toughness; Dismantle is a ranged slash. The sure-hit is the slashes.

### 76.2 The 200-block radius

A 200-block radius is enormous in Minecraft (400 blocks across). It can cover a boss arena, a town, or a dungeon. Use a configurable radius (e.g., 30–80 for a server) and a clear boundary. Do not literally cleave a 200-block radius on a survival server without protection.

### 76.3 The open barrier

No outer shell. Use a particle/visual boundary and a “shrine” core. Players can run out of the radius, but the sure-hit applies while inside. An open domain is harder to trap; pair it with a pull/slow or a confined arena if the design needs a duel.

### 76.4 The shrine build

A bone/obsidian/nether-brick shrine with a torii-like frame, skulls, and red lighting. Use a schematic/tile for the core; the radius is particles. The shrine should be visible from the center and despawn on collapse. Do not build a 200-block shrine of blocks; use a compact center + a visual shell.

### 76.5 Cleave

Cleave adjusts to the target’s toughness: a fragile target is cut easily, a tough target takes a deeper cut. In Minecraft, use `PercentDamage` (a % of max health) capped, or a damage formula based on the target’s defense/health. A flat damage that one-shots a low-health player but not a boss is the wrong feel.

### 76.6 Dismantle

Dismantle is a ranged slash: a projectile/line that cuts targets at a distance. In Minecraft, use a `slash`/`projectile`/`@LivingInLine` effect with a visual arc. It should hit multiple targets in a line, not just one.

### 76.7 The sure-hit

Every valid entity in the radius is hit on an interval (e.g., every 10 ticks). The sure-hit ignores dodge/cover but can be reduced by reinforcement/domain countermeasures. Apply a per-target tick cap; do not hit every tick. Use a `domain_hit` aura to track the interval.

### 76.8 Duration

A domain lasts a configured duration (e.g., 20–30s). The reference is a battle-length domain; a Minecraft domain should be shorter. A boss domain can last a phase. End with a collapse animation and burnout.

### 76.9 Cost

A large CE cost (e.g., 80% max), a cast time, and a burnout. Sukuna is an exception in the fiction; a player should not spam it. If the server has a “Sukuna” boss, the boss can ignore the cost; a player cannot.

### 76.10 Activation

A hand sign (sneak + item), a title (“Malevolent Shrine”), a shrine build, a sound, and a CE deduction. The caster is vulnerable during the cast. A failed cast refunds/partially refunds. A domain in a protected region/dungeon may be blocked by the region owner.

### 76.11 Targets

`@EntitiesInRadius{r=<radius>;target=players,mythic;ignore=...}`. Exclude the caster, party members (if a friendly domain), and protected NPCs. A domain that hits allies is a design choice; state it. A domain that hits through walls is the sure-hit; state it.

### 76.12 Damage math

A practical formula:

```text
cleave = clamp(target.maxHealth * 0.04, 2, 40)
dismantle = weaponDamage * 1.5
hit = (cleave + dismantle) * (1 - target.reinforcement)
```

This is a design example. A 4% max-health cleave is dangerous on a boss but capped; a flat dismantle keeps it threatening. Test on a player, a mob, and a boss.

### 76.13 Visuals

A red/black skybox, a shrine, bone particles, slash arcs, screen shake (careful), and a boss bar with the domain name/time. The sure-hit should have a visible slash, not just a health drop. A player should know they are inside.

### 76.14 Sound

A low drone, a bell, a slash, and a collapse. Use a custom sound if available; a vanilla combination can work. Do not play a loud sound every tick; use an interval.

### 76.15 Domain clash

Against another domain, compare clash strength. If Malevolent Shrine wins, the other sure-hit is disabled; if it loses, its sure-hit is disabled. Both barriers strain; the loser may collapse. Do not let both sure-hits apply. A clash is a dramatic moment; give it a visual/sound.

### 76.16 Counterplay

Run out of the radius, use Simple Domain/Hollow Wicker Basket, reinforce, or break the shrine core (if the design allows). A domain with no counterplay is a cutscene. A 200-block radius with no exit is a server event; use a smaller radius for a duel.

### 76.17 The plugin

The plugin owns: domain session, radius, target set, tick interval, damage, clash, cleanup, burnout. Mythic owns: shrine visual, slash particles, sounds, the caster’s animation. Dungeons owns: the arena/instance if used. Do not put the sure-hit only in a delayed YAML chain.

### 76.18 A YAML sketch

```yaml
MalevolentShrine_Tick:
  Skills:
    - slash{y=1;w=6;h=3;a=180;radius=3;oP=[ - particle{p=SWEEP_ATTACK;a=5} ]} @EntitiesInRadius{r=40;target=players,mythic}
    - damage{a=8;element=SLASH;ignoreArmor=true} @EntitiesInRadius{r=40;target=players,mythic}
    - sound{s=entity.player.attack.sweep;v=1;p=0.6} @self
```

This is a simplified tick. In production, use a plugin-side radius/interval and a per-target cap; the YAML tick can double-hit.

### 76.19 Testing

Test inside/outside, a party member, a protected NPC, a boss, a countermeasure, a clash, a death, a disconnect, a dungeon end, a reload, a restart, and a 40-player radius. Test the damage on low/high health and the cleanup.

### 76.20 Checklist

Source; radius; open barrier; shrine; cleave; dismantle; sure-hit; duration; cost; activation; targets; damage; visuals; sound; clash; counterplay; plugin; tests.

---

## 77. Other domains and anti-domain techniques

Use these as design templates, not as a checklist to implement all at once. Each domain should have a distinct rule, not just a damage number.

### 77.1 Unlimited Void (Gojo)

A void of infinite information; the target is overwhelmed and immobilized. In Minecraft: a closed domain that applies a stun/slow + blindness/nausea, no direct damage, and an “information” boss bar. The sure-hit is the stun; a lethal follow-up is separate. Counterplay: a domain clash or an anti-domain technique.

### 77.2 Chimera Shadow Garden (Megumi)

An incomplete shadow domain with clones and shadows. In Minecraft: a partial arena with shadow clones, a movement slow, and no sure-hit (incomplete). Use it as a progression step: the player learns the barrier before the sure-hit.

### 77.3 Horizon of the Captivating Skandha (Dagon)

A coastal domain with endless fish shikigami. In Minecraft: a water/coast arena, a sure-hit swarm, and a “death by a thousand fish” DoT. The sure-hit is the swarm; a player can fight the shikigami but not escape the rule easily.

### 77.4 Self-Embodiment of Perfection (Mahito)

A domain of soul touch. In Minecraft: a sure-hit that applies a “soul transfiguration” debuff (max health/speed changes) or a forced shape. Use a custom aura and a visual hand. Counterplay: an anti-domain technique or a strong will check.

### 77.5 Coffin of the Iron Mountain (Jogo)

A volcano domain. In Minecraft: a closed arena with heat/lava, a sure-hit burn, and a “the floor is lava” rule. Use a fire resistance check or a safe platform. The sure-hit is the heat; the arena is the hazard.

### 77.6 Deadly Sentencing (Higuruma)

A courtroom domain that puts the target on trial. In Minecraft: a non-lethal domain with a GUI/dialog, a charge, a verdict, and a penalty (confiscation/death penalty). The sure-hit is the rule, not damage. This is a great template for a non-combat domain.

### 77.7 Idle Death Gamble (Hakari)

A pachinko domain with a jackpot. In Minecraft: a non-lethal domain with a minigame, a jackpot buff (infinite CE/regen), and a fail state. The sure-hit is the information/rule. Use a GUI or a physical machine. It is a template for a “gambling” support domain.

### 77.8 Authentic Mutual Love (Yuta)

A domain of copied techniques. In Minecraft: a domain that grants the caster a random copied ability from a pool, or applies a “copy” debuff to the target. The sure-hit is the technique; the pool is the content. Use a cooldown/limit.

### 77.9 Womb Profusion (Kenjaku)

A gravity/curse domain. In Minecraft: a closed arena with gravity manipulation (levitation/pull), a sure-hit crush, and a “womb” visual. Use a plugin-side gravity/velocity control; test the player’s ability to move.

### 77.10 Threefold Affection (Yorozu)

A construction domain with a perfect sphere. In Minecraft: a domain that builds a construct/arena and a sure-hit “perfect sphere” attack. Use a schematic/tile and a charge-up. The construction is the visual; the sphere is the hit.

### 77.11 Time Cell Moon Palace (Naoya)

A womb-like domain with a giant eye; the sure-hit is unblockable film gauges that apply Projection Sorcery on a cellular level. In Minecraft: a closed domain where every player is forced into 24-frame movement; failing a frame freezes/damages; film-gauge particles; a sure-hit tick. Pair it with the Projection Sorcery path engine (section 74).

### 77.12 Domain clash

When two domains overlap, the sure-hits cancel; compare mastery/CE/terrain. The stronger domain overwhelms the weaker. In Minecraft, disable both sure-hits, play a clash animation, and resolve after a short contest. Do not let both sure-hits stack.

### 77.13 Simple Domain

A small personal barrier that neutralizes the sure-hit for a short time. In Minecraft: an aura/item that blocks the domain’s sure-hit, with a movement restriction and a duration. A Simple Domain can be broken by a stronger domain/clash.

### 77.14 Hollow Wicker Basket

An older anti-domain technique: a stationary basket that neutralizes the sure-hit. In Minecraft: a stationary aura with a “don’t move” rule; moving breaks it. It is a counterplay for a player who needs to survive, not escape.

### 77.15 Falling Blossom Emotion

An auto-counter that attacks the barrier. In Minecraft: a reactive aura that reduces/negates the sure-hit and reflects a portion. Use a short duration and a cooldown; a permanent reflect is too strong.

### 77.16 Domain Amplification

A shroud that neutralizes techniques, not a domain. In Minecraft: an aura that reduces incoming technique damage and prevents sure-hit marks, at the cost of not using your own technique. It is a trade-off, not a free defense.

### 77.17 A design table

```text
Domain              | Type      | Sure-hit              | Counterplay
Unlimited Void      | Lethal    | stun/info overload    | clash, simple domain
Malevolent Shrine   | Lethal    | cleave/dismantle      | leave radius, anti-domain
Chimera Shadow      | Incomplete| clones/shadows        | no sure-hit
Horizon Skandha     | Lethal    | fish swarm            | anti-domain, AoE
Self-Embodiment     | Lethal    | soul touch            | anti-domain, will
Coffin Iron Mountain| Lethal    | heat/burn             | fire resistance, anti-domain
Deadly Sentencing   | Non-lethal| trial/verdict         | argue, evidence
Idle Death Gamble   | Non-lethal| pachinko/jackpot      | play, survive
Authentic Mutual    | Lethal    | copied technique      | clash, anti-domain
Womb Profusion      | Lethal    | gravity crush         | anti-domain, mobility
Threefold Affection | Lethal    | perfect sphere        | anti-domain, cover
Time Cell Moon      | Lethal    | 24-frame freeze       | anti-domain, frame skill
```

### 77.18 Implementation notes

Each domain needs a session, a sure-hit interval, a countermeasure check, a clash check, and a cleanup. Do not build 12 domains before one works. Implement `Unlimited Void` (stun) and `Malevolent Shrine` (damage) first; they cover the two main patterns.

### 77.19 Testing

Test each domain’s activation, sure-hit, countermeasure, clash, death, disconnect, dungeon end, reload, and restart. Test the visual boundary and the cleanup. Test a non-lethal domain’s GUI/verdict.

### 77.20 Checklist

Rule; type; sure-hit; counterplay; clash; cost; duration; burnout; visual; cleanup; tests.

---
