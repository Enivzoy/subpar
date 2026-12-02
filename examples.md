# EXAMPLES.md — MythicMobs / SkyBlock Claude Plugin Workflows

> **What this file is:** a set of copy-pasteable user prompts and the expected Claude Code behaviour for a MythicMobs / MythicCrucible / Hypixel SkyBlock-style development plugin.
>
> **What this file is not:** a replacement for `AGENTS.md`, `SKILLS.md`, or `SKILLS-Supplement.md`. Those files define the technical contract. This file shows the *workflow*: memory, inspection, preview, YAML, integration, validation.
>
> **Assumed stack:** Claude Code with file read/write/shell tools, a plugin `skills/` directory, a project `memory/` directory, and a Minecraft server checkout available on disk.

---

## 0. The working model

The plugin has four habits:

1. **Remember** — save stable documentation and server-specific decisions to `memory/` so the next session does not start from zero.
2. **Look** — inspect the actual server files before writing YAML; never guess a path, item ID, or installed version.
3. **Preview** — render lore/tooltips as an HTML artifact before committing to YAML.
4. **Validate** — parse, reference-check, reload in a controlled environment, and report what changed.

### 0.1 Assumed workspace layout

```text
my-server/
  plugins/
    MythicMobs/
      Items/
      Mobs/
      Skills/
      Stats/
      config.yml
    MythicCrucible/
    MythicDungeons/
  memory/
    INDEX.md
    WIKI_MEMORY.md
    mythic_repeat.md
    hypixel_lore.md
    iontech_damage_core.md
    weeb_variables.md
  previews/
    the_terroriser.html
  .claude-plugin/
    plugin.json
  skills/
    wiki-memory/SKILL.md
    mythic-yaml/SKILL.md
    lore-preview/SKILL.md
```

The exact plugin manifest schema varies by Claude Code/plugin version. The important part is that `skills/*/SKILL.md` are discoverable and the memory directory is inside the project, not in a global temp folder.

### 0.2 Ground rules the plugin should enforce

1. **Inspect before authoring.** Read the installed file, not a wiki page, when the two disagree.
2. **Memory before web search.** Check `memory/INDEX.md` before fetching a page you may already have summarized.
3. **Preview before YAML.** A visual artifact is cheaper to revise than a config reload.
4. **YAML before reload.** Parse the file and check references before touching the live server.
5. **No live mutation without confirmation.** Writing a file is not the same as reloading a live dungeon. Ask before `/mm reload`, restart, or any command that changes play.
6. **No secrets in memory.** No tokens, IPs, player data, or console logs with personal information.
7. **IDs, not names.** Memory and YAML use stable IDs; display names are presentation.

---

## 1. Memory Architecture & the “Habit” Skill

### 1.1 The concept

The AI should not "remember" in the chat context alone. It should write a small, sourced note to `memory/` and update an index. The note is the durable artifact; the chat is ephemeral. `memory/WIKI_MEMORY.md` is a one-page digest of the most reused rules; it links to the individual notes, which remain canonical.

A good memory note is:

- **Small:** the rules you will reuse, not a full wiki dump.
- **Sourced:** URL, retrieval date, plugin/version.
- **Actionable:** a minimal example and the caveats that caused bugs.
- **Findable:** a stable `id`, tags, and an index row.
- **Conflict-aware:** if it replaces an older note, say so.

A minimal `WIKI_MEMORY.md` digest:

```markdown
# WIKI_MEMORY.md

## Top rules

- A Hypixel-style item name is `Display`; the first `Lore` line is the type, not the name.
- Item attributes need a slot and an operation: `MainHand: ATTACK_DAMAGE: 8 ADD`.
- `repeat`/`repeatInterval` are universal attributes, not a block-style `repeat{}` key.
- Weeb's snippets are alias-style; translate to the installed schema before use.
- IonTech is a YAML pack, not a Java API; read the pack's module names before calling them.

## Canonical notes

- `memory/hypixel_lore.md`
- `memory/mythic_repeat.md`
- `memory/iontech_damage_core.md`
- `memory/weeb_variables.md`
```

### 1.2 Example 1 — saving a new Weeb Mything page

**User prompt:**

```text
Read the new Weeb Mything documentation on variable lists and save it to our
memory skill as `weeb_variables.md`. Update the index.
```

**Claude should:**

1. Read `memory/INDEX.md` to see whether `weeb_variables` already exists.
2. Fetch/read `https://weeb.gitbook.io/weeb-mything/systems/working-on-variable-lists..md`.
3. Write `memory/weeb_variables.md` with frontmatter, the verified rules, a minimal example, and caveats.
4. Edit `memory/INDEX.md` to add or update the row.
5. Reply with the path, the three most useful rules, and any uncertainty.

