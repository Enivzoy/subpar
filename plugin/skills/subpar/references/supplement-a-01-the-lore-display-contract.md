# Supplement A — A.1 — The lore display contract

## Supplement A — SkyBlock Affix Formatting and Modular Item Implementations

> **Additive module.** This supplement does not modify the 80 sections of `AGENTS.md`. It adds a display contract, five item implementation cards, and a verified reference for the Weeb Mything / IonTech module ecosystems.
>
> **What is verified:** the Hypixel rarity colors and the general `Display`/`Lore` component model; the IonTech module list and licence; the Weeb Mything variable-list, parameterized-handler, and Wave Altar patterns; the standard MythicMobs syntax used in the corrected YAML.
>
> **What is a project convention:** the exact glyph/color mapping in the screenshots, the “SWING >> / USE >>” header style, the `Relic` type label, and the five item names/numbers. Hypixel overhauled its stat icons/colors in 2026; verify the exact glyphs against the target client/resource pack before shipping.
>
> **What the five items are:** original designs derived from the supplied screenshots, not official Hypixel items. Treat them as a server-specific item family; do not present them as canonical Hypixel content.

---

### A.1 — The lore display contract

The lore is a **presentation contract**, not an item schema. The server-side item still needs real attributes, stats, skills, and permissions. If the lore says `+8 Attack Damage`, the item must actually grant that value; otherwise the tooltip is a lie.

#### A.1.1 Rarity and title

The item name is the `Display` field, not the first `Lore` line. In a tooltip, Minecraft renders the display name as the title; a duplicate name in lore appears twice. The template in the supplied module put the name in the lore list; the corrected form is:

```yaml
Display: '&bThe Terroriser'
Lore:
  - '&7Relic'
  - ''
  - '&c❁ +8 Attack Damage'
```

Hypixel rarity colors (project palette, 2026 snapshot):

| Rarity | Code | Typical use |
|---|---|---|
| Common | `&f` | starter gear |
| Uncommon | `&a` | early drops |
| Rare | `&9` | mid-tier |
| Epic | `&5` | late-tier |
| Legendary | `&6` | floor rewards |
| Mythic | `&d` | prestige |
| Divine | `&b` | relic/aspirational |
| Special | `&c` | event/admin |
| Very Special | `&c` | event/admin |

`Relic` is a **type label**, not a Hypixel rarity. It belongs on the `&7` type line, not in the name color. If your server treats `Relic` as a rarity, define it explicitly in your own palette and document it.

#### A.1.2 Type line

The type line is a `&7` lore line immediately below the name:

```yaml
- '&7Relic'
- '&7Sword'
- '&7Knife'
- '&7Staff'
```

Do not use the item’s YAML `Type:` field for this; `Type: ITEM`/`BLOCK` is a Crucible item type. The lore label is display only.

#### A.1.3 Stat block

One stat per line, with a color, an icon, a value, and a label:

```yaml
- '&c❁ +8 Attack Damage'
- '&e⚔ ×40% Attack Speed'
```

The supplied icon table is a screenshot-derived palette, not a universal Hypixel contract:

| Display label | Supplied icon | Supplied color | Note |
|---|---|---|---|
| Attack Damage | `❁` | `&c` | Hypixel’s canonical `❁` is **Strength**, not “Attack Damage”; see A.1.9 |
| Attack Speed | `⚔` | `&e` | plausible; verify the current client glyph |
| Healing / Health | `❤` | `&a` | `❤` is Health-family; Mending/Health Regen may use a different glyph |
| Magic / special damage | `✧` | `&b` or `&d` | use one color consistently per damage family |

The value format is `+N` for flat stats and `×N%` for multipliers. Do not mix `+40%` and `×40%` unless the underlying stat actually differs; document the operation.

#### A.1.4 Ability header

Each ability starts with a trigger label, the ability name, and the cooldown/charge state:

```text
&9SWING >> &bSonic Pulse
&9USE >> &bSonic Scream &a16s
```

- Trigger label: `&9`.
- Ability name: `&b` or `&6` (pick one per rarity/theme).
- Cooldown: `&a16s`.
- Charges: `&a3 Charges`.
- Charges + cooldown: `&a3 Charges &7, 10s`.

The `>>` separator is a project convention. It is readable and compact; keep it consistent across the item family.

#### A.1.5 Ability type line

The next line is an indented `&7` type label:

```yaml
- '&7  └ [ ATTACK ]'
- '&7  └ [ ATTACK MOVESET ]'
- '&7  └ [ POWER ABILITY ]'
- '&7  └ [ DEFENSE ABILITY ]'
```

Use a fixed vocabulary: `ATTACK`, `ATTACK MOVESET`, `POWER ABILITY`, `DEFENSE ABILITY`, `UTILITY`, `PASSIVE`. A player should be able to scan the type without reading the description.

#### A.1.6 Description

The description is a `&7` paragraph, with damage numbers in the theme color (`&b`, `&6`, `&c`, etc.):

```yaml
- '&7Shatter the surrounding air with'
- '&7echoes of the deep, dealing &b8x40%'
- '&7Damage.'
```

Rules:

- Wrap at a readable width; do not rely on the client to wrap a single 200-character line.
- Put the damage number on the same line as its noun when possible.
- Use `x` for hit counts (`8x40%`) and `%` for percentages (`250%`).
- Do not put a cooldown in the description if it is already in the header.
- Do not put a hidden mechanic in the description that the item does not actually implement.

