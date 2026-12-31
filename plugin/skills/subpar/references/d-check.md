# D.6 • Verification

Run the narrowest checks first and record what actually ran.

- Content: parse YAML with duplicate-key detection, resolve identifiers and module paths, trace trigger, conditions and cleanup, then validate with the exact plugin build in staging.
- Integration: compare emitted bytes to fixtures for each direction. Test a supported link and an unsupported client, two players, invalid IDs, replay, delayed response, world swap, logout and plugin disable.
- State: apply an accepted operation twice. A request throttle alone cannot make rewards idempotent. Use a durable transaction keyed by the action's business identity.
- Release: build the correct client and server targets, check dependencies, run one real interaction, reconnect and verify cleanup. Document any step you could not exercise.
- Never print bearer receipts, challenge material, credentials, full player records or private endpoints in diagnostics.
