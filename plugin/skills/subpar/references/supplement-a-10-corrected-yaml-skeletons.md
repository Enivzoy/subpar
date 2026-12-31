# Supplement A — A.10 — Corrected YAML skeletons

### A.10 — Corrected YAML skeletons

#### A.10.1 The Terroriser

```yaml
TheTerroriser:
  Id: NETHERITE_SWORD
  Type: ITEM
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
  Attributes:
    MainHand:
      ATTACK_DAMAGE: 8 ADD
      ATTACK_SPEED: 0.4 MULTIPLY_BASE
  Skills:
    - skill{s=Terroriser_SonicPulse} @self ~onSwing
    - skill{s=Terroriser_SonicScream} @self ~onUse

Terroriser_SonicPulse:
  Skills:
    - damage{a=<caster.damage> * 0.40;
             repeat=8;
             repeatInterval=1;
             preventImmunity=true;
             element=SONIC} @EntitiesInRadius{r=4;target=players,mythic}
    - particle{p=SONIC_BOOM;a=1} @self
    - sound{s=entity.warden.sonic_boom;v=1;p=1.4} @self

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
```

#### A.10.2 Nether Star Greatsword

```yaml
NetherStarGreatsword:
  Id: NETHERITE_SWORD
  Type: ITEM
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
  Attributes:
    MainHand:
      ATTACK_DAMAGE: 10 ADD
      ATTACK_SPEED: 0.3 MULTIPLY_BASE
  Skills:
    - skill{s=NSG_CleavingLight} @self ~onAttack
    - skill{s=NSG_WitherStorm} @self ~onUse

NSG_CleavingLight:
  Skills:
    - damage{a=<caster.damage>;element=HOLY} @target
    - summon{type=EnlightenedSkull;amount=1;radius=1;
             } @target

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
```

#### A.10.3 Dodge Dagger

```yaml
DodgeDagger:
  Id: IRON_SWORD
  Type: ITEM
  Display: '&9Dodge Dagger'
  Lore:
    - '&7Knife'
    - ''
    - '&c❁ +6 Attack Damage'
    - '&e⚔ ×40% Attack Speed'
    - ''
    - '&9SWING >> &bBackstab &a13s'
    - '&7  └ [ ATTACK ]'
    - ''
    - '&7Attacks from behind deal &b300%'
    - '&7Damage every &a13s&7.'
    - ''
    - '&9USE >> &bQuick Dodge &a3 Charges &7, 15s'
    - '&7  └ [ DEFENSE ABILITY ]'
    - ''
    - '&7Perform a quick dodge towards your'
    - '&7current movement direction. Dodging'
    - '&7negates damage taken.'
    - ''
    - '&8&oStep lightly. The grave is patient.'
  Attributes:
    MainHand:
      ATTACK_DAMAGE: 6 ADD
      ATTACK_SPEED: 0.4 MULTIPLY_BASE
  Skills:
    - skill{s=DodgeDagger_Backstab} @self ~onAttack
    - skill{s=DodgeDagger_QuickDodge} @self ~onUse

DodgeDagger_Backstab:
  Cooldown: 13
  Conditions:
    - backstab{angle=90} true
  Skills:
    - damage{a=<caster.damage> * 3.00;element=PHYSICAL} @target

DodgeDagger_QuickDodge:
  Cooldown: 1
  Conditions:
    - variableInRange{var=caster.dodge_charges;value=1to3} true
  Skills:
    - variablesubtract{var=caster.dodge_charges;amount=1} @self
    - directionalvelocity{v=1.2;y=0.2} @self
    - aura{auraName=DodgeImmunity;duration=10;
        components=[
          - ondamaged{cancelEvent=true}
        ]} @self
```

#### A.10.4 Netherite Crucible

```yaml
NetheriteCrucible:
  Id: NETHERITE_AXE
  Type: ITEM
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
  Attributes:
    MainHand:
      ATTACK_DAMAGE: 8 ADD
      ATTACK_SPEED: 0.25 MULTIPLY_BASE
  Skills:
    - skill{s=NC_CrucibleSwing} @self ~onAttack
    - skill{s=NC_MoltenCrush} @self ~onUse

NC_CrucibleSwing:
  Skills:
    - damage{a=<caster.damage>;element=FIRE} @target
    - skill{s=NC_MagmaBlob} @target 0.33

NC_MagmaBlob:
  Skills:
    - summon{type=MagmaBlob;amount=1;radius=1;
             velocity=0.8;yvelocity=0.4;
             onSummon=MagmaBlob_Arm} @target

NC_MoltenCrush:
  Cooldown: 16
  Skills:
    - delay 10
    - damage{a=<caster.damage> * 2.50;element=FIRE} @EntitiesInRadius{r=4;target=players,mythic}
    - summon{type=MagmaBlob;amount=8;radius=3;
             yvelocity=0.5;
             onSummon=MagmaBlob_Arm} @self
```

#### A.10.5 The Missing Scepter

```yaml
TheMissingScepter:
  Id: BLAZE_ROD
  Type: ITEM
  Display: '&5The Missing Scepter'
  Lore:
    - '&7Staff'
    - ''
    - '&c❁ +6 Attack Damage'
    - '&e⚔ ×40% Attack Speed'
    - ''
    - '&9SWING >> &bGlitch &a1s'
    - '&7  └ [ ATTACK ]'
    - ''
    - '&7Launch a contained glitch for'
    - '&b100% &7Damage.'
    - ''
    - '&9USE >> &bCorrupt &a3 Charges &7, 10s'
    - '&7  └ [ POWER ABILITY ]'
    - ''
    - '&7Corrupt an area, striking it for'
    - '&b300% &7Damage.'
    - ''
    - '&8&oIt was not lost. It was hidden.'
  Attributes:
    MainHand:
      ATTACK_DAMAGE: 6 ADD
      ATTACK_SPEED: 0.4 MULTIPLY_BASE
  Skills:
    - skill{s=Scepter_Glitch} @self ~onSwing
    - skill{s=Scepter_Corrupt} @self ~onUse

Scepter_Glitch:
  Cooldown: 1
  Skills:
    - projectile{bulletType=ITEM;material=ENDER_PEARL;
                 velocity=18;
                 accuracy=0.85;
                 horizontalNoise=3;
                 verticalNoise=2;
                 onTick=Scepter_Glitch_Tick;
                 onHit=Scepter_Glitch_Hit} @target

Scepter_Corrupt:
  Cooldown: 1
  Conditions:
    - variableInRange{var=caster.corrupt_charges;value=1to3} true
  Skills:
    - variablesubtract{var=caster.corrupt_charges;amount=1} @self
    - damage{a=<caster.damage> * 3.00;
             element=VOID;
             origin=@TargetLocation} @EntitiesInRadius{r=4;target=players,mythic}
    - particle{p=SPELL_WITCH;a=60;hs=1;vs=0.5} @TargetLocation
```

---
