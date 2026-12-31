# SubPar — MythicCraft Gameplay Engineering Manual

> **What this is:** an agent-facing implementation manual for building Minecraft gameplay systems with MythicMobs, MythicCrucible, MythicDungeons, Paper, Citizens, PlaceholderAPI, ModelEngine, and supporting libraries. It covers content authoring, combat and item design, instanced and procedural dungeons, terminal-style puzzle engines, SkyBlock-inspired encounters, anime-inspired ability systems, and the Java APIs that hold them together.
>
> **How it is organised:** 80 numbered sections, each with 20 numbered subsections. Parts I–V are foundations, content authoring, dungeons, and integrations. Parts VI–IX are combat, SkyBlock recreations, terminal engineering, and Jujutsu Kaisen-style systems. Part X is delivery, operations, and idea generation. **Supplement A** (after the source index) adds the SkyBlock affix/display contract and five modular item implementations.
>
> **Evidence labels:** **Documented** = stated by the linked official wiki or API page. **Verified pattern** = consistent with documented behaviour and standard Paper practice, but still test on your build. **Architecture recommendation** = an engineering pattern inferred from the APIs. **Verify on server** = version/build-sensitive; never ship untested.
>
> **Research snapshot:** 2026-12-01. The MythicMobs wiki was updated 2026-08-19; the Crucible and Dungeons wikis were updated through 2026-11. The Hypixel SkyBlock community wiki pages used for reference were edited 2026-11-20 to 2026-11-27. The official Hypixel wiki closed in July 2026, so SkyBlock facts in this manual come from the community wiki and are labelled as design references, not as a compatibility contract.
>
> **Core rule:** the installed plugin jars are the runtime contract. A page can be newer than the jar. Validate every mechanic, targeter, trigger, condition, item field, function, and API overload against the exact build.
>
> **Revision note (this edition):** expanded from the original 23-section foundation into 80 sections × 20 subsections, plus Supplement A. Added combat/stat/weapon design, Hyperion/Ragnarok/scroll recreations, all four F7 phases plus the Master Mode dragon phase, the Herobrine altar, the F7 terminal plugin architecture, Projection Sorcery, domain expansion, the five-item SkyBlock affix module, and the source trail. The original foundations (YAML, validation, variables, dungeons, integrations) were retained and tightened.

### Fast paths through this manual

| If you are building… | Read first | Then |
|---|---|---|
| A first mob, skill, or item | 3–6, 11, 16 | 7–10, 13–15 |
| A weapon or custom stat layer | 18, 49–51 | 55–56, 58–60 |
| An instanced dungeon | 29–32 | 33–40, 48 |
| A procedural dungeon or tiles | 33–35 | 36–37, 40 |
| An F7-style terminal phase | 63, 67–72 | 31–32, 71–72 |
| A Hyperion/Ragnarok-style item | 58–60 | 49–51, 56 |
| A domain or cursed-energy system | 73–77 | 49–54, 75 |
| A Citizens/PAPI/ModelEngine hook | 39–45 | 47–48 |
| A production rollout | 1–4, 48 | 72, 79–80 |

The sections are numbered so you can cite them in a task: “implement §68.3 and §69.3” is a precise instruction to another agent. Every section ends with a checklist; use it as the acceptance test, not as optional reading.

---

<details>
<summary><strong>Table of contents — 80 sections</strong></summary>

1. How to use this manual
2. Compatibility and version discipline
3. YAML fundamentals and the Mythic configuration thought process
4. Validation, reloading, and debugging
5. MythicMobs execution model
6. Skill-line grammar in practice
7. Metaskills, composition, and reuse
8. Variables, scopes, and persistent state
9. Math, placeholders, and time
10. Debugging and observability
11. Mob definitions and options
12. Types, levels, factions, and scaling
13. Equipment and presentation
14. Spawners and population control
15. Drops, loot tables, and rewards
16. Items, components, and item skills
17. MythicCrucible item system
18. Custom stats and the damage layer
19. Menus, dialogs, cinematics, and HUD
20. Packs, naming, and asset governance
21. Crucible item skills and triggers
22. Augments and socket systems
23. Equipment types, activation, and cosmetics
24. Custom blocks and furniture
25. World generation with Crucible
26. Loot generation and resource-pack pipeline
27. MythicCrucible API
28. Client validation and resource-pack behaviour
29. Dungeon models and types
30. Instance lifecycle and run state
31. Dungeon functions
32. Dungeon triggers and conditions
33. Dungeon rooms and connectors
34. Procedural generation
35. Hierarchical tiles (2.2+)
36. Parties, lives, checkpoints, and respawns
37. MythicDungeons ↔ MythicMobs integration
38. MythicDungeons API and events
39. PlaceholderAPI integration
40. Citizens NPCs
41. “Netizens” and unknown NPC plugins
42. ModelEngine and visual integrations
43. Other integrations and platform services
44. MythicMobs API and custom components
45. Cross-plugin API architecture
46. Skill trees, progression, and ownership
47. Bridge architecture and party synchronization
48. Testing, CI, and production operations
49. The damage pipeline
50. Weapon design
51. Ability economy: cost, cooldown, charges, and cast time
52. Targeting and friendly fire
53. Status effects, shields, stuns, and control
54. Cursed energy and elemental damage
55. Procs, affixes, augments, and build depth
56. Balance, DPS modeling, and encounter tuning
57. Analysing Hypixel SkyBlock as a design source
58. Hyperion and Wither Impact
59. Ragnarok and the channeled burst window
60. Necron’s Blade scrolls and item progression
61. F7 phase 1: Maxor, crystals, and the laser
62. F7 phase 2: Storm, pillars, and Giga Lightning
63. F7 phase 3: Goldor, terminals, and the gate
64. F7 phase 4: Necron and the core
65. Master Mode phase 5: the Wither King and the five dragons
66. The Herobrine altar: a 2011 creepypasta ritual
67. F7 terminal suite: product requirements
68. Terminal domain model
69. GUI engine and inventory safety
70. Puzzle implementations
71. Party synchronization and anti-cheat
72. Persistence, restart safety, and testing
73. Cursed energy: a complete resource system
74. Projection Sorcery: the 24-frame path engine
75. Domain Expansion framework
76. Sukuna’s Malevolent Shrine
77. Other domains and anti-domain techniques
78. Original ability design and idea catalogue
79. Open-source references, licences, and roadmap
80. Appendices, cheat sheets, and operating instructions
- Supplement A — SkyBlock affix formatting and modular item implementations

</details>

---
