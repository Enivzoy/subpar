# SubPar 0.4.0

A Claude skill for Minecraft gameplay development. This fork preserves the [v0.3.0 release](https://github.com/Enivzoy/subpar/releases/tag/v0.3.0) manual, examples, 100-floor dataset and viewer. The short entry point loads individual references on demand. The new connector is optional.

## Use

For a local Claude Code session use `claude --plugin-dir ./plugin` from the fork checkout. From an extracted .plugin archive use the directory containing .claude-plugin instead. In a client with .plugin upload support, upload the file directly. A .plugin is a ZIP. It is not a Minecraft mod.

Try asking Claude to check a MythicMobs skill targeter, inspect Floor 74, or connect a dungeon ready check to a Neuron dialogue. Lookup uses only bundled files and Python 3.10+. No package installs are needed for normal lookups.

```sh
python skills/subpar/scripts/lookup.py 6.3
python skills/subpar/scripts/lookup.py "find:metaskill"
python skills/subpar/scripts/lookup.py floor:74
python skills/subpar/scripts/lookup.py C.1.7
python skills/subpar/scripts/lookup.py bridge
```

Run these from the plugin directory. A lookup returns at most 1,600 content characters by default. Use --offset to continue and --limit 128–4000 to adjust the page. The [reference index](skills/subpar/references/INDEX.md) is available without Python.

## New integrations

[SubparLink](skills/subpar/integration/paper/README.md) is an optional Kotlin Paper adapter using CardinalBridge, Brain and the existing Neuron stage UI. It can send a prompt and emit a server-side event on an approved choice. Shared mode is the default. The Claude skill itself opens no network sockets, runs no install hooks and makes no changes to a running game.

See the current notes on [MythicCraft APIs](skills/subpar/references/d-mythic.md), [Fabric and Paper messaging](skills/subpar/references/d-wire.md), [scenes and mastery](skills/subpar/references/d-stage.md) and [cartography](skills/subpar/references/d-atlas.md). The 1.21.4 chapter is retained for legacy projects. Verify inherited examples on the installed builds.
