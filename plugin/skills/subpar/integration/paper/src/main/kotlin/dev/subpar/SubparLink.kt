package dev.subpar

import net.kyori.adventure.text.Component
import org.bukkit.Bukkit
import org.bukkit.command.Command
import org.bukkit.command.CommandSender
import org.bukkit.entity.Player
import org.bukkit.event.EventHandler
import org.bukkit.event.HandlerList
import org.bukkit.event.Listener
import org.bukkit.event.entity.PlayerDeathEvent
import org.bukkit.event.player.PlayerChangedWorldEvent
import org.bukkit.event.player.PlayerEvent
import org.bukkit.event.player.PlayerQuitEvent
import org.bukkit.plugin.java.JavaPlugin
import org.projectcardinal.bridge.CardinalBridge

class SubparChoiceEvent(player: Player, val prompt: String, val answer: String) : PlayerEvent(player) {
    override fun getHandlers() = list
    companion object {
        private val list = HandlerList()
        @JvmStatic fun getHandlerList() = list
    }
}

class SubparLink : JavaPlugin(), Listener {
    private lateinit var bridge: CardinalBridge
    private val pending = Prompts()
    private val definitions = mutableMapOf<String, Prompt>()
    private var exclusive = false

    override fun onEnable() {
        saveDefaultConfig()
        bridge = server.pluginManager.getPlugin("CardinalBridge") as CardinalBridge
        val prompts = requireNotNull(config.getConfigurationSection("prompts"))
        for (key in prompts.getKeys(false)) {
            val s = requireNotNull(prompts.getConfigurationSection(key))
            val choices = requireNotNull(s.getConfigurationSection("choices"))
            definitions[key] = Prompt(key, s.getString("title").orEmpty(), s.getString("question").orEmpty(),
                choices.getKeys(false).associateWith { choices.getString(it).orEmpty() })
        }
        server.pluginManager.registerEvents(this, this)
        exclusive = config.getBoolean("exclusive-stage", false)
        if (exclusive) bridge.onAction { player, action -> acceptApproved(player, action) }
        else logger.info("Shared mode. The stage owner must compose prompts and route approved actions.")
    }

    /** Use from the owning plugin when composing a larger stage. Merge panels and open into its snapshot. */
    fun createPrompt(player: Player, key: String): com.google.gson.JsonObject {
        check(isEnabled && Bukkit.isPrimaryThread() && player.isOnline && !player.isDead)
        return pending.open(player.uniqueId, player.world.key.toString(), definitions.getValue(key))
    }

    /** Only call from CardinalBridge.onAction after Brain has validated the stage and action. */
    fun acceptApproved(player: Player, action: String): Boolean {
        check(Bukkit.isPrimaryThread())
        if (!isEnabled || !player.isOnline || player.isDead) return false
        val choice = pending.accept(player.uniqueId, player.world.key.toString(), action) ?: return false
        player.sendMessage(Component.text("Selected " + choice.answer))
        server.pluginManager.callEvent(SubparChoiceEvent(player, choice.prompt, choice.answer))
        return true
    }

    override fun onCommand(sender: CommandSender, cmd: Command, label: String, args: Array<out String>): Boolean {
        if (!exclusive || !sender.hasPermission("subparlink.offer")) {
            sender.sendMessage(Component.text("Only the configured stage owner can offer prompts."))
            return true
        }
        if (args.size != 2 || args[1] !in definitions) return false
        val player = server.getPlayerExact(args[0])
        if (player == null || player.isDead) {
            sender.sendMessage(Component.text("Player unavailable."))
            return true
        }
        try {
            bridge.present(player, createPrompt(player, args[1]))
        } catch (_: IllegalStateException) {
            pending.clear(player.uniqueId)
            sender.sendMessage(Component.text("Neuron session unavailable."))
        }
        return true
    }

    @EventHandler fun quit(e: PlayerQuitEvent) = pending.clear(e.player.uniqueId)
    @EventHandler fun moveWorld(e: PlayerChangedWorldEvent) = pending.clear(e.player.uniqueId)
    @EventHandler fun died(e: PlayerDeathEvent) = pending.clear(e.entity.uniqueId)
    override fun onDisable() {
        if (exclusive) bridge.onAction { _, _ -> }
        pending.reset()
        definitions.clear()
    }
}
