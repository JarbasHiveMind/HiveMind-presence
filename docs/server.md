# Announce a server
<!-- agent-hint
covers: how hivemind-core announces itself through this package, and the settings
source: hivemind_presence/presence.py, hivemind_presence/scripts.py, JarbasHiveMind/HiveMind-core:hivemind_core/service.py, JarbasHiveMind/HiveMind-core:hivemind_core/config.py
generated: no
verify: python3 docs/check_examples.py
see: command-line.md
-->

This page shows how to make a HiveMind server visible to a scan.

## With hivemind-core

`hivemind-core` 4.8.0a1 and later starts the announcer itself when this package is
installed. The stable release 4.0.0 does not.

```bash
uv pip install --prerelease=allow "hivemind-core[presence]>=4.8.0a1" zeroconf
hivemind-core listen
```

The `presence` extra installs `hivemind-presence` and `hivemind-ggwave`. It does
not install `zeroconf`. hivemind-core stops the announcer when it shuts down.

The `presence` block in `~/.config/hivemind-core/server.json` controls the
announcer. These are the defaults:

```json
{
  "presence": {
    "enabled": true,
    "name": "HiveMind-Node",
    "zeroconf": true,
    "upnp": false
  }
}
```

Set `enabled` to `false` to stop the announcement. The port and the TLS flag are
not in this block. hivemind-core takes them from the first entry of
`network_protocol`.

The [configuration reference](https://jarbashivemind.github.io/HiveMind-community-docs/reference/config/)
describes the other keys of `server.json`.

## With the announce command

Run `announce` when `presence.enabled` is `false`, or when your server does not
start an announcer. Run it on the server machine, because it announces the address
of the machine that runs it.

```bash
hivemind-presence announce --port 5678 --name living_room
```

The command does not check that a server listens on the port. It runs until you
press Ctrl+C.

---
[Home](index.md) · [Next →](command-line.md)
