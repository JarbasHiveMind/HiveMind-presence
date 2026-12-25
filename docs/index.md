# HiveMind-presence documentation
<!-- agent-hint
covers: the discovery flow and the list of pages
source: hivemind_presence/presence.py, hivemind_presence/discovery.py, hivemind_presence/devices.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

HiveMind-presence finds a HiveMind server on the local network, so that you do not
type its address. For the install and a first scan, see the
[README](../README.md).

```mermaid
sequenceDiagram
    participant S as Server machine
    participant C as Other device
    S->>C: announce: name, host, port, TLS flag
    Note over C: scan gives a HiveMindNode
    C->>S: WebSocket connection with access key and password
```

| Page | What you get there |
| --- | --- |
| [Announce a server](server.md) | how hivemind-core announces itself, and its settings |
| [Command line](command-line.md) | each option of `announce` and `scan` |
| [Python API](python.md) | announce, scan and connect from your program |
| [Transports](transports.md) | the mDNS and UPnP records, ports and limits |
