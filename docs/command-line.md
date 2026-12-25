# Command line
<!-- agent-hint
covers: the options and behaviour of hivemind-presence announce and scan
source: hivemind_presence/scripts.py, hivemind_presence/discovery.py, hivemind_presence/presence.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: python.md
-->

The `hivemind-presence` command has two subcommands, `announce` and `scan`.

```bash
hivemind-presence announce --name kitchen --upnp true
hivemind-presence scan --upnp true
```

Each on/off option takes a value, for example `--upnp true`.

## announce

`announce` announces a server until you press Ctrl+C.

<!-- table: announce -->
| Option | Type | Default | Effect |
| --- | --- | --- | --- |
| `--port` | int | `5678` | the port of the server that the record holds |
| `--name` | str | `HiveMind-Node` | the friendly name that a scan shows |
| `--service-type` | str | `HiveMind-websocket` | the identifier that a scan must match |
| `--zeroconf` | bool | `True` | announce with mDNS |
| `--upnp` | bool | `False` | announce with UPnP |
| `--ssl` | bool | `False` | tell clients that the server uses TLS |

With `--zeroconf false` and no `--upnp true`, the command runs and announces
nothing.

## scan

`scan` searches the network until you press Ctrl+C.

<!-- table: scan -->
| Option | Type | Default | Effect |
| --- | --- | --- | --- |
| `--zeroconf` | bool | `True` | search with mDNS |
| `--upnp` | bool | `False` | search with UPnP |
| `--service-type` | str | `HiveMind-websocket` | show only nodes with this identifier |

The command shows nothing until it finds a node. For each report, it clears the
screen and prints the table with one more row. With both transports on, one node
can get more than one row.

The table does not show the TLS flag. For a server with TLS, use `wss://` in the
client.

With `--zeroconf false` and no `--upnp true`, the command stops with a
`ValueError`.

---
[← Announce a server](server.md) · [Home](index.md) · [Next →](python.md)
