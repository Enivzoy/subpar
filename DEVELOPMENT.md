# SubPar release engineering

The editable Claude plugin is under plugin/. Root SKILL.md and examples.md remain upstream's full manual and example collection. Package only plugin/. The upstream v0.3.0 release asset subpar-v0.3.0-sao.plugin had SHA-256 378d3d92c1e2c0df9a0a3858c3b475c54b650eeb58bace55499a643e87efeb3e.

## Package

Run from the fork root with Python 3.10+ and Claude Code.

```sh
python tools/test_package.py -v
claude plugin validate plugin --strict
claude plugin validate . --strict
python tools/package.py
```

The deterministic zip in dist/ has a .plugin extension. For a release, copy the reviewed result into packages/ and verify the archive again after extraction. Exclude build output, caches and jars from the Claude archive. Keep the optional Paper deployment separate.

## Verify the connector

Build Neuron and Brain's SAODungeonServer/paper first. The following shell example assumes sibling checkouts. Use absolute paths if yours differ. Set the test stage path only in a test process. It writes a dummy prompt fixture.

```sh
export SUBPAR_TEST_STAGE="$PWD/dist/test-stage.json"
BRIDGE="$PWD/../Brain/SAODungeonServer/paper/build/libs/cardinal-bridge-26.4.jar"
../Neuron/gradlew -p plugin/skills/subpar/integration/paper build --rerun-tasks "-PbridgeJar=$BRIDGE"
node tools/check-brain.cjs ../Brain "$SUBPAR_TEST_STAGE" dist/frame.json
java -cp "../Neuron/build/libs/neuron-26.4.jar:$BRIDGE:$GSON_JAR" tools/CheckNeuron.java dist/frame.json
```

Set GSON_JAR to the Gson 2.14.0 jar. On Windows use a semicolon classpath separator. Tests use a Kotlin-generated offer, Brain's actual stage serializer and action validator, then the Neuron client decoder. No game server is started. See [staging checks](plugin/skills/subpar/integration/paper/README.md).

## Context measurements

Claude Code 2.1.296 estimated 181 → 38 always-on tokens and approximately 2,300 → 250 tokens per invocation. These estimates exclude any subsequent file reads. Reproduce with `claude --plugin-dir path/to/extracted/plugin plugin details subpar` for each version.

Use `python tools/measure.py path/to/subpar-v0.3.0-sao.plugin` with tiktoken and its o200k_base vocabulary cached. This is a cross-model estimate for text supplied to the model, excluding replies, tool framing and conversation history. Claude's own accounting will differ.

| Text | v0.3.0 | v0.4.0 |
|---|---:|---:|
| Discovery description | 157 | 30 |
| Activated SKILL.md including metadata | 2,392 | 293 |
| Skill plus §6.3, former index-first path vs direct query | 6,341 | 398 |
| Skill plus Floor 74, former index and complete dataset vs one record | 29,988 | 475 |

Floor 74 is a full-read comparison. A targeted manual read in the old release would cost less. The skill size comparison is independent of which reference the user opens.
