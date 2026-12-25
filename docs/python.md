# Python API
<!-- agent-hint
covers: LocalPresence, LocalDiscovery, HiveMindNode and how to connect to a node
source: hivemind_presence/__init__.py, hivemind_presence/presence.py, hivemind_presence/discovery.py, hivemind_presence/devices.py
generated: no
verify: python3 docs/check_examples.py
see: transports.md
-->

Use these classes to announce, to scan and to connect from your program. You can
import `LocalPresence`, `LocalDiscovery` and `HiveMindNode` from
`hivemind_presence`.

## Announce

```python
from ovos_utils import wait_for_exit_signal

from hivemind_presence import LocalPresence

presence = LocalPresence(port=5678, name="living_room")
presence.start()
wait_for_exit_signal()  # your server runs here
presence.stop()
```

<!-- table: LocalPresence -->
| Argument of `LocalPresence` | Default | Effect |
| --- | --- | --- |
| `port` | `5678` | the port of the server that the record holds |
| `ssl` | `False` | the TLS flag in the record. The string `"false"` is off |
| `service_type` | `"HiveMind-websocket"` | the identifier that a scanner must match |
| `name` | `"HiveMind-Node"` | the friendly name |
| `upnp` | `False` | announce with UPnP |
| `zeroconf` | `True` | announce with mDNS |

With `upnp` and `zeroconf` both off, the object announces nothing and raises no
error. No argument sets the announced host address.

With UPnP on, the object opens TCP port 8088 when you create it. After `start()`,
a thread keeps the process alive until you call `stop()`. Such an object can start
only one time.

## Scan

```python
from hivemind_presence import HiveMindNode, LocalDiscovery


def show(node: HiveMindNode):
    print(node.friendly_name, node.address)


discovery = LocalDiscovery(upnp=False)
discovery.on_new_node = show
discovery.start()
input("Press Enter to stop\n")
discovery.stop()
```

<!-- table: LocalDiscovery -->
| Argument of `LocalDiscovery` | Default | Effect |
| --- | --- | --- |
| `zeroconf` | `True` | search with mDNS |
| `upnp` | `True` | search with UPnP |
| `service_type` | `"HiveMind-websocket"` | keep only nodes with this identifier |

The class turns UPnP on by default, and the command line does not. With `upnp` and
`zeroconf` both off, the constructor raises `ValueError`. When `zeroconf` is on
and the library is not installed, the object logs a warning.

| Member | What it does |
| --- | --- |
| `start()` | starts the scanners |
| `stop()` | stops the scanners |
| `scan(timeout=25)` | starts the scanners if needed, then yields one `HiveMindNode` for each address, for `timeout` seconds. It does not stop the scanners |
| `nodes` | a dictionary from `host:port` to `HiveMindNode` |
| `on_new_node` | a function that you set. A scanner thread calls it with a `HiveMindNode` |

`on_new_node` can run more than one time for one node, for example one time for
each transport. With UPnP on, create another object to scan again after `stop()`.

Do not use a loop over `scan()` to collect several nodes. When a node arrives
while the body of the loop runs, the generator can raise `RuntimeError`. Use
`on_new_node` or `nodes` instead.

## Nodes

<!-- table: HiveMindNode -->
| Property | Value |
| --- | --- |
| `friendly_name` | the announced name |
| `address` | the string `host:port` |
| `host` | the announced host address |
| `port` | the announced port, an `int` |
| `ssl` | the announced TLS flag, a `bool` |
| `device_type` | the service type that matched |

## Connect to a node

Give the address of the node to `HiveMessageBusClient` from
`hivemind-bus-client`, then call its `connect()` method. `hivemind-core
add-client` gives the access key and the password.

```python
from hivemind_bus_client import HiveMessageBusClient
from hivemind_bus_client.identity import NodeIdentity

from hivemind_presence import LocalDiscovery

discovery = LocalDiscovery(upnp=False)
node = next(discovery.scan(timeout=25), None)
discovery.stop()
if node is None:
    raise SystemExit("no HiveMind node found")

scheme = "wss" if node.ssl else "ws"
bus = HiveMessageBusClient(key="<access key>",
                           password="<password>",
                           host=f"{scheme}://{node.host}",
                           port=node.port,
                           identity=NodeIdentity(app_name="my-app"))
bus.connect()  # returns after the handshake
```

The client does not verify the TLS certificate unless you give
`self_signed=False`.

## HiveMindNode.connect

`HiveMindNode.connect()` builds a `HiveMessageBusClient` for the node and calls
its `run_in_thread()` method. It does not call the `connect()` method of the
client, which starts the handshake. The client that it returns does not complete
the HiveMind handshake. Use the example above instead.

<!-- table: connect -->
| Argument of `connect` | Default | Effect |
| --- | --- | --- |
| `key` | required | the access key |
| `crypto_key` | `None` | goes to the client unchanged |
| `self_signed` | `True` | accept the TLS certificate without a check |
| `useragent` | `"HiveMind-websocket-client"` | the name that the client sends |
| `identity` | `None` | a `NodeIdentity`. With `None`, the method uses the identity of the `hivemind-presence` application |

The method has no password argument. The client reads the password from the
identity, and raises `RuntimeError` when the identity has none.

---
[← Command line](command-line.md) · [Home](index.md) · [Next →](transports.md)