#### A.1.7 Flavor text

End the lore with a blank line and one `&8&o` line (or two if wrapped):

```yaml
- '&8&oThe Ancient City still mourns what it'
- '&8&oused to be...'
```

Flavor text is optional. Do not use it to explain a mechanic; use the description for that. Keep it short enough to fit the tooltip without scrolling.

#### A.1.8 Spacing

Use one blank lore line between blocks:

```text
name (Display)
type
(blank)
stat
stat
(blank)
ability header
ability type
(blank)
description
(blank)
ability header
ability type
(blank)
description
(blank)
flavor
```

Do not use multiple consecutive blank lines; some clients collapse them. Do not put a blank line between the ability header and its type line; they are one visual unit.

#### A.1.9 The `❁`/Strength caveat

Hypixel’s canonical `❁` icon represents **Strength**, a stat that increases damage dealt. “Attack Damage” is a weapon stat (the damage number on the sword), not the same thing. If you want Hypixel-faithful lore:

```yaml
- '&c❁ +8 Strength'
```

If you want the screenshot’s “Attack Damage” label, either:

1. Use a custom `ATTACK_DAMAGE` stat with the `❁` glyph and accept that it is a project convention, or
2. Rename the line to `Strength` and wire it to a `STRENGTH` stat that feeds your damage formula.

Do not ship a line that says “Attack Damage” while the item grants a `STRENGTH` stat; the tooltip will not match the math. Pick one and document it.

#### A.1.10 Trigger vocabulary

| Trigger | Label | Use |
|---|---|---|
| Left-click / swing | `SWING >>` | air slashes, attack movesets |
| Right-click / use | `USE >>` | power/defense abilities |
| Passive | `PASSIVE >>` | always-on effects |
| On-hit | `HIT >>` | effects that require a landed hit |

`SWING` and `HIT` are not interchangeable. A swing can occur with no entity; an on-hit effect requires a target. If the ability summons a skull on hit, label it `HIT >>`, not `SWING >>`.

#### A.1.11 Cooldown and charge display

- Cooldown only: `&a16s`.
- Charges only: `&a3 Charges`.
- Charges with recharge: `&a3 Charges &7, 10s`.
- No cooldown: omit the suffix; do not write `&a0s`.

If the ability has an internal cooldown (ICD) that is not the same as the item cooldown, show the ICD in the description, not in the header. A player should know whether the number is “per use” or “per target”.

#### A.1.12 Full corrected template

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
```

#### A.1.13 Legacy codes versus MiniMessage

The examples use legacy `&` codes because that is the supplied style. Modern Mythic also supports MiniMessage (`<aqua>`, `<gradient:...>`). Pick one per pack:

- **Legacy `&`**: shorter, familiar, works in most fields; escape apostrophes/colons with `<&sq>`/`<&co>`.
- **MiniMessage**: richer gradients/click/hover; more verbose; verify the target field parses it.

Do not mix `&b` and `<aqua>` on the same item unless you have tested the parser. Do not use a raw `&` in a MiniMessage string; it is a literal.

#### A.1.14 Dynamic values

If the item’s lore shows a live value (e.g., “Current charges: 3”), use a dynamic lore/placeholder mechanism, not a hard-coded line. The static line is the base contract; the dynamic line is a live overlay. Test the item after a reload; a stale dynamic line is worse than no line.

#### A.1.15 Width and truncation

A long ability name can push the cooldown off-screen. Test the tooltip at GUI scale 1/2/3 and with a narrow window. Keep the header under ~45 visible characters; move the cooldown to the type line if needed. A truncated cooldown looks like a bug.

#### A.1.16 Accessibility

- Do not use color alone to distinguish damage types; include a word (`Fire`, `Sonic`, `Void`).
- Keep contrast readable for `&8&o` flavor text; dark gray on a dark tooltip is hard to read.
- Avoid flashing glyphs; the client renders them statically.
- Provide a text description of any symbol-based mechanic.

#### A.1.17 Localization

If the server supports multiple languages, keep the item ID and the numeric values language-independent; localize only the display/lore strings. Do not translate the `&` codes or the `<&sq>` escapes. A translated lore line that changes the number is a balance bug.

#### A.1.18 Validation

A simple lore validator should check:

- `Display` exists and is not duplicated as the first lore line.
- Every ability header has a type line and a description.
- Every `&` code is followed by a valid code character.
- Every `%`/`x` number is plausible and matches the configured skill.
- No raw `%placeholder%` is left unresolved in a static line.
- No line exceeds the client’s readable width at scale 2.

#### A.1.19 Anti-patterns

- Name in `Display` and again in `Lore`.
- `&7Relic` used as the Minecraft `Type:` field.
- A stat line that does not match the actual attribute/stat.
- A cooldown shown as `16` with no `s`, or `0s` for no cooldown.
- A `SWING` label on an on-hit summon.
- A description that promises a 250% blast but the skill deals flat 2.5 damage.
- A flavor line longer than the description.

#### A.1.20 Checklist

Display; type; blank; stats; blank; ability header; type; blank; description; blank; ability header; type; blank; description; blank; flavor. Every number matches the implementation. Every trigger label matches the actual trigger. Every cooldown/charge is displayable. Test at three GUI scales.

---
