# D.4 • Presentation routes

Brain 274f1f4 and Neuron f601d62, protocol v2. Consult Brain/PROTOCOL_SPEC.md for complete fields. Reuse existing channels, never put node secrets into client assets.

- Stage v1 is a complete presentation. Supply the exact dimension key. Max 30,000 raw UTF-8 bytes, 29,960 before cinematic scheduling. Up to 16 panels with 48 rows each. Use shop, quest, party or dialogue templates. Actions across skills, objects and rows must be unique. Action requests fit 256 bytes. Enforce revision and at least 175 ms between accepted actions. A repeated action can still be valid later.
- Use presentTogether for synchronized party cinematics. Preserve server skip policy and existing stage sections. Wardrobe slots head, chest, waist, back, left and right attach models to their intended anchors.
- Scene v2 manages resource-backed ambience and holograms independently. Register assets first. Sync on entry, edit ambience in the active instance and clear on exit. Retain a complete authoritative snapshot to recover after reconnect.
- Send complete vitals with optional XP and feedback. Mastery v2 carries visible prerequisites, icon/holder and sequence, capped at 16,384 bytes. Keep hidden unlock predicates in Brain. Neuron renders and requests purchases. Brain checks sequence, parents and budget.

For maps use atlas. For the connector use bridge.