**Expected file:**

````markdown
---
id: weeb_variables
title: Weeb Mything — Variable Lists
source: https://weeb.gitbook.io/weeb-mything/systems/working-on-variable-lists..md
retrieved: 2026-12-01
plugin: Weeb Mything (GitBook)
confidence: high
tags: [weeb, variables, lists, quests]
---

# Weeb Mything — Variable Lists

## Verified rules

- A list must be initialized before it can be appended to: `test_list: list/fix`.
- `varadd{name=caster.test_list;value=<target.held.item>}` appends.
- `variableContains{name=...;value=...;compareType=ANY}` tests membership.
- `.indexof{value=...}` returns the position of an entry; `.get{index=...}` reads a position.
- The list position is the contract. If you reorder one list, you must reorder every parallel list.

## Minimal example

```yaml
list_mob:
  Type: HUSK
  Variables:
    test_list: list/fix
  Skills:
    # Weeb source style
    - varadd{name=caster.test_list;value=<target.held.item>} @trigger
    # Standard Mythic translation
    # - variableadd{var=caster.test_list;amount=<target.held.item>} @trigger
```

## Caveats

- Weeb's snippets use a non-standard alias style (`varadd{name=...}`, `skill{skill=...}`). Translate to the installed schema (`variableadd{var=...}`, `skill{s=...}`) before use.
- Do not use a list for security-critical state; it is content, not a transaction log.
````

**Expected index update:**

```markdown
| ID | File | Source | Updated | Confidence | Tags |
|---|---|---|---|---|---|
| weeb_variables | memory/weeb_variables.md | weeb.gitbook.io/.../working-on-variable-lists | 2026-12-01 | high | weeb, variables, lists |
```

**Expected tool trace:**

```text
Write  memory/weeb_variables.md   (new file, ~1.1 KB)
Edit   memory/INDEX.md            (+1 row)
```

**Expected reply:**

```text
Saved to memory/weeb_variables.md and added it to memory/INDEX.md.
Key rules: initialize with `list/fix`, append with `varadd`, read with `.get{index=...}`.
Caveat: Weeb's `varadd{name=...}` is an alias; translate to `variableadd{var=...}`.
```

### 1.3 Example 2 — retrieve before searching

**User prompt:**

```text
Before we write the quest NPC, what do we already know about list variables?
Check memory first, then the current Weeb page only if the note is stale.
```

**Claude should:**

1. Read `memory/INDEX.md`.
2. Open `memory/weeb_variables.md`.
3. Check the `retrieved` date and the installed plugin version.
4. Answer from memory with the note path.
5. Only fetch the web page if the note is older than the project’s freshness threshold (for example, 30 days) or the user says the docs changed.

**Expected reply shape:**

```text
Memory: memory/weeb_variables.md (retrieved 2026-12-01, confidence high).
Use `list/fix` to initialize, `varadd` to append, `.get{index=...}` to read.
The note is 0 days old, so I did not re-fetch the page.
```

This is the “memory first” habit: it saves tokens and prevents the AI from re-learning a rule with a different wording.

### 1.4 Example 3 — update, supersede, do not silently overwrite

**User prompt:**

```text
The Weeb variable-list URL moved. Update the memory note, keep the old source
as superseded, and tell me what changed.
```

**Claude should:**

1. Read the existing `memory/weeb_variables.md`.
2. Fetch the new URL.
3. Edit the note, not overwrite it:
   - update `source` and `retrieved`;
   - add `supersedes: <old-url>`;
   - preserve the old rule if it still applies;
   - add a “Changed” section if the rule changed.
4. Update the index row.
5. Report the diff in plain language.

**Expected note header after the edit:**

```yaml
---
id: weeb_variables
title: Weeb Mything — Variable Lists
source: https://weeb.gitbook.io/weeb-mything/systems/working-on-variable-lists..md
supersedes: https://weeb.gitbook.io/weeb-mything/systems/working-on-variable-lists
retrieved: 2026-12-02
plugin: Weeb Mything (GitBook)
confidence: high
tags: [weeb, variables, lists, quests]
---
```

The old URL stays in `supersedes` so a future agent can understand the history. Do not delete the old decision; annotate it.

### 1.5 The memory file template

````markdown
---
id: <stable_snake_case>
title: <human title>
source: <URL or local file path>
supersedes: <optional old source/id>
retrieved: <YYYY-MM-DD>
plugin: <plugin + version, if known>
confidence: high | medium | low
tags: [tag, tag]
---

# <Title>

## Why this note exists

One sentence: what decision or bug this note prevents.

## Verified rules

- Rule, with the exact syntax.
- Rule, with the exact syntax.

