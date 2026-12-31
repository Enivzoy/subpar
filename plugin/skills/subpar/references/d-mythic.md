# D.3 • MythicCraft API updates

Check installed artifact versions first. If an optional plugin is absent, isolate its classes in a separate listener and disable just that feature. Avoid static initialization of optional classes.

MythicMobs: resolve an entity UUID with MythicBukkit.inst().getMobManager().getActiveMob(uuid). Handle the empty Optional. Compare the internal type, then validate the participant and instance. A display name cannot identify a quest target.
https://wiki.mythiccraft.io/mythicmobs/API

MythicDungeons: resolve MythicDungeonsService from Bukkit's ServicesManager after enable. Handle a missing provider. Check run membership and instance ID again when an answer arrives. Clear pending interactions on run end. Keep distribution-only types out of API-only builds.
https://wiki.mythiccraft.io/mythicdungeons/Introduction-to-API

MythicCrucible: rebuild older Dist consumers against MythicCrucible-API. Refresh item caches on enable and MythicCrucibleReloadedEvent. The one-time loaded event can precede dependent plugins. For generated assets wait for MythicCrucibleGeneratePackEvent, then verify the completed file and publish a new pack hash through the deployment pipeline.
https://wiki.mythiccraft.io/mythiccrucible/API

For command-based prompts see D.1. Verify target placeholders and executor on the installed build.
https://wiki.mythiccraft.io/mythicmobs/Skills/Mechanics/command
