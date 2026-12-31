# Supplement A — A.8 — Weeb Mything: verified patterns

### A.8 — Weeb Mything: verified patterns

#### A.8.1 What it is

A GitBook of MythicMobs/MythicCrucible/ModelEngine systems and ideas, aimed at users who already know Mythic and use Premium. It is not a plugin or a formal API; it is a pattern library.

#### A.8.2 The parameterized handler

The “Universal dmg animation” page is a **parameterized attack handler**, not a literal damage-number animation. It shows one `attack_handler` skill called with parameters:

```yaml
- skill{s=attack_handler;animation_name=atk;damage_amount=10;
         sound_effect=entity.illusioner.cast_spell;
         animation_time=15;skill_cooldow=50} ~onAttack
```

The handler uses `<skill.animation_name>`, `<skill.damage_amount>`, etc. This is the pattern to reuse for `MultiHit`, `SonicScream`, and any item family with per-item numbers. The supplied page’s `sound{s=sound_effect=...}` line is a typo; use `sound{s=<skill.sound_effect>}`.

#### A.8.3 Variable lists

The “Simple quest mob” page uses list variables for quests, items, quantities, and rewards, and one `Quests_Skill` to handle all interactions. The pattern:

- `common_quests: list/...`
- `common_quest_items: list/...`
- `common_quest_item_quantities: list/...`
- `common_quest_rewards: list/...`
- A random index selects a quest; `.get{index=...}` reads the other lists.

Use this for item families: a list of ability IDs, a list of cooldowns, a list of costs. It keeps the YAML compact. Do not use it for security-critical state; a list is content, not a transaction log.

#### A.8.4 Wave Altar

The Wave Altar page confirms `wave_difficulty` and `wave_difficulty_scale`, `max_waves`, `spawning_tokens`, rarity weights, and `wave_difficulty * WAVE_NUMBER * wave_difficulty_scale`. Use the same pattern for a horde arena: a token budget, a weighted rarity pool, and a per-wave difficulty multiplier. Keep the lists aligned; a missing entry shifts every later index.

#### A.8.5 Caveat: dialect

The Weeb snippets use a non-standard alias style (`skill{skill=...}`, `varadd{name=...}`, `message{message=...}`). Standard Mythic uses `skill{s=...}`, `variableadd{var=...}`, `message{m=...}`. Do not copy the snippets verbatim; translate them to the installed schema. The *patterns* are valuable; the exact keys are not a compatibility contract.

---
