# Reference index

Prefer a targeted query with `../scripts/lookup.py`. Use this table for manual navigation. Line ranges refer to the bundled part files.

## Current workflows

| Lookup | Notes |
|---|---|
| bridge | [Connecting Paper to Neuron](d-bridge.md) and [SubparLink](../integration/paper/README.md) |
| wire | [Standalone Fabric and Paper payloads](d-wire.md) |
| mythic | [MythicCraft integration updates](d-mythic.md) |
| stage | [Stage, scenes, wardrobe, vitals and mastery](d-stage.md) |
| atlas | [Cartography and server-managed map data](d-atlas.md) |
| check | [Verification](d-check.md) |
| workflow | [Authoring and validation](d-workflow.md) |

The B.5 floor registry and B.6 export are historical design references. Use your server's live manifest for coordinates. C.2 describes the older 1.21.4 input design.

## Files

| File | Contents |
|---|---|
| `00-overview.md` | Overview, fast paths, original ToC |
| `part-01-foundations.md` | Part I — Foundations (§1–10) |
| `part-02-content-authoring.md` | Part II — Content authoring (§11–20) |
| `part-03-crucible-world.md` | Part III — Crucible and world (§21–28) |
| `part-04-dungeons.md` | Part IV — Dungeons (§29–40, incl. PAPI and Citizens) |
| `part-05-integrations.md` | Part V — Integrations and architecture (§41–48) |
| `part-06-combat.md` | Part VI — Combat systems (§49–56) |
| `part-07-skyblock.md` | Part VII — SkyBlock recreations (§57–64) |
| `part-08-dragons-terminal.md` | Part VIII — Dragons and terminals (§65–72) |
| `part-09-jujutsu.md` | Part IX — Jujutsu-style systems (§73–77) |
| `part-10-design-ops.md` | Part X — Design, delivery and operations (§78–80) |
| `supplement-a-01-the-lore-display-contract.md` | Supplement A |
| `supplement-a-02-correct-mythic-implementation-grammar.md` | Supplement A |
| `supplement-a-03-the-terroriser.md` | Supplement A |
| `supplement-a-04-nether-star-greatsword.md` | Supplement A |
| `supplement-a-05-dodge-dagger.md` | Supplement A |
| `supplement-a-06-netherite-crucible.md` | Supplement A |
| `supplement-a-07-the-missing-scepter.md` | Supplement A |
| `supplement-a-08-weeb-mything-verified-patterns.md` | Supplement A |
| `supplement-a-09-iontech-modular-systems-verified-modul.md` | Supplement A |
| `supplement-a-10-corrected-yaml-skeletons.md` | Supplement A |
| `supplement-a-11-test-and-balance-checklist.md` | Supplement A |
| `supplement-a-12-source-index.md` | Supplement A |
| `supplement-b-01-sao-cardinal-mechanics.md` | Supplement B — SAO Cardinal core mechanics |
| `supplement-b-02-aincrad-floors-biomes.md` | Supplement B — Aincrad 1–100 & Alicization echo biomes |
| `supplement-b-03-swords-skills-consumables.md` | Supplement B — Corrected SAO/Alicization swords, skills & consumables |
| `supplement-b-04-proxy-dungeons-mythicapi.md` | Supplement B — Proxy Dungeons & MythicAPI integration |
| `supplement-b-05-floors-1-to-100.json` | Supplement B — Complete 100-floor JSON registry |
| `supplement-b-06-live-cardinal-export.yml` | Supplement B — Archived Cardinal arsenal, bosses & proxy dungeon YAML |
| `supplement-c-01-mythiccraft-wiki-api-menus-seasons.md` | Supplement C — Official MythicCraft wiki API, SkillTrees, Custom Menus, Placeholders, MythicSeasons & Crucible API |
| `supplement-c-02-sao-input-framework.md` | Supplement C — SAO Input Framework technical design (Fabric 1.21.4 + Paper) |
| `../aincrad-3d.html` | Interactive standalone 3D Aincrad citadel viewer with hoverable floor maps |

## Sections