## Minimal example

```yaml
# the smallest copy-pasteable example
```

## Caveats

- Version-specific behavior.
- Alias/dialect differences.
- What to test on the server.

## Related

- `memory/other_note.md`
````

### 1.6 The index template

```markdown
# WIKI_MEMORY INDEX

| ID | File | Source | Updated | Confidence | Tags |
|---|---|---|---|---|---|
| hypixel_lore | memory/hypixel_lore.md | local screenshots + wiki | 2026-12-01 | medium | lore, formatting |
| mythic_repeat | memory/mythic_repeat.md | wiki.mythiccraft.io/... | 2026-12-01 | high | skills, repeat |
| iontech_damage_core | memory/iontech_damage_core.md | github.com/I0nTech/... | 2026-12-01 | high | iontech, damage |
```

Rules for the index:

- One row per note.
- `Updated` is the retrieval/verification date, not the file mtime.
- `Confidence` is `high` only when the note was tested on the installed build; `medium` for docs-only; `low` for a single screenshot/uncertain source.
- If two notes conflict, the newer one wins and must say `supersedes`.

### 1.7 The `wiki-memory` skill file

```markdown
---
name: wiki-memory
description: Save and retrieve server-specific Mythic documentation in memory/*.md and keep memory/INDEX.md current. Use when the user says remember/save/update the wiki, or after learning a stable rule that will be reused.
---

# Wiki Memory

## When to use

- The user says “remember”, “save to memory”, “add to the wiki”, “update the note”.
- You just learned a stable, reusable rule from official docs, a GitHub README, or a tested server behavior.
- A config change invalidates an existing note.

## Procedure

1. Read `memory/INDEX.md`.
2. Search for an existing note with `Glob memory/*.md` and `Grep`.
3. If new: `Write memory/<slug>.md` using the template.
4. If existing: `Read` first, then `Edit`; never overwrite blindly.
5. Update `memory/INDEX.md`.
6. Reply with the path, three key rules, and any caveat.

## Rules

- Never store secrets, tokens, IPs, player data, or full logs.
- Always include a source URL/file and a retrieval date.
- Prefer exact syntax over prose.
- Mark confidence; do not claim “tested” if it was only read.
- Keep the note small enough to paste into a future context.
- After a research task, ask once: “Should I save this to memory?” Do not ask for every trivial fact.
```

### 1.8 Memory failure modes

- **The wiki dump:** a 10,000-word page saved as memory. The next agent cannot find the rule. Save the rules, not the page.
- **The unsourced claim:** “Repeat means 8 hits” with no URL/version. Mark it and test it.
- **The silent overwrite:** the old note had a caveat that prevented a bug; the new note drops it. Use `supersedes` and keep the history.
- **The stale note:** a 2024 note used against a 2026 build. Always check the date/version.
- **The secret leak:** a server IP or token in a note. Redact it.

---

## 2. Server Visibility — Claude Code’s “Eyes”

### 2.1 Example 1 — audit custom swords

**User prompt:**

```text
Look inside `plugins/MythicMobs/Items/` and tell me the current base Attack Damage
for our custom swords. Cross-reference it with `config.yml`.
```

**Claude should:**

1. `Glob plugins/MythicMobs/Items/**/*.yml` to list the actual files.
2. `Grep` for `Id:`, `Material:`, `ATTACK_DAMAGE`, `ATTACK_SPEED`, `Damage:`, and `Stats:` in those files.
3. `Read` each candidate file, not just the grep line, so it sees the slot and operation.
4. `Read plugins/MythicMobs/config.yml` for defaults and any global stat configuration.
5. Return a table with file, item ID, base material, the attribute value/operation, and a note.
6. Do **not** edit anything.

**Expected tool transcript (illustrative):**

```text
Glob  plugins/MythicMobs/Items/**/*.yml
  -> 7 files

Grep  "^(Id|Material|ATTACK_DAMAGE|ATTACK_SPEED|Damage|Stats):"
      plugins/MythicMobs/Items/**/*.yml
  -> 14 matches

Read  plugins/MythicMobs/Items/Swords.yml
Read  plugins/MythicMobs/Items/Relics.yml
Read  plugins/MythicMobs/config.yml
```

If the file tools are unavailable, the equivalent read-only shell is:

```bash
find plugins/MythicMobs/Items -name '*.yml' -maxdepth 3
rg -n "^(Id|Material|ATTACK_DAMAGE|ATTACK_SPEED|Damage|Stats):" plugins/MythicMobs/Items
```

The low-level equivalent is `ls plugins/MythicMobs/Items/` and `cat` on one specific small YAML file. Prefer `Read` because it gives line numbers and avoids dumping a huge file.

The AI should not pipe these files into a mutating command, and should not `cat` a whole log or a secrets file.

**Expected answer:**

```text
I found 4 custom swords across 2 files. The `ATTACK_DAMAGE` values are additive
bonuses, not the final damage. The base material's own attack damage still applies.

