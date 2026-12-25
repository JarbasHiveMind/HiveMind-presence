# HiveMind-presence
<!-- agent-hint
covers: what the package does, the install line, the two commands and one Python example
source: pyproject.toml, hivemind_presence/scripts.py, hivemind_presence/discovery.py, hivemind_presence/presence.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

HiveMind-presence finds [hivemind-core](https://github.com/JarbasHiveMind/HiveMind-core)
on the local network. The server announces its address. A scan on another device
shows that address.

The package gives the `hivemind-presence` command and a Python library. It uses
mDNS (Zeroconf) and UPnP (SSDP). Discovery does not give credentials. A client
needs an access key and a password to connect.

## Install

```bash
uv pip install --prerelease=allow hivemind-presence zeroconf
```

The only stable release on PyPI, 0.0.1, does not have the `hivemind-presence`
command. For this reason, the line uses `--prerelease=allow`.

mDNS needs the `zeroconf` library on the server and on the device that scans.
`zeroconf` has the LGPL license, so this package does not install it. Without it,
mDNS is off and the log shows a warning.

## Quickstart

If you run `hivemind-core` 4.8.0a1 or later, or can upgrade to it, install its
`presence` extra on the server. The stable release 4.0.0 does not have this
extra.

```bash
uv pip install --prerelease=allow "hivemind-core[presence]>=4.8.0a1" zeroconf
```

Restart hivemind-core. It announces itself when it starts to listen. See
[Announce a server](docs/server.md).

For a server that does not announce itself, run this command on the server
machine:

```bash
hivemind-presence announce --port 5678 --name living_room
```

Then scan on another device:

```bash
hivemind-presence scan
```

The scan shows a table with the columns Friendly Name, Host and Port. It adds a
row each time it gets a report of a node. It runs until you press Ctrl+C.

Discovery data is not authenticated. Any device on the network can announce a
name and an address.

## Python

This program scans with mDNS for 10 seconds:

```python
import time

from hivemind_presence import LocalDiscovery

discovery = LocalDiscovery(upnp=False)
discovery.start()
time.sleep(10)
discovery.stop()
for node in discovery.nodes.values():
    print(node.friendly_name, node.address, node.ssl)
```

It prints one line for each node: the name, `host:port`, and the TLS flag. To
connect, see [Connect to a node](docs/python.md#connect-to-a-node).

## Documentation

| Page | What you get there |
| --- | --- |
| [Announce a server](docs/server.md) | how hivemind-core announces itself, and its settings |
| [Command line](docs/command-line.md) | each option of `announce` and `scan` |
| [Python API](docs/python.md) | announce, scan and connect from your program |
| [Transports](docs/transports.md) | the mDNS and UPnP records, ports and limits |
| [Discovery in the HiveMind community docs](https://jarbashivemind.github.io/HiveMind-community-docs/concepts/discovery/) | discovery in a HiveMind network, with the other ways to pair a device |

## Credits

The SSDP server in `hivemind_presence/ssdp.py` keeps the copyright notices of Tim
Potter, John-Mark Gurney, Fluendo, Frank Scholz and Erwan Martin. Its header
declares the MIT license.

## License

`pyproject.toml` declares the MIT license. The [LICENSE](LICENSE) file holds the
text of the Apache License 2.0.
