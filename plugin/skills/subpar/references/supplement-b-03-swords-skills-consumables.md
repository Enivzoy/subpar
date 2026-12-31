# Supplement B — B.3 — SAO & Alicization Swords, Skills & Consumables (Corrected Mythic Grammar)

> **Strictly compliant with `A.1` (Lore Display Contract) and `A.2` (Correct Mythic implementation grammar):**
> - No `Display` duplicated inside `Lore`.
> - Triggers placed on item `Skills:` lines (`~onSwing`, `~onUse`, `~onAttack`), never inside metaskills.
> - Slot + explicit operation on all `Attributes:` (`MainHand: ATTACK_DAMAGE: N ADD`, `ATTACK_SPEED: N MULTIPLY_BASE`).
> - Percentage weapon skills use `<caster.damage> * N`, **never** flat `damage{amount=1.5}` or `PercentDamage`.
> - Multi-hit skills use `repeat=N;repeatInterval=T;preventImmunity=true` (verify `N` vs `N+1` off-by-one on server).
> - Lowercase namespaced Bukkit sound keys only (`entity.player.attack.sweep`).
> - No native `charges:` field on items — use a cooldown or aura with charges (`A.2.4`).

---

## B.3.1 Canonical & Alicization Swords (MythicCrucible)

```yaml
SAO_Elucidator:
  Id: NETHERITE_SWORD
  Type: ITEM
  Display: '&6Elucidator'
  Group: 'Aincrad_Legendary'
  Attributes:
    MainHand:
      ATTACK_DAMAGE: 14 ADD
      ATTACK_SPEED: 0.28 MULTIPLY_BASE
  Lore:
    - '&7One-Handed Sword'
    - ''
    - '&c❁ +14 Attack Damage'
    - '&e⚔ ×28% Attack Speed'
    - '&7Priority: &e44 &8· &7Durability: &f1350'
    - ''
    - '&9USE >> &6Vorpal Strike &a8s'
    - '&7  └ [ ATTACK ]'
    - ''
    - '&7Lunge forward with a crimson sonic'
    - '&7thrust dealing &6310% &7Damage and'
    - '&7heavy stagger.'
    - ''
    - '&8&oForged in shadow beneath the 74th'
    - '&8&oLabyrinth.'
  Skills:
    - skill{s=SAO_VorpalStrike} @self ~onUse

SAO_NightSkySword:
  Id: NETHERITE_SWORD
  Type: ITEM
  Display: '&bNight Sky Sword'
  Group: 'Aincrad_Divine'
  Attributes:
    MainHand:
      ATTACK_DAMAGE: 18 ADD
      ATTACK_SPEED: 0.42 MULTIPLY_BASE
  Lore:
    - '&7One-Handed Sword · Divine Object'
    - ''
    - '&c❁ +18 Attack Damage'
    - '&e⚔ ×42% Attack Speed'
    - '&7Priority: &b52 &8· &7Durability: &f2000'
    - ''
    - '&9SWING >> &bDark Horizon'
    - '&7  └ [ ATTACK ]'
    - ''
    - '&7Sweep absorbed night-sky energy in'
    - '&7a crescent arc for &b120% &7Damage.'
    - ''
    - '&9USE >> &bEnhance Armament &a22s'
    - '&7  └ [ POWER ABILITY ]'
    - ''
    - '&7Unleash &b6x85% &7Void-aligned slashes'
    - '&7and blind nearby foes for 2s.'
    - ''
    - '&8&oCarved from the apex bough of the'
    - '&8&oGigas Cedar.'
  Skills:
    - skill{s=SAO_NightSkyArc} @self ~onSwing
    - skill{s=SAO_EnhanceNightSky} @self ~onUse

SAO_BlueRoseSword:
  Id: DIAMOND_SWORD
  Type: ITEM
  Display: '&bBlue Rose Sword'
  Group: 'Aincrad_Divine'
  Attributes:
    MainHand:
      ATTACK_DAMAGE: 16 ADD
      ATTACK_SPEED: 0.34 MULTIPLY_BASE
  Lore:
    - '&7One-Handed Sword · Divine Object'
    - ''
    - '&c❁ +16 Attack Damage'
    - '&e⚔ ×34% Attack Speed'
    - '&7Priority: &b50 &8· &7Durability: &f1950'
    - ''
    - '&9USE >> &bRelease Recollection &a32s'
    - '&7  └ [ POWER ABILITY ]'
    - ''
    - '&7Bloom crystalline frost roses in an'
    - '&78m radius, rooting foes and dealing'
    - '&b12x60% &7Frost Damage.'
    - ''
    - '&8&oBound in eternal northern mountain'
    - '&8&oice.'
  Skills:
    - skill{s=SAO_ReleaseBlueRose} @self ~onUse

SAO_FragrantOliveSword:
  Id: GOLDEN_SWORD
  Type: ITEM
  Display: '&bFragrant Olive Sword'
  Group: 'Aincrad_Divine'
  Attributes:
    MainHand:
      ATTACK_DAMAGE: 17 ADD
      ATTACK_SPEED: 0.38 MULTIPLY_BASE
  Lore:
    - '&7One-Handed Sword · Divine Object'
    - ''
    - '&c❁ +17 Attack Damage'
    - '&e⚔ ×38% Attack Speed'
    - '&7Priority: &b51 &8· &7Durability: &f1900'
    - ''
    - '&9USE >> &6Olive Blossom Tempest &a30s'
    - '&7  └ [ POWER ABILITY ]'
    - ''
    - '&7Shatter into golden petals dealing'
    - '&618x40% &7Damage along a sweeping gale.'
    - ''
    - '&8&oBlessed by the southern wind.'
  Skills:
    - skill{s=SAO_OliveBlossomTempest} @self ~onUse

SAO_TimePiercingSword:
  Id: IRON_SWORD
  Type: ITEM
  Display: '&bTime Piercing Sword'
  Group: 'Aincrad_Divine'
  Attributes:
    MainHand:
      ATTACK_DAMAGE: 15 ADD
      ATTACK_SPEED: 0.54 MULTIPLY_BASE
  Lore:
    - '&7Rapier · Divine Object'
    - ''
    - '&c❁ +15 Attack Damage'
    - '&e⚔ ×54% Attack Speed'
    - '&7Priority: &b49 &8· &7Durability: &f1800'
    - ''
    - '&9USE >> &bTime-Split Thrust &a20s'
    - '&7  └ [ ATTACK MOVESET ]'
    - ''
    - '&7Deliver &b5x95% &7staggered temporal'
    - '&7thrusts and slow targets by 40%.'
    - ''
    - '&8&oEngraved with the hands of a stopped'
    - '&8&oSanctuary clock.'
  Skills:
    - skill{s=SAO_TimeSplitThrust} @self ~onUse
```