| § | Title | File | Lines |
|---|---|---|---|
| §1 | How to use this manual | `part-01-foundations.md` | 3–88 |
| §2 | Compatibility and version discipline | `part-01-foundations.md` | 89–200 |
| §3 | YAML fundamentals and the Mythic configuration thought process | `part-01-foundations.md` | 201–385 |
| §4 | Validation, reloading, and debugging | `part-01-foundations.md` | 386–490 |
| §5 | MythicMobs execution model | `part-01-foundations.md` | 491–632 |
| §6 | Skill-line grammar in practice | `part-01-foundations.md` | 633–761 |
| §7 | Metaskills, composition, and reuse | `part-01-foundations.md` | 762–909 |
| §8 | Variables, scopes, and persistent state | `part-01-foundations.md` | 910–1024 |
| §9 | Math, placeholders, and time | `part-01-foundations.md` | 1025–1116 |
| §10 | Debugging and observability | `part-01-foundations.md` | 1117–1201 |
| §11 | Mob definitions and options | `part-02-content-authoring.md` | 3–139 |
| §12 | Types, levels, factions, and scaling | `part-02-content-authoring.md` | 140–237 |
| §13 | Equipment and presentation | `part-02-content-authoring.md` | 238–355 |
| §14 | Spawners and population control | `part-02-content-authoring.md` | 356–462 |
| §15 | Drops, loot tables, and rewards | `part-02-content-authoring.md` | 463–562 |
| §16 | Items, components, and item skills | `part-02-content-authoring.md` | 563–705 |
| §17 | MythicCrucible item system | `part-02-content-authoring.md` | 706–806 |
| §18 | Custom stats and the damage layer | `part-02-content-authoring.md` | 807–953 |
| §19 | Menus, dialogs, cinematics, and HUD | `part-02-content-authoring.md` | 954–1053 |
| §20 | Packs, naming, and asset governance | `part-02-content-authoring.md` | 1054–1176 |
| §21 | Crucible item skills and triggers | `part-03-crucible-world.md` | 3–98 |
| §22 | Augments and socket systems | `part-03-crucible-world.md` | 99–249 |
| §23 | Equipment types, activation, and cosmetics | `part-03-crucible-world.md` | 250–350 |
| §24 | Custom blocks and furniture | `part-03-crucible-world.md` | 351–460 |
| §25 | World generation with Crucible | `part-03-crucible-world.md` | 461–588 |
| §26 | Loot generation and resource-pack pipeline | `part-03-crucible-world.md` | 589–687 |
| §27 | MythicCrucible API | `part-03-crucible-world.md` | 688–794 |
| §28 | Client validation and resource-pack behaviour | `part-03-crucible-world.md` | 795–879 |
| §29 | Dungeon models and types | `part-04-dungeons.md` | 3–88 |
| §30 | Instance lifecycle and run state | `part-04-dungeons.md` | 89–183 |
| §31 | Dungeon functions | `part-04-dungeons.md` | 184–269 |
| §32 | Dungeon triggers and conditions | `part-04-dungeons.md` | 270–354 |
| §33 | Dungeon rooms and connectors | `part-04-dungeons.md` | 355–448 |
| §34 | Procedural generation | `part-04-dungeons.md` | 449–534 |
| §35 | Hierarchical tiles (2.2+) | `part-04-dungeons.md` | 535–626 |
| §36 | Parties, lives, checkpoints, and respawns | `part-04-dungeons.md` | 627–712 |
| §37 | MythicDungeons ↔ MythicMobs integration | `part-04-dungeons.md` | 713–815 |
| §38 | MythicDungeons API and events | `part-04-dungeons.md` | 816–911 |
| §39 | PlaceholderAPI integration | `part-04-dungeons.md` | 912–1022 |
| §40 | Citizens NPCs | `part-04-dungeons.md` | 1023–1131 |
| §41 | “Netizens” and unknown NPC plugins | `part-05-integrations.md` | 3–108 |
| §42 | ModelEngine and visual integrations | `part-05-integrations.md` | 109–194 |
| §43 | Other integrations and platform services | `part-05-integrations.md` | 195–280 |
| §44 | MythicMobs API and custom components | `part-05-integrations.md` | 281–411 |
| §45 | Cross-plugin API architecture | `part-05-integrations.md` | 412–527 |
| §46 | Skill trees, progression, and ownership | `part-05-integrations.md` | 528–631 |
| §47 | Bridge architecture and party synchronization | `part-05-integrations.md` | 632–741 |
| §48 | Testing, CI, and production operations | `part-05-integrations.md` | 742–840 |
| §49 | The damage pipeline | `part-06-combat.md` | 3–99 |
| §50 | Weapon design | `part-06-combat.md` | 100–198 |
| §51 | Ability economy: cost, cooldown, charges, and cast time | `part-06-combat.md` | 199–306 |
| §52 | Targeting and friendly fire | `part-06-combat.md` | 307–407 |
| §53 | Status effects, shields, stuns, and control | `part-06-combat.md` | 408–510 |
| §54 | Cursed energy and elemental damage | `part-06-combat.md` | 511–621 |
| §55 | Procs, affixes, augments, and build depth | `part-06-combat.md` | 622–728 |
| §56 | Balance, DPS modeling, and encounter tuning | `part-06-combat.md` | 729–830 |
| §57 | Analysing Hypixel SkyBlock as a design source | `part-07-skyblock.md` | 3–95 |
| §58 | Hyperion and Wither Impact | `part-07-skyblock.md` | 96–213 |
| §59 | Ragnarok and the channeled burst window | `part-07-skyblock.md` | 214–351 |
| §60 | Necron’s Blade scrolls and item progression | `part-07-skyblock.md` | 352–455 |
| §61 | F7 phase 1: Maxor, crystals, and the laser | `part-07-skyblock.md` | 456–554 |
| §62 | F7 phase 2: Storm, pillars, and Giga Lightning | `part-07-skyblock.md` | 555–653 |
| §63 | F7 phase 3: Goldor, terminals, and the gate | `part-07-skyblock.md` | 654–752 |
| §64 | F7 phase 4: Necron and the core | `part-07-skyblock.md` | 753–849 |
| §65 | Master Mode phase 5: the Wither King and the five dragons | `part-08-dragons-terminal.md` | 3–104 |
| §66 | The Herobrine altar: a 2011 creepypasta ritual | `part-08-dragons-terminal.md` | 105–212 |
| §67 | F7 terminal suite: product requirements | `part-08-dragons-terminal.md` | 213–314 |
| §68 | Terminal domain model | `part-08-dragons-terminal.md` | 315–484 |
| §69 | GUI engine and inventory safety | `part-08-dragons-terminal.md` | 485–585 |
| §70 | Puzzle implementations | `part-08-dragons-terminal.md` | 586–696 |
| §71 | Party synchronization and anti-cheat | `part-08-dragons-terminal.md` | 697–782 |
| §72 | Persistence, restart safety, and testing | `part-08-dragons-terminal.md` | 783–867 |
| §73 | Cursed energy: a complete resource system | `part-09-jujutsu.md` | 3–141 |
| §74 | Projection Sorcery: the 24-frame path engine | `part-09-jujutsu.md` | 142–274 |
| §75 | Domain Expansion framework | `part-09-jujutsu.md` | 275–367 |
| §76 | Sukuna’s Malevolent Shrine | `part-09-jujutsu.md` | 368–469 |
| §77 | Other domains and anti-domain techniques | `part-09-jujutsu.md` | 470–568 |
| §78 | Original ability design and idea catalogue | `part-10-design-ops.md` | 3–120 |
| §79 | Open-source references, licences, and roadmap | `part-10-design-ops.md` | 121–206 |
| §80 | Appendices, cheat sheets, and operating instructions | `part-10-design-ops.md` | 207–437 |
| Supp. A | Supplement A — SkyBlock Affix Formatting and Modular Item Implementations | `supplement-a-01-the-lore-display-contract.md` | 3–14 |
| A.1 | A.1 — The lore display contract | `supplement-a-01-the-lore-display-contract.md` | 15–285 |
| A.2 | A.2 — Correct Mythic implementation grammar | `supplement-a-02-correct-mythic-implementation-grammar.md` | 3–174 |
| A.3 | A.3 — The Terroriser | `supplement-a-03-the-terroriser.md` | 3–120 |
| A.4 | A.4 — Nether Star Greatsword | `supplement-a-04-nether-star-greatsword.md` | 3–154 |
| A.5 | A.5 — Dodge Dagger | `supplement-a-05-dodge-dagger.md` | 3–123 |
| A.6 | A.6 — Netherite Crucible | `supplement-a-06-netherite-crucible.md` | 3–138 |
| A.7 | A.7 — The Missing Scepter | `supplement-a-07-the-missing-scepter.md` | 3–127 |
| A.8 | A.8 — Weeb Mything: verified patterns | `supplement-a-08-weeb-mything-verified-patterns.md` | 3–41 |
| A.9 | A.9 — IonTech Modular Systems: verified modules | `supplement-a-09-iontech-modular-systems-verified-modul.md` | 3–55 |
| A.10 | A.10 — Corrected YAML skeletons | `supplement-a-10-corrected-yaml-skeletons.md` | 3–295 |
| A.11 | A.11 — Test and balance checklist | `supplement-a-11-test-and-balance-checklist.md` | 3–45 |
| A.12 | A.12 — Source index | `supplement-a-12-source-index.md` | 3–13 |
| B.1 | B.1 — SAO Cardinal core mechanics (Anti-Crystal, Switch!, LA, persistence) | `supplement-b-01-sao-cardinal-mechanics.md` | 1–end |
| B.2 | B.2 — Aincrad Floors 1–100 & Alicization echo biomes | `supplement-b-02-aincrad-floors-biomes.md` | 1–end |
| B.3 | B.3 — SAO & Alicization swords, skills & consumables (A.1/A.2 YAML) | `supplement-b-03-swords-skills-consumables.md` | 1–end |
| B.4 | B.4 — Proxy Dungeons & MythicAPI integration (`MythicDungeonsService`) | `supplement-b-04-proxy-dungeons-mythicapi.md` | 1–end |
| B.5 | B.5 — Machine-readable 100-floor Aincrad dataset | `supplement-b-05-floors-1-to-100.json` | 1–end |
| B.6 | B.6 — Archived Cardinal arsenal, bosses & proxy dungeon YAML | `supplement-b-06-live-cardinal-export.yml` | 1–end |
| C.1 | C.1 — MythicDungeons API, SkillTrees, Custom Menus, MythicBukkit API, Placeholders, MythicSeasons & Crucible API | `supplement-c-01-mythiccraft-wiki-api-menus-seasons.md` | 1–end |
| C.2 | C.2 — SAO Input Framework technical design (Fabric 1.21.4 + Paper custom payloads) | `supplement-c-02-sao-input-framework.md` | 1–end |