| File | Item ID | Base | Attribute | Operation | Effective note |
|---|---|---|---|---|---|
| Items/Swords.yml | Flameblade | NETHERITE_SWORD | ATTACK_DAMAGE 9 | ADD | base + 9 |
| Items/Swords.yml | Frostbite | IRON_SWORD | ATTACK_DAMAGE 6 | ADD | base + 6 |
| Items/Relics.yml | TheTerroriser | NETHERITE_SWORD | ATTACK_DAMAGE 8 | ADD | base + 8 |
| Items/Relics.yml | NetherStarGreatsword | NETHERITE_SWORD | ATTACK_DAMAGE 10 | ADD | base + 10 |

`config.yml` does not define a per-item ATTACK_DAMAGE. It defines global defaults
only; the per-item values above are the source of truth for these swords.
I did not modify any file.
```

The exact values are illustrative. The important behavior is that Claude reads the actual files and distinguishes “base damage” from “bonus damage”.

### 2.2 Cross-referencing `config.yml` correctly

`config.yml` may contain global defaults, stat registration, or feature toggles. It usually does **not** contain a per-item damage override. The AI should state what it found, not assume:

- If `config.yml` has a `Stats`/`DefaultStats` key, read it and explain how it affects the base.
- If the item has both `Damage:` and `ATTACK_DAMAGE`, check which one the item schema actually uses; `Damage:` on a mob is not the same as an item attribute.
- If the item uses a custom stat (`DAMAGE_CURSED`), check `stats.yml` and the stat’s `Type`/`Formula`; the lore number may be a display value, not the final damage.

### 2.3 Example 2 — did the item actually load?

**User prompt:**

```text
Which of these swords failed to load? Check the latest log and list the missing
skill or item IDs. Don’t fix anything yet.
```

**Claude should:**

1. `Glob` the latest log path (for example `logs/latest.log`).
2. `Grep` for `Could not find`, `invalid`, `Error`, `Exception`, `Failed to load`, and the item IDs from the audit.
3. `Read` the surrounding lines, not just the matching line, to get the file/line context.
4. Return a table: item ID, error, likely cause, suggested next check.
5. Not edit or reload.

**Expected answer shape:**

```text
Two candidate errors found:

| Item | Error | Likely cause | Next check |
|---|---|---|---|
| TheTerroriser | Could not find skill `SonicPulse` | skill file not loaded / wrong ID | `Grep "SonicPulse:" Skills/` |
| NetherStarGreatsword | Invalid material `NETHER_STAR_SWORD` | material name typo | `Grep "NETHER_STAR_SWORD"` |