---

## B.3.2 Corrected MythicMobs Sword Skills & Sacred Arts

> **Verify on server:** `repeat=N` with `repeatInterval>=1` may fire `N+1` times on certain Mythic builds (`A.2.3`). Adjust to `N-1` after measuring hits on a training dummy.

```yaml
SAO_VorpalStrike:
  Cooldown: 8
  Skills:
    - lunge{velocity=1.45;velocityY=0.12} @targetLocation
    - sound{s=entity.player.attack.crit;p=0.85;v=1.0} @self
    - effect:particles{p=dust;color=#ef4444;amount=24;speed=0.12;hS=0.5;vS=0.4} @Forward{f=3}
    - damage{a=<caster.damage> * 3.10;preventImmunity=true} @EntitiesInLine{r=6;w=1.8;ignore=players}

SAO_StarburstStream:
  Cooldown: 18
  Skills:
    - sound{s=entity.player.attack.sweep;p=1.15;v=0.9} @self
    - damage{a=<caster.damage> * 0.40;repeat=15;repeatInterval=2;preventImmunity=true} @EntitiesInRadius{r=4.2;ignore=players}
    - effect:particles{p=dust;color=#38bdf8;amount=14;speed=0.1;hS=1.4;vS=0.9;repeat=7;repeatInterval=4} @self

SAO_EnhanceNightSky:
  Cooldown: 22
  Skills:
    - sound{s=entity.warden.sonic_boom;p=1.2;v=0.75} @self
    - effect:particles{p=dust;color=#312e81;amount=32;speed=0.12;hS=2.4;vS=0.9} @Forward{f=4}
    - damage{a=<caster.damage> * 0.85;repeat=5;repeatInterval=2;preventImmunity=true} @EntitiesInRadius{r=5.5;ignore=players}
    - potion{type=BLINDNESS;duration=40;level=0} @EntitiesInRadius{r=5.5;ignore=players}

SAO_ReleaseBlueRose:
  Cooldown: 32
  Skills:
    - sound{s=block.glass.break;p=0.95;v=1.0} @self
    - effect:particles{p=dust;color=#7dd3fc;amount=45;speed=0.06;hS=4.0;vS=0.4;repeat=4;repeatInterval=8} @self
    - potion{type=SLOWNESS;duration=80;level=5} @EntitiesInRadius{r=8;ignore=players}
    - damage{a=<caster.damage> * 0.60;repeat=11;repeatInterval=3;preventImmunity=true} @EntitiesInRadius{r=8;ignore=players}

SAO_OliveBlossomTempest:
  Cooldown: 30
  Skills:
    - sound{s=entity.breeze.wind_burst;p=1.1;v=0.9} @self
    - effect:particles{p=dust;color=#eab308;amount=40;speed=0.15;hS=3.5;vS=1.2;repeat=6;repeatInterval=3} @Forward{f=4}
    - damage{a=<caster.damage> * 0.40;repeat=17;repeatInterval=1;preventImmunity=true} @EntitiesInRadius{r=6.5;ignore=players}

SAO_TimeSplitThrust:
  Cooldown: 20
  Skills:
    - sound{s=block.note_block.chime;p=1.8;v=0.8} @self
    - damage{a=<caster.damage> * 0.95;repeat=4;repeatInterval=3;preventImmunity=true} @EntitiesInLine{r=7;w=1.5;ignore=players}
    - potion{type=SLOWNESS;duration=60;level=2} @EntitiesInLine{r=7;w=1.5;ignore=players}
```

---

## B.3.3 Consumables & Relics (MythicCrucible)

```yaml
SAO_HealingCrystal:
  Id: AMETHYST_SHARD
  Type: ITEM
  Display: '&bHealing Crystal'
  MaxStackSize: 16
  Lore:
    - '&7Crystal · Common'
    - ''
    - '&9USE >> &aInstant Restore'
    - '&7  └ [ UTILITY ]'
    - ''
    - '&7Instantly restores &a45% HP&7.'
    - '&cBlocked in Anti-Crystal Zones.'
  Skills:
    - skill{s=SAO_UseHealingCrystal} @self ~onUse

SAO_SacredDewVial:
  Id: HONEY_BOTTLE
  Type: ITEM
  Display: '&dSacred Dew Vial'
  MaxStackSize: 6
  Lore:
    - '&7Potion · Epic'
    - ''
    - '&9USE >> &dLuminous Refill'
    - '&7  └ [ UTILITY ]'
    - ''
    - '&7Restores &a70% stamina &7and grants'
    - '&d+20% Sacred Art haste &7for 20s.'
    - ''
    - '&8&oDistilled inside Floor 68 Cathedral'
    - '&8&ogardens.'
  Skills:
    - skill{s=SAO_UseSacredDew} @self ~onUse
```
