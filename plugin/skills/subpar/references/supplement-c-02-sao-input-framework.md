# Supplement C.2 — SAO Input Framework (Technical Implementation Design)

- **Target stack**: Fabric client mod (Minecraft 1.21.4, Java 21) + Paper server plugin (Java 21, Paper API)
- **Design goal**: Standalone, reusable client-input framework — contains **no** hardcoded paralysis, sword skill, dialogue, or QTE mechanics. Those are separate consumers.
- **Core principle**: *The server controls which input contexts are active. The client detects and reports input. Individual mechanics decide what those inputs mean.*

---

## 1. Overall Architecture

- **Fabric Client Mod** (`fabric-client`, MC 1.21.4 · Java 21)
  - Keyboard and mouse detection
  - Input context management
  - Input capture and suppression
  - Local event dispatch
  - Packet transmission
- **Bidirectional Networking**: Minecraft Custom Payloads
- **Paper Plugin** (`paper-plugin`, Java 21 · Paper API)
  - Session management
  - Input validation & rate limiting
  - Server-side event dispatch
  - Context authorization
- **Independent Consumers**: Paralysis, Quick-Time Events (QTE), Sword Skills, Dialogue, Dodging, and other mechanics.

---

## 2. Multi-Module Gradle Repository Structure

```text
sao-input/
├── build.gradle
├── settings.gradle
├── input-api/
│   └── src/main/java/.../api/
│       ├── InputManager.java
│       ├── InputEvent.java
│       ├── InputContext.java
│       ├── InputBinding.java
│       ├── InputListener.java
│       ├── InputAction.java
│       ├── InputType.java
│       └── CaptureMode.java
├── input-common/
│   └── src/main/java/.../network/
│       ├── InputPayload.java
│       ├── ContextStartPayload.java
│       ├── ContextStopPayload.java
│       ├── ContextUpdatePayload.java
│       └── ProtocolVersion.java
├── fabric-client/
│   └── src/main/java/.../client/
│       ├── SaoInputClient.java
│       ├── InputCapture.java
│       ├── InputDispatcher.java
│       ├── InputContextManager.java
│       ├── InputClientNetworking.java
│       └── InputKeyResolver.java
└── paper-plugin/
    └── src/main/java/.../paper/
        ├── SaoInputPlugin.java
        ├── InputSessionManager.java
        ├── InputServerHandler.java
        ├── InputValidator.java
        └── InputRateLimiter.java
```

Keep `input-api` completely independent of Fabric and Paper; keep `input-common` strictly responsible for wire payloads and codecs.

---

## 3. Input Contexts, Capture Modes & Priority

Register contexts by unique string identifier (never a hardcoded enum):

```java
InputContext paralysis = InputContext.builder("sao:paralysis")
    .priority(100)
    .captureMode(CaptureMode.EXCLUSIVE)
    .bind(InputKey.SPACE)
    .build();
```

| Mode | Behaviour |
|---|---|
| `OBSERVE` | Detect input without suppressing Minecraft controls |
| `EXCLUSIVE` | Detect input and suppress normal Minecraft controls |
| `HYBRID` | Context decides capture behaviour per binding |

Hybrid per-binding example:
```java
InputBinding.builder(InputKey.SPACE)
    .onPress(true)
    .onRelease(true)
    .capture(true)
    .build();
```

### Priority Conflict Resolution
- Dialogue: priority `20`
- Sword skill: priority `50`
- Paralysis: priority `100`

When two contexts request exclusive capture of the same key, the higher-priority context wins. Lower-priority contexts may still receive events explicitly marked as shared/observable.

---

## 4. Bidirectional Networking Protocol

Suggested channel namespace:
- `sao:input`
- `sao:context_start`
- `sao:context_stop`
- `sao:context_update`
- `sao:protocol_handshake`

*(For initial rollout, prefer a single custom payload channel with a packet-type discriminator rather than registering a separate channel per event.)*

### Client -> Server (`INPUT_EVENT`)
```json
{
  "version": 1,
  "session": "unique-session-id",
  "context": "sao:paralysis",
  "sequence": 42,
  "input": "SPACE",
  "action": "PRESSED"
}
```

