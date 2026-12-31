# D.1 • Neuron 26.4 and Paper

Use the existing authenticated link. Paper calls CardinalBridge.present(player, definition) on the server thread. Brain validates the stage and adds v=1 plus a revision. Neuron renders the open panel and sends only revision and action. Brain checks the current grant. Paper receives the linked Player and action via onAction. Recheck live eligibility before any effect.

See ../integration/paper for the buildable SubparLink connector. The bridge has ONE callback. In shared mode, compose createPrompt(player, key) into your stage, append its panels, copy open, then route approved actions through acceptApproved. Reserve sp_ handles and panel ID subpar_prompt. Never replace a live stage for an unrelated dialogue. One pending prompt per player expires after 30 seconds. SubparChoiceEvent carries the plugin's configured prompt and answer. Other plugins decide what those mean.

Exclusive mode is for a dedicated stage owner. A trusted console or operator may run /subparlink Alex expedition with the sample config. Use an actual online player. Do not interpolate player text into commands. Dialogue alone grants nothing. The plugin does not execute commands from payloads.

Sources at Brain 274f1f4: PROTOCOL_SPEC.md, Cardinal/stage.js, SAODungeonServer/paper/.../CardinalBridge.java. Neuron f601d62: Stage.kt and SystemPanel.kt.