The other two swords loaded without a matching error. I did not change the files.
```

### 2.4 Visibility safety rules

- **Read-only first.** Audit prompts should not write, reload, or restart.
- **Path-scoped.** Stay inside the server checkout; do not scan the user’s home directory.
- **No secrets.** Do not print tokens, IPs, database URLs, or full player data.
- **No live `cat` of huge logs.** Grep first, then read a window.
- **No assumptions about the plugin version.** Read `plugins/MythicMobs/config.yml`, the jar name, or a version file.
- **No “fix” without a diagnosis.** The audit ends with a hypothesis and a next check, not a blind edit.

---

## 3. Artifact & HTML Generation — Previewing the Tooltip

### 3.1 Example prompt

```text
I want to make a new sword called “The Terroriser”. Use the Hypixel SkyBlock
lore formatting rules from our memory. Generate an HTML artifact so I can see
exactly what the tooltip will look like in-game.
```

**Claude should:**

1. Read `memory/hypixel_lore.md` and `memory/iontech_damage_core.md`.
2. Read the current item family (for example `Items/Relics.yml`) to match the visual language.
3. Write `previews/the_terroriser.html` or open an HTML artifact.
4. Use CSS classes for the Minecraft colors; do not rely on raw `&` codes in HTML.
5. Include the name, type line, stats, ability headers, descriptions, and flavor.
6. Not write the Mythic YAML yet.
7. Ask the user to review color, spacing, width, and wording.

### 3.2 Expected HTML artifact

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>The Terroriser — Tooltip Preview</title>
<style>
  :root {
    --bg: #08080a;
    --panel: #100f0f;
    --border: #2b2b2b;
    --text: #aaaaaa;
    --white: #ffffff;
    --aqua: #55ffff;
    --gold: #ffaa00;
    --red: #ff5555;
    --yellow: #ffff55;
    --blue: #5555ff;
    --dark: #3f3f3f;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    min-height: 100vh;
    background: radial-gradient(circle at 50% 30%, #1b1b1f, #050506 70%);
    display: grid;
    place-items: center;
    font-family: "Minecraft", "Segoe UI", monospace;
    color: var(--text);
  }
  .stage {
    display: flex;
    align-items: flex-start;
    gap: 28px;
    padding: 40px;
  }
  .slot {
    width: 64px;
    height: 64px;
    background: #1a1a1a;
    border: 2px solid #333;
    box-shadow: inset 0 0 0 2px #0a0a0a;
    display: grid;
    place-items: center;
  }
  .sword {
    width: 40px;
    height: 40px;
    background: linear-gradient(135deg, #d8d8d8 0 20%, #8a8a8a 20% 40%,
                #ffffff 40% 50%, #6a6a6a 50% 70%, #bbbbbb 70% 100%);
    clip-path: polygon(50% 0, 62% 12%, 62% 62%, 72% 62%, 72% 72%,
                       50% 92%, 28% 72%, 28% 62%, 38% 62%, 38% 12%);
    filter: drop-shadow(0 0 5px rgba(85, 255, 255, .45));
  }
  .tooltip {
    width: 360px;
    background: rgba(16, 15, 15, .97);
    border: 2px solid var(--border);
    box-shadow: 0 12px 40px rgba(0, 0, 0, .65);
    padding: 10px 12px;
  }
  .name { color: var(--aqua); font-size: 18px; text-shadow: 2px 2px 0 #000; }
  .type { color: #aaaaaa; font-size: 14px; margin: 2px 0 10px; }
  .line { font-size: 14px; line-height: 1.35; text-shadow: 2px 2px 0 #000; }
  .blank { height: 8px; }
  .aqua { color: var(--aqua); }
  .gold { color: var(--gold); }
  .red { color: var(--red); }
  .yellow { color: var(--yellow); }
  .blue { color: var(--blue); }
  .gray { color: #aaaaaa; }
  .dark { color: var(--dark); }
  .type-line { color: #aaaaaa; padding-left: 8px; }
  .flavor { color: #3f3f3f; font-style: italic; }
  .legend {
    width: 300px; color: #888; font-size: 12px; line-height: 1.5;
  }
  .legend code { color: #ddd; }
</style>
</head>
<body>
  <div class="stage">
    <div class="slot"><div class="sword"></div></div>

    <div class="tooltip">
      <div class="name">The Terroriser</div>
      <div class="type">Relic</div>
      <div class="blank"></div>
      <div class="line red">❁ +8 Attack Damage</div>
      <div class="line yellow">⚔ ×40% Attack Speed</div>
      <div class="blank"></div>
      <div class="line blue">SWING &gt;&gt; <span class="aqua">Sonic Pulse</span></div>
      <div class="line type-line">└ [ ATTACK ]</div>
      <div class="blank"></div>
      <div class="line gray">Shatter the surrounding air with</div>
      <div class="line gray">echoes of the deep, dealing <span class="aqua">8x40%</span></div>
      <div class="line gray">Damage.</div>
      <div class="blank"></div>
      <div class="line blue">USE &gt;&gt; <span class="aqua">Sonic Scream</span> <span class="aqua">16s</span></div>
      <div class="line type-line">└ [ POWER ABILITY ]</div>
      <div class="blank"></div>
      <div class="line gray">Unleash a terrifying scream, dealing</div>
      <div class="line gray"><span class="aqua">150%</span> Damage per second. Finishes with</div>
      <div class="line gray">a sonic blast that inflicts <span class="aqua">250%</span></div>
      <div class="line gray">Damage.</div>
      <div class="blank"></div>
      <div class="line flavor">The Ancient City still mourns what it</div>
      <div class="line flavor">used to be...</div>
    </div>

    <div class="legend">
      <strong>Preview notes</strong><br>
      <code>❁</code> is the Strength icon in canonical Hypixel lore; this
      screenshot-derived palette labels it “Attack Damage”. Confirm which stat
      the item actually grants.<br><br>
      The cooldown suffix is part of the ability header, not a separate line.
      The flavor block is <code>#3f3f3f</code> italic.<br><br>
      This is a visual preview only. It does not prove that the YAML parses.
    </div>
  </div>
</body>
</html>
```

### 3.3 Review checklist

Ask the user to check:

- Does the name color match the rarity?
- Is the type line readable and not confused with the item’s YAML `Type:`?
- Do the stat icons and labels match the actual attributes?
- Is the ability header readable at GUI scale 2?
- Is the cooldown/charge suffix present and correct?
- Does the flavor text fit without pushing the tooltip off-screen?
- Is the text width comfortable, or does it wrap awkwardly?