### Server -> Client (`CONTEXT_START`)
```json
{
  "version": 1,
  "session": "unique-session-id",
  "context": "sao:paralysis",
  "priority": 100,
  "captureMode": "HYBRID",
  "bindings": [
    {
      "input": "SPACE",
      "capture": true,
      "listenPress": true,
      "listenRelease": false
    }
  ],
  "expiresIn": 10000
}
```

**Paper compatibility rule**: Never accept a client-created context as authorization. Register plugin messaging channels on the Paper server, transmit over player connections, and handle disconnects cleanly. Do not assume plugin messaging is an independent persistent socket.

---

## 5. Context Lifecycle

```text
INACTIVE -> REQUESTED -> ACTIVE -> (COMPLETED | CANCELLED | EXPIRED | DISCONNECTED)
```

Cleanup steps when any context ends (mandatory to prevent stuck keys like permanently captured `SPACE`):
1. Stop accepting new input for that context.
2. Remove its capture rules.
3. Clear buffered input.
4. Release any keys currently suppressed by the framework.
5. Notify local listeners.
6. Remove the context from the active registry.

---

## 6. Public API Example

```java
public class ParalysisMechanic {
    public void start(Player player) {
        InputContext context = InputContext.builder("sao:paralysis")
            .priority(100)
            .captureMode(CaptureMode.HYBRID)
            .bind(InputBinding.builder(InputKey.SPACE)
                .onPress(true)
                .capture(true)
                .build())
            .build();

        InputManager.activate(player, context);
    }

    public void stop(Player player) {
        InputManager.deactivate(player, "sao:paralysis");
    }
}

InputManager.addListener("sao:paralysis", event -> {
    if (event.action() == InputAction.PRESSED) {
        // Process input in consumer mechanic
    }
});
```

Keep client-side registration cleanly separated from server-side authorization and dispatch.

---

## 7. Server-Side Security Checklist

| Protection | Purpose |
|---|---|
| Session IDs | Prevent stale events from affecting new contexts |
| Sequence numbers | Detect duplicate and out-of-order packets |
| Rate limiter | Prevent excessive packet submissions |
| Expiration | Prevent indefinitely active contexts |
| Binding validation | Reject keys not authorized for the context |
| Protocol version | Reject incompatible clients |
| Thread safety | Keep Bukkit API calls on the main server thread |

*Note*: The server validates protocol conformance, not physical keyboard authenticity; gameplay mechanics must account for automation risk.

---

## 8. Default Configuration

**Fabric Client (`config/sao-input.json`)**:
```json
{
  "input": {
    "enabled": true,
    "defaultCaptureMode": "OBSERVE",
    "maxBufferedEvents": 32,
    "showDebugOverlay": false
  }
}
```

**Paper Plugin (`plugins/SaoInput/config.yml`)**:
```yaml
protocol:
  version: 1
  minimum-client-version: 1

input:
  max-events-per-second: 30
  max-active-contexts: 8
  session-timeout-ms: 15000
  reject-unknown-bindings: true

debug:
  log-input-events: false
```

---

## 9. Implementation Roadmap & First Milestone

1. **Shared API and protocol** (`input-api`, `input-common`)
2. **Fabric input engine** (press/release transitions, hybrid capture, priority, cleanup)
3. **Paper networking** (channel registration, payload codecs, sessions, dispatch)
4. **Integration** (session synchronization and lifecycle edge cases)
5. **Testing** (overlapping contexts, disconnects, expiry, held keys, packet flooding, version mismatch)
6. **Example consumer** (Paralysis QTE as the first external mechanic)

**First Milestone**: Working `SPACE` capture demo — Paper starts a context, Fabric captures `SPACE`, server receives individual press events, Paper ends the context and cleanly releases `SPACE`. No paralysis mechanic yet.

## 10. Acceptance Criteria
- Fabric client works on Minecraft 1.21.4.
- Paper plugin works without Fabric installed server-side.
- Detects individual key presses and releases.
- Dynamic context activation/deactivation and coexistence.
- Per-binding hybrid capture leaves normal controls untouched outside exclusive bindings.
- Server validates every incoming event; disconnects clean up all active contexts; stale packets cannot affect new sessions.
- Framework remains fully decoupled from SAO-specific gameplay mechanics.
