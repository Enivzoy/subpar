package dev.subpar

import com.google.gson.JsonArray
import com.google.gson.JsonObject
import java.util.UUID

private val id = Regex("[a-z0-9_-]{1,40}")
private fun plain(s: String) = s.length in 1..80 && s.none { it.isISOControl() || it == '§' }

data class Prompt(val key: String, val title: String, val question: String, val choices: Map<String, String>) {
    init {
        require(id.matches(key) && plain(title) && plain(question))
        require(choices.size in 1..8 && choices.all { id.matches(it.key) && plain(it.value) })
    }
}

data class Choice(val prompt: String, val answer: String)

/** Called on the server thread. The client sees opaque handles, never executable strings. */
class Prompts(private val now: () -> Long = System::nanoTime) {
    private data class Offer(val world: String, val issued: Long, val choices: Map<String, Choice>)
    private val pending = mutableMapOf<UUID, Offer>()

    fun open(player: UUID, world: String, prompt: Prompt): JsonObject {
        val allowed = mutableMapOf<String, Choice>()
        val rows = JsonArray()
        rows.add(JsonObject().apply { addProperty("label", prompt.question) })
        for ((key, label) in prompt.choices) {
            val handle = "sp_" + UUID.randomUUID().toString().replace("-", "")
            allowed[handle] = Choice(prompt.key, key)
            rows.add(JsonObject().apply {
                addProperty("label", label)
                addProperty("action", handle)
            })
        }
        val panel = JsonObject().apply {
            addProperty("id", "subpar_prompt")
            addProperty("title", prompt.title)
            addProperty("template", "dialogue")
            add("rows", rows)
        }
        pending[player] = Offer(world, now(), allowed)
        return JsonObject().apply {
            addProperty("world", world)
            addProperty("open", "subpar_prompt")
            add("panels", JsonArray().apply { add(panel) })
        }
    }

    fun accept(player: UUID, world: String, action: String): Choice? {
        val offer = pending[player] ?: return null
        if (world != offer.world || now() - offer.issued !in 0L until 30_000_000_000L) {
            clear(player)
            return null
        }
        val choice = offer.choices[action] ?: return null
        clear(player)
        return choice
    }

    fun clear(player: UUID) { pending.remove(player) }
    fun reset() = pending.clear()
}
