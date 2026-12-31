# SubparLink 0.4.0

This optional Paper plugin lets a game plugin offer an approved dialogue in the existing Neuron client. The Claude .plugin is independent. SubparLink depends on CardinalBridge 26.4 and its bundled Kotlin runtime. Use Java 25, the compatible Brain node and a ready Neuron player. The server already owns authentication and transport. No new HTTP port, client jar or operator secret is needed here.

## Build and install

Use a compatible Gradle 9 wrapper, for example Neuron's. From this directory run

```sh
gradle build -PbridgeJar=/absolute/path/to/cardinal-bridge-26.4.jar
```

Install subpar-link-0.4.0.jar from build/libs alongside CardinalBridge on a staging server. Windows profiles with apostrophes use build/windows output/libs. Restart and check the server log for successful enable. Configure plugins/SubparLink/config.yml. The default mode leaves the existing action callback alone.

## Shared mode

Declare SubparLink and CardinalBridge as dependencies of a coordinating Paper plugin. Use their provided instances on the main thread. Compose the returned prompt into the authoritative stage, preserving the other panels. Refresh from the source definition each time. Reserve one of 16 panel slots, the ID subpar_prompt and the sp_ action prefix. Never interrupt a cinematic. Only the coordinating plugin should set the bridge callback.

```kotlin
// Install once in the current dispatcher. Also keep the existing gameplay handlers.
bridge.onAction { player, id ->
    if (id.startsWith("sp_")) link.acceptApproved(player, id)
    else handleGameplayAction(player, id)
}

// For a ready participant, after validating run membership and prompt eligibility.
val frame = baseStage.deepCopy()
val panels = frame.getAsJsonArray("panels") ?: com.google.gson.JsonArray()
require(panels.size() < 16 && panels.none { it.asJsonObject["id"].asString == "subpar_prompt" })
val prompt = link.createPrompt(player, "expedition")
panels.add(prompt.getAsJsonArray("panels")[0])
frame.add("panels", panels)
frame.add("open", prompt["open"])
frame.add("world", prompt["world"])
bridge.present(player, frame)
```

## Dedicated demo

Only when no plugin already owns the stage or callback, set exclusive-stage to true and restart. From console run `subparlink Alex expedition` with a real online player. A server-side MythicMobs command mechanic can invoke the same command. Check executor and target placeholders against the installed version first. For a fixed test player the skill list entry is

```yaml
- command{c="subparlink Alex expedition"} @self
```

The sample only displays a confirmation and fires an event. It does not enroll a player, change inventory or grant rewards. To consume the event in another Paper plugin, register a Bukkit Listener with a handler like this one.

```kotlin
@EventHandler
fun choice(event: dev.subpar.SubparChoiceEvent) {
    if (event.prompt != "expedition" || event.answer != "ready") return
    val player = event.player
    // The game plugin owns eligibility and durable state.
    if (isCurrentParticipant(player)) markReadyOnce(player.uniqueId)
}
```

The example functions handleGameplayAction, isCurrentParticipant and markReadyOnce belong to the host. Check permissions, session, inventory, instance and costs again there. Never use an answer as a command.

## Limits and staging checks

Each new offer replaces that player's prior offer. Answers expire after 30 seconds or on death, world change, quit or disable. The host controls closing or replacing visible panels. A stale visible button cannot reopen the consumed offer. The TTL bounds acceptance, with at most one record retained per player until replacement or cleanup. Restart instead of hot-reloading bridge dependencies.

Try two online players. Check that each receives only their own prompt, each accepted choice fires once and an expired click has no effect. Repeat after reconnect and world change. Restore shared mode before using another stage owner. Test the MythicMobs snippet separately on your installed build.

[Cardinal contract](https://github.com/pecta675-ctrl/Brain/blob/274f1f40bb9f44b5a3e695a04dbcf307b3ea3e49/PROTOCOL_SPEC.md) · [MythicMobs command](https://wiki.mythiccraft.io/mythicmobs/Skills/Mechanics/command)
