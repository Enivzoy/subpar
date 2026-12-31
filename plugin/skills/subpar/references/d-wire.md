# D.2 • Standalone Fabric and Paper

Choose this path for other servers or features that cannot use Cardinal's existing messages. Check the exact Fabric API and Paper jars. For the 26.4 Neuron build use Java 25, Fabric API 0.169.4+26.4 and Paper API 26.4.build.71-alpha. Do not copy the older C.2 imports.

1. Specify two namespaced play channels, direction, schema version, payload ceiling and failure response. Model independent Kotlin messages. Keep one canonical codec and byte fixtures. For plugin messages, pass the raw bytes through unchanged. writeUtf adds a length prefix.
2. Register clientboundPlay and serverboundPlay payload types before receivers. In ClientPlayNetworking.registerGlobalReceiver verify connection and world, accept only newer snapshots and update client state on the client thread. Before sending check canSend. Clear on disconnect and world changes.
3. Paper registers outgoing and incoming channels on enable. Use the event Player. Bound bytes before allocating, parse strictly, reject unknown versions and actions, then enforce cost, timing and scope server-side. Keep network I/O off the tick thread. Return to the server thread and recheck the session before touching Bukkit. Unregister listeners and expire state on disable.
4. Test missing clients, stale packets, packet limits and reconnect. A proxy must not expose server-only control channels to players.

https://docs.fabricmc.net/develop/networking
https://docs.papermc.io/paper/dev/plugin-messaging/