### 3.4 Example follow-up — a variant

**User prompt:**

```text
Make a Rare variant with 3 Charges instead of a 16s cooldown. Keep the same
layout and show it side by side with the Relic version.
```

**Claude should** edit the HTML artifact, not the YAML. Add a second `.tooltip` with the Rare color (`#5555ff`) and the `3 Charges` suffix. The YAML is only written after the visual variant is approved.

### 3.5 Why an HTML artifact is useful

- It catches color/contrast problems before a reload.
- It lets a non-technical owner review the item without reading YAML.
- It produces a screenshot/asset for a wiki or changelog.
- It separates “design” from “parser”: a beautiful tooltip can still have invalid YAML.

---

## 4. Generating MythicMobs YAML — The Config Work

### 4.1 Example prompt

```text
Now that I like the HTML preview, generate the actual MythicMobs YAML for
“The Terroriser”. Use the IonTech Damage Core module for the 8x40% damage,
and set the cooldown to 16 seconds. Write it to `items/TheTerroriser.yml`.
```

### 4.2 What Claude should read first

1. `memory/hypixel_lore.md` — the display contract.
2. `memory/iontech_damage_core.md` — the module names/parameters actually installed.
3. `plugins/MythicMobs/Items/` — the existing item style and file layout.
4. `plugins/MythicMobs/Skills/` — whether a `Spell`/`damage-ability`/`setRandomID` skill already exists.
5. The IonTech pack’s `damage_core.yml` and `spell_handler.yml` if present — do not guess module parameters.
6. Resolve path case: the prompt says `items/`, but the installed folder may be `Items/`; use the actual path. Linux servers are case-sensitive even if the developer is on Windows.

### 4.3 Expected YAML

```yaml
# plugins/MythicMobs/Items/TheTerroriser.yml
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
    # IonTech Damage Core path. The pack uses `setRandomID` + `damage-ability`.
    # Verify the exact module names/parameters against the installed pack.
    - skill{s=[
        - skill{s=setRandomID}
        - skill{s=damage-ability;
                 immune=2;
                 damageMod=[ - variableMath{var=damage;equation="x*0.40"} ];
                 onHit=[ - sound{s=entity.warden.sonic_boom;v=1;p=1.4} ]}
      ];repeat=8;repeatInterval=1} @EntitiesInRadius{r=4;target=players,mythic}

Terroriser_SonicScream:
  Skills:
    # IonTech Spell Casting Handler path: cooldown/charges/VFX.
    - skill{s=Spell;
             id=Terroriser_SonicScream_Exec;
             name=Sonic Scream;
             type=ABILITY,SONIC;
             spellcd=16} @self

Terroriser_SonicScream_Exec:
  Skills:
    - sound{s=entity.warden.sonic_boom;v=2;p=0.8} @self
    - skill{s=damage-ability;
             immune=20;
             damageMod=[ - variableMath{var=damage;equation="x*1.50"} ];
             repeat=3;
             repeatInterval=20} @EntitiesInRadius{r=8;target=players,mythic}
    - delay 65
    - skill{s=damage-ability;
             immune=20;
             damageMod=[ - variableMath{var=damage;equation="x*2.50"} ]} @EntitiesInRadius{r=10;target=players,mythic}
```

`repeat` on a `skill` meta line is a universal attribute in current builds; if your build does not re-execute the inline list, use the native fallback or IonTech's `projectile_barrage` pattern. Test the random-ID behavior per hit: the pack's `setRandomID` is designed to make each hit a separate damage instance, and the `repeat`/`immune` interaction is version-sensitive.

### 4.4 What Claude should say after writing

```text
Wrote plugins/MythicMobs/Items/TheTerroriser.yml (49 lines).

Checks run:
- YAML parses.
- The item has a MainHand attribute block.
- The two item triggers are on the item, not inside a metaskill.
- `setRandomID`, `damage-ability`, and `Spell` are referenced; they must exist in the IonTech pack.
- No reload/restart was performed.

Next: run `/mm reload`, then `/mm items get TheTerroriser` on the test server.
If the log says `Could not find skill damage-ability`, the IonTech pack is not
loaded or the module name differs in your build.
```

### 4.5 Example failure and repair

**User prompt:**

```text
The reload failed with “Could not find skill damage-ability”. Fix it without
changing the design.
```

**Claude should:**

1. `Grep` the IonTech pack for `damage-ability:` and `damage_core`.
2. Check `plugins/MythicMobs/Packs/` or wherever the pack is installed.
3. If the pack is absent, offer the native fallback rather than inventing a module.
4. If the pack is present but the module name differs, update the reference to the installed name.
5. Re-parse and re-test; do not change the damage numbers.

