package dev.subpar

import java.util.UUID
import org.junit.jupiter.api.Assertions.*
import org.junit.jupiter.api.Test

class PromptsTest {
    private val a = UUID.randomUUID()
    private val b = UUID.randomUUID()
    private val world = "minecraft:overworld"
    private val prompt = Prompt("gate", "Gate", "Enter?", mapOf("yes" to "Yes", "no" to "No"))
    private var time = 0L
    private val prompts = Prompts { time }
    private fun open(): String {
        val stage = prompts.open(a, world, prompt)
        System.getenv("SUBPAR_TEST_STAGE")?.let { java.io.File(it).writeText(stage.toString()) }
        return stage.getAsJsonArray("panels")[0].asJsonObject.getAsJsonArray("rows")[1].asJsonObject["action"].asString
    }
    @Test fun isolation() {
        val token = open()
        assertNull(prompts.accept(b, world, token))
        assertNull(prompts.accept(a, world, "yes"))
        assertEquals(Choice("gate","yes"), prompts.accept(a, world, token))
        assertNull(prompts.accept(a, world, token))
    }
    @Test fun staleAndCrossWorld() {
        val first = open()
        val second = open()
        assertNull(prompts.accept(a, world, first))
        assertNull(prompts.accept(a, "minecraft:the_nether", second))
        assertNull(prompts.accept(a, world, second))
        val third = open()
        time += 30_000_000_000L
        assertNull(prompts.accept(a, world, third))
        val fourth = open()
        prompts.clear(a)
        assertNull(prompts.accept(a, world, fourth))
    }
    @Test fun malformed() {
        assertThrows(IllegalArgumentException::class.java) { prompt.copy(key="Bad Key") }
        assertThrows(IllegalArgumentException::class.java) { prompt.copy(choices=emptyMap()) }
    }
}