Native fallback:

```yaml
Terroriser_SonicPulse:
  Skills:
    - damage{a=<caster.damage> * 0.40;
             repeat=8;
             repeatInterval=1;
             preventImmunity=true;
             element=SONIC} @EntitiesInRadius{r=4;target=players,mythic}
    - particle{p=SONIC_BOOM;a=1} @self
    - sound{s=entity.warden.sonic_boom;v=1;p=1.4} @self
```

The fallback is documented Mythic syntax; the IonTech path is the integration. Keep both in `memory/iontech_damage_core.md` so the next agent knows which one is authoritative.

### 4.6 Safe-write rules

- **Read before write.** If the file exists, read it and show a diff plan.
- **One file per item family.** Do not append to a 2,000-line `Items.yml`.
- **No live reload on write.** Write, parse, inspect; reload only with confirmation.
- **Back up before overwrite.** A timestamped copy or a git commit.
- **Report the exact path and line count.** “Wrote the file” is not enough.

---

## 5. Cross-Plugin Integration — PlaceholderAPI

### 5.1 Example prompt

```text
Update the item lore to show the player’s current Cursed Energy using
PlaceholderAPI.
```

### 5.2 The important distinction: static lore vs live lore

A normal `Lore:` block is created when the item is generated. It is **not** automatically re-rendered every tick for each player. Putting `%cursed_energy%` in `Lore:` only works if one of these is true:

1. The item is generated per player and rebuilt when the value changes.
2. A Crucible mechanic such as `SetLore` refreshes the held item.
3. A plugin reads the placeholder and writes the new lore on a controlled update.

If none of those is true, the placeholder stays as literal text or shows a stale value. The AI should say this before editing.

### 5.3 YAML — the display contract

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
    - '&7Cursed Energy: &b%cursed_energy%&7/&b%cursed_energy_max%'
    - ''
    - '&9SWING >> &bSonic Pulse'
    - '&7  └ [ ATTACK ]'
    - ''
    - '&7Shatter the surrounding air with'
    - '&7echoes of the deep, dealing &b8x40%'
    - '&7Damage.'
```

### 5.4 Refreshing the lore

`SetLore` replaces the entire lore. The single-line example below would delete the stats and abilities if used on The Terroriser as-is. Use it only on a dedicated meter item, or pass the full lore list / a plugin-side renderer that preserves the rest of the tooltip.

```yaml
# WARNING: this replaces the entire lore; use on a meter item or pass the full list.
Terroriser_RefreshLore:
  Skills:
    - setlore{l="&7Cursed Energy: &b%cursed_energy%&7/&b%cursed_energy_max%"} @self
```

Call it from a controlled item trigger or a plugin task. Do not refresh every tick; once per second is enough for a HUD. Test whether `SetLore` parses PlaceholderAPI in your build.

### 5.5 The PlaceholderAPI expansion

```java
public final class CursedEnergyExpansion extends PlaceholderExpansion {
    private final CursedEnergyService service;

    public CursedEnergyExpansion(CursedEnergyService service) {
        this.service = service;
    }

    @Override public String getIdentifier() { return "cursed"; }
    @Override public String getAuthor()   { return "Server"; }
    @Override public String getVersion()  { return "1.0.0"; }
    @Override public boolean persist()    { return true; }

    @Override
    public String onRequest(OfflinePlayer player, String params) {
        if (player == null) return "";
        return switch (params.toLowerCase()) {
            case "energy"     -> Integer.toString(service.current(player.getUniqueId()));
            case "energy_max" -> Integer.toString(service.max(player.getUniqueId()));
            default -> null;
        };
    }
}
```

This exposes `%cursed_energy%` and `%cursed_energy_max%` if the identifier is `cursed` and the keys are `energy`/`energy_max`. Keep the identifier/keys in memory so the item lore and the expansion cannot drift.

### 5.6 Test the placeholder before the item

```text
/papi parse me %cursed_energy%
/papi parse me %cursed_energy_max%
```

Expected:

```text
120
200
```

If the output is blank or a raw `%cursed_energy%`, the expansion is not registered, the identifier/key is wrong, or the player is not loaded. Fix that before editing the item.

### 5.7 Security rule

PlaceholderAPI is **display only**. Do not use `%cursed_energy%` as the authority for an ability cost, a reward, or a gate. The server-side check must read the profile:

```yaml
Conditions:
  - variableInRange{var=caster.ce_current;value=50to999999} true
```

or a custom Java condition. A placeholder can be stale, blank, or player-influenced; it is not a transaction.

### 5.8 Memory note for the integration

```markdown
---
id: papi_cursed_energy
title: Cursed Energy PlaceholderAPI Contract
source: local plugin source + /papi parse
retrieved: 2026-12-01
plugin: CursedEnergy 1.0.0 + PlaceholderAPI
confidence: high
tags: [papi, cursed-energy, placeholders]
---

# Contract

- Identifier: `cursed`
- `%cursed_energy%` -> current pool
- `%cursed_energy_max%` -> maximum pool
- Unknown keys return `null`.
- Values are cached; invalidate on spend/regen.
- Never use the placeholder for authorization.
```

---

## 6. An end-to-end run

### 6.1 The one-shot prompt

```text
Build “The Terroriser” end to end:
1. Check memory for the Hypixel lore rules and the IonTech damage/spell modules.
2. Inspect Items/ and Skills/ so the new file matches the project.
3. Generate an HTML tooltip preview and show it to me.
4. Wait for my approval before writing YAML.
5. Write TheTerroriser.yml using the IonTech Damage Core for 8x40% and a 16s cooldown.
6. Validate YAML and references, then tell me the exact reload/test commands.
Do not reload or restart without asking.
```

### 6.2 Expected sequence

```text
1. Read memory/INDEX.md
2. Read memory/hypixel_lore.md, memory/iontech_damage_core.md
3. Glob/Grep/Read plugins/MythicMobs/Items and Skills
4. Write previews/the_terroriser.html
5. Show the preview and ask for approval
   ── user approves ──
6. Write plugins/MythicMobs/Items/TheTerroriser.yml
7. Run a YAML parse + reference check
8. Report: file, lines, checks, unresolved module references
9. Ask: “Reload now?”
   ── user confirms ──
10. `/mm reload`; read the first parser error; test `/mm items get TheTerroriser`
```

### 6.3 What to do when a step fails

| Failure | First check | Do not |
|---|---|---|
| HTML looks wrong | CSS class/color, line width | Do not edit YAML to fix CSS |
| YAML parse error | indentation, tabs, duplicate keys | Do not reload to “see what happens” |
| `Could not find skill` | pack loaded, exact module name | Do not invent a new module name |
| Attribute not applied | slot/operation, Crucible installed | Do not put a custom stat in `Attributes` |
| Lore shows a raw `%...%` | PAPI expansion/identifier/key | Do not treat the raw string as valid |
| Item missing after restart | item ID, pack load order, file extension | Do not recreate it with a new ID |

---

## 7. Prompt cheat sheet

### 7.1 Memory

```text
Remember this: <rule>. Save it as `memory/<slug>.md`, include the source and
date, and update the index.
```

```text
What do we already know about <topic>? Check memory first; only fetch the web
if the note is stale or missing.
```

```text
The source changed. Update the note, keep the old source as superseded, and
tell me what changed.
```

### 7.2 Inspection

```text
Inspect `plugins/MythicMobs/Items/` and tell me <specific question>. Do not edit.
```

```text
Check the latest log for errors related to <item/mob/skill>. Quote the file and
line, and give me a hypothesis before a fix.
```

### 7.3 Preview

```text
Use the lore contract in memory to generate an HTML tooltip preview for <item>.
Do not write YAML yet.
```

```text
Show me two variants: <A> and <B>. Keep the same layout.
```

### 7.4 YAML

```text
Generate the MythicMobs YAML for <item>. Use <module> for <effect>, cooldown
<seconds>, and write it to `<path>`. Parse it and report the checks.
```

```text
This failed with <error>. Diagnose it without changing the design. If the module
is absent, show me the native fallback.
```

### 7.5 Integration

```text
Add `%<placeholder>%` to the item lore. First tell me whether the lore is static
or live, and how it will refresh.
```

```text
Use the placeholder for display only; keep the actual cost/gate server-side.
```

### 7.6 Reload

```text
The file is written and parsed. Give me the exact reload and test commands.
Ask before running anything that affects the live server.
```

---

## 8. Definition of done for an example run

- [ ] The prompt’s target file path exists and was read before writing.
- [ ] The memory note (if new) has source, date, confidence, and an index row.
- [ ] The HTML preview was reviewed before the YAML.
- [ ] The YAML parses and the IDs resolve.
- [ ] The item uses the correct attribute slot/operation.
- [ ] Damage percentages match the lore, not a flat number.
- [ ] Cooldowns/charges are server-side and survive a relog.
- [ ] PlaceholderAPI values are display-only.
- [ ] No live reload/restart happened without explicit confirmation.
- [ ] The final report names the file, the checks, and the next command.

This is the workflow the plugin should repeat for every item, mob, skill, dungeon, or integration: **remember the rule, look at the server, preview the result, write the config, validate it, then ask before touching the live world.**
